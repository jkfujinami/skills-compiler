"""
Transformer Service - 変換サービス

SourceSkill を CompiledSkill に変換
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from skill_compiler.models.skill import CompiledSkill, SourceSkill
from skill_compiler.utils.path_utils import singularize

if TYPE_CHECKING:
    from skill_compiler.models.config import CompilerConfig


class TransformerService:
    """
    変換サービス

    SourceSkill を CompiledSkill に変換する
    """

    def __init__(self, config: CompilerConfig) -> None:
        """
        Args:
            config: コンパイラ設定
        """
        self.config = config
        # スキル名のマッピング（本文内参照更新用）
        self._name_mapping: dict[str, str] = {}

    def transform(self, skills: list[SourceSkill]) -> list[CompiledSkill]:
        """
        スキルリストを変換

        Args:
            skills: 変換対象のソーススキルリスト

        Returns:
            変換されたコンパイル済みスキルリスト
        """
        # まず全スキルの名前マッピングを構築
        self._build_name_mapping(skills)

        # 各スキルを変換
        return [self._transform_single(skill) for skill in skills]

    def _build_name_mapping(self, skills: list[SourceSkill]) -> None:
        """名前マッピングを構築"""
        self._name_mapping.clear()

        for skill in skills:
            compiled_name = self._generate_compiled_name(skill)
            # 複数の形式でマッピング
            self._name_mapping[skill.full_source_name] = compiled_name
            self._name_mapping[skill.original_name] = compiled_name
            if skill.category:
                # カテゴリ/スキル名 形式も
                self._name_mapping[f"{skill.category}/{skill.original_name}"] = (
                    compiled_name
                )

    def _transform_single(self, skill: SourceSkill) -> CompiledSkill:
        """
        単一スキルを変換

        Args:
            skill: 変換対象のスキル

        Returns:
            変換されたスキル
        """
        # 新しい名前を生成
        new_name = self._generate_compiled_name(skill)

        # frontmatterを更新
        new_frontmatter = self._update_frontmatter(skill, new_name)

        # 本文内の参照を更新
        new_body = self._update_references(skill.body)

        return CompiledSkill(
            name=new_name,
            frontmatter=new_frontmatter,
            body=new_body,
            source=skill,
        )

    def _generate_compiled_name(self, skill: SourceSkill) -> str:
        """
        コンパイル後の名前を生成

        Args:
            skill: 対象スキル

        Returns:
            コンパイル後の名前
        """
        if not self.config.add_category_prefix or skill.category is None:
            return skill.original_name

        category = skill.category

        # 単数形に変換
        if self.config.singularize_category:
            category = singularize(category)

        # カスタムマッピングを適用
        if category in self.config.category_map:
            category = self.config.category_map[category]

        return f"{category}{self.config.separator}{skill.original_name}"

    def _update_frontmatter(
        self,
        skill: SourceSkill,
        new_name: str,
    ) -> dict[str, object]:
        """
        frontmatterを更新

        Args:
            skill: 元のスキル
            new_name: 新しい名前

        Returns:
            更新されたfrontmatter
        """
        new_fm: dict[str, object] = {}

        # nameを設定（最初に）
        new_fm["name"] = new_name

        # descriptionをコピー
        if skill.description:
            new_fm["description"] = skill.description

        # その他のフィールドをコピー（一部は除外/更新）
        skip_fields = {"name", "description", "category", "depends_on"}
        for key, value in skill.frontmatter.items():
            if key not in skip_fields:
                new_fm[key] = value

        # depends_on を新しい名前で更新
        if skill.depends_on:
            new_deps = []
            for dep in skill.depends_on:
                new_dep = self._name_mapping.get(dep, dep)
                new_deps.append(new_dep)
            new_fm["depends_on"] = new_deps

        # ソース情報をメタデータとして追加
        new_fm["_source_category"] = skill.category
        new_fm["_source_name"] = skill.original_name
        new_fm["_source_path"] = str(skill.path)

        return new_fm

    def _update_references(self, body: str) -> str:
        """
        本文内のスキル参照を更新

        Args:
            body: 元の本文

        Returns:
            参照が更新された本文
        """
        if not body:
            return body

        updated = body

        # skills-src/ や カテゴリ/スキル名 形式の参照を更新
        for old_name, new_name in self._name_mapping.items():
            if old_name == new_name:
                continue

            # パターン: skills-src/category/skill-name
            pattern = re.compile(
                rf"skills-src/{re.escape(old_name)}",
                re.IGNORECASE,
            )
            updated = pattern.sub(f".agent/skills/{new_name}", updated)

            # パターン: category/skill-name（単独の参照）
            # 慎重に置換（単語境界を考慮）
            pattern = re.compile(
                rf"\b{re.escape(old_name)}\b",
            )
            # この置換は意図しない置換を避けるため、明示的なスキル参照のみ
            # （コードブロック内などは除外が難しいため、ログで警告する方が良い）

        return updated
