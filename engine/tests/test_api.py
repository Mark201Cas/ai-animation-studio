import json

import pytest
from fastapi.testclient import TestClient

from studio_engine.app import app
from studio_engine.projects import FOLDERS, slugify


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDIO_PROJECTS_DIR", str(tmp_path))
    return TestClient(app)


def test_slugify():
    assert slugify("Efren Reyes: The Boy Who Became a Legend") == "efren-reyes-the-boy-who-became-a-legend"
    assert slugify("Ñiño's Story!") == "nino-s-story"
    assert slugify("!!!") == "film"


def test_health_reports_tools(client):
    body = client.get("/api/health").json()
    names = [t["name"] for t in body["tools"]]
    assert names[:2] == ["Python", "FFmpeg"]
    assert isinstance(body["ok"], bool)
    assert body["missing"] == [t["name"] for t in body["tools"] if t["required"] and not t["found"]]


def test_create_list_get_update(client, tmp_path):
    r = client.post("/api/projects", json={"title": "Efren Reyes: The Boy Who Became a Legend", "languages": ["en", "fil", "en"]})
    assert r.status_code == 201
    p = r.json()
    assert p["id"] == "efren-reyes-the-boy-who-became-a-legend"
    assert p["languages"] == ["en", "fil"]

    folder = tmp_path / p["id"]
    for sub in FOLDERS:
        assert (folder / sub).is_dir()
    on_disk = json.loads((folder / "project.json").read_text(encoding="utf-8"))
    assert on_disk["title"] == p["title"]

    # Same title twice gets a new id, never overwrites.
    p2 = client.post("/api/projects", json={"title": "Efren Reyes: The Boy Who Became a Legend"}).json()
    assert p2["id"] == "efren-reyes-the-boy-who-became-a-legend-2"

    assert {x["id"] for x in client.get("/api/projects").json()} == {p["id"], p2["id"]}
    assert client.get(f"/api/projects/{p['id']}").json()["title"] == p["title"]

    u = client.patch(f"/api/projects/{p['id']}", json={"logline": "  A boy on Coca-Cola crates.  "}).json()
    assert u["logline"] == "A boy on Coca-Cola crates."
    assert u["title"] == p["title"]


def test_folder_report_counts_inbox_files(client, tmp_path):
    p = client.post("/api/projects", json={"title": "Test film"}).json()
    (tmp_path / p["id"] / "clips" / "inbox" / "s01_sh01.mp4").write_bytes(b"x")
    report = {f["folder"]: f for f in client.get(f"/api/projects/{p['id']}/folders").json()}
    assert report["clips/inbox"]["files"] == 1
    assert report["renders"]["files"] == 0


def test_missing_and_invalid_ids(client):
    assert client.get("/api/projects/nope").status_code == 404
    assert client.get("/api/projects/..%2F..%2Fetc").status_code == 404
    assert client.patch("/api/projects/nope", json={"title": "x"}).status_code == 404
    assert client.post("/api/projects", json={"title": ""}).status_code == 422
    assert client.post("/api/projects", json={"title": "x", "languages": ["de"]}).status_code == 422


def test_blender_is_optional_and_honours_env(client, monkeypatch, tmp_path):
    monkeypatch.setenv("BLENDER_PATH", str(tmp_path / "missing-blender.exe"))
    body = client.get("/api/health").json()
    blender = next(t for t in body["tools"] if t["name"] == "Blender")
    assert blender["required"] is False
    assert blender["found"] is False
    assert "Blender" not in body["missing"]
