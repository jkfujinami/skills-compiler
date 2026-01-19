"""
YAML Parser - YAMLフロントマターパーサー

SKILL.md形式のファイルからfrontmatterと本文を分離
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

# Frontmatterの区切りパターン（空のfrontmatterもマッチ）
FRONTMATTER_PATTERN = re.compile(
    r"^---\s*\n(.*?)\n?---\s*\n?(.*)$",
    re.DOTALL,
)


class YamlParseError(Exception):
    """YAMLパースエラー"""

    def __init__(self, message: str, file_path: Path | None = None) -> None:
        self.file_path = file_path
        super().__init__(message)


@dataclass
class ParsedSkillMd:
    """
    パース済みSKILL.md

    frontmatterと本文を分離した状態
    """

    frontmatter: dict[str, Any]
    """YAMLフロントマター"""

    body: str
    """本文"""

    raw_frontmatter: str
    """生のfrontmatter文字列"""


def parse_skill_md(content: str, file_path: Path | None = None) -> ParsedSkillMd:
    """
    SKILL.md内容をパース

    Args:
        content: SKILL.mdの内容
        file_path: ファイルパス（エラーメッセージ用）

    Returns:
        パース結果

    Raises:
        YamlParseError: パースに失敗した場合
    """
    # 空のコンテンツ
    if not content.strip():
        return ParsedSkillMd(
            frontmatter={},
            body="",
            raw_frontmatter="",
        )

    # frontmatterがない場合
    if not content.startswith("---"):
        return ParsedSkillMd(
            frontmatter={},
            body=content,
            raw_frontmatter="",
        )

    # frontmatterをパース
    match = FRONTMATTER_PATTERN.match(content)
    if not match:
        raise YamlParseError(
            "Invalid frontmatter format. Expected '---' delimiters.",
            file_path=file_path,
        )

    raw_frontmatter = match.group(1)
    body = match.group(2).strip()

    try:
        frontmatter = yaml.safe_load(raw_frontmatter)
        if frontmatter is None:
            frontmatter = {}
        if not isinstance(frontmatter, dict):
            raise YamlParseError(
                f"Frontmatter must be a mapping, got {type(frontmatter).__name__}",
                file_path=file_path,
            )
    except yaml.YAMLError as e:
        raise YamlParseError(
            f"YAML parse error: {e}",
            file_path=file_path,
        ) from e

    return ParsedSkillMd(
        frontmatter=frontmatter,
        body=body,
        raw_frontmatter=raw_frontmatter,
    )


def parse_skill_md_file(path: Path) -> ParsedSkillMd:
    """
    SKILL.mdファイルをパース

    Args:
        path: ファイルパス

    Returns:
        パース結果

    Raises:
        FileNotFoundError: ファイルが存在しない場合
        YamlParseError: パースに失敗した場合
    """
    content = path.read_text(encoding="utf-8")
    return parse_skill_md(content, file_path=path)


def generate_frontmatter(data: dict[str, Any]) -> str:
    """
    frontmatter用のYAML文字列を生成

    Args:
        data: frontmatterデータ

    Returns:
        YAML文字列
    """
    if not data:
        return ""

    return yaml.dump(
        data,
        allow_unicode=True,
        default_flow_style=False,
        sort_keys=False,
    )


def generate_skill_md(frontmatter: dict[str, Any], body: str) -> str:
    """
    SKILL.md形式の文字列を生成

    Args:
        frontmatter: frontmatterデータ
        body: 本文

    Returns:
        完全なSKILL.md内容
    """
    fm_str = generate_frontmatter(frontmatter)
    if fm_str:
        return f"---\n{fm_str}---\n\n{body}"
    return body
