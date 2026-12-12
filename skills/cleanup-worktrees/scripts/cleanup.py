#!/usr/bin/env python3
import argparse
import contextlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

GH = shutil.which("gh") or "gh"
COLUMNS = ["class", "reason", "branch", "worktree", "pr_state", "pr_url", "changes", "unpushed"]


def git(repo, *args, check=True):
    result = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if check and result.returncode != 0:
        sys.exit(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result


def worktrees(repo):
    entries = []
    for block in git(repo, "worktree", "list", "--porcelain").stdout.strip().split("\n\n"):
        fields = dict(line.split(" ", 1) if " " in line else (line, "") for line in block.splitlines())
        branch = fields.get("branch", "-").replace("refs/heads/", "", 1)
        entries.append((fields["worktree"], branch, "locked" in fields, fields.get("HEAD", "-")))
    return entries


def default_branch(repo):
    head = git(repo, "symbolic-ref", "--short", "refs/remotes/origin/HEAD", check=False).stdout.strip()
    if head:
        return head.split("/", 1)[1]
    has_main = git(repo, "show-ref", "--verify", "--quiet", "refs/heads/main", check=False).returncode == 0
    return "main" if has_main else "master"


def slug(repo):
    url = re.sub(r"\.git$", "", git(repo, "remote", "get-url", "origin").stdout.strip())
    return "/".join(re.split(r"[:/]", url)[-2:])


def skill_links():
    links = []
    for folder in (".agents", ".claude"):
        skills = Path.home() / folder / "skills"
        if skills.is_dir():
            links += [(entry.name, os.path.normcase(os.path.realpath(entry))) for entry in skills.iterdir()]
    return links


def lost_on_removal(line):
    if not line.startswith("!! "):
        return True
    name = os.path.basename(line[3:].strip('"'))
    return name == ".env" or name.startswith(".env.")


def under(path, root):
    real, root = (os.path.normcase(os.path.realpath(p)) for p in (path, root))
    return real == root or real.startswith(root + os.sep)


def processes_under(root):
    output = subprocess.run(
        ["lsof", "-a", "-d", "cwd", "-Fpcn"], cwd="/", capture_output=True, text=True, errors="replace"
    ).stdout
    found, fields = {}, {}
    for line in output.splitlines():
        key, value = line[:1], line[1:]
        if key == "p":
            fields = {"p": int(value)}
        elif key == "c":
            fields["c"] = value
        elif key == "n" and os.path.isabs(value) and under(value, root):
            found[fields["p"]] = fields.get("c", "?")
    table = subprocess.run(["ps", "-axo", "pid=,ppid="], capture_output=True, text=True, check=True).stdout
    parents = dict(map(int, line.split()) for line in table.splitlines())
    pid = os.getpid()
    while pid in parents:
        found.pop(pid, None)
        pid = parents.pop(pid)
    found.pop(pid, None)
    return found


def stop_processes(root):
    if not shutil.which("lsof"):
        print(f"skip: lsof not found, processes under {root} left running")
        return
    found = processes_under(root)
    for pid, command in found.items():
        print(f"stopping process {pid} {command}", flush=True)
        with contextlib.suppress(OSError):
            os.kill(pid, signal.SIGTERM)
    deadline = time.monotonic() + 3
    while found and time.monotonic() < deadline:
        time.sleep(0.1)
        found = dict.fromkeys(found.keys() & processes_under(root).keys())
    for pid in found:
        with contextlib.suppress(OSError):
            os.kill(pid, signal.SIGKILL)


def docker(*args):
    return subprocess.run(["docker", *args], capture_output=True, text=True, check=True, timeout=30).stdout


def remove_containers(root):
    labels = '{{.Label "com.docker.compose.project.working_dir"}}\t{{.Label "worktree"}}'
    try:
        lines = docker("ps", "-a", "--format", "{{.ID}}\t{{.Names}}\t" + labels).splitlines()
    except (OSError, subprocess.SubprocessError) as error:
        print(f"skip: docker unavailable, containers for {root} left running ({error})")
        return
    for fields in (line.split("\t") for line in lines):
        if len(fields) < 2:
            continue
        container, name, *paths = fields
        if any(os.path.isabs(path) and under(path, root) for path in paths):
            print(f"removing container {container} {name}", flush=True)
            try:
                docker("rm", "-f", container)
            except (OSError, subprocess.SubprocessError) as error:
                print(f"skip: container {container} {name} not removed ({error})")


def classify(repo, repo_slug, branch):
    if branch == "-":
        return "keep", "no PR", None
    result = subprocess.run(
        [GH, "pr", "list", "--repo", repo_slug, "--state", "all", "--head", branch,
         "--json", "number,state,url,headRefOid"],
        capture_output=True, text=True, stdin=subprocess.DEVNULL,
    )
    if result.returncode != 0:
        sys.exit(result.stderr.strip() or "gh pr list failed")
    prs = json.loads(result.stdout or "[]")
    head = git(repo, "rev-parse", f"refs/heads/{branch}").stdout.strip()
    rules = [
        ("keep", "open PR", lambda p: p["state"] == "OPEN"),
        ("target", "merged", lambda p: p["state"] == "MERGED"
         and git(repo, "merge-base", "--is-ancestor", head, p["headRefOid"], check=False).returncode == 0),
        ("keep", "commits after merge", lambda p: p["state"] == "MERGED"),
        ("keep", "closed without merge", lambda p: p["state"] == "CLOSED"),
    ]
    for cls, reason, match in rules:
        pr = next((p for p in prs if match(p)), None)
        if pr:
            return cls, reason, pr
    return "keep", "no PR", None


def row(repo, repo_slug, links, branch, path, head):
    cls, reason, pr = classify(repo, repo_slug, branch)
    keys = {branch} - {"-"}
    changes = unpushed = "-"
    if pr:
        keys |= {str(pr["number"]), f"#{pr['number']}"}
    if path != "-":
        changes = "missing"
        if os.path.isdir(path):
            status = git(path, "status", "--porcelain", "--untracked-files=all", "--ignored=matching", check=False)
            changes = str(sum(map(lost_on_removal, status.stdout.splitlines()))) if status.returncode == 0 else "unreadable"
        name = Path(path).name
        keys |= {name, os.path.normcase(os.path.abspath(path))}
        if name.startswith("proto-"):
            cls, reason = "target", f"proto ({reason})"
            tip = f"refs/heads/{branch}" if branch != "-" else head
            unpushed = git(repo, "rev-list", "--count", tip, "--not", "--remotes").stdout.strip()
        real = os.path.normcase(os.path.realpath(path))
        link = next((n for n, target in links if under(target, real)), None)
        if link:
            cls, reason = "keep", f"linked: {link}"
    state, url = (pr["state"], pr["url"]) if pr else ("-", "-")
    return keys, [cls, reason, branch, path, state, url, changes, unpushed]


def audit(repo):
    git(repo, "fetch", "--prune", "--quiet")
    entries = worktrees(repo)
    skip = {default_branch(repo), entries[0][1]} - {"-"}
    repo_slug, links = slug(repo), skill_links()
    items = [(branch, path, head) for path, branch, _, head in entries[1:] if branch not in skip]
    attached = {branch for _, branch, _, _ in entries}
    for branch in git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads").stdout.split():
        if branch not in skip and branch not in attached:
            items.append((branch, "-", "-"))
    return [row(repo, repo_slug, links, *item) for item in items]


def matching(rows, name):
    wanted = {name, os.path.normcase(os.path.abspath(name))}
    return [fields for keys, fields in rows if keys & wanted]


def at_risk(fields):
    return any(count not in ("-", "0", "missing") for count in fields[6:8])


def select(rows, names, accepts, label):
    chosen, refused = {}, []
    for name in names:
        hits = matching(rows, name)
        if not hits or not all(accepts(fields) for fields in hits):
            refused.append(name)
        chosen.update({(fields[2], fields[3]): fields for fields in hits})
    if refused:
        sys.exit(f"refused, not {label}: {' '.join(refused)}")
    return chosen


def remove(repo, rows, names, keep_names):
    targets = select(rows, names, lambda fields: fields[0] == "target", "a target")
    forced = select(rows, keep_names, lambda fields: fields[0] == "keep" or at_risk(fields), "a keep row")
    risky = [fields[2] if fields[2] != "-" else fields[3] for key, fields in targets.items() if at_risk(fields) and key not in forced]
    if risky:
        sys.exit(f"refused, uncommitted or unpushed work: {' '.join(risky)}; pass to --force-keep once the human confirms")
    chosen = {**targets, **forced}
    locked_paths = {path for path, _, locked, _ in worktrees(repo) if locked}
    locked = [branch if branch != "-" else path for branch, path in chosen if path in locked_paths]
    if locked:
        sys.exit(f"refused, locked worktree: {' '.join(locked)}; unlock it first")
    for (branch, path), fields in forced.items():
        print(f"overriding keep ({fields[1]}): {branch} {path}")
    def run(args, check=True):
        print("+ git " + " ".join(args), flush=True)
        return git(repo, *args, check=check)

    for _, path in chosen:
        if path != "-":
            stop_processes(path)
            remove_containers(path)
            run(["worktree", "remove", "--force", path])
    failed = []
    checked_out = {branch: path for path, branch, _, _ in worktrees(repo)}
    for branch in dict.fromkeys(b for b, _ in chosen if b != "-"):
        if branch in checked_out:
            print(f"keeping branch {branch}, checked out in {checked_out[branch]}", flush=True)
        else:
            result = run(["branch", "-D", branch], check=False)
            if result.returncode != 0:
                failed.append(f"failed to delete branch {branch}: {result.stderr.strip()}")
    if not any(branch == "-" and not os.path.isdir(path) for path, branch, _, _ in worktrees(repo)):
        run(["worktree", "prune"])
    if failed:
        sys.exit("\n".join(failed))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("repo")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--only", help="branch, worktree path or directory name, or PR number")
    group.add_argument("--remove", nargs="+", metavar="NAME", help="remove these targets")
    parser.add_argument("--force-keep", nargs="+", metavar="NAME", help="remove these keep rows")
    args = parser.parse_args()
    if args.only and args.force_keep:
        parser.error("--force-keep cannot be used with --only")
    rows = audit(args.repo)
    if args.remove or args.force_keep:
        return remove(args.repo, rows, args.remove or [], args.force_keep or [])
    fields = [f for _, f in rows]
    if args.only:
        fields = matching(rows, args.only)
        if not fields:
            sys.exit(f"no worktree or local branch matches {args.only}")
    print("\t".join(COLUMNS))
    for f in fields:
        print("\t".join(f))


if __name__ == "__main__":
    main()
