import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(*args, stdin=None):
    return subprocess.run(
        [sys.executable, "-m", "topframe_detect"] + list(args),
        cwd=ROOT,
        input=stdin,
        capture_output=True,
        text=True,
    )


class CliTests(unittest.TestCase):
    def test_version(self):
        result = run("--version")
        self.assertEqual(result.returncode, 0)
        self.assertIn("topframe-detect", result.stdout)

    def test_detect_json_is_parseable(self):
        result = run("detect", "tests/fixtures/ai_sample.txt", "--json")
        self.assertEqual(result.returncode, 0)
        self.assertGreater(json.loads(result.stdout)["score"], 60)

    def test_detect_reads_stdin(self):
        result = run("detect", "--json", stdin="It is important to note that this is a test.")
        self.assertEqual(result.returncode, 0)
        self.assertIn("score", json.loads(result.stdout))

    def test_fail_over_exit_code(self):
        self.assertEqual(run("detect", "tests/fixtures/ai_sample.txt", "--fail-over", "50").returncode, 1)
        self.assertEqual(run("detect", "tests/fixtures/ai_sample.txt", "--fail-over", "99").returncode, 0)

    def test_missing_file_is_a_clean_error(self):
        result = run("detect", "definitely-not-here.txt")
        self.assertEqual(result.returncode, 2)
        self.assertIn("cannot read", result.stderr)

    def test_bench_runs(self):
        result = run("bench", "--repeat", "2")
        self.assertEqual(result.returncode, 0)
        self.assertIn("peak RSS", result.stdout)

    def test_launcher_runs_from_any_directory(self):
        launcher = os.path.join(ROOT, "bin", "topframe-detect")
        result = subprocess.run(
            [launcher, "--version"], cwd=__import__("tempfile").gettempdir(),
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("topframe-detect", result.stdout)


if __name__ == "__main__":
    unittest.main()