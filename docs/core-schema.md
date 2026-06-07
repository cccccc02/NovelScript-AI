# Core-YAML Schema

Core-YAML 是 Novel2Script AI MVP 阶段唯一的结构化剧本数据契约。后续 Mock、LLM JSON 输出、后端 YAML 序列化、YAML 校验、前端剧本预览和 Markdown 导出都必须服从本契约。

PR5 固定 Core Schema 的文档、标准样例和后端 Pydantic 模型。Extended Schema 字段不得混入 Core Schema。

## 设计目标

Core Schema 解决三个问题：

1. 把小说改编结果固定为可校验、可编辑、可导出的结构化剧本。
2. 保留每个场景的原文章节来源，便于作者追溯和人工检查。
3. 让 LLM、示例 Mock、YAML 校验和前端预览共享同一份数据契约，避免各自发明字段。

## 为什么交付 YAML

YAML 更适合作者和评委阅读：字段层级清楚，适合在文档、README 和演示材料中展示，也方便后续在线编辑。

但 LLM 不直接输出 YAML。真实改编链路中，LLM 应输出 JSON，后端先用 Pydantic 校验 JSON，再由后端序列化为 YAML。这样可以减少缩进错误、未知字段和类型漂移。

```txt
LLM JSON -> Pydantic CoreScript -> 后端序列化 YAML -> 前端展示/编辑
```

## 顶层结构

Core Script 固定包含五个顶层字段：

```yaml
schema_version: "1.0"
project: {}
source: {}
characters: []
scenes: []
```

不得新增顶层 `script_title`、`chapters`、`dialogues`、`actions` 等字段。

- `script_title` 属于 `project.title`。
- 原文章节属于 `source.chapters`。
- 动作、对白、旁白和转场按剧本发生顺序统一存放在 `scene.content`。

## 顶层分层原因

`project` 描述改编项目本身，例如标题、目标格式和一句话梗概。

`source` 描述输入小说来源和章节摘要，服务于溯源、覆盖率和后续导出。

`characters` 是全局角色表，所有场景和对白只能引用这里定义过的角色 ID。

`scenes` 是剧本主体。每个场景包含来源章节、地点、时间、出场角色、改编意图、戏剧冲突、改编说明和有序内容。

## 有序内容

`scene.content` 是有序数组，用于保留剧本节奏：

```yaml
content:
  - type: "action"
    text: "林晚拖着行李箱走出旧城车站。"
  - type: "dialogue"
    character: "char_001"
    text: "我只是回来处理一点家事。"
  - type: "transition"
    text: "切至：林家老宅。"
```

不把 `dialogues` 和 `actions` 拆成两个顶层数组，是因为拆开后会丢失“动作 -> 对白 -> 动作 -> 对白”的原始顺序。

## 溯源字段

每个场景必须包含 `source_chapters`。它只允许引用 `source.chapters[].id` 中存在的章节 ID。

该字段用于：

- 解释场景来自哪些小说章节。
- 支持作者回查原文。
- 支持后续质量检测中的章节覆盖率。
- 支持导出时标注来源。

## 改编字段

每个场景必须包含：

- `scene_purpose`：说明该场景在剧本结构中的作用。
- `scene_conflict`：说明该场景的戏剧冲突。
- `adapt_note`：说明从小说到剧本的改编方式。

这些字段不是质量评分，而是结构化改编结果的一部分。PR5 只校验字段存在和类型正确，不检查它们写得好不好。

## 字段表

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `schema_version` | `"1.0"` | 是 | Core Schema 版本。 |
| `project.title` | string | 是 | 剧本标题。 |
| `project.target_format` | enum | 是 | `short_drama` 或 `web_series`。 |
| `project.logline` | string | 是 | 一句话梗概。 |
| `source.filename` | string | 否 | 输入文件名。 |
| `source.chapter_count` | integer | 是 | 原文章节数量，必须等于 `source.chapters` 长度。 |
| `source.chapters[].id` | chapter ID | 是 | 章节 ID。 |
| `source.chapters[].title` | string | 是 | 章节标题。 |
| `source.chapters[].summary` | string | 是 | 章节摘要。 |
| `characters[].id` | character ID | 是 | 角色 ID。 |
| `characters[].name` | string | 是 | 角色名。 |
| `characters[].role` | enum | 是 | `protagonist`、`supporting` 或 `minor`。 |
| `characters[].desc` | string | 是 | 角色说明。 |
| `scenes[].id` | scene ID | 是 | 场景 ID。 |
| `scenes[].source_chapters` | chapter ID[] | 是 | 场景来源章节。 |
| `scenes[].location` | string | 是 | 场景地点。 |
| `scenes[].time` | string | 是 | 场景时间。 |
| `scenes[].characters` | character ID[] | 是 | 场景出场角色。 |
| `scenes[].scene_purpose` | string | 是 | 场景目的。 |
| `scenes[].scene_conflict` | string | 是 | 场景冲突。 |
| `scenes[].adapt_note` | string | 是 | 改编说明。 |
| `scenes[].content` | content[] | 是 | 有序剧本内容。 |
| `content[].type` | enum | 是 | `action`、`dialogue`、`voice_over` 或 `transition`。 |
| `dialogue.character` | character ID | 是 | 说话角色。 |
| `voice_over.character` | character ID | 否 | 旁白角色。 |
| `content[].text` | string | 是 | 内容文本。 |

