"""
Base Validator - バリデータ基底クラス

全てのバリデータの抽象基底クラス
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from skill_compiler.models.result import ValidationResult
    from skill_compiler.models.skill import SourceSkill


class SkillValidator(ABC):
    """
    スキルバリデータの抽象基底クラス

    全てのバリデータはこのクラスを継承する
    """

    @property
    @abstractmethod
    def rule_id(self) -> str:
        """バリデーションルールのID"""

    @property
    @abstractmethod
    def name(self) -> str:
        """バリデータの名前"""

    @abstractmethod
    def validate(self, skills: list[SourceSkill]) -> ValidationResult:
        """
        スキルを検証

        Args:
            skills: 検証対象のスキルリスト

        Returns:
            検証結果
        """
