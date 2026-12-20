"""Checks that the tools the studio depends on are installed.

Each check runs the real executable and reports its version, so the
dashboard never shows a tool as ready when it is missing.
"""

from __future__ import annotations

import glob
import os
import platform
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass


@dataclass
class ToolStatus:
    name: str
    purpose: str
    required: bool
    found: bool
    version: str | None
    path: str | None
    install_hint: str


# (name, executable, version args, purpose, required, Windows install hint)
TOOLS: list[tuple[str, str, list[str], str, bool, str]] = [
    (
        "FFmpeg",
        "ffmpeg",
        ["-version"],
        "Conform clips, color grade, mix audio, encode exports",
        True,
        "winget install Gyan.FFmpeg  (then reopen the terminal)",
    ),
    (
        "FFprobe",
        "ffprobe",
        ["-version"],
        "Read clip duration, frame rate and resolution",
        True,
        "Installed together with FFmpeg",
    ),
    (
        "Node.js",
        "node",
        ["--version"],
        "Run the dashboard and Remotion renders",
        True,
        "winget install OpenJS.NodeJS.LTS",
    ),
    (
        "Blender",
        "blender",
        ["--version"],
        "Billiards physics shots, 3D layout and camera blocking (cel-shaded)",
        False,
        "winget install BlenderFoundation.Blender  (or set BLENDER_PATH)",
    ),
]


def find_blender() -> str | None:
    """Blender is often not on PATH on Windows, so also look in its default
    install folder. ``BLENDER_PATH`` overrides both."""
    env = os.environ.get("BLENDER_PATH")
    if env:
        return env if os.path.isfile(env) else None
    on_path = shutil.which("blender")
    if on_path:
        return on_path
    if platform.system() == "Windows":
        base = os.environ.get("ProgramFiles", r"C:\Program Files")
        hits = sorted(glob.glob(os.path.join(base, "Blender Foundation", "Blender*", "blender.exe")))
        if hits:
            return hits[-1]
    return None


def _first_line(text: str) -> str:
    for line in text.splitlines():
        if line.strip():
            return line.strip()
    return ""


def check_tool(
    name: str, exe: str, args: list[str], purpose: str, required: bool, hint: str
) -> ToolStatus:
    path = find_blender() if exe == "blender" else shutil.which(exe)
    if path is None:
        return ToolStatus(name, purpose, required, False, None, None, hint)
    try:
        result = subprocess.run(
            [path, *args], capture_output=True, text=True, timeout=15, check=False
        )
        # "ffmpeg version 6.1 Copyright (c) ..." -> "ffmpeg version 6.1"
        version = _first_line(result.stdout or result.stderr).split(" Copyright")[0] or None
        found = result.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        version, found = None, False
    return ToolStatus(name, purpose, required, found, version, path, hint)


def health_report() -> dict:
    tools = [asdict(check_tool(*t)) for t in TOOLS]
    tools.insert(
        0,
        asdict(
            ToolStatus(
                "Python",
                "Run the media engine",
                True,
                True,
                f"Python {platform.python_version()}",
                sys.executable,
                "",
            )
        ),
    )
    missing = [t["name"] for t in tools if t["required"] and not t["found"]]
    return {
        "ok": not missing,
        "platform": f"{platform.system()} {platform.release()}",
        "missing": missing,
        "tools": tools,
    }
