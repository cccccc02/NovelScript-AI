from pathlib import Path

import yaml

from app.models.script import CoreScript
from app.services.script_export_service import ScriptExportService


FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


def load_script() -> CoreScript:
    payload = yaml.safe_load((FIXTURES_DIR / "valid_core_script.yaml").read_text(encoding="utf-8"))
    return CoreScript.model_validate(payload)


def test_exports_yaml_as_round_trippable_core_script() -> None:
    artifact = ScriptExportService().export(load_script(), "yaml")

    assert artifact.filename == "novel2script.yaml"
    assert artifact.media_type == "application/x-yaml; charset=utf-8"
    assert "schema_version: '1.0'" in artifact.content
    assert "source_chapters:" in artifact.content

    parsed = yaml.safe_load(artifact.content)
    script = CoreScript.model_validate(parsed)
    assert script.project.title == load_script().project.title


def test_exports_markdown_readable_script_preview() -> None:
    artifact = ScriptExportService().export(load_script(), "markdown")

    assert artifact.filename == "novel2script.md"
    assert artifact.media_type == "text/markdown; charset=utf-8"
    assert artifact.content.startswith("# 雨夜归来")
    assert "## 角色" in artifact.content
    assert "- 林晚 (char_001, protagonist)" in artifact.content
    assert "## 场景" in artifact.content
    assert "### scene_001 · 旧城车站 · 雨夜" in artifact.content
    assert "来源章节：chapter_01, chapter_02" in artifact.content
    assert "**林晚**：我只是回来处理一点家事。" in artifact.content


def test_export_is_deterministic() -> None:
    service = ScriptExportService()
    script = load_script()

    first = service.export(script, "markdown").content
    second = service.export(script, "markdown").content

    assert first == second
