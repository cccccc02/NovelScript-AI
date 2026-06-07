from pathlib import Path

from app.services.chapter_splitter import PREVIEW_MAX_LENGTH, ChapterSplitter


FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


def fixture_text(name: str) -> str:
    return (FIXTURES_DIR / name).read_text(encoding="utf-8")


def test_splits_chinese_chapter_headings() -> None:
    result = ChapterSplitter().preview(fixture_text("chinese_headings.txt"))

    assert result.chapter_count == 3
    assert result.split_type == "heading"
    assert [chapter.id for chapter in result.chapters] == [
        "chapter_01",
        "chapter_02",
        "chapter_03",
    ]
    assert result.chapters[0].title == "第一章 雨夜归来"
    assert "林晚回到老宅" not in result.chapters[0].preview
    assert result.chapters[0].word_count == len(
        "林晚拖着行李箱走出旧城车站，雨水顺着屋檐落下。江辰站在出口旁，手里握着一把黑伞，像是已经等了很久。她想绕开他，却听见他说：“你终于还是回来了。”"
    )


def test_splits_markdown_headings_only_when_heading_text_is_chapter_like() -> None:
    result = ChapterSplitter().preview(fixture_text("markdown_headings.txt"))

    assert result.chapter_count == 3
    assert result.split_type == "markdown_heading"
    assert result.chapters[0].title == "第一章 雨夜归来"
    assert "这是作品简介" in result.chapters[0].preview
    assert "卷名也不应该被当作章节" in result.chapters[0].preview
    assert result.chapters[1].title == "第二章 旧信"


def test_splits_english_chapter_headings_case_insensitively() -> None:
    result = ChapterSplitter().preview(fixture_text("english_headings.txt"))

    assert result.chapter_count == 3
    assert result.split_type == "heading"
    assert result.chapters[2].title == "CHAPTER 3 Family Secret"
    assert "old ledger" in result.chapters[2].preview


def test_auto_length_split_is_deterministic_and_has_no_empty_chapters() -> None:
    result = ChapterSplitter(auto_split_target_length=140, auto_split_min_length=80).preview(
        fixture_text("no_headings.txt")
    )

    assert result.chapter_count == 3
    assert result.split_type == "auto_length"
    assert [chapter.title for chapter in result.chapters] == [
        "自动分段 1",
        "自动分段 2",
        "自动分段 3",
    ]
    assert all(chapter.word_count > 0 for chapter in result.chapters)
    assert all(chapter.preview for chapter in result.chapters)


def test_single_chapter_is_returned_without_forcing_three_chapters() -> None:
    result = ChapterSplitter().preview("第一章 雨夜归来\n\n林晚走出车站。")

    assert result.chapter_count == 1
    assert result.split_type == "heading"
    assert result.chapters[0].id == "chapter_01"
    assert result.chapters[0].title == "第一章 雨夜归来"


def test_inline_chapter_phrase_does_not_split_body_text() -> None:
    text = "第一章 雨夜归来不是标题，而是她在旧书中读到的一句话。\n\n她继续向前走。"

    result = ChapterSplitter().preview(text)

    assert result.chapter_count == 1
    assert result.split_type == "auto_length"
    assert result.chapters[0].title == "自动分段 1"


def test_preface_before_first_heading_merges_into_first_chapter_body() -> None:
    text = "作品简介：这是一个关于回乡的故事。\n\n第一章 雨夜归来\n\n林晚走出车站。\n\n第二章 旧信\n\n她找到旧信。"

    result = ChapterSplitter().preview(text)

    assert result.chapter_count == 2
    assert result.chapters[0].preview.startswith("作品简介：这是一个关于回乡的故事。")
    assert "林晚走出车站。" in result.chapters[0].preview


def test_windows_newlines_are_normalized() -> None:
    text = "第一章 雨夜归来\r\n\r\n林晚走出车站。\r\n\r\n第二章 旧信\r\n\r\n她找到旧信。"

    result = ChapterSplitter().preview(text)

    assert result.chapter_count == 2
    assert result.chapters[1].title == "第二章 旧信"


def test_mixed_markdown_and_plain_headings_share_boundaries() -> None:
    text = "## 第一章 雨夜归来\n\n林晚走出车站。\n\n第二章 旧信\n\n她找到旧信。\n\n### Chapter 3 Secret\n\nThe ledger appears."

    result = ChapterSplitter().preview(text)

    assert result.chapter_count == 3
    assert result.split_type == "markdown_heading"
    assert [chapter.title for chapter in result.chapters] == [
        "第一章 雨夜归来",
        "第二章 旧信",
        "Chapter 3 Secret",
    ]


def test_preview_collapses_whitespace_and_truncates_long_body() -> None:
    long_body = "第一章 长夜\n\n" + "林晚  走进   雨里。" * 20

    result = ChapterSplitter().preview(long_body)

    preview = result.chapters[0].preview
    assert len(preview) == PREVIEW_MAX_LENGTH + 3
    assert preview.endswith("...")
    assert "  " not in preview
