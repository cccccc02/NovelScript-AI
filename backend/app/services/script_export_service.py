from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import yaml

from app.models.script import CoreScript


ExportFormat = Literal["yaml", "markdown"]


@dataclass(frozen=True)
class ScriptExportArtifact:
    content: str
    filename: str
    media_type: str


class ScriptExportService:
    def export(self, script: CoreScript, export_format: ExportFormat) -> ScriptExportArtifact:
        if export_format == "yaml":
            return ScriptExportArtifact(
                content=self._to_yaml(script),
                filename="novel2script.yaml",
                media_type="application/x-yaml; charset=utf-8",
            )

        return ScriptExportArtifact(
            content=self._to_markdown(script),
            filename="novel2script.md",
            media_type="text/markdown; charset=utf-8",
        )

    def _to_yaml(self, script: CoreScript) -> str:
        return yaml.safe_dump(
            script.model_dump(mode="json"),
            allow_unicode=True,
            sort_keys=False,
        )

    def _to_markdown(self, script: CoreScript) -> str:
        character_names = {character.id: character.name for character in script.characters}
        lines = [
            f"# {script.project.title}",
            "",
            f"- 目标格式：{script.project.target_format.value}",
            f"- 一句话梗概：{script.project.logline}",
            f"- 原文章节数：{script.source.chapter_count}",
        ]

        if script.source.filename:
            lines.append(f"- 来源文件：{script.source.filename}")

        lines.extend(["", "## 原文章节", ""])
        for chapter in script.source.chapters:
            lines.extend(
                [
                    f"### {chapter.id} · {chapter.title}",
                    "",
                    chapter.summary,
                    "",
                ]
            )

        lines.extend(["## 角色", ""])
        for character in script.characters:
            lines.append(f"- {character.name} ({character.id}, {character.role.value})：{character.desc}")

        lines.extend(["", "## 场景", ""])
        for scene in script.scenes:
            lines.extend(
                [
                    f"### {scene.id} · {scene.location} · {scene.time}",
                    "",
                    f"- 来源章节：{', '.join(scene.source_chapters)}",
                    f"- 出场角色：{', '.join(character_names[character_id] for character_id in scene.characters)}",
                    f"- 场景目标：{scene.scene_purpose}",
                    f"- 戏剧冲突：{scene.scene_conflict}",
                    f"- 改编说明：{scene.adapt_note}",
                    "",
                ]
            )

            for content_item in scene.content:
                lines.append(self._content_line(content_item, character_names))
            lines.append("")

        return "\n".join(lines).rstrip() + "\n"

    def _content_line(self, content_item, character_names: dict[str, str]) -> str:
        if content_item.type == "action":
            return f"- 动作：{content_item.text}"
        if content_item.type == "dialogue":
            return f"- **{character_names[content_item.character]}**：{content_item.text}"
        if content_item.type == "voice_over":
            prefix = "旁白"
            if content_item.character is not None:
                prefix = f"{character_names[content_item.character]} 旁白"
            return f"- **{prefix}**：{content_item.text}"
        return f"- 转场：{content_item.text}"
