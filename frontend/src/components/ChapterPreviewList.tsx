import type { ChapterPreviewResponse, SplitType } from "../types/chapter";

interface ChapterPreviewListProps {
  preview: ChapterPreviewResponse;
}

const splitTypeLabels: Record<SplitType, string> = {
  heading: "标准章节标题",
  markdown_heading: "Markdown 章节标题",
  auto_length: "按长度自动切分",
};

export function ChapterPreviewList({ preview }: ChapterPreviewListProps) {
  return (
    <section className="preview-panel" aria-label="章节预览结果">
      <div className="preview-summary">
        <div>
          <p className="eyebrow">章节预览</p>
          <h2>已识别 {preview.chapter_count} 个章节</h2>
        </div>
        <span className="split-badge">{splitTypeLabels[preview.split_type]}</span>
      </div>

      <ol className="chapter-list">
        {preview.chapters.map((chapter) => (
          <li className="chapter-item" key={chapter.id}>
            <div className="chapter-heading">
              <span className="chapter-id">{chapter.id}</span>
              <h3>{chapter.title}</h3>
            </div>
            <p className="chapter-count">正文 {chapter.word_count.toLocaleString()} 字符</p>
            <p className="chapter-preview">{chapter.preview}</p>
          </li>
        ))}
      </ol>
    </section>
  );
}
