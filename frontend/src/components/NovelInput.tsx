import type { PreviewStatus } from "../types/chapter";

interface NovelInputProps {
  filename: string | null;
  maxTextCharacters: number;
  status: PreviewStatus;
  text: string;
  onFileChange: (file: File | null) => void;
  onSubmit: () => void;
  onTextChange: (value: string) => void;
}

export function NovelInput({
  filename,
  maxTextCharacters,
  status,
  text,
  onFileChange,
  onSubmit,
  onTextChange,
}: NovelInputProps) {
  const isLoading = status === "loading";
  const isTextBlank = text.trim().length === 0;
  const isOverLimit = text.length > maxTextCharacters;

  return (
    <section className="input-panel" aria-labelledby="input-title">
      <div className="section-heading">
        <p className="eyebrow">小说录入</p>
        <h2 id="input-title">导入正文并识别章节</h2>
      </div>

      <div className="upload-row">
        <label className="file-button">
          上传小说文件
          <input
            type="file"
            accept=".txt,.md,text/plain,text/markdown"
            onChange={(event) => {
              onFileChange(event.currentTarget.files?.[0] ?? null);
              event.currentTarget.value = "";
            }}
          />
        </label>
        <span className="upload-hint">支持 .txt / .md，文件内容会回填到正文输入框。</span>
      </div>

      {filename ? <p className="file-name">{filename}</p> : null}

      <label className="field-label" htmlFor="novel-text">
        小说正文
      </label>
      <textarea
        id="novel-text"
        className="novel-textarea"
        value={text}
        maxLength={maxTextCharacters + 1}
        placeholder="粘贴至少 3 章小说正文，或上传 .txt / .md 文件。"
        onChange={(event) => onTextChange(event.currentTarget.value)}
      />

      <div className="input-footer">
        <span className={isOverLimit ? "text-count text-count-error" : "text-count"}>
          {text.length.toLocaleString()} / {maxTextCharacters.toLocaleString()} 字符
        </span>
        <button
          className="primary-button"
          type="button"
          disabled={isLoading || isTextBlank || isOverLimit}
          onClick={onSubmit}
        >
          {isLoading ? "正在识别章节..." : "识别章节"}
        </button>
      </div>
    </section>
  );
}
