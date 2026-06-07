# API 设计

本文档记录 MVP 计划中的 API 边界。接口实现从 PR2 开始。

## 计划接口

| PR | Method | Path | 用途 |
| --- | --- | --- | --- |
| PR2 | GET | `/api/health` | 后端健康检查。 |
| PR3 | POST | `/api/chapters/preview` | 切分并预览小说章节。 |
| PR6 | POST | `/api/scripts/convert` | 示例演示模式，将内置样本转换为 Core-YAML。 |
| PR7 | POST | `/api/scripts/validate` | 重新校验编辑后的 YAML 并刷新预览。 |
| PR8 | POST | `/api/scripts/export` | 导出 YAML 或 Markdown 文件流。 |
| PR9 | POST | `/api/scripts/convert` | 增加真实 LLM 改编模式。 |

## PR2 已实现接口

### GET `/api/health`

返回后端服务状态。

请求：

```http
GET /api/health
```

响应状态码：`200`

响应示例：

```json
{
  "status": "ok"
}
```

## PR3 已实现接口

### POST `/api/chapters/preview`

切分并预览小说章节。后端统一识别章节结构，前端只提交文本和可选文件名。

请求：

```http
POST /api/chapters/preview
Content-Type: application/json
```

请求示例：

```json
{
  "text": "第一章 雨夜归来\n\n林晚拖着行李箱走出旧城车站...",
  "filename": "sample.txt"
}
```

`filename` 为可选字段，仅用于保留输入来源信息，不参与章节切分。

成功响应示例：

```json
{
  "chapter_count": 3,
  "split_type": "heading",
  "chapters": [
    {
      "id": "chapter_01",
      "title": "第一章 雨夜归来",
      "word_count": 120,
      "preview": "林晚拖着行李箱走出旧城车站..."
    }
  ]
}
```

`split_type` 可选值：

- `heading`：中文或英文章节标题。
- `markdown_heading`：带 Markdown 标记的章节标题。
- `auto_length`：未识别到章节标题，按段落和长度阈值兜底切分。

当前版本中，`word_count` 表示章节正文字符数量，不包含章节标题和首尾空白。`preview` 只取正文，合并连续空白，最多保留前 120 个字符，超出时追加 `...`。

章节标题识别规则：

- Markdown 标题只有在去除 `#` 后仍符合章节语义时，才作为章节边界。
- 中文章节标题支持 `第...章`、`第...节`、`第...回`。
- 英文章节标题支持 `Chapter N`，大小写不敏感。
- 标题必须独立成行，正文中的“第一章”等词语不会触发切分。
- 第一个章节标题前的前言会合并到第一章正文，不生成 `chapter_00`。

输入校验：

- `text` 必填，不能为空或纯空白。
- `text` 当前最大长度为 20000 个字符。
- 非字符串 `text` 会被拒绝。

## PR4 前端对接说明

PR4 不新增后端接口，前端统一通过 `/api/chapters/preview` 相对路径访问 PR3 接口。

前端页面行为：

- 支持粘贴小说正文。
- 支持上传 `.txt` 和 `.md` 文件，文件内容会回填到正文输入框。
- 点击“识别章节”后才发起请求，不在输入变化时自动请求。
- 请求期间禁用重复提交，并使用 `AbortController` 避免旧请求覆盖新结果。
- 修改正文或上传新文件后清空旧章节预览结果。
- `chapter_count < 3` 时仍展示章节列表，同时提示章节数量不足。
- `split_type = auto_length` 时显示切分警告，章节数量不足提示可同时存在。
- `word_count` 在页面展示为“正文 N 字符”，避免误导为分词后的词数。

## PR6 已实现接口
### POST `/api/scripts/convert`

示例演示模式转换接口。PR6 只支持内置白名单样本，不接收用户小说正文、文件路径或真实 LLM 参数。

请求：
```http
POST /api/scripts/convert
Content-Type: application/json
```

请求示例：
```json
{
  "mode": "example_demo",
  "example_id": "default"
}
```

字段说明：

- `mode` 必须为 `example_demo`，其它值由 Pydantic/FastAPI 返回 `422`。
- `example_id` 默认为 `default`，目前只支持白名单内置样本。
- 额外字段会被拒绝，避免 PR6 接收任意正文或文件路径。

成功响应示例：
```json
{
  "status": "success",
  "mode": "example_demo",
  "example_id": "default",
  "script": {
    "schema_version": "1.0",
    "project": {
      "title": "雨夜归来",
      "target_format": "short_drama",
      "logline": "..."
    },
    "source": {
      "filename": "sample-novel.txt",
      "chapter_count": 3,
      "chapters": [
        {
          "id": "chapter_01",
          "title": "第一章 雨夜归来",
          "summary": "..."
        },
        {
          "id": "chapter_02",
          "title": "第二章 旧信",
          "summary": "..."
        },
        {
          "id": "chapter_03",
          "title": "第三章 家族秘密",
          "summary": "..."
        }
      ]
    },
    "characters": [
      {
        "id": "char_001",
        "name": "林晚",
        "role": "protagonist",
        "desc": "..."
      }
    ],
    "scenes": [
      {
        "id": "scene_001",
        "source_chapters": ["chapter_01"],
        "location": "旧城车站",
        "time": "雨夜",
        "characters": ["char_001"],
        "scene_purpose": "...",
        "scene_conflict": "...",
        "adapt_note": "...",
        "content": [
          {
            "type": "action",
            "text": "..."
          }
        ]
      }
    ]
  }
}
```

