# Novel2Script AI

Novel2Script AI 是一个面向中文网文作者的 AI 剧本改编工作台，目标是将 3 章及以上中文小说转换成可编辑、可校验、可原文溯源的 Core-YAML 结构化剧本初稿。

产品核心不是让 AI 一次性生成最终商业剧本，而是形成完整的创作闭环：

```txt
AI 初稿生成 + 作者在线编辑 + 结构化规则校验
```

## 产品定位

Novel2Script AI 将小说叙事转化为剧本结构，同时保留作者检查、修改和重新校验的能力。Core-YAML 用结构化字段保存角色、场景、对白、动作、来源章节、场景目标、场景冲突和改编说明。

核心价值：

1. 将小说叙事转换为剧本结构。
2. 使用 `source_chapters` 保留每个场景的原文溯源。
3. 支持作者编辑 YAML 后重新校验并刷新预览。
4. 通过 `scene_purpose`、`scene_conflict` 和 `adapt_note` 体现真实剧本改编，而不是普通摘要。

## 当前状态

当前仓库处于 PR8：前端小说录入与章节预览页面、后端 FastAPI 服务、`GET /api/health` 健康检查、`POST /api/chapters/preview` 章节预览接口、Core-YAML Pydantic 数据模型、`POST /api/scripts/convert` 示例演示模式接口、`POST /api/scripts/validate` YAML 校验接口和 `POST /api/scripts/export` 导出接口已加入。

后续 PR 将继续加入真实 LLM 适配器、质量检测、Docker 部署和最终 Demo 材料。

## 核心业务流程

```mermaid
flowchart LR
    A["用户小说文本输入"] --> B["ChapterSplitter 后端章节切分"]
    B --> C{"运行模式判定"}
    C -->|"一键示例演示"| D["读取内置标准 JSON"]
    C -->|"真实改编模式"| E["LLM 生成结构化 JSON"]
    D --> F["Pydantic 数据校验"]
    E --> F
    F -->|"校验通过"| G["后端序列化生成 YAML"]
    F -->|"校验失败"| H["Repair Prompt 重试 1 次"]
    H -->|"仍失败"| I["Failed Fallback 空白模板"]
    G --> J["ScriptQualityChecker 剧本质量检测"]
    J --> K["可编辑 YAML 与剧本预览"]
    I --> K
    K --> L["重新校验、刷新预览、导出文件"]
```

工程原则：

```txt
LLM 只输出 JSON，不直接输出 YAML。
后端负责 JSON 校验、YAML 序列化、YAML 解析、业务规则校验和预览渲染。
前端只负责展示、编辑和提交字符串，不在前端解析 YAML。
```

## MVP 功能边界

MVP 计划实现：

- 小说文本粘贴和 txt/md 上传
- 后端章节预览和章节数量校验
- 无 API Key 环境下的一键示例演示
- 真实 LLM 改编模式，输出结构化 JSON
- Pydantic 校验和后端 YAML 序列化
- YAML 在线编辑和后端重新校验
- Markdown 剧本预览刷新
- 本地规则剧本质量检测
- YAML 和 Markdown 导出
- README 与 Demo 交付材料

MVP 不实现：

- 多 Agent
- 历史版本
- Monaco 或 CodeMirror 高级编辑器
- 长文本分片改编
- 角色关系图
- 分镜生成
- 多人协作
- 剧本工业格式排版
- 道具与伏笔连续性管理
- 人物弧光分析
- 多生成模式

## 技术栈

前端：

- React
- TypeScript
- Vite
- Tailwind CSS

后端：

- Python
- FastAPI
- Pydantic
- PyYAML
- Uvicorn

AI：

- DeepSeek、Qwen 或 OpenAI-compatible Adapter

部署：

- Docker
- docker-compose

## 目录结构

```txt
novel2script-ai/
  frontend/
    index.html
    package.json
    package-lock.json
    src/
      api/
        chapters.ts
      components/
        ChapterPreviewList.tsx
        ChapterStatusAlert.tsx
        NovelInput.tsx
      pages/
        ProjectCreatePage.tsx
      test/
        setup.ts
      types/
        chapter.ts
      App.test.tsx
      App.tsx
      main.tsx
      styles.css

  backend/
    app/
      api/
        chapters.py
        health.py
        scripts.py
      models/
        chapter.py
        conversion.py
        script.py
      services/
        chapter_splitter.py
        example_demo_service.py
        script_export_service.py
        script_validation_service.py
      main.py
    tests/
      api/
        test_chapters.py
        test_scripts.py
      fixtures/
        valid_core_script.json
        valid_core_script.yaml
        invalid_duplicate_ids.json
        invalid_character_reference.json
        invalid_chapter_reference.json
      models/
        test_script_models.py
      services/
        test_chapter_splitter.py
        test_example_demo_service.py
        test_script_export_service.py
        test_script_validation_service.py
      test_health.py
    requirements.txt

  docs/
    api-design.md
    core-schema.md
    extended-schema.md
    prompt-design.md

  examples/
    .gitkeep
    core-script-example.json
    sample-novel.txt

  README.md
  .env.example
  .gitignore
```

