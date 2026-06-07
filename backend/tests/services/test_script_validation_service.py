from pathlib import Path

from app.models.script import CoreScript
from app.services.script_validation_service import ScriptValidationService


FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


def fixture_text(name: str) -> str:
    return (FIXTURES_DIR / name).read_text(encoding="utf-8")


def test_valid_yaml_returns_core_script_without_errors() -> None:
    result = ScriptValidationService().validate_yaml(fixture_text("valid_core_script.yaml"))

    assert result.valid is True
    assert isinstance(result.script, CoreScript)
    assert result.errors == []
    assert result.script.project.title == "雨夜归来"


def test_invalid_yaml_syntax_returns_safe_parse_error() -> None:
    result = ScriptValidationService().validate_yaml("schema_version: [")

    assert result.valid is False
    assert result.script is None
    assert result.errors[0].type == "yaml_parse"
    assert result.errors[0].field is None
    assert "D:" not in result.errors[0].message


def test_non_mapping_yaml_returns_structure_error() -> None:
    result = ScriptValidationService().validate_yaml("- just\n- a\n- list")

    assert result.valid is False
    assert result.script is None
    assert result.errors[0].type == "yaml_structure"
    assert result.errors[0].field is None


def test_schema_errors_are_returned_with_field_paths() -> None:
    result = ScriptValidationService().validate_yaml(
        """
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
    )

    assert result.valid is False
    assert result.script is None
    assert any(error.type == "schema_validation" for error in result.errors)
    assert any(error.field == "project.target_format" for error in result.errors)


def test_valid_yaml_validation_is_deterministic() -> None:
    service = ScriptValidationService()
    yaml_text = fixture_text("valid_core_script.yaml")

    first = service.validate_yaml(yaml_text).model_dump(mode="json")
    second = service.validate_yaml(yaml_text).model_dump(mode="json")

    assert first == second
