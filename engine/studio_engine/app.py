"""HTTP API the dashboard talks to.

Run from the ``engine`` folder:  ``python -m uvicorn studio_engine.app:app --port 8000``
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException

from . import projects
from .config import projects_dir
from .health import health_report
from .models import Project, ProjectCreate, ProjectUpdate

app = FastAPI(title="AI Animation Studio engine", version="0.1.0")


@app.get("/api/health")
def health() -> dict:
    report = health_report()
    report["projects_dir"] = str(projects_dir())
    return report


@app.get("/api/projects", response_model=list[Project])
def list_projects() -> list[Project]:
    return projects.list_projects(projects_dir())


@app.post("/api/projects", response_model=Project, status_code=201)
def create_project(data: ProjectCreate) -> Project:
    return projects.create_project(projects_dir(), data)


@app.get("/api/projects/{project_id}", response_model=Project)
def get_project(project_id: str) -> Project:
    try:
        return projects.get_project(projects_dir(), project_id)
    except projects.ProjectNotFound:
        raise HTTPException(404, f"No project '{project_id}'") from None


@app.patch("/api/projects/{project_id}", response_model=Project)
def update_project(project_id: str, data: ProjectUpdate) -> Project:
    try:
        return projects.update_project(projects_dir(), project_id, data)
    except projects.ProjectNotFound:
        raise HTTPException(404, f"No project '{project_id}'") from None


@app.get("/api/projects/{project_id}/folders")
def project_folders(project_id: str) -> list[dict]:
    try:
        return projects.folder_report(projects_dir(), project_id)
    except projects.ProjectNotFound:
        raise HTTPException(404, f"No project '{project_id}'") from None
