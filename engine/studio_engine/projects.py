"""Create, list, read and update film projects on disk.

A project is a folder named by its id, holding ``project.json`` and the
standard sub-folders below.
"""

from __future__ import annotations

import json
import os
import re
import tempfile
import unicodedata
from pathlib import Path

from .models import Project, ProjectCreate, ProjectUpdate, utc_now

PROJECT_FILE = "project.json"

# Folders every film gets. Later build steps read and write these.
FOLDERS: dict[str, str] = {
    "research": "Sources, fact list, timeline",
    "script": "Screenplay and narration drafts",
    "characters": "Character sheets and reference images",
    "locations": "Location references",
    "clips/inbox": "Drop clips downloaded from Flow here",
    "clips/shots": "Clips filed by scene and shot",
    "audio/voice": "Narration and dialogue lines",
    "audio/music": "Music tracks and their licenses",
    "audio/sfx": "Sound effects and Foley",
    "subtitles": "Subtitle files",
    "renders": "Exported films",
}

_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,79}$")


class ProjectNotFound(Exception):
    pass


def slugify(title: str) -> str:
    text = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text[:60].strip("-") or "film"


def _project_path(root: Path, project_id: str) -> Path:
    if not _ID_RE.match(project_id):
        raise ProjectNotFound(project_id)
    return root / project_id


def _write_json(path: Path, data: dict) -> None:
    # Write to a temp file then replace, so a crash never leaves half a file.
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".project-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def _save(root: Path, project: Project) -> None:
    _write_json(root / project.id / PROJECT_FILE, project.model_dump())


def create_project(root: Path, data: ProjectCreate) -> Project:
    base = slugify(data.title)
    project_id, n = base, 2
    while (root / project_id).exists():
        project_id = f"{base}-{n}"
        n += 1
    folder = root / project_id
    folder.mkdir(parents=True)
    for sub in FOLDERS:
        (folder / sub).mkdir(parents=True, exist_ok=True)
    project = Project(
        id=project_id,
        title=data.title.strip(),
        logline=data.logline.strip(),
        languages=list(dict.fromkeys(data.languages)) or ["en"],
    )
    _save(root, project)
    return project


def get_project(root: Path, project_id: str) -> Project:
    path = _project_path(root, project_id) / PROJECT_FILE
    if not path.is_file():
        raise ProjectNotFound(project_id)
    return Project.model_validate_json(path.read_text(encoding="utf-8"))


def list_projects(root: Path) -> list[Project]:
    projects = []
    for child in sorted(root.iterdir()):
        if (child / PROJECT_FILE).is_file():
            try:
                projects.append(get_project(root, child.name))
            except (ProjectNotFound, ValueError):
                continue  # skip folders that are not valid projects
    projects.sort(key=lambda p: p.updated_at, reverse=True)
    return projects


def update_project(root: Path, project_id: str, data: ProjectUpdate) -> Project:
    project = get_project(root, project_id)
    changes = data.model_dump(exclude_none=True)
    if "title" in changes:
        changes["title"] = changes["title"].strip()
    if "logline" in changes:
        changes["logline"] = changes["logline"].strip()
    if "languages" in changes:
        changes["languages"] = list(dict.fromkeys(changes["languages"])) or ["en"]
    project = project.model_copy(update={**changes, "updated_at": utc_now()})
    _save(root, project)
    return project


def folder_report(root: Path, project_id: str) -> list[dict]:
    """Which standard folders exist and how many files each holds."""
    folder = _project_path(root, project_id)
    if not (folder / PROJECT_FILE).is_file():
        raise ProjectNotFound(project_id)
    report = []
    for sub, purpose in FOLDERS.items():
        path = folder / sub
        files = [p for p in path.iterdir() if p.is_file()] if path.is_dir() else []
        report.append(
            {
                "folder": sub,
                "purpose": purpose,
                "exists": path.is_dir(),
                "files": len(files),
                "path": str(path),
            }
        )
    return report
