from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

from pydantic import ValidationError

from app.models.script import CoreScript
from app.services.chapter_splitter import ChapterSplitter


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_EXAMPLES_DIR = PROJECT_ROOT / "examples"
DEFAULT_EXAMPLE_REGISTRY = {
    "default": {
        "novel": "sample-novel.txt",
        "script": "core-script-example.json",
    }
}


class ExampleDemoError(Exception):
    pass


class ExampleNotFoundError(ExampleDemoError):
    def __init__(self, example_id: str) -> None:
        super().__init__(f"Example '{example_id}' was not found.")
        self.example_id = example_id


class ExampleLoadError(ExampleDemoError):
    pass


class ExampleDemoService:
    def __init__(
        self,
        examples_dir: Path = DEFAULT_EXAMPLES_DIR,
        registry: Mapping[str, Mapping[str, str]] = DEFAULT_EXAMPLE_REGISTRY,
        chapter_splitter: ChapterSplitter | None = None,
    ) -> None:
        self.examples_dir = examples_dir
        self.registry = registry
        self.chapter_splitter = chapter_splitter or ChapterSplitter()

    def convert(self, example_id: str = "default") -> CoreScript:
        entry = self._registry_entry(example_id)
        script = self._load_script(entry["script"])
        novel_text = self._load_text(entry["novel"])
        self._validate_script_matches_novel(script, novel_text)
        return script

    def load_novel_text(self, example_id: str = "default") -> str:
        entry = self._registry_entry(example_id)
        return self._load_text(entry["novel"])

    def _registry_entry(self, example_id: str) -> Mapping[str, str]:
        try:
            return self.registry[example_id]
        except KeyError as exc:
            raise ExampleNotFoundError(example_id) from exc

    def _load_script(self, filename: str) -> CoreScript:
        try:
            return CoreScript.model_validate_json(self._example_path(filename).read_text(encoding="utf-8"))
        except (OSError, ValidationError, ValueError) as exc:
            raise ExampleLoadError("Example demo data could not be loaded.") from exc

    def _load_text(self, filename: str) -> str:
        try:
            return self._example_path(filename).read_text(encoding="utf-8")
        except OSError as exc:
            raise ExampleLoadError("Example demo data could not be loaded.") from exc

    def _example_path(self, filename: str) -> Path:
        return self.examples_dir / filename

    def _validate_script_matches_novel(self, script: CoreScript, novel_text: str) -> None:
        preview = self.chapter_splitter.preview(novel_text)
        script_chapters = script.source.chapters

        if preview.chapter_count < 3:
            raise ExampleLoadError("Example demo data could not be loaded.")
        if script.source.chapter_count != preview.chapter_count:
            raise ExampleLoadError("Example demo data could not be loaded.")
        if [chapter.id for chapter in script_chapters] != [chapter.id for chapter in preview.chapters]:
            raise ExampleLoadError("Example demo data could not be loaded.")
        if [chapter.title for chapter in script_chapters] != [chapter.title for chapter in preview.chapters]:
            raise ExampleLoadError("Example demo data could not be loaded.")
