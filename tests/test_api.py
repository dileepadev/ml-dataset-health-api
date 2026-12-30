"""Endpoint behaviour."""

import asyncio
import json
import tomllib
from pathlib import Path

from app.config import settings
from app.routers import datasets

CSV = b"id,age,city\n1,30,Colombo\n2,41,Kandy\n3,25,Galle\n"


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": settings.version}


def test_version_matches_the_package():
    """The version is written in two places, and a release has to change both."""
    pyproject = tomllib.loads(Path("pyproject.toml").read_text())
    assert settings.version == pyproject["project"]["version"]


def test_profile_csv_returns_a_report(client):
    response = client.post("/datasets/profile", files={"file": ("data.csv", CSV, "text/csv")})
    assert response.status_code == 200

    body = response.json()
    assert body["rows"] == 3
    assert body["columns"] == 3
    assert body["filename"] == "data.csv"
    assert 0 <= body["health_score"] <= 100
    assert body["ml_readiness"] in {
        "ready",
        "needs_minor_cleanup",
        "needs_work",
        "not_ready",
    }
    assert {c["name"] for c in body["column_profiles"]} == {"id", "age", "city"}
    assert body["id"]


def test_profile_json(client):
    payload = json.dumps([{"a": 1, "b": "x"}, {"a": 2, "b": "y"}]).encode()
    response = client.post(
        "/datasets/profile", files={"file": ("data.json", payload, "application/json")}
    )
    assert response.status_code == 200
    assert response.json()["rows"] == 2


def test_report_is_retrievable_by_id(client):
    created = client.post(
        "/datasets/profile", files={"file": ("data.csv", CSV, "text/csv")}
    ).json()

    fetched = client.get(f"/datasets/{created['id']}")
    assert fetched.status_code == 200
    assert fetched.json() == created


def test_profiling_runs_off_the_event_loop(client, monkeypatch):
    """On the event loop, one large dataset would hold up every other request."""
    on_event_loop = []
    build_report = datasets.build_report

    def spy(*args):
        try:
            asyncio.get_running_loop()
            on_event_loop.append(True)
        except RuntimeError:
            on_event_loop.append(False)
        return build_report(*args)

    monkeypatch.setattr(datasets, "build_report", spy)
    client.post("/datasets/profile", files={"file": ("data.csv", CSV, "text/csv")})
    assert on_event_loop == [False]


def test_unknown_report_returns_404(client):
    response = client.get("/datasets/does-not-exist")
    assert response.status_code == 404
    assert "does-not-exist" in response.json()["detail"]


def test_unsupported_file_type_returns_400(client):
    response = client.post(
        "/datasets/profile",
        files={"file": ("data.xlsx", b"binary", "application/vnd.ms-excel")},
    )
    assert response.status_code == 400
    assert "Unsupported file type" in response.json()["detail"]


def test_empty_file_returns_400(client):
    response = client.post("/datasets/profile", files={"file": ("data.csv", b"", "text/csv")})
    assert response.status_code == 400


def test_malformed_json_returns_400(client):
    response = client.post(
        "/datasets/profile", files={"file": ("data.json", b"{oops", "application/json")}
    )
    assert response.status_code == 400


def test_nested_json_values_are_profiled(client):
    payload = b'[{"id": 1, "tags": ["a"]}, {"id": 2, "tags": ["a"]}, {"id": 2, "tags": ["a"]}]'
    response = client.post(
        "/datasets/profile", files={"file": ("data.json", payload, "application/json")}
    )
    assert response.status_code == 200
    assert response.json()["duplicate_rows"] == 1


def test_oversized_upload_returns_413(client, monkeypatch):
    monkeypatch.setattr(settings, "max_upload_bytes", 8)
    response = client.post("/datasets/profile", files={"file": ("data.csv", CSV, "text/csv")})
    assert response.status_code == 413
    assert "upload limit" in response.json()["detail"]


def test_missing_file_field_returns_422(client):
    assert client.post("/datasets/profile").status_code == 422


def test_openapi_schema_documents_every_endpoint(client):
    paths = client.get("/openapi.json").json()["paths"]
    assert "/health" in paths
    assert "/datasets/profile" in paths
    assert "/datasets/{dataset_id}" in paths


def test_scalar_docs_are_served_at_docs(client):
    response = client.get("/docs")
    assert response.status_code == 200
    assert "Scalar" in response.text
    assert client.get("/scalar").status_code == 404


def test_root_links_to_docs(client):
    response = client.get("/")
    assert response.status_code == 200
    assert 'href="/docs"' in response.text
