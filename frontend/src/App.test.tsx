import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import App from "./App";

const autoLengthWarning =
  "未识别到标准章节标题，系统按文本长度自动切分章节，可能存在章节拆分不准确，建议补充章节标题后重新上传。";

function chapter(id: number, title = `第${id}章 标题`) {
  return {
    id: `chapter_${String(id).padStart(2, "0")}`,
    title,
    word_count: id * 1200,
    preview: `这是第 ${id} 章的预览文本。`,
  };
}

function previewResponse(chapterCount = 3, splitType = "heading") {
  return {
    chapter_count: chapterCount,
    split_type: splitType,
    chapters: Array.from({ length: chapterCount }, (_, index) => chapter(index + 1)),
  };
}

function mockFetchSuccess(data = previewResponse()) {
  return vi.fn().mockResolvedValue({
    ok: true,
    json: () => Promise.resolve(data),
  } as Response);
}

describe("App chapter preview workflow", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("disables chapter recognition when text is empty", () => {
    render(<App />);

    expect(screen.getByRole("button", { name: "识别章节" })).toBeDisabled();
  });

  it("fills the novel text box when a txt file is uploaded", async () => {
    const user = userEvent.setup();
    render(<App />);

    const file = new File(["第一章 雨夜归来\n\n正文内容"], "sample.txt", {
      type: "text/plain",
    });
    await user.upload(screen.getByLabelText("上传小说文件"), file);

    await waitFor(() => {
      expect(screen.getByLabelText("小说正文")).toHaveValue("第一章 雨夜归来\n\n正文内容");
    });
    expect(screen.getByText("sample.txt")).toBeInTheDocument();
  });

  it("fills the novel text box when a markdown file is uploaded", async () => {
    const user = userEvent.setup();
    render(<App />);

    const file = new File(["# 第一章 雨夜归来\n\n正文内容"], "sample.md", {
      type: "text/markdown",
    });
    await user.upload(screen.getByLabelText("上传小说文件"), file);

    await waitFor(() => {
      expect(screen.getByLabelText("小说正文")).toHaveValue("# 第一章 雨夜归来\n\n正文内容");
    });
    expect(screen.getByText("sample.md")).toBeInTheDocument();
  });

  it("shows an error for unsupported file formats", async () => {
    const user = userEvent.setup({ applyAccept: false });
    const fetchMock = mockFetchSuccess();
    vi.stubGlobal("fetch", fetchMock);
    render(<App />);

    const file = new File(["%PDF"], "sample.pdf", { type: "application/pdf" });
    await user.upload(screen.getByLabelText("上传小说文件"), file);

    expect(await screen.findByText("仅支持 .txt 和 .md 文件。")).toBeInTheDocument();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("shows an error for oversized files", async () => {
    const user = userEvent.setup();
    render(<App />);

    const file = new File(["x".repeat(80_001)], "large.txt", { type: "text/plain" });
    await user.upload(screen.getByLabelText("上传小说文件"), file);

    expect(await screen.findByText("文件大小不能超过 80 KB。")).toBeInTheDocument();
  });

  it("displays chapter preview results after a successful API response", async () => {
    const user = userEvent.setup();
    const fetchMock = mockFetchSuccess(previewResponse(3, "heading"));
    vi.stubGlobal("fetch", fetchMock);
    render(<App />);

    await user.type(screen.getByLabelText("小说正文"), "第一章 雨夜归来\n\n正文内容");
    await user.click(screen.getByRole("button", { name: "识别章节" }));

    expect(await screen.findByText("已识别 3 个章节")).toBeInTheDocument();
    expect(screen.getByText("章节要求已满足")).toBeInTheDocument();
    expect(screen.getByText("正文 1,200 字符")).toBeInTheDocument();
    expect(screen.getByText("第1章 标题")).toBeInTheDocument();
  });

  it("keeps showing results and warns when fewer than three chapters are recognized", async () => {
    const user = userEvent.setup();
    vi.stubGlobal("fetch", mockFetchSuccess(previewResponse(2, "heading")));
    render(<App />);

    await user.type(screen.getByLabelText("小说正文"), "第一章\n\n正文");
    await user.click(screen.getByRole("button", { name: "识别章节" }));

    expect(await screen.findByText("已识别 2 个章节")).toBeInTheDocument();
    expect(screen.getByText("第1章 标题")).toBeInTheDocument();
    expect(
      screen.getByText("仅识别到 2 个章节。项目要求至少包含 3 个章节，请补充章节内容后重新识别。"),
    ).toBeInTheDocument();
  });

  it("shows the auto length warning without hiding chapter count warnings", async () => {
    const user = userEvent.setup();
    vi.stubGlobal("fetch", mockFetchSuccess(previewResponse(2, "auto_length")));
    render(<App />);

    await user.type(screen.getByLabelText("小说正文"), "没有标准标题的长文本");
    await user.click(screen.getByRole("button", { name: "识别章节" }));

    expect(await screen.findByText(autoLengthWarning)).toBeInTheDocument();
    expect(
      screen.getByText("仅识别到 2 个章节。项目要求至少包含 3 个章节，请补充章节内容后重新识别。"),
    ).toBeInTheDocument();
  });

  it("disables the recognize button while the request is loading", async () => {
    const user = userEvent.setup();
    let resolveFetch: (value: Response) => void = () => undefined;
    const fetchPromise = new Promise<Response>((resolve) => {
      resolveFetch = resolve;
    });
    vi.stubGlobal("fetch", vi.fn().mockReturnValue(fetchPromise));
    render(<App />);

    await user.type(screen.getByLabelText("小说正文"), "第一章\n\n正文");
    await user.click(screen.getByRole("button", { name: "识别章节" }));

    expect(screen.getByRole("button", { name: "正在识别章节..." })).toBeDisabled();

    resolveFetch({
      ok: true,
      json: () => Promise.resolve(previewResponse()),
    } as Response);
    expect(await screen.findByText("已识别 3 个章节")).toBeInTheDocument();
  });

  it("clears stale results when a later request fails", async () => {
    const user = userEvent.setup();
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({
        ok: true,
        json: () => Promise.resolve(previewResponse()),
      } as Response)
      .mockRejectedValueOnce(new Error("后端不可用"));
    vi.stubGlobal("fetch", fetchMock);
    render(<App />);

    const textBox = screen.getByLabelText("小说正文");
    await user.type(textBox, "第一章\n\n正文");
    await user.click(screen.getByRole("button", { name: "识别章节" }));
    expect(await screen.findByText("第1章 标题")).toBeInTheDocument();

    await user.clear(textBox);
    await user.type(textBox, "第二次输入");
    await user.click(screen.getByRole("button", { name: "识别章节" }));

    expect(await screen.findByText("后端不可用")).toBeInTheDocument();
    expect(screen.queryByText("第1章 标题")).not.toBeInTheDocument();
  });

  it("clears old preview results when the text changes", async () => {
    const user = userEvent.setup();
    vi.stubGlobal("fetch", mockFetchSuccess(previewResponse()));
    render(<App />);

    const textBox = screen.getByLabelText("小说正文");
    await user.type(textBox, "第一章\n\n正文");
    await user.click(screen.getByRole("button", { name: "识别章节" }));
    const previewRegion = await screen.findByRole("region", { name: "章节预览结果" });
    expect(within(previewRegion).getByText("第1章 标题")).toBeInTheDocument();

    await user.type(textBox, "新增内容");

    expect(screen.queryByRole("region", { name: "章节预览结果" })).not.toBeInTheDocument();
    expect(screen.getByText("输入或上传小说正文后，点击识别章节查看预览。")).toBeInTheDocument();
  });
});
