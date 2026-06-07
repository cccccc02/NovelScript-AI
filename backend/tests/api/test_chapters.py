from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"
client = TestClient(app)


def fixture_text(name: str) -> str:
    return (FIXTURES_DIR / name).read_text(encoding="utf-8")


def test_preview_chapters_endpoint_returns_expected_contract() -> None:
    response = client.post(
        "/api/chapters/preview",
        json={
            "text": fixture_text("chinese_headings.txt"),
            "filename": "novel.txt",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["chapter_count"] == 3
    assert data["split_type"] == "heading"
    assert data["chapters"][0] == {
        "id": "chapter_01",
        "title": "第一章 雨夜归来",
        "word_count": len(
            "林晚拖着行李箱走出旧城车站，雨水顺着屋檐落下。江辰站在出口旁，手里握着一把黑伞，像是已经等了很久。她想绕开他，却听见他说：“你终于还是回来了。”"
        ),
        "preview": "林晚拖着行李箱走出旧城车站，雨水顺着屋檐落下。江辰站在出口旁，手里握着一把黑伞，像是已经等了很久。 她想绕开他，却听见他说：“你终于还是回来了。”",
    }


def test_preview_chapters_endpoint_rejects_empty_text() -> None:
    response = client.post(
        "/api/chapters/preview",
        json={
            "text": "",
            "filename": "empty.txt",
        },
    )

    assert response.status_code == 422


def test_preview_chapters_endpoint_rejects_whitespace_only_text() -> None:
    response = client.post(
        "/api/chapters/preview",
        json={
            "text": " \n\t ",
            "filename": "blank.txt",
        },
    )

    assert response.status_code == 422


def test_preview_chapters_endpoint_rejects_non_string_text() -> None:
    response = client.post(
        "/api/chapters/preview",
        json={
            "text": 123,
            "filename": "bad.txt",
        },
    )

    assert response.status_code == 422


def test_preview_chapters_endpoint_rejects_oversized_text() -> None:
    response = client.post(
        "/api/chapters/preview",
        json={
            "text": "林" * 20001,
            "filename": "oversized.txt",
        },
    )

    assert response.status_code == 422
