import os
import subprocess
from pathlib import Path


def producer_revision() -> str:
    """Return a pinned build commit or explicitly mark local/unknown provenance."""
    configured = os.environ.get("ATLASOS_BUILD_REVISION", "").strip().lower()
    if len(configured) in {40, 64} and all(char in "0123456789abcdef" for char in configured):
        return configured
    repo_root = Path(__file__).resolve().parents[4]
    try:
        revision = subprocess.run(
            ["git", "rev-parse", "--verify", "HEAD^{commit}"],
            cwd=repo_root,
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        ).stdout.strip().lower()
        if len(revision) not in {40, 64} or any(char not in "0123456789abcdef" for char in revision):
            return "unknown"
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=all"],
            cwd=repo_root,
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        ).stdout.strip()
        return f"worktree:{revision}" if dirty else revision
    except (OSError, subprocess.SubprocessError):
        return "unknown"
