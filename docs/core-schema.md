# Core Schema

Core Schema 的完整实现计划在 PR5 完成。PR1 只记录 MVP 边界，保证文档链接和仓库结构先就位。

## MVP 顶层字段

Core-YAML 将使用以下顶层区域：

- `project`
- `source`
- `characters`
- `scenes`

## 边界

Extended 字段不得混入 MVP Schema 实现。后续 PR 会补齐 Pydantic 模型、校验规则和 Core-YAML 示例。
