"""
Frontmatter Validator - フロントマターバリデータ

必須フィールドとカテゴリ整合性をチェック
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from skill_compiler.models.result import ValidationResult
from skill_compiler.validators.base import SkillValidator

if TYPE_CHECKING:
    from skill_compiler.models.skill import SourceSkill


class RequiredFieldValidator(SkillValidator):
    """
    必須フィールドバリデータ

    descriptionなどの必須フィールドの存在をチェック
    """

    def __init__(self, required_fields: list[str] | None = None) -> None:
        self.required_fields = required_fields or ["description"]

    @property
    def rule_id(self) -> str:
        return "FIELD001"

    @property
    def name(self) -> str:
        return "Required Field Validator"

    def validate(self, skills: list[SourceSkill]) -> ValidationResult:
        result = ValidationResult()

        for skill in skills:
            for field in self.required_fields:
                value = skill.frontmatter.get(field)
                if value is None or (isinstance(value, str) and not value.strip()):
                    result.add_warning(
                        f"Missing required field '{field}'",
                        skill_name=skill.full_source_name,
                        file_path=str(skill.path / "SKILL.md"),
                        rule_id=self.rule_id,
                    )

        return result


class CategoryConsistencyValidator(SkillValidator):
    """
    カテゴリ整合性バリデータ

    ディレクトリ構造とfrontmatterのカテゴリが一致するかチェック
    """

    @property
    def rule_id(self) -> str:
        return "CAT001"

    @property
    def name(self) -> str:
        return "Category Consistency Validator"

    def validate(self, skills: list[SourceSkill]) -> ValidationResult:
        result = ValidationResult()

        for skill in skills:
            fm_category = skill.frontmatter.get("category")
            if fm_category is not None and skill.category is not None:
                # frontmatterとディレクトリのカテゴリが異なる場合は警告
                if fm_category != skill.category:
                    result.add_warning(
                        f"Category mismatch: frontmatter says '{fm_category}' "
                        f"but directory is '{skill.category}'",
                        skill_name=skill.full_source_name,
                        file_path=str(skill.path / "SKILL.md"),
                        rule_id=self.rule_id,
                    )

        return result