## 快速启动

### 后端安装与启动

```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

默认地址：`http://127.0.0.1:8000`

健康检查：

```text
http://127.0.0.1:8000/api/health
```

预期返回：

```json
{
  "status": "ok"
}
```

### 后端测试

```powershell
cd backend
python -m pytest -q
```

### 前端安装与启动

```powershell
cd frontend
npm install
npm run dev
```

默认地址：`http://localhost:5173`

### 前端构建

```powershell
cd frontend
npm run build
```

### 前端测试

```powershell
cd frontend
npm test
```

### Vite 开发代理

PR2 已配置 Vite `/api` 开发代理：

```txt
/api -> http://127.0.0.1:8000
```

后续前端代码应优先使用 `/api/...` 访问后端，避免硬编码后端端口和域名。

### PR4 章节预览页面

前端首页已接入小说录入与章节预览流程：

- 支持粘贴小说正文。
- 支持上传 `.txt` 和 `.md` 文件，并将文件内容回填到同一个正文输入框。
- 点击“识别章节”后调用 `POST /api/chapters/preview`，不会在输入变化时自动请求后端。
- 请求期间禁用重复提交，并在修改正文或上传新文件后清空旧预览结果。
- 章节少于 3 章时仍展示识别结果，同时显示红色提示，后续转换资格为不可继续。
- `split_type` 为 `auto_length` 时显示黄色切分警告，不覆盖章节数量不足提示。
- 页面按普通文本渲染章节预览，不使用 HTML 注入。

## 环境变量

应用脚手架补齐后，可复制 `.env.example` 为 `.env` 进行本地开发。

主要变量：

- `APP_ENV`：本地运行环境。
- `API_HOST`：后端监听地址。
- `API_PORT`：后端端口。
- `FRONTEND_PORT`：前端开发服务端口。
- `CORS_ORIGINS`：允许跨域访问的前端地址。
- `LLM_PROVIDER`：真实改编模式使用的模型服务商。
- `LLM_API_KEY`：模型服务 API Key。只运行示例演示时可留空。
- `LLM_BASE_URL`：OpenAI-compatible 服务地址。
- `LLM_MODEL`：真实改编模式使用的模型名称。
- `REQUEST_TIMEOUT_SECONDS`：模型请求超时时间。

## API 说明

计划中的接口见 [docs/api-design.md](docs/api-design.md)。

当前接口：

- PR2：`GET /api/health`
- PR3：`POST /api/chapters/preview`
- PR6：`POST /api/scripts/convert` 示例演示模式
- PR7：`POST /api/scripts/validate` YAML 重新校验
- PR8：`POST /api/scripts/export` YAML / Markdown 文件导出

后续接口：

- PR9：真实 LLM 改编模式

## Schema 文档

- [Core Schema](docs/core-schema.md)：MVP Core-YAML 主结构、字段设计原因、ID 规则、结构校验规则和完整样例。
- [Extended Schema](docs/extended-schema.md)：二期规划文档，不接入 MVP 代码。

## 示例演示说明

示例演示模式已在 PR6 实现。它用于无 API Key 环境下复现标准样例转换链路，输入和输出来自 `examples/` 内置样本。

调用方式：

```http
POST /api/scripts/convert
Content-Type: application/json
```

```json
{
  "mode": "example_demo",
  "example_id": "default"
}
```

成功响应会返回 `status`、`mode`、`example_id` 和通过 `CoreScript` 校验的 `script` 对象。

规则：

- 示例演示模式只支持内置样本。
- 用户自定义原创小说必须使用真实改编模式。
- 示例输出会经过 `CoreScript` Pydantic 校验，并校验 `examples/sample-novel.txt` 的章节切分结果与脚本来源章节一致。

## YAML 校验说明

PR7 已实现后端 YAML 重新校验接口，用于作者编辑 Core-YAML 后刷新结构化预览数据。

调用方式：

```http
POST /api/scripts/validate
Content-Type: application/json
```

```json
{
  "yaml_text": "schema_version: \"1.0\"\nproject:\n  title: \"雨夜归来\"\n..."
}
```

响应规则：

