"""
Skill Models - スキルデータモデル

SourceSkill と CompiledSkill のデータ構造を定義
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class SourceSkill:
    """
    ソースディレクトリ内のスキル

    skills-src/ から検出されたスキルを表現する
    """

    path: Path
    """スキルディレクトリのパス"""

    category: str | None
    """カテゴリ名（ディレクトリから推論）"""

    original_name: str
    """元のスキル名"""

    frontmatter: dict[str, Any]
    """YAML frontmatter"""

    body: str
    """SKILL.md の本文"""

    resources: list[Path] = field(default_factory=list)
    """付随リソース（scripts/, examples/ など）"""

    @property
    def description(self) -> str:
        """スキルの説明を取得"""
        return str(self.frontmatter.get("description", ""))

    @property
    def depends_on(self) -> list[str]:
        """依存スキルのリストを取得"""
        deps = self.frontmatter.get("depends_on", [])
        if isinstance(deps, list):
            return [str(d) for d in deps]
        return []

    @property
    def full_source_name(self) -> str:
        """カテゴリを含む完全なソース名"""
        if self.category:
            return f"{self.category}/{self.original_name}"
        return self.original_name


@dataclass
class CompiledSkill:
    """
    コンパイル済みスキル

    フラットな構造に変換されたスキル
    """

    name: str
    """コンパイル後の名前 (e.g., 'orchestrator-my-skill')"""

    frontmatter: dict[str, Any]
    """更新された frontmatter"""

    body: str
    """更新された本文"""

    source: SourceSkill
    """元のソーススキル"""

    def to_skill_md(self) -> str:
        """
        SKILL.md 形式の文字列を生成

        Returns:
            YAML frontmatter と本文を含む完全なSKILL.md内容
        """
        # frontmatterをYAML形式に変換
        fm_str = yaml.dump(
            self.frontmatter,
            allow_unicode=True,
            default_flow_style=False,
            sort_keys=False,
        )
        return f"---\n{fm_str}---\n\n{self.body}"

    @property
    def output_dir_name(self) -> str:
        """出力ディレクトリ名"""
        return self.name
