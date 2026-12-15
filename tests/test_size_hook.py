"""Tests for perfiles/ci/size_hook.py: the R02 brake after every `git commit` (Claude Code hook)."""

import contextlib
import io
import json
import os
import unittest
from pathlib import Path
from unittest import mock

from helpers import ROOT, in_temp_dir
from test_size_check import commit_all, git, start_repo, write_doc, write_lines

import size_hook

TEMPLATE_COMMAND = ('[ ! -f "$CLAUDE_PROJECT_DIR/scripts/size_hook.py" ] || '
                    'python3 "$CLAUDE_PROJECT_DIR/scripts/size_hook.py"')


def run_hook(payload: object) -> str:
    out = io.StringIO()
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    with contextlib.redirect_stdout(out), mock.patch("sys.stdin", io.StringIO(raw)), \
            mock.patch.object(os, "environ", {**os.environ, "KERNEL_BASE": "base"}):
        code = size_hook.main()
    assert code == 0, "the hook must never fail the session"
    return out.getvalue()


def commit_payload(command: str = 'git commit -m "x"') -> dict[str, object]:
    return {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(Path.cwd())}


class DecideTests(unittest.TestCase):
    def test_small_change_says_nothing(self) -> None:
        self.assertIsNone(size_hook.decide(319, 159))

    def test_from_80_percent_of_either_cap_it_warns(self) -> None:
        for code, docs in [(321, 0), (0, 161)]:
            out = size_hook.decide(code, docs)
            assert out is not None
            self.assertIn("additionalContext", out["hookSpecificOutput"])  # type: ignore[operator]

    def test_over_either_cap_it_blocks(self) -> None:
        for code, docs in [(401, 0), (0, 201)]:
            out = size_hook.decide(code, docs)
            assert out is not None
            self.assertEqual(out["decision"], "block")
            self.assertIn("divide el PR", str(out["reason"]))


class HookTests(unittest.TestCase):
    def test_commit_over_the_cap_blocks(self) -> None:
        with in_temp_dir():
            start_repo()
            write_lines("app/a.py", 401)
            commit_all()
            out = json.loads(run_hook(commit_payload("git add . && git commit -m big")))
            self.assertEqual(out["decision"], "block")
            self.assertIn("401/400", out["reason"])

    def test_docs_over_the_cap_block(self) -> None:
        with in_temp_dir():
            start_repo()
            write_doc("docs/a.md", 201)
            commit_all()
            self.assertEqual(json.loads(run_hook(commit_payload()))["decision"], "block")

    def test_near_the_cap_warns(self) -> None:
        with in_temp_dir():
            start_repo()
            write_lines("app/a.py", 330)
            commit_all()
            out = json.loads(run_hook(commit_payload("git -c user.name=x commit -qm y")))
            self.assertIn("330/400", out["hookSpecificOutput"]["additionalContext"])

    def test_other_commands_are_ignored(self) -> None:
        with in_temp_dir():
            start_repo()
            write_lines("app/a.py", 500)
            commit_all()
            for command in ["git status", "echo commit", "ls", "git-commit-msg-check", ""]:
                self.assertEqual(run_hook(commit_payload(command)), "", command)

    def test_bad_input_or_missing_base_is_silent(self) -> None:
        with in_temp_dir():
            start_repo()
            self.assertEqual(run_hook("not json"), "")
            self.assertEqual(run_hook({"tool_input": "x"}), "")
            with mock.patch.object(os, "environ", {**os.environ, "KERNEL_BASE": "no-such-branch"}):
                out = io.StringIO()
                with contextlib.redirect_stdout(out), \
                        mock.patch("sys.stdin", io.StringIO(json.dumps(commit_payload()))):
                    self.assertEqual(size_hook.main(), 0)
                self.assertEqual(out.getvalue(), "")


