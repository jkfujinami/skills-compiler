"""
Name Validator - 名前重複バリデータ

コンパイル後の名前の重複をチェック
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from skill_compiler.models.result import ValidationResult
from skill_compiler.utils.path_utils import singularize
from skill_compiler.validators.base import SkillValidator

if TYPE_CHECKING:
    from skill_compiler.models.config import CompilerConfig
    from skill_compiler.models.skill import SourceSkill


class NameDuplicateValidator(SkillValidator):
    """
    名前重複バリデータ

    コンパイル後の名前が重複していないかチェック
    """

    def __init__(self, config: CompilerConfig) -> None:
        self.config = config

    @property
    def rule_id(self) -> str:
        return "NAME001"

    @property
    def name(self) -> str:
        return "Name Duplicate Validator"

    def validate(self, skills: list[SourceSkill]) -> ValidationResult:
        result = ValidationResult()

        # コンパイル後の名前を計算
        compiled_names: dict[str, list[SourceSkill]] = {}

        for skill in skills:
            compiled_name = self._compute_compiled_name(skill)
            if compiled_name not in compiled_names:
                compiled_names[compiled_name] = []
            compiled_names[compiled_name].append(skill)

        # 重複をチェック
        for compiled_name, duplicates in compiled_names.items():
            if len(duplicates) > 1:
                sources = ", ".join(s.full_source_name for s in duplicates)
                result.add_error(
                    f"Duplicate compiled name '{compiled_name}': {sources}",
                    skill_name=compiled_name,
                    rule_id=self.rule_id,
                )

        return result

    def _compute_compiled_name(self, skill: SourceSkill) -> str:
        """コンパイル後の名前を計算"""
        if not self.config.add_category_prefix or skill.category is None:
            return skill.original_name

        category = skill.category
        if self.config.singularize_category:
            category = singularize(category)

        # カスタムマッピングをチェック
        if category in self.config.category_map:
            category = self.config.category_map[category]

        return f"{category}{self.config.separator}{skill.original_name}"
