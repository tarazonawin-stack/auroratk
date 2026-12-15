"""Contracts for agent instructions and CI stages."""
import os
import json
import shutil
import subprocess
import sys
import textwrap
import unittest
from pathlib import Path
from helpers import in_temp_dir

ROOT = Path(__file__).resolve().parents[1]
CI = (ROOT / "perfiles/ci/python-django.yml").read_text(encoding="utf-8")


class OperationTests(unittest.TestCase):
    def test_combined_context(self):
        def select(*args):
            return subprocess.run([sys.executable, "-B", str(ROOT / "aurora.py"), "context", *args],
                                  capture_output=True, encoding="utf-8")

        pair = ["--task", "analizar", "--task", "planificar"]
        result = select(*pair, "--profile", "stack-node-typescript")
        self.assertEqual(result.returncode, 0, result.stderr)
        for marker in ["Analyst", "Coordinator", "**R01 ", "**R02 ", "# Perfil · Profile: Node"]:
            self.assertEqual(result.stdout.count(marker), 1, marker)
        self.assertEqual(select(*pair, "--team").returncode, 2)
        self.assertEqual(select(*pair, "--budget", "100").returncode, 2)
        self.assertEqual(select(*pair[:2]).stdout, select(*pair[:2], *pair[:2]).stdout)

    def test_team_routing(self):
        result = subprocess.run([sys.executable, "-B", str(ROOT / "aurora.py"), "context",
                                 "--team", "--request", "Implementa la interfaz"],
                                capture_output=True, encoding="utf-8", check=True)
        steps = json.loads(result.stdout)
        self.assertEqual([s["task"] for s in steps], ["interfaz", "implementar", "revisar", "cerrar"])
        self.assertTrue(steps[2]["independent"])
        self.assertEqual(steps[3]["after"], "revisar")

    def test_task_inference(self):
        def select(*args):
            return subprocess.run([sys.executable, "-B", str(ROOT / "aurora.py"), "context", *args],
                                  capture_output=True, encoding="utf-8")

        for request, marker in [("Revisa los cambios", "Reviewer"), ("Plan the release", "Coordinator"),
                                ("Cierra la sesión", "name: cerrar-sesion"), ("PR de riesgo 3", "con-tus-palabras")]:
            result = select("--request", request)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(marker, result.stdout)
        for request in ["no implementes", "no revises", "no revisar", "analiza y revisa", "continúa"]:
            result = select("--request", request)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
        self.assertIn("Analyst", select("--request", "revisa", "--task", "analizar").stdout)

    def test_affected_selection(self):
        import runpy
        module = runpy.run_path(str(ROOT / "aurora.py"))
        affected = module["affected"]
        self.assertEqual(set(affected(["docs/a.md"])), set(module["QUICK"]))
        self.assertIn("test_kernel_sync.py", affected(["plantillas/AGENTS.md"]))
        self.assertEqual(affected(["docs/a.md", "new.py"]), module["FULL"])

    def test_failure_memory(self):
        import runpy
        remember = runpy.run_path(str(ROOT / "aurora.py"))["remember_checks"]
        with in_temp_dir():
            path = Path("history")
            for _ in range(2):
                remember(path, "affected", True)
            remember(path, "quick", False)
            self.assertEqual(path.read_bytes(), b"affected\n")
            remember(path, "full", False)
            self.assertEqual(path.read_bytes(), b"")

    def test_review_routes_visual_and_defers_large_profile(self):
        for args, marker in [(["--request", "Revisa la interfaz"], "Web:"),
                             (["--task", "revisar", "--profile", "stack-python"], "Perfil pendiente:")]:
            result = subprocess.run([sys.executable, "-B", str(ROOT / "aurora.py"), "context", *args],
                                    capture_output=True, encoding="utf-8", check=True)
            self.assertIn(marker, result.stdout)
            self.assertIn("Reviewer", result.stdout)

    def test_selective_context(self):
        def run(*args):
            return subprocess.run([sys.executable, "-B", str(ROOT / "aurora.py"),
                                   "context", *args], capture_output=True, encoding="utf-8")

        self.assertEqual(run().stdout.count("**R"), 16)
        self.assertIn("--skill cerrar-sesion", run().stdout)
        skill = run("--skill", "cerrar-sesion")
        self.assertIn("# Cerrar la sesión", skill.stdout)
        self.assertNotIn("name: con-tus-palabras", skill.stdout)
        selected = run("r02", "R02", "--profile", "stack-python")
        self.assertEqual(selected.returncode, 0, selected.stderr)
        self.assertEqual(selected.stdout.count("**R02 "), 1)
        self.assertNotIn("**R03 ", selected.stdout)
        self.assertIn((ROOT / "perfiles/stack-python.md").read_text(encoding="utf-8").strip(), selected.stdout)
        for args in [("R99",), ("R01", "--budget", "10"), ("--profile", "../README"),
                     ("--skill", "../README"), ("--skill", "cerrar-sesion", "--budget", "20")]:
            rejected = run(*args)
            self.assertEqual(rejected.returncode, 2)
            self.assertFalse(rejected.stdout)

    def test_scoped_lessons(self):
        with in_temp_dir() as folder:
            shutil.copy(ROOT / "aurora.py", folder)
            shutil.copy(ROOT / "aurora_context.py", folder)
            shutil.copy(ROOT / "KERNEL.md", folder)
            Path("docs").mkdir()
            Path("docs/ESTADO.md").write_text("checkpoint", encoding="utf-8")
            Path("docs/LECCIONES.md").write_text(
                "- [R03] unrelated\n- [R13] oldest\n- [R13] A\n- [R13] B\n- [R13] B\n- [R13] C\n",
                encoding="utf-8")
            result = subprocess.run([sys.executable, "-B", "aurora.py", "context", "--resume", "R13"],
                                    capture_output=True, encoding="utf-8", check=True)
            self.assertTrue(result.stdout.startswith("checkpoint"))
            self.assertEqual(result.stdout.split("Antecedentes para verificar:\n")[1], "C\nB\nA\n")

    def test_instruction_budget(self):
        for name in ("AGENTS.md", "plantillas/AGENTS.md"):
            with self.subTest(name=name):
                words = (ROOT / name).read_text(encoding="utf-8").split()
                self.assertTrue(0 < len(words) <= 450)

    def test_context_settings(self):
        with in_temp_dir():
            for name in ("aurora_context.py", "KERNEL.md"):
                shutil.copy(ROOT / name, name)
            config = Path("aurora.toml")
            command = [sys.executable, "-B", "aurora_context.py", "R01"]
            config.write_text("[context]\nbudget=5\n", encoding="utf-8")
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)
            self.assertEqual(subprocess.run(command + ["--budget", "8000"], capture_output=True).returncode, 0)
            for invalid in ("lessons=0", "budget=true", 'profiles=["missing"]'):
                config.write_text("[context]\n" + invalid, encoding="utf-8")
                self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)

    def test_stage_validation_precedes_both_jobs(self):
        self.assertIn('[[ "$STAGE" =~ ^[123]$ ]]', CI)
        self.assertEqual(CI.count("needs: configuration"), 2)
        self.assertIn("vars.KERNEL_STAGE == '3' && (", CI)

    def test_configuration_boundaries(self):
        block = CI.split("  configuration:", 1)[1].split("  verify:", 1)[0]
        script = textwrap.dedent(block.split("run: |", 1)[1])
        for stage, level, score, ok in [
            ("0", "standard", "60", False), ("4", "standard", "60", False),
            ("1", "standard", "60", True), ("2", "strict", "74", False),
            ("3", "strict", "75", True), ("3", "strict", "101", False),
            ("2", "unknown", "80", False), ("2", "standard", "100", True),
        ]:
            with self.subTest(stage=stage, level=level, score=score):
                env = dict(os.environ, STAGE=stage, LEVEL=level, MUTATION_MIN=score)
                result = subprocess.run([shutil.which("bash") or "bash", "-ec", script],
                                        env=env, capture_output=True)
                self.assertEqual(result.returncode, 0 if ok else 1, result.stderr)

    def test_codex_skills_are_distributed(self):
        import kernel_sync

        with in_temp_dir():
            kernel_sync.sync(ROOT, None, None)
            for skill in ("cerrar-sesion", "con-tus-palabras"):
                rel = Path("skills", skill, "SKILL.md")
                self.assertEqual((Path(".agents") / rel).read_bytes(), (ROOT / "plantillas" / rel).read_bytes())
            local = Path(".agents") / rel
            local.write_text("custom", encoding="utf-8")
            kernel_sync.sync(ROOT, None, None)
            self.assertEqual(local.read_bytes(), b"custom")

    def test_project_tasks_and_local_memory(self):
        import kernel_sync

        with in_temp_dir():
            kernel_sync.sync(ROOT, None, None)
            memory = Path("docs/LECCIONES.md")
            memory.write_text("- [R03] project-note", encoding="utf-8")
            kernel_sync.sync(ROOT, None, None)
            for task, marker in [("analizar", "Analyst"), ("planificar", "Coordinator"),
                                 ("implementar", "project-note"), ("revisar", "Reviewer"),
                                 ("avance", "Progress report"), ("cerrar", "name: cerrar-sesion"),
                                 ("interfaz", "Lighthouse"),
                                 ("pr-riesgo-2-3", "name: con-tus-palabras")]:
                with self.subTest(task=task):
                    result = subprocess.run([sys.executable, "-B", "scripts/aurora_context.py",
                                             "--task", task], capture_output=True, encoding="utf-8")
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn(marker, result.stdout)
                    if task != "implementar":
                        self.assertNotIn("project-note", result.stdout)
