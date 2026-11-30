import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "fixture.py"


class FixtureTest(unittest.TestCase):
    def test_fixture_playbooks_install_under_an_eval_prefixed_directory(self):
        with tempfile.TemporaryDirectory() as home:
            env = {**os.environ, "HOME": home, "USERPROFILE": home}
            subprocess.run([sys.executable, "-I", str(SCRIPT), "install"], env=env, check=True)
            installed = [p.name for p in (Path(home) / ".agents" / "playbooks").iterdir()]
        self.assertEqual(len(installed), 1)
        self.assertTrue(installed[0].startswith("eval-"))

    def test_no_arguments_exits_1_with_usage(self):
        result = subprocess.run([sys.executable, "-I", str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stderr.startswith("python3 fixture.py install"))


if __name__ == "__main__":
    unittest.main()
