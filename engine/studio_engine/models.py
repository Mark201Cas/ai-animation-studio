"""Data model for a film project, stored as ``project.json`` in its folder.

Scenes and shots are defined now so later build steps (scene planner,
prompt generator, clip intake) share one format.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field

SCHEMA_VERSION = 1

Language = Literal["en", "fil"]
FactStatus = Literal["documented", "dramatized"]
ShotStatus = Literal["planned", "prompted", "generated", "approved"]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Shot(BaseModel):
    number: int
    duration_s: float = Field(gt=0, le=60)
    visual: str = ""
    characters: list[str] = []
    location: str = ""
    camera: str = ""
    movement: str = ""
    lighting: str = ""
    sound_notes: str = ""
    narration: str = ""
    transition: str = ""
    prompt: str = ""
    chosen_clip: str | None = None
    takes: list[str] = []
    status: ShotStatus = "planned"


class Scene(BaseModel):
    number: int
    title: str
    era: str = ""
    fact_status: FactStatus = "dramatized"
    shots: list[Shot] = []


class Character(BaseModel):
    id: str
    name: str
    description: str = ""
    fact_status: FactStatus = "dramatized"
    voice: str = ""
    reference_images: list[str] = []


class ProjectCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    logline: str = Field(default="", max_length=2000)
    languages: list[Language] = ["en"]


class ProjectUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    logline: str | None = Field(default=None, max_length=2000)
    languages: list[Language] | None = None


class Project(BaseModel):
    schema_version: int = SCHEMA_VERSION
    id: str
    title: str
    logline: str = ""
    languages: list[Language] = ["en"]
    created_at: str = Field(default_factory=utc_now)
    updated_at: str = Field(default_factory=utc_now)
    characters: list[Character] = []
    scenes: list[Scene] = []
