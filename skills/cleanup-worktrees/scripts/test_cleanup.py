import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import unittest
from itertools import count
from pathlib import Path
from unittest import mock

import cleanup

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "cleanup.py"
FAKE_GH = HERE.parent / "evals" / "fake_gh.py"
FAKE_DOCKER = """#!/usr/bin/env python3
import json, sys
from pathlib import Path

state = Path(__file__).with_name("docker.json")
data = json.loads(state.read_text())
if data["down"]:
    sys.exit("Cannot connect to the Docker daemon")
if sys.argv[1] == "ps":
    for row in data["containers"]:
        print("\\t".join(row))
else:
    with state.with_name("docker.log").open("a") as log:
        log.write(" ".join(sys.argv[1:]) + "\\n")
"""


class CleanupTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        shutil.copy(FAKE_GH, bin_dir / "gh")
        (bin_dir / "gh").chmod(0o755)
        (bin_dir / "gh.cmd").write_text(f'@"{sys.executable}" "{bin_dir / "gh"}" %*\r\n')
        (bin_dir / "docker").write_text(FAKE_DOCKER)
        (bin_dir / "docker").chmod(0o755)
        self.docker([])
        self.env = dict(
            os.environ,
            PATH=f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
            HOME=str(self.root),
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_AUTHOR_NAME="t",
            GIT_AUTHOR_EMAIL="t@example.com",
            GIT_COMMITTER_NAME="t",
            GIT_COMMITTER_EMAIL="t@example.com",
        )
        self.origin = self.root / "origin.git"
        self.app = self.root / "app"
        self.git(self.root, "init", "--bare", "-q", "-b", "main", str(self.origin))
        self.git(self.root, "clone", "-q", str(self.origin), str(self.app))
        self.git(self.app, "commit", "-q", "--allow-empty", "-m", "one")
        self.git(self.app, "push", "-q", "origin", "HEAD:main")
        merged = self.add_worktree("done")
        self.add_worktree("open")
        self.add_worktree("wip")
        prs = {
            "done": [self.pr(1, "MERGED", self.git(merged, "rev-parse", "HEAD"))],
            "open": [self.pr(2, "OPEN", "0" * 40)],
        }
        (bin_dir / "prs.json").write_text(json.dumps(prs))

    def docker(self, containers, down=False):
        (self.root / "bin" / "docker.json").write_text(json.dumps({"containers": containers, "down": down}))

    def docker_calls(self):
        log = self.root / "bin" / "docker.log"
        return log.read_text().splitlines() if log.exists() else []

    def sleeper(self, cwd, setup=""):
        cwd.mkdir(parents=True, exist_ok=True)
        code = f"import signal, time\n{setup}\nprint(flush=True)\ntime.sleep(60)"
        process = subprocess.Popen([sys.executable, "-I", "-c", code], cwd=cwd, stdout=subprocess.PIPE)
        self.addCleanup(process.stdout.close)
        self.addCleanup(process.wait)
        self.addCleanup(process.kill)
        process.stdout.readline()
        return process

    def git(self, cwd, *args):
        result = subprocess.run(["git", "-C", str(cwd), *args], env=self.env, capture_output=True, text=True, check=True)
        return result.stdout.strip()

    def pr(self, number, state, head):
        return {"number": number, "state": state, "url": f"https://example.com/{number}", "headRefOid": head}

    def add_worktree(self, name):
        path = self.root / "trees" / name
        self.git(self.app, "worktree", "add", "-q", "-b", name, str(path))
        self.git(path, "commit", "-q", "--allow-empty", "-m", name)
        return path

    def run_script(self, *args):
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT), str(self.app), *args],
            cwd=self.root, env=self.env, capture_output=True, text=True,
        )

    def branches(self):
        return set(self.git(self.app, "for-each-ref", "--format=%(refname:short)", "refs/heads").split())

    def assert_untouched(self, result, message):
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertEqual(result.stderr.strip(), message)
        self.assertEqual(result.stdout, "")
        self.assertEqual(self.branches(), {"main", "done", "open", "wip"})
        for name in ("done", "open", "wip"):
            self.assertTrue((self.root / "trees" / name).is_dir(), name)

    def assert_refused(self, result, message):
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertEqual(result.stderr.strip(), message)
        self.assertEqual(result.stdout, "")

    def risk_message(self, name):
        return f"refused, uncommitted or unpushed work: {name}; pass to --force-keep once the human confirms"

    def test_local_behind_pr_head_is_a_merged_target(self):
        done = self.root / "trees" / "done"
        self.git(done, "commit", "-q", "--allow-empty", "-m", "on the PR only")
        head = self.git(done, "rev-parse", "HEAD")
        self.git(done, "reset", "-q", "--hard", "HEAD~1")
        (self.root / "bin" / "prs.json").write_text(json.dumps({"done": [self.pr(1, "MERGED", head)]}))
        result = self.run_script("--only", "done")
        self.assertEqual(result.stdout.splitlines()[1].split("\t")[:2], ["target", "merged"], result.stderr)

    def test_local_ahead_of_pr_head_is_kept(self):
        self.git(self.root / "trees" / "done", "commit", "-q", "--allow-empty", "-m", "after merge")
        result = self.run_script("--only", "done")
        self.assertEqual(result.stdout.splitlines()[1].split("\t")[:2], ["keep", "commits after merge"], result.stderr)

    def test_merged_pr_head_not_a_local_object_is_kept(self):
        (self.root / "bin" / "prs.json").write_text(json.dumps({"done": [self.pr(1, "MERGED", "1" * 40)]}))
        result = self.run_script("--only", "done")
        self.assertEqual(result.stdout.splitlines()[1].split("\t")[:2], ["keep", "commits after merge"], result.stderr)

    def test_remove_refuses_a_proto_branch_with_unpushed_commits(self):
        path = self.add_worktree("proto-x")
        self.assert_refused(self.run_script("--remove", "proto-x"), self.risk_message("proto-x"))
        self.assertTrue(path.is_dir())

    def test_remove_refuses_a_detached_proto_with_unpushed_commits(self):
        path = self.root / "trees" / "proto-d"
        self.git(self.app, "worktree", "add", "-q", "--detach", str(path))
        self.git(path, "commit", "-q", "--allow-empty", "-m", "detached")
        self.assert_refused(self.run_script("--remove", "proto-d"), self.risk_message(path.as_posix()))
        self.assertTrue(path.is_dir())

    def test_detached_proto_with_a_deleted_directory_keeps_its_unpushed_commits(self):
        path = self.root / "trees" / "proto-d"
        self.git(self.app, "worktree", "add", "-q", "--detach", str(path))
        self.git(path, "commit", "-q", "--allow-empty", "-m", "detached")
        shutil.rmtree(path)
        entry = f"worktree {path.as_posix()}\n"
        self.assert_refused(self.run_script("--remove", "proto-d"), self.risk_message(path.as_posix()))
        shutil.rmtree(self.root / "trees" / "done")
        result = self.run_script("--remove", "done")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("trees/done", self.git(self.app, "worktree", "list", "--porcelain"))
        self.assertIn(entry, self.git(self.app, "worktree", "list", "--porcelain"))
        result = self.run_script("--force-keep", "proto-d")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(entry, self.git(self.app, "worktree", "list", "--porcelain"))

    def test_remove_clears_a_target_whose_directory_is_gone(self):
        shutil.rmtree(self.root / "trees" / "done")
        result = self.run_script("--remove", "done")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.branches(), {"main", "open", "wip"})
        self.assertNotIn("trees/done", self.git(self.app, "worktree", "list", "--porcelain"))

    def test_remove_refuses_a_target_whose_status_fails(self):
        path = self.root / "trees" / "done"
        (path / self.git(path, "rev-parse", "--git-path", "index")).write_text("corrupt")
        self.assert_refused(self.run_script("--remove", "done"), self.risk_message("done"))
        self.assertTrue(path.is_dir())

    def test_audit_says_missing_only_when_the_directory_is_gone(self):
        shutil.rmtree(self.root / "trees" / "done")
        result = self.run_script("--only", "done")
        self.assertEqual(result.stdout.splitlines()[1].split("\t")[6], "missing", result.stderr)

    def ignore(self, *patterns):
        (self.app / ".git" / "info" / "exclude").write_text("\n".join(patterns))

    def test_ignored_env_files_are_work_to_lose(self):
        self.ignore(".env", ".env.*")
        done = self.root / "trees" / "done"
        for name in (".env", ".env.local", "sub dir/.env"):
            with self.subTest(name):
                secret = done / name
                secret.parent.mkdir(exist_ok=True)
                secret.write_text("TOKEN=1")
                audit = self.run_script("--only", "done")
                self.assertEqual(audit.stdout.splitlines()[1].split("\t")[6], "1", audit.stderr)
                self.assert_untouched(self.run_script("--remove", "done"), self.risk_message("done"))
                secret.unlink()
        (done / ".env").write_text("TOKEN=1")
        result = self.run_script("--force-keep", "done")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(done.exists())

    def test_other_ignored_files_do_not_block_removal(self):
        self.ignore("coverage.txt", "node_modules/")
        done = self.root / "trees" / "done"
        (done / "coverage.txt").write_text("ok")
        (done / "node_modules" / "pkg").mkdir(parents=True)
        (done / "node_modules" / "pkg" / ".env").write_text("sample")
        result = self.run_script("--remove", "done")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(done.exists())

    def test_remove_clears_a_branch_checked_out_in_two_worktrees(self):
        twin = self.root / "trees" / "twin"
        self.git(self.app, "worktree", "add", "-q", "--force", str(twin), "done")
        result = self.run_script("--remove", "done")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.branches(), {"main", "open", "wip"})
        self.assertFalse((self.root / "trees" / "done").exists())
        self.assertFalse(twin.exists())

    def test_remove_keeps_a_branch_still_checked_out_in_an_unselected_worktree(self):
        done = self.root / "trees" / "done"
        twin = self.root / "trees" / "twin"
        self.git(self.app, "worktree", "add", "-q", "--force", str(twin), "done")
        self.git(self.app, "branch", "later", "done")
        prs = self.root / "bin" / "prs.json"
        data = json.loads(prs.read_text())
        data["later"] = [self.pr(3, "MERGED", self.git(done, "rev-parse", "HEAD"))]
        prs.write_text(json.dumps(data))
        result = self.run_script("--remove", "twin", "later")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"keeping branch done, checked out in {done.as_posix()}", result.stdout.splitlines())
        self.assertIn("+ git worktree prune", result.stdout.splitlines())
        self.assertEqual(self.branches(), {"main", "done", "open", "wip"})
        self.assertTrue(done.is_dir())
        self.assertFalse(twin.exists())

    def test_a_failed_branch_delete_does_not_stop_later_deletes_or_the_prune(self):
        done = self.root / "trees" / "done"
        twin = self.root / "trees" / "twin"
        self.git(self.app, "worktree", "add", "-q", "--force", str(twin), "done")
        subprocess.run(["git", "-C", str(twin), "rebase", "--exec", "false", "HEAD~1"], env=self.env, capture_output=True)
        self.git(self.app, "branch", "later", "done")
        prs = self.root / "bin" / "prs.json"
        data = json.loads(prs.read_text())
        data["later"] = [self.pr(3, "MERGED", self.git(done, "rev-parse", "HEAD"))]
        prs.write_text(json.dumps(data))
        result = self.run_script("--remove", "done", "later")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("failed to delete branch done: ", result.stderr)
        self.assertIn("+ git worktree prune", result.stdout.splitlines())
        self.assertEqual(self.branches(), {"main", "done", "open", "wip"})
        self.assertFalse(done.exists())
        self.assertTrue(twin.is_dir())

    def test_force_keep_covers_a_dirty_target_also_passed_to_remove(self):
        (self.root / "trees" / "done" / "scratch").write_text("lost")
        result = self.run_script("--remove", "done", "--force-keep", "done")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.branches(), {"main", "open", "wip"})

    def test_locked_worktree_is_refused_before_anything_is_removed(self):
        self.git(self.app, "worktree", "lock", str(self.root / "trees" / "wip"))
        self.assert_untouched(
            self.run_script("--remove", "done", "--force-keep", "wip"),
            "refused, locked worktree: wip; unlock it first",
        )

    def test_remove_refuses_a_keep_row(self):
        self.assert_untouched(self.run_script("--remove", "done", "wip"), "refused, not a target: wip")

    def test_remove_refuses_a_target_with_work_to_lose_until_force_keep(self):
        (self.root / "trees" / "done" / "scratch").write_text("lost")
        self.assert_untouched(
            self.run_script("--remove", "done"),
            "refused, uncommitted or unpushed work: done; pass to --force-keep once the human confirms",
        )
        result = self.run_script("--force-keep", "done")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.branches(), {"main", "open", "wip"})
        self.assertFalse((self.root / "trees" / "done").exists())

    def test_force_keep_removes_only_the_named_keep_row_and_its_dirty_work(self):
        (self.root / "trees" / "wip" / "scratch").write_text("lost")
        self.git(self.app, "push", "-q", "origin", "wip")
        result = self.run_script("--force-keep", "wip")
        self.assertEqual(result.returncode, 0, result.stderr)
        path = (self.root / "trees" / "wip").as_posix()
        self.assertEqual(
            [line for line in result.stdout.splitlines() if not line.startswith("skip: ")],
            [
                f"overriding keep (no PR): wip {path}",
                f"+ git worktree remove --force {path}",
                "+ git branch -D wip",
                "+ git worktree prune",
            ],
        )
        self.assertFalse(Path(path).exists())
        self.assertEqual(self.branches(), {"main", "done", "open"})
        self.assertIn("refs/heads/wip", self.git(self.origin, "for-each-ref"))

    def test_force_keep_combines_with_remove(self):
        result = self.run_script("--remove", "done", "--force-keep", "#2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("overriding keep (open PR): open ", result.stdout)
        self.assertEqual(self.branches(), {"main", "wip"})

    def test_force_keep_refuses_a_target(self):
        self.assert_untouched(self.run_script("--force-keep", "wip", "done"), "refused, not a keep row: done")

    def test_default_branch_and_main_checkout_are_refused(self):
        self.git(self.app, "switch", "-q", "-c", "side")
        for name in ("main", "side", str(self.app)):
            result = self.run_script("--force-keep", name)
            self.assertEqual(result.stderr.strip(), f"refused, not a keep row: {name}")
            self.assertEqual(result.returncode, 1)
        self.assertEqual(self.branches(), {"main", "side", "done", "open", "wip"})
        self.assertTrue(self.app.is_dir())

    @unittest.skipUnless(os.name == "posix" and shutil.which("lsof"), "needs lsof")
    def test_remove_stops_only_processes_running_under_the_target(self):
        trees = self.root / "trees"
        server = self.sleeper(trees / "done")
        stubborn = self.sleeper(trees / "done" / "web", "signal.signal(signal.SIGTERM, signal.SIG_IGN)")
        kept = [self.sleeper(trees / "open"), self.sleeper(trees / "done-sibling")]
        (trees / "done" / "web").rmdir()
        for args in ((), ("--only", "done"), ("--remove", "done", "wip")):
            self.run_script(*args)
            self.assertIsNone(server.poll(), args)
        result = self.run_script("--remove", "done")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(server.wait(timeout=10), -signal.SIGTERM)
        self.assertEqual(stubborn.wait(timeout=10), -signal.SIGKILL)
        self.assertEqual([process.poll() for process in kept], [None, None])
        self.assertIn(f"stopping process {server.pid} ", result.stdout)
        self.assertFalse((trees / "done").exists())

    @unittest.skipUnless(os.name == "posix" and shutil.which("lsof"), "needs lsof")
    def test_remove_spares_itself_and_its_ancestors(self):
        done = self.root / "trees" / "done"
        self.docker([["c1", "unlabelled", "", ""]])
        result = subprocess.run(
            ["sh", "-c", '"$0" "$@" && echo alive', sys.executable, "-I", str(SCRIPT), str(self.app), "--remove", "done"],
            cwd=done, env=self.env, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[-1], "alive")
        self.assertNotIn("stopping", result.stdout)
        self.assertEqual(self.docker_calls(), [])

    @unittest.skipUnless(os.name == "posix", "fake docker is a shebang script")
    def test_remove_deletes_only_containers_started_under_the_target(self):
        trees = self.root / "trees"
        self.docker([
            ["c1", "compose-root", str(trees / "done"), ""],
            ["c2", "label-below", "", str(trees / "done" / "web")],
            ["c3", "compose-kept", str(trees / "open"), ""],
            ["c4", "label-sibling", "", str(trees / "done-sibling")],
            ["c5", "unlabelled", "", ""],
        ])
        self.run_script("--only", "done")
        self.assertEqual(self.docker_calls(), [])
        result = self.run_script("--remove", "done")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.docker_calls(), ["rm -f c1", "rm -f c2"])
        self.assertIn("removing container c1 compose-root", result.stdout.splitlines())

    @unittest.skipUnless(os.name == "posix", "fake docker is a shebang script")
    def test_docker_daemon_down_does_not_block_removal(self):
        self.docker([], down=True)
        result = self.run_script("--remove", "done")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("skip: docker unavailable", result.stdout)
        self.assertFalse((self.root / "trees" / "done").exists())

    @unittest.skipUnless(os.name == "posix", "needs symlinks")
    def test_missing_lsof_and_docker_do_not_block_removal(self):
        bin_dir = self.root / "bin"
        (bin_dir / "docker").unlink()
        (bin_dir / "git").symlink_to(shutil.which("git"))
        (bin_dir / "python3").symlink_to(sys.executable)
        self.env["PATH"] = str(bin_dir)
        result = self.run_script("--remove", "done")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("skip: lsof not found", result.stdout)
        self.assertIn("skip: docker unavailable", result.stdout)
        self.assertFalse((self.root / "trees" / "done").exists())