- YAML 语法正确且通过 `CoreScript` 校验时返回 `valid: true`、`script` 对象和空 `errors`。
- YAML 语法错误、顶层不是对象或 Schema 校验失败时返回 `valid: false`、`script: null` 和结构化 `errors`。
- 空白 `yaml_text`、额外文件路径字段或超长输入会被 FastAPI/Pydantic 拒绝为 `422`。
- 该接口不读取本地文件、不调用 LLM，也不依赖 API Key。

## 导出说明

PR8 已实现后端文件导出接口，用于把已通过 `CoreScript` 校验的剧本结构导出为 YAML 或 Markdown 附件。

调用方式：

```http
POST /api/scripts/export
Content-Type: application/json
```

```json
{
  "format": "markdown",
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

响应规则：

- `format: "yaml"` 返回 `application/x-yaml; charset=utf-8`，附件名为 `novel2script.yaml`。
- `format: "markdown"` 返回 `text/markdown; charset=utf-8`，附件名为 `novel2script.md`。
- `script` 必须符合 `CoreScript`，非法字段、非法格式或额外路径字段会被拒绝为 `422`。
- 该接口不读取本地文件、不接收输出路径、不调用 LLM，也不依赖 API Key。

## 第三方依赖说明

前端依赖：

- React
- TypeScript
- Vite
- Tailwind CSS

后端依赖：

- FastAPI
- Pydantic
- PyYAML
- Uvicorn

AI 集成：

- DeepSeek、Qwen 或 OpenAI-compatible SDK / HTTP API

部署：

- Docker
- docker-compose

## 自研模块说明

计划中的自研模块：

- Core-YAML Schema 设计
- `ChapterSplitter`
- `example_demo_service`
- `script_export_service`
- `script_validation_service`
- LLM JSON 到 YAML 序列化链路
- Pydantic 与业务规则校验
- `ScriptQualityChecker`
- 三段式 `adapt_note` 规则检测
- YAML 编辑、重校验和预览刷新闭环

## FAQ

### Q1：为什么选用 YAML 结构化格式，而不是纯文本剧本？

纯文本剧本只能阅读，不能稳定解析。Core-YAML 将角色、场景、对白、动作和原文来源拆成结构化字段，既方便作者在线修改，也能让程序自动校验角色引用、章节溯源和场景完整性，降低人工校对成本。

### Q2：为什么让 LLM 输出 JSON，而不是直接生成 YAML？

YAML 对缩进和空格敏感，大模型直接生成时容易出现语法错误。JSON 更适合结构化约束，也更容易使用 Pydantic 校验。后端再统一序列化为 YAML，可以提升最终产物的格式稳定性。

### Q3：示例演示模式是不是固定假数据？

示例演示模式只用于无 API Key 环境下复现完整产品链路，并且只支持内置样本文本。用户自定义原创小说必须切换真实改编模式，实时调用大模型生成对应剧本。

### Q4：如何证明这是改编工具，而不是普通摘要工具？

产品不只生成故事总结，还生成 `scene_purpose`、`scene_conflict` 和三段式 `adapt_note`。其中 `adapt_note` 明确记录原文出处、改编形式和改编原因，用来说明小说叙事如何被转化为动作、对白、旁白或转场。

### Q5：AI 输出异常怎么办？

系统提供三层兜底：第一层使用 Pydantic 校验 JSON 字段；第二层在失败时调用 Repair Prompt 重试一次；第三层在仍失败时返回 `failed_with_fallback` 空白模板。前端会明确显示生成失败，不会将空模板伪装为成功结果。

## PR 记录说明

- PR1：仓库初始化、目录分层、README 基础骨架、流程图录入。
- PR2：前端 Vite + React 基础框架，后端 FastAPI 服务、健康检查、Vite `/api` 代理和启动说明。
- PR3：`POST /api/chapters/preview`，完成确定性章节切分、输入校验、边界测试和 4 类测试文本。
- PR4：前端小说正文粘贴、`.txt/.md` 上传、章节预览展示、请求状态、文件校验、少于 3 章提示和 `auto_length` 黄标。
- PR5：Core-YAML Schema 文档、标准 JSON 样例、后端 Pydantic 模型、判别联合内容类型、ID/引用/数量校验和模型测试。
- PR6：新增 `example_demo` 示例演示转换模式，提供白名单样本读取、固定项目根目录路径、核心脚本校验、章节来源一致性校验和 `POST /api/scripts/convert` 包装响应。
- PR7：新增 `POST /api/scripts/validate`，支持 YAML 解析、CoreScript 校验、结构化错误返回、空白/额外字段拒绝和无 API Key 运行。
- PR8：新增 `POST /api/scripts/export`，支持已校验 CoreScript 导出为 YAML 或 Markdown 附件，并拒绝非法格式、非法脚本和额外路径字段。
