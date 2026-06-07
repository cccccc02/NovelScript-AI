from __future__ import annotations

from enum import Enum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator


ChapterId = Annotated[str, StringConstraints(pattern=r"^chapter_\d{2,}$")]
CharacterId = Annotated[str, StringConstraints(pattern=r"^char_\d{3,}$")]
SceneId = Annotated[str, StringConstraints(pattern=r"^scene_\d{3,}$")]
NonEmptyString = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class CoreModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class TargetFormat(str, Enum):
    SHORT_DRAMA = "short_drama"
    WEB_SERIES = "web_series"


class CharacterRole(str, Enum):
    PROTAGONIST = "protagonist"
    SUPPORTING = "supporting"
    MINOR = "minor"


class ActionContent(CoreModel):
    type: Literal["action"]
    text: NonEmptyString


class DialogueContent(CoreModel):
    type: Literal["dialogue"]
    character: CharacterId
    text: NonEmptyString


class VoiceOverContent(CoreModel):
    type: Literal["voice_over"]
    text: NonEmptyString
    character: CharacterId | None = None


class TransitionContent(CoreModel):
    type: Literal["transition"]
    text: NonEmptyString


ContentItem = Annotated[
    ActionContent | DialogueContent | VoiceOverContent | TransitionContent,
    Field(discriminator="type"),
]


class Project(CoreModel):
    title: NonEmptyString
    target_format: TargetFormat
    logline: NonEmptyString


class Chapter(CoreModel):
    id: ChapterId
    title: NonEmptyString
    summary: NonEmptyString


class Source(CoreModel):
    chapter_count: int = Field(ge=3)
    chapters: list[Chapter] = Field(min_length=3)
    filename: NonEmptyString | None = None


class Character(CoreModel):
    id: CharacterId
    name: NonEmptyString
    role: CharacterRole
    desc: NonEmptyString


class Scene(CoreModel):
    id: SceneId
    source_chapters: list[ChapterId] = Field(min_length=1)
    location: NonEmptyString
    time: NonEmptyString
    characters: list[CharacterId] = Field(min_length=1)
    scene_purpose: NonEmptyString
    scene_conflict: NonEmptyString
    adapt_note: NonEmptyString
    content: list[ContentItem] = Field(min_length=1)


class CoreScript(CoreModel):
    schema_version: Literal["1.0"]
    project: Project
    source: Source
    characters: list[Character] = Field(min_length=1)
    scenes: list[Scene] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_core_invariants(self) -> CoreScript:
        chapter_ids = [chapter.id for chapter in self.source.chapters]
        character_ids = [character.id for character in self.characters]
        scene_ids = [scene.id for scene in self.scenes]

        if self.source.chapter_count != len(chapter_ids):
            raise ValueError("source.chapter_count must match the number of source.chapters")

        _ensure_unique("chapter", chapter_ids)
        _ensure_unique("character", character_ids)
        _ensure_unique("scene", scene_ids)

        chapter_id_set = set(chapter_ids)
        character_id_set = set(character_ids)

        for scene in self.scenes:
            scene_chapter_ids = set(scene.source_chapters)
            missing_chapters = scene_chapter_ids - chapter_id_set
            if missing_chapters:
                raise ValueError(
                    f"{scene.id} references unknown source_chapters: {', '.join(sorted(missing_chapters))}"
                )

            scene_character_ids = set(scene.characters)
            missing_scene_characters = scene_character_ids - character_id_set
            if missing_scene_characters:
                raise ValueError(
                    f"{scene.id} references unknown characters: {', '.join(sorted(missing_scene_characters))}"
                )

            for content_item in scene.content:
                if isinstance(content_item, DialogueContent):
                    if content_item.character not in character_id_set:
                        raise ValueError(
                            f"{scene.id} dialogue references unknown character: {content_item.character}"
                        )
                    if content_item.character not in scene_character_ids:
                        raise ValueError(
                            f"{scene.id} dialogue character must be listed in scene.characters: "
                            f"{content_item.character}"
                        )
                if isinstance(content_item, VoiceOverContent) and content_item.character is not None:
                    if content_item.character not in character_id_set:
                        raise ValueError(
                            f"{scene.id} voice_over references unknown character: {content_item.character}"
                        )

        return self


def _ensure_unique(label: str, values: list[str]) -> None:
    seen: set[str] = set()
    duplicates: set[str] = set()
    for value in values:
        if value in seen:
            duplicates.add(value)
        seen.add(value)

    if duplicates:
        raise ValueError(f"duplicate {label} ids: {', '.join(sorted(duplicates))}")
