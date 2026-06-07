from __future__ import annotations

from pathlib import Path

import pytest

from app.models.script import CoreScript
from app.services.chapter_splitter import ChapterSplitter
from app.services.example_demo_service import (
    ExampleDemoService,
    ExampleLoadError,
    ExampleNotFoundError,
)


def test_default_example_loads_core_script() -> None:
    script = ExampleDemoService().convert("default")

    assert isinstance(script, CoreScript)
    assert script.source.filename == "sample-novel.txt"
    assert script.source.chapter_count == len(script.source.chapters)


def test_default_example_matches_sample_novel_chapter_split() -> None:
    service = ExampleDemoService()
    script = service.convert("default")
    novel_text = service.load_novel_text("default")

    preview = ChapterSplitter().preview(novel_text)

    assert preview.chapter_count >= 3
    assert script.source.chapter_count == preview.chapter_count
    assert [chapter.id for chapter in script.source.chapters] == [
        chapter.id for chapter in preview.chapters
    ]
    assert [chapter.title for chapter in script.source.chapters] == [
        chapter.title for chapter in preview.chapters
    ]

    chapter_ids = {chapter.id for chapter in script.source.chapters}
    for scene in script.scenes:
        assert set(scene.source_chapters) <= chapter_ids


def test_default_example_is_independent_from_process_cwd(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)

    script = ExampleDemoService().convert("default")

    assert script.source.filename == "sample-novel.txt"


def test_unknown_example_id_is_rejected() -> None:
    with pytest.raises(ExampleNotFoundError, match="Example 'unknown' was not found."):
        ExampleDemoService().convert("unknown")


def test_broken_example_json_raises_load_error(tmp_path: Path) -> None:
    (tmp_path / "broken.json").write_text("{", encoding="utf-8")
    service = ExampleDemoService(
        examples_dir=tmp_path,
        registry={"default": {"novel": "missing.txt", "script": "broken.json"}},
    )

    with pytest.raises(ExampleLoadError):
        service.convert("default")


def test_invalid_example_schema_raises_load_error(tmp_path: Path) -> None:
    (tmp_path / "invalid.json").write_text('{"schema_version": "1.0"}', encoding="utf-8")
    service = ExampleDemoService(
        examples_dir=tmp_path,
        registry={"default": {"novel": "missing.txt", "script": "invalid.json"}},
    )

    with pytest.raises(ExampleLoadError):
        service.convert("default")


def test_default_example_conversion_is_deterministic() -> None:
    service = ExampleDemoService()

    first = service.convert("default").model_dump(mode="json")
    second = service.convert("default").model_dump(mode="json")

    assert first == second
