from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.api import scripts as scripts_api
from app.main import app
from app.models.script import CoreScript
from app.services.example_demo_service import ExampleDemoService


client = TestClient(app)


def test_convert_example_demo_endpoint_returns_wrapped_script() -> None:
    response = client.post(
        "/api/scripts/convert",
        json={"mode": "example_demo", "example_id": "default"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["mode"] == "example_demo"
    assert data["example_id"] == "default"

    script = CoreScript.model_validate(data["script"])
    assert script.source.filename == "sample-novel.txt"


def test_convert_example_demo_defaults_to_default_example() -> None:
    response = client.post(
        "/api/scripts/convert",
        json={"mode": "example_demo"},
    )

    assert response.status_code == 200
    assert response.json()["example_id"] == "default"


def test_convert_endpoint_rejects_invalid_mode() -> None:
    response = client.post(
        "/api/scripts/convert",
        json={"mode": "demo", "example_id": "default"},
    )

    assert response.status_code == 422


def test_convert_endpoint_rejects_user_supplied_text() -> None:
    response = client.post(
        "/api/scripts/convert",
        json={
            "mode": "example_demo",
            "example_id": "default",
            "text": "Chapter 1\n\nUser supplied content is not accepted in PR6.",
        },
    )

    assert response.status_code == 422


def test_convert_endpoint_rejects_file_paths() -> None:
    response = client.post(
        "/api/scripts/convert",
        json={
            "mode": "example_demo",
            "example_id": "default",
            "example_file": "../secrets.txt",
        },
    )

    assert response.status_code == 422


def test_convert_endpoint_returns_404_for_unknown_example() -> None:
    response = client.post(
        "/api/scripts/convert",
        json={"mode": "example_demo", "example_id": "unknown"},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Example 'unknown' was not found."}


def test_convert_endpoint_hides_internal_example_errors(monkeypatch, tmp_path: Path) -> None:
    (tmp_path / "broken.json").write_text("{", encoding="utf-8")
    monkeypatch.setattr(
        scripts_api,
        "example_demo_service",
        ExampleDemoService(
            examples_dir=tmp_path,
            registry={"default": {"novel": "missing.txt", "script": "broken.json"}},
        ),
    )

    response = client.post(
        "/api/scripts/convert",
        json={"mode": "example_demo", "example_id": "default"},
    )

    assert response.status_code == 500
    assert response.json() == {"detail": "Example demo data could not be loaded."}


def test_convert_example_demo_does_not_require_api_keys(monkeypatch) -> None:
    for env_name in (
        "MODEL_API_KEY",
        "OPENAI_API_KEY",
        "DEEPSEEK_API_KEY",
        "QWEN_API_KEY",
        "LLM_API_KEY",
    ):
        monkeypatch.delenv(env_name, raising=False)

    response = client.post(
        "/api/scripts/convert",
        json={"mode": "example_demo", "example_id": "default"},
    )

    assert response.status_code == 200
