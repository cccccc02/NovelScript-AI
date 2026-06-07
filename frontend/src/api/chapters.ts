import type { ChapterPreviewResponse } from "../types/chapter";

interface PreviewChaptersOptions {
  filename?: string;
  signal?: AbortSignal;
}

export async function previewChapters(
  text: string,
  options: PreviewChaptersOptions = {},
): Promise<ChapterPreviewResponse> {
  const response = await fetch("/api/chapters/preview", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      text,
      filename: options.filename,
    }),
    signal: options.signal,
  });

  if (!response.ok) {
    throw new Error(await extractErrorMessage(response));
  }

  return response.json() as Promise<ChapterPreviewResponse>;
}

async function extractErrorMessage(response: Response): Promise<string> {
  try {
    const payload = (await response.json()) as { detail?: unknown };
    if (typeof payload.detail === "string") {
      return payload.detail;
    }
    if (Array.isArray(payload.detail) && payload.detail.length > 0) {
      return "章节识别失败，请检查输入内容。";
    }
  } catch {
    const text = await response.text().catch(() => "");
    if (text.trim()) {
      return text.trim();
    }
  }

  return "章节识别失败，请稍后重试。";
}
