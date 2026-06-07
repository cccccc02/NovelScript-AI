export type SplitType = "heading" | "markdown_heading" | "auto_length";

export interface ChapterPreviewItem {
  id: string;
  title: string;
  word_count: number;
  preview: string;
}

export interface ChapterPreviewResponse {
  chapter_count: number;
  split_type: SplitType;
  chapters: ChapterPreviewItem[];
}

export type PreviewStatus = "idle" | "loading" | "success" | "error";