class StackedBranchTests(unittest.TestCase):
    """A stacked PR declares its base with `git config branch.<name>.kernelbase <base>`."""

    def test_the_branch_base_is_used_instead_of_main(self) -> None:
        with in_temp_dir():
            start_repo()
            write_lines("app/a.py", 380)
            commit_all()
            git("checkout", "-q", "-b", "next")
            write_lines("app/b.py", 30)
            commit_all()
            git("update-ref", "refs/remotes/origin/main", "base")  # main would count all 410 lines
            git("config", "branch.next.kernelbase", "work")
            out = io.StringIO()
            with contextlib.redirect_stdout(out), mock.patch.object(os, "environ", os.environ.copy()), \
                    mock.patch("sys.stdin", io.StringIO(json.dumps(commit_payload()))):
                os.environ.pop("KERNEL_BASE", None)
                size_hook.main()
            self.assertEqual(out.getvalue(), "", "only the 30 lines of this PR count")

    def test_without_config_or_env_it_measures_against_origin_main(self) -> None:
        with in_temp_dir():
            start_repo()
            self.assertEqual(size_hook.base_ref(), "origin/main")


class ReviewFixesTests(unittest.TestCase):
    """Findings of the independent review: false positives, evasions and the 80 % edge."""

    def test_text_that_only_mentions_git_commit_is_ignored(self) -> None:
        for command in ['echo "git commit"', "git log --grep commit", "python -c 'print(\"git commit\")'"]:
            self.assertIsNone(size_hook.GIT_WRITES.search(command), command)

    def test_commands_that_create_commits_are_measured(self) -> None:
        for command in ["git commit -m x", "git add . && git commit -qm y", "cd a; git merge b",
                        "git cherry-pick abc", "git revert HEAD", "git am p.patch", "git rebase main",
                        "git pull", "git -c user.name=x commit -m y", "(git commit -m z)"]:
            self.assertIsNotNone(size_hook.GIT_WRITES.search(command), command)

    def test_warning_starts_at_exactly_80_percent(self) -> None:
        self.assertIsNotNone(size_hook.decide(320, 0))
        self.assertIsNotNone(size_hook.decide(0, 160))
        self.assertIsNone(size_hook.decide(319, 159))


class SettingsTests(unittest.TestCase):
    """The settings template and the kernel's own settings wire the hook after Bash."""

    def hook_commands(self, name: str) -> list[str]:
        settings = json.loads((ROOT / name).read_text(encoding="utf-8"))
        return [hook["command"] for entry in settings["hooks"]["PostToolUse"]
                if entry["matcher"] == "Bash" for hook in entry["hooks"] if hook["type"] == "command"]

    def test_template_runs_the_copied_script(self) -> None:
        self.assertIn(TEMPLATE_COMMAND, self.hook_commands("plantillas/claude-settings.json"))

    def test_a_missing_script_is_silent_not_a_block(self) -> None:
        """4.0.0-rc.2: on a branch from before adoption the hook must not stop the AI (exit 2)."""
        import subprocess
        with in_temp_dir() as folder:
            command = self.hook_commands("plantillas/claude-settings.json")[0]  # the template's real command
            result = subprocess.run(["bash", "-c", command], input="{}", text=True,
                                    capture_output=True, env={**os.environ, "CLAUDE_PROJECT_DIR": str(folder)})
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_kernel_repo_runs_its_own_script(self) -> None:
        self.assertIn('[ ! -f "$CLAUDE_PROJECT_DIR/perfiles/ci/size_hook.py" ] || '
                      'python3 "$CLAUDE_PROJECT_DIR/perfiles/ci/size_hook.py"',
                      self.hook_commands(".claude/settings.json"))

    def test_kernel_repo_keeps_every_deny_rule_of_the_template(self) -> None:
        def deny(name: str) -> set[str]:
            return set(json.loads((ROOT / name).read_text(encoding="utf-8"))["permissions"]["deny"])
        self.assertLessEqual(deny("plantillas/claude-settings.json"), deny(".claude/settings.json"))


if __name__ == "__main__":
    unittest.main()
