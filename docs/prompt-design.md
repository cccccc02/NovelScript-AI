# Prompt 设计

真实 LLM 改编 Prompt 计划在 PR9 实现，Repair Prompt 兜底计划在 PR10 实现。

## MVP Prompt 硬性约束

真实改编模式必须要求：

- 只输出 JSON。
- 不输出 Markdown。
- 不输出解释说明。
- 必须包含 `project`、`source`、`characters` 和 `scenes`。
- 角色 ID 必须统一。
- `source_chapters` 必须引用已存在的 `source.chapters`。
- `scenes` 数量至少 1。
- 每个 `scene.content` 至少 1 条。
- `dialogue.character` 必须引用已存在的角色。
- `adapt_note` 必须包含原文出处、改编形式和改编原因。
