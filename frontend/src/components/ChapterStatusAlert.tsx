import type { ChapterPreviewResponse, PreviewStatus } from "../types/chapter";

export const AUTO_LENGTH_WARNING =
  "未识别到标准章节标题，系统按文本长度自动切分章节，可能存在章节拆分不准确，建议补充章节标题后重新上传。";

interface ChapterStatusAlertProps {
  errorMessage: string | null;
  preview: ChapterPreviewResponse | null;
  status: PreviewStatus;
}

export function ChapterStatusAlert({ errorMessage, preview, status }: ChapterStatusAlertProps) {
  if (status === "loading") {
    return (
      <div className="status-alert status-alert-info" role="status">
        正在识别章节...
      </div>
    );
  }

  if (status === "error" && errorMessage) {
    return (
      <div className="status-alert status-alert-error" role="alert">
        {errorMessage}
      </div>
    );
  }

  if (!preview) {
    return (
      <div className="status-alert status-alert-muted">
        输入或上传小说正文后，点击识别章节查看预览。
      </div>
    );
  }

  const hasEnoughChapters = preview.chapter_count >= 3;
  const showAutoLengthWarning = preview.split_type === "auto_length";

  return (
    <div className="alert-stack">
      {showAutoLengthWarning ? (
        <div className="status-alert status-alert-warning" role="status">
          {AUTO_LENGTH_WARNING}
        </div>
      ) : null}
      {hasEnoughChapters ? (
        <div className="status-alert status-alert-success" role="status">
          章节要求已满足
        </div>
      ) : (
        <div className="status-alert status-alert-error" role="alert">
          仅识别到 {preview.chapter_count} 个章节。项目要求至少包含 3
          个章节，请补充章节内容后重新识别。
        </div>
      )}
    </div>
  );
}
