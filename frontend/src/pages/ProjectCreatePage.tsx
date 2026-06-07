import { useRef, useState } from "react";

import { previewChapters } from "../api/chapters";
import { ChapterPreviewList } from "../components/ChapterPreviewList";
import { ChapterStatusAlert } from "../components/ChapterStatusAlert";
import { NovelInput } from "../components/NovelInput";
import type { ChapterPreviewResponse, PreviewStatus } from "../types/chapter";

const MAX_TEXT_CHARACTERS = 20_000;
const MAX_FILE_SIZE_BYTES = MAX_TEXT_CHARACTERS * 4;
const SUPPORTED_FILE_EXTENSIONS = [".txt", ".md"];

export function ProjectCreatePage() {
  const [text, setText] = useState("");
  const [filename, setFilename] = useState<string | null>(null);
  const [preview, setPreview] = useState<ChapterPreviewResponse | null>(null);
  const [status, setStatus] = useState<PreviewStatus>("idle");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  function clearPreviewState() {
    setPreview(null);
    setErrorMessage(null);
    setStatus("idle");
  }

  function handleTextChange(nextText: string) {
    if (status === "loading") {
      abortControllerRef.current?.abort();
    }
    setText(nextText);
    clearPreviewState();
  }

  async function handleFileChange(file: File | null) {
    if (!file) {
      return;
    }

    if (!isSupportedFile(file)) {
      setErrorMessage("仅支持 .txt 和 .md 文件。");
      setStatus("error");
      setPreview(null);
      return;
    }

    if (file.size > MAX_FILE_SIZE_BYTES) {
      setErrorMessage("文件大小不能超过 80 KB。");
      setStatus("error");
      setPreview(null);
      return;
    }

    try {
      const fileText = await file.text();
      if (!fileText.trim()) {
        setErrorMessage("文件内容为空，请重新选择。");
        setStatus("error");
        setPreview(null);
        return;
      }
      if (fileText.length > MAX_TEXT_CHARACTERS) {
        setErrorMessage("文本不能超过 20,000 个字符。");
        setStatus("error");
        setPreview(null);
        return;
      }

      setText(fileText);
      setFilename(file.name);
      clearPreviewState();
    } catch {
      setErrorMessage("文件读取失败，请重新选择。");
      setStatus("error");
      setPreview(null);
    }
  }

  async function handleSubmit() {
    if (!text.trim()) {
      setErrorMessage("文本不能为空，请输入小说正文。");
      setStatus("error");
      setPreview(null);
      return;
    }

    if (text.length > MAX_TEXT_CHARACTERS) {
      setErrorMessage("文本不能超过 20,000 个字符。");
      setStatus("error");
      setPreview(null);
      return;
    }

    abortControllerRef.current?.abort();
    const controller = new AbortController();
    abortControllerRef.current = controller;

    setStatus("loading");
    setErrorMessage(null);
    setPreview(null);

    try {
      const response = await previewChapters(text, {
        filename: filename ?? undefined,
        signal: controller.signal,
      });
      setPreview(response);
      setStatus("success");
    } catch (error) {
      if (controller.signal.aborted) {
        return;
      }
      setPreview(null);
      setErrorMessage(error instanceof Error ? error.message : "章节识别失败，请稍后重试。");
      setStatus("error");
    } finally {
      if (abortControllerRef.current === controller) {
        abortControllerRef.current = null;
      }
    }
  }

  return (
    <main className="app-shell">
      <section className="app-header" aria-labelledby="app-title">
        <p className="eyebrow">Novel2Script AI</p>
        <h1 id="app-title">小说录入与章节预览</h1>
        <p className="header-copy">粘贴正文或上传文本文件，先确认章节边界，再进入后续剧本转换流程。</p>
      </section>

      <div className="workspace-grid">
        <NovelInput
          filename={filename}
          maxTextCharacters={MAX_TEXT_CHARACTERS}
          status={status}
          text={text}
          onFileChange={handleFileChange}
          onSubmit={handleSubmit}
          onTextChange={handleTextChange}
        />

        <aside className="result-panel" aria-label="章节识别状态">
          <ChapterStatusAlert errorMessage={errorMessage} preview={preview} status={status} />
          {preview ? <ChapterPreviewList preview={preview} /> : null}
        </aside>
      </div>
    </main>
  );
}

function isSupportedFile(file: File) {
  const lowerName = file.name.toLowerCase();
  return SUPPORTED_FILE_EXTENSIONS.some((extension) => lowerName.endsWith(extension));
}
