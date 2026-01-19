"""
Output Service - 出力サービス

コンパイル済みスキルをファイルシステムに出力
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import TYPE_CHECKING

from skill_compiler.utils.path_utils import ensure_dir, is_protected_name

if TYPE_CHECKING:
    from skill_compiler.models.config import CompilerConfig
    from skill_compiler.models.skill import CompiledSkill, SourceSkill


class OutputError(Exception):
    """出力エラー"""


class OutputService:
    """
    出力サービス

    コンパイル済みスキルをファイルシステムに出力する
    """

    def __init__(self, config: CompilerConfig) -> None:
        """
        Args:
            config: コンパイラ設定
        """
        self.config = config
        self.output_dir = config.output_dir

    def write(self, skills: list[CompiledSkill]) -> list[Path]:
        """
        スキルを出力

        Args:
            skills: 出力するスキルリスト

        Returns:
            出力されたディレクトリのリスト
        """
        output_paths: list[Path] = []

        # クリーンビルド
        if self.config.clean_build and not self.config.dry_run:
            self._clean_output_dir()

        # 出力ディレクトリを確保
        if not self.config.dry_run:
            ensure_dir(self.output_dir)

        # 各スキルを出力
        for skill in skills:
            path = self._write_skill(skill)
            output_paths.append(path)

        return output_paths

    def _clean_output_dir(self) -> None:
        """
        出力ディレクトリをクリーン

        保護対象のディレクトリは除外
        """
        if not self.output_dir.exists():
            return

        for item in self.output_dir.iterdir():
            # 保護対象はスキップ
            if is_protected_name(item.name, self.config.protected_prefixes):
                continue

            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()

    def _write_skill(self, skill: CompiledSkill) -> Path:
        """
        単一スキルを出力

        Args:
            skill: 出力するスキル

        Returns:
            出力されたディレクトリパス
        """
        skill_dir = self.output_dir / skill.name

        if self.config.dry_run:
            # ドライランでは実際に書き込まない
            return skill_dir

        # スキルディレクトリを作成
        ensure_dir(skill_dir)

        # SKILL.md を出力
        skill_md_path = skill_dir / "SKILL.md"
        skill_md_path.write_text(skill.to_skill_md(), encoding="utf-8")

        # リソースをコピー
        self._copy_resources(skill_dir, skill.source)

        return skill_dir

    def _copy_resources(self, skill_dir: Path, source: SourceSkill) -> None:
        """
        リソースディレクトリをコピー

        Args:
            skill_dir: 出力先スキルディレクトリ
            source: ソーススキル
        """
        for resource_dir in source.resources:
            if not resource_dir.exists():
                continue

            dest_dir = skill_dir / resource_dir.name
            if dest_dir.exists():
                shutil.rmtree(dest_dir)

            shutil.copytree(resource_dir, dest_dir)

    def write_single(self, skill: CompiledSkill) -> Path:
        """
        単一スキルを出力

        Args:
            skill: 出力するスキル

        Returns:
            出力されたディレクトリパス
        """
        if not self.config.dry_run:
            ensure_dir(self.output_dir)

        return self._write_skill(skill)
