from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient
import yaml

from app.api import scripts as scripts_api
from app.main import app
from app.models.script import CoreScript
from app.services.example_demo_service import ExampleDemoService


FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"
client = TestClient(app)


def fixture_text(name: str) -> str:
    return (FIXTURES_DIR / name).read_text(encoding="utf-8")


def fixture_script_payload() -> dict:
    return yaml.safe_load(fixture_text("valid_core_script.yaml"))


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


def test_validate_script_endpoint_returns_valid_script_preview() -> None:
    response = client.post(
        "/api/scripts/validate",
        json={"yaml_text": fixture_text("valid_core_script.yaml")},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["valid"] is True
    assert data["errors"] == []

    script = CoreScript.model_validate(data["script"])
    assert script.project.title == "雨夜归来"
    assert script.source.chapter_count == 3


def test_validate_script_endpoint_returns_yaml_parse_errors() -> None:
    response = client.post(
        "/api/scripts/validate",
        json={"yaml_text": "schema_version: ["},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["valid"] is False
    assert data["script"] is None
    assert data["errors"][0]["type"] == "yaml_parse"
    assert data["errors"][0]["field"] is None


def test_validate_script_endpoint_returns_schema_errors() -> None:
    response = client.post(
        "/api/scripts/validate",
        json={
            "yaml_text": """
schema_version: "1.0"
project:
  title: "雨夜归来"
  target_format: "feature_film"
  logline: "invalid format"
source:
  chapter_count: 0
  chapters: []
characters: []
scenes: []
"""
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["valid"] is False
    assert data["script"] is None
    assert any(error["type"] == "schema_validation" for error in data["errors"])
    assert any(error["field"] == "project.target_format" for error in data["errors"])


def test_validate_script_endpoint_rejects_blank_yaml() -> None:
    response = client.post(
        "/api/scripts/validate",
        json={"yaml_text": " \n\t "},
    )

    assert response.status_code == 422


def test_validate_script_endpoint_rejects_file_paths() -> None:
    response = client.post(
        "/api/scripts/validate",
        json={"yaml_text": fixture_text("valid_core_script.yaml"), "yaml_file": "../script.yaml"},
    )

    assert response.status_code == 422


def test_validate_script_endpoint_does_not_require_api_keys(monkeypatch) -> None:
    for env_name in (
        "MODEL_API_KEY",
        "OPENAI_API_KEY",
        "DEEPSEEK_API_KEY",
        "QWEN_API_KEY",
        "LLM_API_KEY",
    ):
        monkeypatch.delenv(env_name, raising=False)

    response = client.post(
        "/api/scripts/validate",
        json={"yaml_text": fixture_text("valid_core_script.yaml")},
    )

    assert response.status_code == 200
    assert response.json()["valid"] is True


def test_export_script_endpoint_returns_yaml_attachment() -> None:
    response = client.post(
        "/api/scripts/export",
        json={"format": "yaml", "script": fixture_script_payload()},
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/x-yaml; charset=utf-8"
    assert response.headers["content-disposition"] == 'attachment; filename="novel2script.yaml"'

    script = CoreScript.model_validate(yaml.safe_load(response.text))
    assert script.project.title == "雨夜归来"


def test_export_script_endpoint_returns_markdown_attachment() -> None:
    response = client.post(
        "/api/scripts/export",
        json={"format": "markdown", "script": fixture_script_payload()},
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "text/markdown; charset=utf-8"
    assert response.headers["content-disposition"] == 'attachment; filename="novel2script.md"'
    assert response.text.startswith("# 雨夜归来")
    assert "## 场景" in response.text
    assert "**林晚**：我只是回来处理一点家事。" in response.text


def test_export_script_endpoint_rejects_invalid_format() -> None:
    response = client.post(
        "/api/scripts/export",
        json={"format": "pdf", "script": fixture_script_payload()},
    )

    assert response.status_code == 422


def test_export_script_endpoint_rejects_invalid_script() -> None:
    payload = fixture_script_payload()
    payload["project"]["target_format"] = "feature_film"

    response = client.post(
        "/api/scripts/export",
        json={"format": "yaml", "script": payload},
    )

    assert response.status_code == 422


def test_export_script_endpoint_rejects_file_paths() -> None:
    response = client.post(
        "/api/scripts/export",
        json={"format": "markdown", "script": fixture_script_payload(), "output_path": "../script.md"},
    )

    assert response.status_code == 422


def test_export_script_endpoint_does_not_require_api_keys(monkeypatch) -> None:
    for env_name in (
        "MODEL_API_KEY",
        "OPENAI_API_KEY",
        "DEEPSEEK_API_KEY",
        "QWEN_API_KEY",
        "LLM_API_KEY",
    ):
        monkeypatch.delenv(env_name, raising=False)

    response = client.post(
        "/api/scripts/export",
        json={"format": "yaml", "script": fixture_script_payload()},
    )

    assert response.status_code == 200
