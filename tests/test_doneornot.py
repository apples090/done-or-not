import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import doneornot  # noqa: E402


def git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
        env={
            "GIT_AUTHOR_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.com",
            "GIT_COMMITTER_NAME": "Test",
            "GIT_COMMITTER_EMAIL": "test@example.com",
            "PATH": "/usr/bin:/bin:/usr/local/bin",
            "HOME": str(repo),
        },
    )


class ReceiptTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        git(self.repo, "init", "-q")
        (self.repo / "app.py").write_text("print('hi')\n", encoding="utf-8")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-qm", "init")
        (self.repo / "app.py").write_text("print('hello')\nprint('world')\n", encoding="utf-8")
        (self.repo / "new.txt").write_text("brand new\n", encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_receipt_contains_evidence(self) -> None:
        receipt, passed = doneornot.build_receipt(
            self.repo, "Demo task", "python3 -c \"print('ok')\"", timeout=60
        )
        self.assertTrue(passed)
        self.assertIn("Demo task", receipt)
        self.assertIn("| M | `app.py` |", receipt)
        self.assertIn("new.txt", receipt)
        self.assertIn("Exit code: **0**", receipt)
        self.assertIn("does **not** prove the work is correct", receipt)

    def test_failing_test_is_recorded(self) -> None:
        receipt, passed = doneornot.build_receipt(
            self.repo, "Failing", "python3 -c \"raise SystemExit(3)\"", timeout=60
        )
        self.assertFalse(passed)
        self.assertIn("FAILED", receipt)
        self.assertIn("Exit code: **3**", receipt)

    def test_no_test_cmd_warns(self) -> None:
        receipt, passed = doneornot.build_receipt(self.repo, "No tests", None, timeout=60)
        self.assertFalse(passed)
        self.assertIn("No test command", receipt)


if __name__ == "__main__":
    unittest.main()
