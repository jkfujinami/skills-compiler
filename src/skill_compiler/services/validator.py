"""
Validator Service - バリデーションサービス

複数のバリデータを集約して実行
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from skill_compiler.models.result import ValidationResult
from skill_compiler.validators.base import SkillValidator
from skill_compiler.validators.dependency_validator import (
    CircularDependencyValidator,
    DependencyExistsValidator,
)
from skill_compiler.validators.frontmatter_validator import (
    CategoryConsistencyValidator,
    RequiredFieldValidator,
)
from skill_compiler.validators.name_validator import NameDuplicateValidator

if TYPE_CHECKING:
    from skill_compiler.models.config import CompilerConfig
    from skill_compiler.models.skill import SourceSkill


class ValidatorService:
    """
    バリデーションサービス

    複数のバリデータを管理し、一括で実行する
    """

    def __init__(self, validators: list[SkillValidator] | None = None) -> None:
        """
        Args:
            validators: 使用するバリデータのリスト。Noneの場合はデフォルトなし
        """
        self.validators: list[SkillValidator] = validators or []

    def register(self, validator: SkillValidator) -> None:
        """
        バリデータを登録

        Args:
            validator: 登録するバリデータ
        """
        self.validators.append(validator)

    def validate(self, skills: list[SourceSkill]) -> ValidationResult:
        """
        全てのバリデータを実行

        Args:
            skills: 検証対象のスキルリスト

        Returns:
            集約された検証結果
        """
        result = ValidationResult()

        for validator in self.validators:
            validator_result = validator.validate(skills)
            result.merge(validator_result)

        return result

    @classmethod
    def create_default(cls, config: CompilerConfig) -> ValidatorService:
        """
        デフォルトのバリデータを含むサービスを作成

        Args:
            config: コンパイラ設定

        Returns:
            デフォルト設定のValidatorService
        """
        validators: list[SkillValidator] = [
            NameDuplicateValidator(config),
            RequiredFieldValidator(),
            CategoryConsistencyValidator(),
            DependencyExistsValidator(),
            CircularDependencyValidator(),
        ]
        return cls(validators)
