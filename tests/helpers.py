"""Shared test helpers: import the CI scripts and run code inside a temporary folder."""

import contextlib
import os
import shutil
import sys
import tempfile
import unittest
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CI_DIR = ROOT / "perfiles" / "ci"


def fixture_link(link: Path, target: Path) -> None:
    try:
        link.symlink_to(target, target_is_directory=target.is_dir())
    except OSError as exc:
        if getattr(exc, "winerror", None) != 1314:
            raise
        raise unittest.SkipTest("Windows lacks symlink privilege. Run the Linux suite.") from exc


if os.name == "nt" and (git := shutil.which("git")):
    # Prefer Git Bash over the Windows Store alias for subprocess tests.
    git_bin = Path(git).resolve().parents[1] / "bin"
    if (git_bin / "bash.exe").is_file():
        os.environ["PATH"] = str(git_bin) + os.pathsep + os.environ["PATH"]
if str(CI_DIR) not in sys.path:
    sys.path.insert(0, str(CI_DIR))


@contextlib.contextmanager
def in_temp_dir() -> Iterator[Path]:
    """Run the block inside a fresh empty folder, then go back."""
    previous = Path.cwd()
    with tempfile.TemporaryDirectory() as folder:
        os.chdir(folder)
        try:
            yield Path(folder)
        finally:
            os.chdir(previous)
