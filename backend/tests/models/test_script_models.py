from __future__ import annotations

from copy import deepcopy
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.models.script import (
    ActionContent,
    CoreScript,
    DialogueContent,
    TransitionContent,
    VoiceOverContent,
)


FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"
REPO_ROOT = Path(__file__).resolve().parents[3]


def load_fixture(name: str) -> dict:
    return CoreScript.model_validate_json((FIXTURES_DIR / name).read_text(encoding="utf-8")).model_dump(
        mode="json"
    )


def valid_payload() -> dict:
    return load_fixture("valid_core_script.json")


def assert_invalid(payload: dict) -> None:
    with pytest.raises(ValidationError):
        CoreScript.model_validate(payload)


def test_valid_core_script_fixture_matches_model_contract() -> None:
    script = CoreScript.model_validate(valid_payload())

    assert script.schema_version == "1.0"
    assert script.project.title == "雨夜归来"
    assert script.source.chapter_count == 3
    assert [chapter.id for chapter in script.source.chapters] == [
        "chapter_01",
        "chapter_02",
        "chapter_03",
    ]


def test_standard_example_file_matches_model_contract() -> None:
    example_path = REPO_ROOT / "examples" / "core-script-example.json"

    script = CoreScript.model_validate_json(example_path.read_text(encoding="utf-8"))

    assert script.project.title == "雨夜归来"
    assert script.scenes[0].source_chapters == ["chapter_01", "chapter_02"]


def test_content_items_use_discriminated_union_models() -> None:
    content = CoreScript.model_validate(valid_payload()).scenes[0].content

    assert isinstance(content[0], ActionContent)
    assert isinstance(content[1], DialogueContent)
    assert isinstance(content[3], VoiceOverContent)
    assert isinstance(content[4], TransitionContent)
    assert content[1].character == "char_001"


def test_json_schema_exports_successfully() -> None:
    schema = CoreScript.model_json_schema()

    assert schema["type"] == "object"
    assert "project" in schema["properties"]
    assert "scenes" in schema["properties"]


def test_rejects_missing_top_level_field() -> None:
    payload = valid_payload()
    del payload["project"]

    assert_invalid(payload)


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("schema_version",), "2.0"),
        (("project", "target_format"), "feature_film"),
        (("characters", 0, "role"), "hero"),
        (("scenes", 0, "content", 0, "type"), "camera"),
    ],
)
def test_rejects_invalid_literal_or_enum_values(path: tuple[str | int, ...], value: str) -> None:
    payload = valid_payload()
    target = payload
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value

    assert_invalid(payload)


def test_rejects_dialogue_without_character() -> None:
    payload = valid_payload()
    del payload["scenes"][0]["content"][1]["character"]

    assert_invalid(payload)


def test_rejects_unknown_fields() -> None:
    payload = valid_payload()
    payload["scenes"][0]["content"][0]["character"] = "char_001"

    assert_invalid(payload)


def test_rejects_chapter_count_mismatch() -> None:
    payload = valid_payload()
    payload["source"]["chapter_count"] = 4

    assert_invalid(payload)


@pytest.mark.parametrize(
    "fixture_name",
    [
        "invalid_duplicate_ids.json",
        "invalid_character_reference.json",
        "invalid_chapter_reference.json",
    ],
)
def test_rejects_invalid_fixture_examples(fixture_name: str) -> None:
    with pytest.raises(ValidationError):
        CoreScript.model_validate_json((FIXTURES_DIR / fixture_name).read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    ("collection_path", "duplicate_id"),
    [
        (("source", "chapters"), "chapter_01"),
        (("characters",), "char_001"),
        (("scenes",), "scene_001"),
    ],
)
def test_rejects_duplicate_ids(collection_path: tuple[str, ...], duplicate_id: str) -> None:
    payload = valid_payload()
    collection = payload
    for key in collection_path:
        collection = collection[key]
    duplicate_item = deepcopy(collection[0])
    duplicate_item["id"] = duplicate_id
    collection.append(duplicate_item)
    if collection_path == ("source", "chapters"):
        payload["source"]["chapter_count"] = len(collection)

    assert_invalid(payload)


def test_rejects_dialogue_character_that_is_not_defined_globally() -> None:
    payload = valid_payload()
    payload["scenes"][0]["content"][1]["character"] = "char_999"

    assert_invalid(payload)


def test_rejects_dialogue_character_that_is_not_in_scene_characters() -> None:
    payload = valid_payload()
    payload["characters"].append(
        {
            "id": "char_004",
            "name": "旁观者",
            "role": "minor",
            "desc": "只在后续场景出现的人物。",
        }
    )
    payload["scenes"][0]["content"][1]["character"] = "char_004"

    assert_invalid(payload)


def test_rejects_voice_over_character_that_is_not_defined_globally() -> None:
    payload = valid_payload()
    payload["scenes"][0]["content"][3]["character"] = "char_999"

    assert_invalid(payload)


@pytest.mark.parametrize(
    "mutation",
    [
        lambda payload: payload["source"].update({"chapters": [], "chapter_count": 0}),
        lambda payload: payload.update({"characters": []}),
        lambda payload: payload.update({"scenes": []}),
        lambda payload: payload["scenes"][0].update({"source_chapters": []}),
        lambda payload: payload["scenes"][0].update({"content": []}),
    ],
)
def test_rejects_empty_core_collections(mutation) -> None:
    payload = valid_payload()
    mutation(payload)

    assert_invalid(payload)


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("source", "chapters", 0, "id"), "chapter_one"),
        (("characters", 0, "id"), "character_001"),
        (("scenes", 0, "id"), "scene_1"),
    ],
)
def test_rejects_invalid_id_formats(path: tuple[str | int, ...], value: str) -> None:
    payload = valid_payload()
    target = payload
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value

    assert_invalid(payload)
