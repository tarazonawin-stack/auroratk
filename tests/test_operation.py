"""Local checks of the kernel repository (aurora.py)."""

import runpy
import subprocess
import sys
import unittest
from pathlib import Path

from helpers import ROOT, in_temp_dir


class OperationTests(unittest.TestCase):
    def test_affected_selection(self):
        module = runpy.run_path(str(ROOT / "aurora.py"))
        affected = module["affected"]
        self.assertEqual(set(affected(["docs/a.md"])), set(module["QUICK"]))
        self.assertIn("test_kernel_sync.py", affected(["plantillas/AGENTS.md"]))
        self.assertIn("test_context.py", affected(["aurora_context.py"]))
        self.assertEqual(affected(["docs/a.md", "new.py"]), module["FULL"])

    def test_failure_memory(self):
        remember = runpy.run_path(str(ROOT / "aurora.py"))["remember_checks"]
        with in_temp_dir():
            path = Path("history")
            for _ in range(2):
                remember(path, "affected", True)
            remember(path, "quick", False)
            self.assertEqual(path.read_bytes(), b"affected\n")
            remember(path, "full", False)
            self.assertEqual(path.read_bytes(), b"")

    def test_instruction_budget(self):
        for name in ("AGENTS.md", "plantillas/AGENTS.md"):
            with self.subTest(name=name):
                words = (ROOT / name).read_text(encoding="utf-8").split()
                self.assertTrue(0 < len(words) <= 450)

    def test_context_command_delegates_to_the_selector(self):
        result = subprocess.run([sys.executable, "-B", str(ROOT / "aurora.py"), "context", "R02"],
                                capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("**R02 "), 1)


if __name__ == "__main__":
    unittest.main()
