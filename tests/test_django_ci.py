"""Contracts of the Django CI template: stage, level and mutation threshold (R03)."""

import os
import shutil
import subprocess
import textwrap
import unittest

from helpers import ROOT

import pr_check

CI = (ROOT / "perfiles/ci/python-django.yml").read_text(encoding="utf-8")


def configuration(stage: str, level: str, score: str) -> int:
    """Exit code of the template's own validation script."""
    block = CI.split("  configuration:", 1)[1].split("  verify:", 1)[0]
    script = textwrap.dedent(block.split("run: |", 1)[1])
    env = {**os.environ, "STAGE": stage, "LEVEL": level, "MUTATION_MIN": score}
    return subprocess.run([shutil.which("bash") or "bash", "-ec", script], env=env, capture_output=True).returncode


class DjangoCiTests(unittest.TestCase):
    def test_stage_validation_precedes_both_jobs(self) -> None:
        self.assertEqual(CI.count("needs: configuration"), 2)
        self.assertIn("vars.KERNEL_STAGE == '3' && (", CI)

    def test_configuration_boundaries(self) -> None:
        for stage, level, score, ok in [
            ("0", "estandar", "60", False), ("4", "estandar", "60", False),
            ("1", "estandar", "60", True), ("2", "estricto", "74", False),
            ("3", "estricto", "75", True), ("3", "estricto", "101", False),
            ("2", "unknown", "80", False), ("2", "estandar", "100", True),
        ]:
            with self.subTest(stage=stage, level=level, score=score):
                self.assertEqual(configuration(stage, level, score), 0 if ok else 1)

    def test_level_names_are_the_ones_pr_check_accepts(self) -> None:
        """KERNEL_LEVEL is one repository variable read by both workflows."""
        for level in sorted(pr_check.LEVELS):
            with self.subTest(level=level):
                self.assertEqual(configuration("3", level, "75"), 0)
        for level in ("standard", "strict"):
            self.assertNotIn(level, pr_check.LEVELS)
            self.assertEqual(configuration("3", level, "75"), 1)
        self.assertIn("vars.KERNEL_LEVEL || 'estandar'", CI)
        self.assertIn("vars.KERNEL_LEVEL == 'estricto' && '75' || '60'", CI)


if __name__ == "__main__":
    unittest.main()
