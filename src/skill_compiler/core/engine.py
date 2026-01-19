"""
Core Engine - コンパイラエンジン

コンパイルパイプラインを制御するメインエンジン
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from skill_compiler.models.result import CompileResult, ValidationResult
from skill_compiler.services.discovery import DiscoveryError, DiscoveryService
from skill_compiler.services.output import OutputService
from skill_compiler.services.transformer import TransformerService
from skill_compiler.services.validator import ValidatorService

if TYPE_CHECKING:
    from skill_compiler.models.config import CompilerConfig


class CompilerEngine:
    """
    コンパイラエンジン

    コンパイルパイプラインを制御するメインエンジン
    """

    def __init__(
        self,
        config: CompilerConfig,
        discovery: DiscoveryService | None = None,
        validator: ValidatorService | None = None,
        transformer: TransformerService | None = None,
        output: OutputService | None = None,
    ) -> None:
        """
        Args:
            config: コンパイラ設定
            discovery: スキル検出サービス（Noneでデフォルト作成）
            validator: バリデーションサービス（Noneでデフォルト作成）
            transformer: 変換サービス（Noneでデフォルト作成）
            output: 出力サービス（Noneでデフォルト作成）
        """
        self.config = config
        self.discovery = discovery or DiscoveryService(config)
        self.validator = validator or ValidatorService.create_default(config)
        self.transformer = transformer or TransformerService(config)
        self.output = output or OutputService(config)

    def compile(self, only: str | None = None) -> CompileResult:
        """
        コンパイルを実行

        Args:
            only: 特定のスキルのみ処理する場合のスキル名

        Returns:
            コンパイル結果
        """
        # Phase 1: Discovery
        try:
            skills = self.discovery.discover()
        except DiscoveryError as e:
            result = ValidationResult()
            result.add_error(str(e), rule_id="DISCOVERY")
            return CompileResult.failed(result)

        # フィルタリング（--only オプション）
        if only:
            skills = [
                s
                for s in skills
                if s.original_name == only or s.full_source_name == only
            ]
            if not skills:
                result = ValidationResult()
                result.add_error(f"Skill not found: {only}", rule_id="DISCOVERY")
                return CompileResult.failed(result)

        # Phase 2: Validation
        validation_result = self.validator.validate(skills)
        if validation_result.has_errors:
            return CompileResult.failed(validation_result)

        # Phase 3: Transformation
        transformed = self.transformer.transform(skills)

        # Phase 4: Output
        self.output.write(transformed)

        return CompileResult.succeeded(transformed, validation_result)

    def validate_only(self) -> ValidationResult:
        """
        バリデーションのみ実行

        Returns:
            バリデーション結果
        """
        try:
            skills = self.discovery.discover()
        except DiscoveryError as e:
            result = ValidationResult()
            result.add_error(str(e), rule_id="DISCOVERY")
            return result

        return self.validator.validate(skills)

    def compile_single(self, skill_path: Path) -> CompileResult:
        """
        単一スキルをコンパイル

        Args:
            skill_path: スキルディレクトリのパス

        Returns:
            コンパイル結果
        """
        try:
            skill = self.discovery.discover_single(skill_path)
        except DiscoveryError as e:
            result = ValidationResult()
            result.add_error(str(e), rule_id="DISCOVERY")
            return CompileResult.failed(result)

        # 単一スキルでもバリデーション
        validation_result = self.validator.validate([skill])
        if validation_result.has_errors:
            return CompileResult.failed(validation_result)

        # 変換と出力
        transformed = self.transformer.transform([skill])
        self.output.write(transformed)

        return CompileResult.succeeded(transformed, validation_result)

    @classmethod
    def create(cls, config: CompilerConfig) -> CompilerEngine:
        """
        デフォルト設定でエンジンを作成

        Args:
            config: コンパイラ設定

        Returns:
            作成されたエンジン
        """
        return cls(config)