所有核心字符串字段都必须是非空字符串。Pydantic 模型会清理首尾空白并拒绝未知字段。

## 枚举

`project.target_format`：

- `short_drama`
- `web_series`

`characters[].role`：

- `protagonist`
- `supporting`
- `minor`

`content[].type`：

- `action`
- `dialogue`
- `voice_over`
- `transition`

## ID 命名规则

章节 ID：

```txt
chapter_01
chapter_02
chapter_100
```

正则：`^chapter_\d{2,}$`

角色 ID：

```txt
char_001
char_002
char_100
```

正则：`^char_\d{3,}$`

场景 ID：

```txt
scene_001
scene_002
scene_100
```

正则：`^scene_\d{3,}$`

## 结构校验规则

PR5 后端模型校验以下结构错误：

- `schema_version` 必须为 `"1.0"`。
- 必填字段不得缺失。
- 未定义字段直接拒绝。
- 核心字符串字段不得为空。
- `target_format`、`role` 和 `content.type` 必须是合法枚举值。
- `source.chapters` 至少包含 3 个章节。
- `characters` 至少包含 1 个角色。
- `scenes` 至少包含 1 个场景。
- 每个 `scene.source_chapters` 至少包含 1 个章节 ID。
- 每个 `scene.content` 至少包含 1 条内容。
- `source.chapter_count` 必须等于 `source.chapters` 长度。
- 章节、角色、场景 ID 在各自数组中必须唯一。
- `scene.source_chapters` 必须引用已存在章节。
- `scene.characters` 必须引用已存在角色。
- `dialogue.character` 必须引用已存在角色，并且该角色必须列入当前 `scene.characters`。
- `voice_over.character` 如存在，必须引用已存在角色。

PR5 不做质量建议。例如 `adapt_note` 是否足够详细、冲突是否强烈、对白是否有交锋，这些属于后续质量检测 PR。

## 内容类型

内容项使用判别联合类型，由 `type` 决定合法字段。

### action

```yaml
- type: "action"
  text: "林晚拖着行李箱走出旧城车站。"
```

`action` 不接受 `character` 字段。

### dialogue

```yaml
- type: "dialogue"
  character: "char_001"
  text: "我只是回来处理一点家事。"
```

`dialogue` 必须包含 `character`。

### voice_over

```yaml
- type: "voice_over"
  character: "char_001"
  text: "我以为自己永远不会再回到这里。"
```

`voice_over.character` 可选；填写时必须引用全局角色。

### transition

```yaml
- type: "transition"
  text: "切至：林家老宅。"
```

`transition` 不接受 `character` 字段。

## 完整 YAML 示例

```yaml
schema_version: "1.0"
project:
  title: "雨夜归来"
  target_format: "short_drama"
  logline: "林晚在雨夜回到旧城，必须面对家族旧案和未解的感情。"
source:
  filename: "rain-night.txt"
  chapter_count: 3
  chapters:
    - id: "chapter_01"
      title: "第一章 雨夜归来"
      summary: "林晚回到旧城车站，与江辰重逢。"
    - id: "chapter_02"
      title: "第二章 旧信"
      summary: "林晚在老宅发现母亲留下的旧信。"
    - id: "chapter_03"
      title: "第三章 家族秘密"
      summary: "旧账本揭开林家与江家的共同秘密。"
characters:
  - id: "char_001"
    name: "林晚"
    role: "protagonist"
    desc: "离开旧城多年后回乡的小说作者。"
  - id: "char_002"
    name: "江辰"
    role: "supporting"
    desc: "守在旧城的旧友，知道林家秘密。"
  - id: "char_003"
    name: "老管家"
    role: "minor"
    desc: "林家老宅的看守者。"
scenes:
  - id: "scene_001"
    source_chapters:
      - "chapter_01"
      - "chapter_02"
    location: "旧城车站"
    time: "雨夜"
    characters:
      - "char_001"
      - "char_002"
    scene_purpose: "建立林晚返乡与江辰重逢的开场局面。"
    scene_conflict: "林晚想独自处理家事，江辰却坚持介入。"
    adapt_note: "合并第一章车站重逢和第二章旧信伏笔，压缩为短剧开场。"
    content:
      - type: "action"
        text: "林晚拖着行李箱走出旧城车站，雨水顺着屋檐落下。"
      - type: "dialogue"
        character: "char_001"
        text: "我只是回来处理一点家事。"
      - type: "dialogue"
        character: "char_002"
        text: "你母亲留下的那封信，不只是家事。"
      - type: "voice_over"
        character: "char_001"
        text: "我以为自己永远不会再回到这里。"
      - type: "transition"
        text: "切至：林家老宅。"
```

同一份标准 JSON 样例位于 `examples/core-script-example.json`，后端测试会校验它符合 Pydantic 模型。

## Core 与 Extended 边界

Core Schema 只保留 MVP 必须字段。以下内容不进入 PR5：

- 分镜、镜头、景别、机位、镜头运动。
- 角色关系图。
- 道具连续性。
- 伏笔管理。
- 商业短剧节奏评分。
- 场景质量评分。
- 章节覆盖率警告。

这些字段和规则属于 Extended Schema 或后续质量检测 PR。Core Schema 发现未知字段时会直接报错，而不是静默忽略。
