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

## 接口职责边界

后端负责结构化解析和校验。前端提交文本或 YAML 字符串，并渲染后端返回的结果。
