from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


MAX_TEXT_LENGTH = 20_000
SplitType = Literal["heading", "markdown_heading", "auto_length"]


class ChapterPreviewRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_TEXT_LENGTH)
    filename: str | None = None

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("text must not be blank")
        return value


class ChapterPreviewItem(BaseModel):
    id: str
    title: str
    word_count: int
    preview: str


class ChapterPreviewResponse(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    chapter_count: int
    split_type: SplitType
    chapters: list[ChapterPreviewItem]
