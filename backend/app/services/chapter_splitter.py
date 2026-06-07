from __future__ import annotations

from dataclasses import dataclass
import re

from app.models.chapter import ChapterPreviewItem, ChapterPreviewResponse, SplitType


PREVIEW_MAX_LENGTH = 120
AUTO_SPLIT_TARGET_LENGTH = 1_500
AUTO_SPLIT_MIN_LENGTH = 800

MARKDOWN_HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*$")
CHINESE_CHAPTER_RE = re.compile(r"^\s*第[一二三四五六七八九十百千万零〇两\d]+[章节回]\s*.*$")
ENGLISH_CHAPTER_RE = re.compile(r"^\s*chapter\s+\d+\b.*$", re.IGNORECASE)
SENTENCE_PUNCTUATION_RE = re.compile(r"[，。！？；：,.!?;:]")


@dataclass(frozen=True)
class HeadingMatch:
    line_index: int
    title: str
    is_markdown: bool


@dataclass(frozen=True)
class ChapterBlock:
    title: str
    body: str


class ChapterSplitter:
    def __init__(
        self,
        auto_split_target_length: int = AUTO_SPLIT_TARGET_LENGTH,
        auto_split_min_length: int = AUTO_SPLIT_MIN_LENGTH,
    ) -> None:
        self.auto_split_target_length = auto_split_target_length
        self.auto_split_min_length = auto_split_min_length

    def preview(self, text: str) -> ChapterPreviewResponse:
        normalized_text = self._normalize_text(text)
        heading_matches = self._find_heading_matches(normalized_text)

        if heading_matches:
            split_type: SplitType = (
                "markdown_heading" if any(match.is_markdown for match in heading_matches) else "heading"
            )
            blocks = self._split_by_headings(normalized_text, heading_matches)
        else:
            split_type = "auto_length"
            blocks = self._split_by_auto_length(normalized_text)

        chapters = [
            ChapterPreviewItem(
                id=f"chapter_{index:02d}",
                title=block.title,
                word_count=self._character_count(block.body),
                preview=self._preview(block.body),
            )
            for index, block in enumerate(blocks, start=1)
        ]

        return ChapterPreviewResponse(
            chapter_count=len(chapters),
            split_type=split_type,
            chapters=chapters,
        )

    def _normalize_text(self, text: str) -> str:
        without_bom = text.lstrip("\ufeff")
        normalized_newlines = without_bom.replace("\r\n", "\n").replace("\r", "\n")
        return "\n".join(line.rstrip() for line in normalized_newlines.split("\n")).strip()

    def _find_heading_matches(self, text: str) -> list[HeadingMatch]:
        matches: list[HeadingMatch] = []
        for line_index, line in enumerate(text.split("\n")):
            title, is_markdown = self._extract_heading_title(line)
            if title is not None:
                matches.append(HeadingMatch(line_index=line_index, title=title, is_markdown=is_markdown))
        return matches

    def _extract_heading_title(self, line: str) -> tuple[str | None, bool]:
        markdown_match = MARKDOWN_HEADING_RE.match(line)
        if markdown_match:
            markdown_title = self._clean_inline_text(markdown_match.group(1))
            if self._is_chapter_heading(markdown_title):
                return markdown_title, True
            return None, False

        plain_title = self._clean_inline_text(line)
        if self._is_chapter_heading(plain_title):
            return plain_title, False
        return None, False

    def _is_chapter_heading(self, title: str) -> bool:
        if SENTENCE_PUNCTUATION_RE.search(title):
            return False
        return bool(CHINESE_CHAPTER_RE.match(title) or ENGLISH_CHAPTER_RE.match(title))

    def _split_by_headings(self, text: str, matches: list[HeadingMatch]) -> list[ChapterBlock]:
        lines = text.split("\n")
        preface = "\n".join(lines[: matches[0].line_index]).strip()
        blocks: list[ChapterBlock] = []

        for index, match in enumerate(matches):
            body_start = match.line_index + 1
            body_end = matches[index + 1].line_index if index + 1 < len(matches) else len(lines)
            body = "\n".join(lines[body_start:body_end]).strip()
            if index == 0 and preface:
                body = f"{preface}\n\n{body}".strip()
            blocks.append(ChapterBlock(title=match.title, body=body))

        return blocks

    def _split_by_auto_length(self, text: str) -> list[ChapterBlock]:
        paragraphs = self._paragraphs(text)
        if not paragraphs:
            return [ChapterBlock(title="自动分段 1", body="")]

        chunks: list[list[str]] = []
        current_chunk: list[str] = []
        current_length = 0

        for paragraph in paragraphs:
            paragraph_length = self._character_count(paragraph)
            should_close = current_chunk and current_length >= self.auto_split_target_length
            if should_close:
                chunks.append(current_chunk)
                current_chunk = []
                current_length = 0

            current_chunk.append(paragraph)
            current_length += paragraph_length

        if current_chunk:
            if chunks and current_length < self.auto_split_min_length:
                chunks[-1].extend(current_chunk)
            else:
                chunks.append(current_chunk)

        return [
            ChapterBlock(title=f"自动分段 {index}", body="\n\n".join(chunk))
            for index, chunk in enumerate(chunks, start=1)
            if chunk
        ]

    def _paragraphs(self, text: str) -> list[str]:
        return [paragraph.strip() for paragraph in re.split(r"\n\s*\n", text) if paragraph.strip()]

    def _preview(self, text: str) -> str:
        collapsed = self._clean_inline_text(text)
        if len(collapsed) <= PREVIEW_MAX_LENGTH:
            return collapsed
        return f"{collapsed[:PREVIEW_MAX_LENGTH]}..."

    def _character_count(self, text: str) -> int:
        return len(re.sub(r"\s+", "", text.strip()))

    def _clean_inline_text(self, text: str) -> str:
        return re.sub(r"\s+", " ", text.strip())
