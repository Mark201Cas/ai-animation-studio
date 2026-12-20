"""Runtime settings for the media engine.

Everything is read from environment variables so the same code runs on
Windows, macOS and Linux without edits.
"""

from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def projects_dir() -> Path:
    """Folder that holds one sub-folder per film.

    Defaults to ``<repo>/projects`` (git-ignored, because films hold large
    media). Set ``STUDIO_PROJECTS_DIR`` to keep films somewhere else, such as
    a bigger drive.
    """
    raw = os.environ.get("STUDIO_PROJECTS_DIR")
    path = Path(raw).expanduser() if raw else REPO_ROOT / "projects"
    path.mkdir(parents=True, exist_ok=True)
    return path