实际 `script` 字段返回完整 `CoreScript` 对象，并在服务层完成以下校验：

- `examples/core-script-example.json` 能通过 `CoreScript` Pydantic 模型校验。
- `examples/sample-novel.txt` 能被 PR3 `ChapterSplitter` 切分为至少 3 章。
- `source.chapter_count` 与切分章节数一致。
- `source.chapters` 的 ID 和标题与切分结果一致。
- 场景 `source_chapters` 引用必须存在于 `source.chapters`。

错误响应：

- 未知 `example_id` 返回 `404`：`{"detail": "Example 'unknown' was not found."}`。
- 内置文件缺失、JSON 损坏或脚本结构无效返回 `500`：`{"detail": "Example demo data could not be loaded."}`。
- 非 `example_demo` 模式、额外正文或文件路径字段返回 `422`。

## PR7 已实现接口
### POST `/api/scripts/validate`

YAML 重新校验接口。PR7 只接收前端提交的 YAML 字符串，不读取本地文件、不调用 LLM，也不负责导出。

请求：
```http
POST /api/scripts/validate
Content-Type: application/json
```

请求示例：
```json
{
  "yaml_text": "schema_version: \"1.0\"\nproject:\n  title: \"雨夜归来\"\n..."
}
```

成功校验响应示例：
```json
{
  "valid": true,
  "script": {
    "schema_version": "1.0",
    "project": {
      "title": "雨夜归来",
      "target_format": "short_drama",
      "logline": "..."
    },
    "source": {
      "filename": "sample-novel.txt",
      "chapter_count": 3,
      "chapters": [
        {
          "id": "chapter_01",
          "title": "第一章 雨夜归来",
          "summary": "..."
        },
        {
          "id": "chapter_02",
          "title": "第二章 旧信",
          "summary": "..."
        },
        {
          "id": "chapter_03",
          "title": "第三章 家族秘密",
          "summary": "..."
        }
      ]
    },
    "characters": [
      {
        "id": "char_001",
        "name": "林晚",
        "role": "protagonist",
        "desc": "..."
      }
    ],
    "scenes": [
      {
        "id": "scene_001",
        "source_chapters": ["chapter_01"],
        "location": "旧城车站",
        "time": "雨夜",
        "characters": ["char_001"],
        "scene_purpose": "...",
        "scene_conflict": "...",
        "adapt_note": "...",
        "content": [
          {
            "type": "action",
            "text": "..."
          }
        ]
      }
    ]
  },
  "errors": []
}
```

校验失败响应示例：
```json
{
  "valid": false,
  "script": null,
  "errors": [
    {
      "type": "schema_validation",
      "field": "project.target_format",
      "message": "Input should be 'short_drama' or 'web_series'"
    }
  ]
}
```

`errors[].type` 可选值：

- `yaml_parse`：YAML 语法错误。
- `yaml_structure`：YAML 可解析，但顶层不是对象。
- `schema_validation`：YAML 对象不符合 `CoreScript` Pydantic 模型。

输入校验：

- `yaml_text` 必填，不能为空或纯空白。
- `yaml_text` 当前最大长度为 200000 个字符。
- 额外字段会被拒绝，因此不能通过该接口传入文件路径。

## PR8 已实现接口
### POST `/api/scripts/export`

YAML / Markdown 文件导出接口。PR8 只接收已经符合 `CoreScript` 的结构化脚本对象和导出格式，不读取本地文件、不接收输出路径、不调用 LLM。

请求：
```http
POST /api/scripts/export
Content-Type: application/json
```

请求示例：
```json
{
  "format": "yaml",
  "script": {
    "schema_version": "1.0",
    "project": {
      "title": "雨夜归来",
      "target_format": "short_drama",
      "logline": "..."
    },
    "source": {
      "filename": "sample-novel.txt",
      "chapter_count": 3,
      "chapters": [
        {
          "id": "chapter_01",
          "title": "第一章 雨夜归来",
          "summary": "..."
        },
        {
          "id": "chapter_02",
          "title": "第二章 旧信",
          "summary": "..."
        },
        {
          "id": "chapter_03",
          "title": "第三章 家族秘密",
          "summary": "..."
        }
      ]
    },
    "characters": [
      {
        "id": "char_001",
        "name": "林晚",
        "role": "protagonist",
        "desc": "..."
      }
    ],
    "scenes": [
      {
        "id": "scene_001",
        "source_chapters": ["chapter_01"],
        "location": "旧城车站",
        "time": "雨夜",
        "characters": ["char_001"],
        "scene_purpose": "...",
        "scene_conflict": "...",
        "adapt_note": "...",
        "content": [
          {
            "type": "action",
            "text": "..."
          }
        ]
      }
    ]
  }
}
```

导出格式：

- `format: "yaml"`：返回 `application/x-yaml; charset=utf-8`，`Content-Disposition: attachment; filename="novel2script.yaml"`。
- `format: "markdown"`：返回 `text/markdown; charset=utf-8`，`Content-Disposition: attachment; filename="novel2script.md"`。

错误响应：

- 非 `yaml` / `markdown` 的 `format` 返回 `422`。
- 不符合 `CoreScript` 的 `script` 返回 `422`。
- 额外字段会被拒绝，因此不能通过该接口传入文件路径或输出路径。

## 接口职责边界

后端负责结构化解析和校验。前端提交文本或 YAML 字符串，并渲染后端返回的结果。
