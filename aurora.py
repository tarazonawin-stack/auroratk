"""Local checks for the AuroraTK source repository. Standard library only."""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

from aurora_context import context

ROOT = Path(__file__).resolve().parent
QUICK = ("test_kernel_files.py", "test_operation.py", "test_context.py")
FULL = ("test*.py",)
MEMORY = ROOT / ".aurora-checks"


def remember_checks(path, mode, failed):
    """Keep a bounded failure streak per suite. Never store output or commands."""
    if mode == "doctor" or path.is_symlink():
        return
    previous = path.read_bytes() if path.is_file() else b""
    history = [m for m in ("quick", "affected", "full") if m.encode() in previous.splitlines()]
    if failed and mode not in history:
        history.append(mode)
    elif not failed and mode == "full":
        history.clear()
    elif not failed and mode in history:
        history.remove(mode)
    if history or previous:
        path.write_bytes(b"".join(m.encode() + b"\n" for m in history))


def changed_paths():
    paths = set()
    for args in (["diff", "--name-only", "--no-renames", "-z", "HEAD"],
                 ["ls-files", "--others", "--exclude-standard", "-z"]):
        data = subprocess.check_output(["git", *args], cwd=ROOT)
        paths.update(name.decode("utf-8", "surrogateescape") for name in data.split(b"\0") if name)
    return paths


def affected(paths):
    patterns = set(QUICK)
    for name in paths:
        if name in {"aurora.py", "aurora_context.py", "AGENTS.md", "README.md", "README.en.md",
                    "CHANGELOG.md", "tests/test_operation.py", "tests/test_context.py"}:
            continue
        if name.startswith(("docs/", "guias/")) and name.endswith(".md"):
            continue
        if name.startswith("plantillas/"):
            patterns.update(("test_kernel_sync.py", "test_size_check.py", "test_size_hook.py"))
        else:
            return FULL
    return tuple(sorted(patterns))


def main():
    if sys.argv[1:2] == ["context"]:
        return context(sys.argv[2:])
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("doctor", "quick", "full", "context", "affected"))
    parser.add_argument("--plan", action="store_true", help="List selected tests without running them")
    opts = parser.parse_args()
    mode = opts.mode
    if opts.plan and mode != "affected":
        parser.error("--plan requires affected")
    patterns = QUICK if mode == "quick" else FULL
    if mode == "affected":
        try:
            paths = changed_paths()
        except (OSError, subprocess.CalledProcessError):
            parser.error("Cannot read local Git changes")
        patterns = affected(paths)
        if MEMORY.is_file() and not MEMORY.is_symlink() and MEMORY.stat().st_size:
            print("Previous check failed. Rechecking the full suite.", flush=True)
            patterns = FULL
        print(f"{len(paths)} local paths -> {', '.join(patterns)}", flush=True)
        if opts.plan:
            return 0
    start = time.monotonic()
    print("Python", sys.version.split()[0], flush=True)
    commands = [["git", "--version"], ["git", "diff", "--check", "HEAD"]]
    for name in ("AGENTS.md", "plantillas/AGENTS.md"):
        words = len((ROOT / name).read_text(encoding="utf-8").split())
        print(f"{name}: {words}/450", flush=True)
        if not 0 < words <= 450:
            return 1
    if mode != "doctor":
        suite = [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"]
        commands.extend(suite + ["-p", pattern] for pattern in patterns)
    failed = False
    for command in commands:
        try:
            env = {**os.environ, "PYTHONUTF8": "1"} if command[0] == sys.executable else None
            if subprocess.run(command, cwd=ROOT, env=env).returncode:
                failed = True
        except FileNotFoundError:
            print(f"Missing executable: {command[0]}", file=sys.stderr)
            return 1
    remember_checks(MEMORY, "full" if patterns == FULL and mode != "doctor" else mode, failed)
    print(f"{mode}: {time.monotonic() - start:.2f} s")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
