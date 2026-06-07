from fastapi import APIRouter

from app.models.chapter import ChapterPreviewRequest, ChapterPreviewResponse
from app.services.chapter_splitter import ChapterSplitter


router = APIRouter(prefix="/chapters", tags=["Chapters"])
chapter_splitter = ChapterSplitter()


@router.post("/preview", response_model=ChapterPreviewResponse)
def preview_chapters(request: ChapterPreviewRequest) -> ChapterPreviewResponse:
    return chapter_splitter.preview(request.text)
