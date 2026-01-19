"""
Result Models - 結果モデル

バリデーションとコンパイルの結果を表現
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from skill_compiler.models.skill import CompiledSkill


class Severity(Enum):
    """問題の深刻度"""

    ERROR = "error"
    """エラー（コンパイルを中断）"""

    WARNING = "warning"
    """警告（コンパイルは続行）"""

    INFO = "info"
    """情報（参考のみ）"""


@dataclass
class ValidationIssue:
    """
    バリデーション問題

    エラーや警告を表現
    """

    severity: Severity
    """問題の深刻度"""

    message: str
    """問題の説明"""

    skill_name: str | None = None
    """関連するスキル名（オプション）"""

    file_path: str | None = None
    """関連するファイルパス（オプション）"""

    line_number: int | None = None
    """関連する行番号（オプション）"""

    rule_id: str | None = None
    """バリデーションルールのID（オプション）"""

    def __str__(self) -> str:
        """人間が読める形式で表示"""
        parts = []

        if self.skill_name:
            parts.append(f"[{self.skill_name}]")

        if self.file_path:
            loc = self.file_path
            if self.line_number:
                loc += f":{self.line_number}"
            parts.append(f"({loc})")

        if self.rule_id:
            parts.append(f"<{self.rule_id}>")

        parts.append(self.message)

        return " ".join(parts)


@dataclass
class ValidationResult:
    """
    バリデーション結果

    全てのバリデーション問題を集約
    """

    issues: list[ValidationIssue] = field(default_factory=list)
    """検出された問題のリスト"""

    @property
    def errors(self) -> list[ValidationIssue]:
        """エラーのみを取得"""
        return [i for i in self.issues if i.severity == Severity.ERROR]

    @property
    def warnings(self) -> list[ValidationIssue]:
        """警告のみを取得"""
        return [i for i in self.issues if i.severity == Severity.WARNING]

    @property
    def infos(self) -> list[ValidationIssue]:
        """情報のみを取得"""
        return [i for i in self.issues if i.severity == Severity.INFO]

    @property
    def has_errors(self) -> bool:
        """エラーがあるかどうか"""
        return len(self.errors) > 0

    @property
    def is_valid(self) -> bool:
        """バリデーションが成功したか（エラーなし）"""
        return not self.has_errors

    def add_error(
        self,
        message: str,
        skill_name: str | None = None,
        file_path: str | None = None,
        line_number: int | None = None,
        rule_id: str | None = None,
    ) -> None:
        """エラーを追加"""
        self.issues.append(
            ValidationIssue(
                severity=Severity.ERROR,
                message=message,
                skill_name=skill_name,
                file_path=file_path,
                line_number=line_number,
                rule_id=rule_id,
            )
        )

    def add_warning(
        self,
        message: str,
        skill_name: str | None = None,
        file_path: str | None = None,
        line_number: int | None = None,
        rule_id: str | None = None,
    ) -> None:
        """警告を追加"""
        self.issues.append(
            ValidationIssue(
                severity=Severity.WARNING,
                message=message,
                skill_name=skill_name,
                file_path=file_path,
                line_number=line_number,
                rule_id=rule_id,
            )
        )

    def add_info(
        self,
        message: str,
        skill_name: str | None = None,
        file_path: str | None = None,
        line_number: int | None = None,
        rule_id: str | None = None,
    ) -> None:
        """情報を追加"""
        self.issues.append(
            ValidationIssue(
                severity=Severity.INFO,
                message=message,
                skill_name=skill_name,
                file_path=file_path,
                line_number=line_number,
                rule_id=rule_id,
            )
        )

    def merge(self, other: ValidationResult) -> None:
        """他の結果をマージ"""
        self.issues.extend(other.issues)


@dataclass
class CompileResult:
    """
    コンパイル結果

    コンパイルの成否と詳細を保持
    """

    success: bool
    """コンパイルが成功したか"""

    skills: list[CompiledSkill] = field(default_factory=list)
    """コンパイルされたスキル"""

    validation: ValidationResult = field(default_factory=ValidationResult)
    """バリデーション結果"""

    @classmethod
    def succeeded(
        cls,
        skills: list[CompiledSkill],
        validation: ValidationResult | None = None,
    ) -> CompileResult:
        """成功結果を生成"""
        return cls(
            success=True,
            skills=skills,
            validation=validation or ValidationResult(),
        )

    @classmethod
    def failed(cls, validation: ValidationResult) -> CompileResult:
        """失敗結果を生成"""
        return cls(
            success=False,
            skills=[],
            validation=validation,
        )

    @property
    def compiled_count(self) -> int:
        """コンパイルされたスキル数"""
        return len(self.skills)

    @property
    def error_count(self) -> int:
        """エラー数"""
        return len(self.validation.errors)

    @property
    def warning_count(self) -> int:
        """警告数"""
        return len(self.validation.warnings)