class UnitTest(unittest.TestCase):
    @unittest.skipUnless(os.name == "posix", "needs symlinks")
    def test_under_resolves_symlinks_and_rejects_siblings(self):
        with tempfile.TemporaryDirectory() as tmp:
            real = Path(tmp).resolve() / "done"
            (real / "web").mkdir(parents=True)
            link = real.with_name("link")
            link.symlink_to(real)
            self.assertTrue(cleanup.under(real / "web", link))
            self.assertTrue(cleanup.under(link / "web", real))
            self.assertTrue(cleanup.under(link, real))
            self.assertFalse(cleanup.under(f"{real}-2", real))
            self.assertFalse(cleanup.under("/", real))

    @unittest.skipUnless(os.name == "posix", "needs posix paths")
    def test_ancestors_above_another_users_process_are_spared(self):
        outputs = {
            "lsof": "p10\ncterminal\nn/trees/done\np30\ncpython\nn/trees/done\np40\ncserver\nn/trees/done\n",
            "ps": "  10     1\n  20    10\n  30    20\n  40     1\n",
        }
        run = lambda args, **kwargs: subprocess.CompletedProcess(args, 0, outputs[args[0]])
        with mock.patch.object(cleanup.subprocess, "run", run), mock.patch.object(cleanup.os, "getpid", lambda: 30):
            self.assertEqual(cleanup.processes_under("/trees/done"), {40: "server"})

    @unittest.skipUnless(os.name == "posix", "needs SIGKILL")
    def test_process_started_during_the_grace_is_not_killed(self):
        scans = iter([{1: "server"}])
        with (
            mock.patch.object(cleanup.shutil, "which", return_value="lsof"),
            mock.patch.object(cleanup, "processes_under", lambda root: next(scans, {1: "server", 2: "late"})),
            mock.patch.object(cleanup.time, "monotonic", count().__next__),
            mock.patch.object(cleanup.time, "sleep"),
            mock.patch.object(cleanup.os, "kill") as kill,
            mock.patch("builtins.print"),
        ):
            cleanup.stop_processes("/trees/done")
        self.assertEqual(kill.call_args_list, [mock.call(1, signal.SIGTERM), mock.call(1, signal.SIGKILL)])

    def test_bad_container_line_or_failed_removal_does_not_skip_the_rest(self):
        root = os.path.abspath("done")
        listing = f"c1\tstuck\t{root}\t\nlabel tail\nc2\tnext\t{root}\t\n"

        def docker(*args):
            if args[0] == "ps":
                return listing
            if args[-1] == "c1":
                raise subprocess.CalledProcessError(1, "docker")
            return ""

        with mock.patch.object(cleanup, "docker", side_effect=docker) as calls, mock.patch("builtins.print") as printed:
            cleanup.remove_containers(root)
        self.assertEqual(calls.call_args_list[1:], [mock.call("rm", "-f", "c1"), mock.call("rm", "-f", "c2")])
        output = "\n".join(call.args[0] for call in printed.call_args_list)
        self.assertIn("skip: container c1 stuck not removed", output)
        self.assertNotIn("docker unavailable", output)


if __name__ == "__main__":
    unittest.main()
