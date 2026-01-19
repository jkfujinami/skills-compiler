"""
Config Models - 設定モデル

コンパイラの設定を管理するデータ構造
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class CompilerConfig:
    """
    コンパイラの設定

    全てのコンパイル動作を制御するパラメータを保持
    """

    # 入出力
    source_dir: Path = field(default_factory=lambda: Path("skills-src"))
    """ソーススキルのディレクトリ"""

    output_dir: Path = field(default_factory=lambda: Path(".agent/skills"))
    """コンパイル済みスキルの出力先"""

    # ビルド設定
    clean_build: bool = True
    """出力前に出力ディレクトリをクリーンするか"""

    dry_run: bool = False
    """実際には書き込まないドライランモード"""

    # 命名規則
    separator: str = "-"
    """カテゴリとスキル名の区切り文字"""

    singularize_category: bool = True
    """カテゴリ名を単数形に変換するか (e.g., orchestrators -> orchestrator)"""

    add_category_prefix: bool = True
    """カテゴリプレフィックスを追加するか"""

    # カテゴリマッピング
    category_map: dict[str, str] = field(default_factory=dict)
    """カテゴリ名のカスタムマッピング (e.g., {'utils': 'utility'})"""

    # 保護対象
    protected_prefixes: list[str] = field(default_factory=lambda: ["_", "user-"])
    """削除から保護するプレフィックス"""

    # 詳細オプション
    verbose: bool = False
    """詳細ログを出力するか"""

    max_nesting_depth: int = 2
    """許可する最大ネスト深度（これを超えると警告）"""

    @classmethod
    def from_yaml(cls, path: Path) -> CompilerConfig:
        """
        YAMLファイルから設定を読み込む

        Args:
            path: 設定ファイルのパス

        Returns:
            読み込まれた設定

        Raises:
            FileNotFoundError: ファイルが存在しない場合
            yaml.YAMLError: YAMLパースエラーの場合
        """
        with open(path, encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if data is None:
            return cls()

        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CompilerConfig:
        """
        辞書から設定を生成

        Args:
            data: 設定辞書

        Returns:
            生成された設定
        """
        config = cls()

        if "source_dir" in data:
            config.source_dir = Path(data["source_dir"])
        if "output_dir" in data:
            config.output_dir = Path(data["output_dir"])
        if "clean_build" in data:
            config.clean_build = bool(data["clean_build"])
        if "dry_run" in data:
            config.dry_run = bool(data["dry_run"])
        if "separator" in data:
            config.separator = str(data["separator"])
        if "singularize_category" in data:
            config.singularize_category = bool(data["singularize_category"])
        if "add_category_prefix" in data:
            config.add_category_prefix = bool(data["add_category_prefix"])
        if "category_map" in data:
            config.category_map = dict(data["category_map"])
        if "protected_prefixes" in data:
            config.protected_prefixes = list(data["protected_prefixes"])
        if "verbose" in data:
            config.verbose = bool(data["verbose"])
        if "max_nesting_depth" in data:
            config.max_nesting_depth = int(data["max_nesting_depth"])

        return config

    def to_dict(self) -> dict[str, Any]:
        """
        設定を辞書に変換

        Returns:
            設定辞書
        """
        return {
            "source_dir": str(self.source_dir),
            "output_dir": str(self.output_dir),
            "clean_build": self.clean_build,
            "dry_run": self.dry_run,
            "separator": self.separator,
            "singularize_category": self.singularize_category,
            "add_category_prefix": self.add_category_prefix,
            "category_map": self.category_map,
            "protected_prefixes": self.protected_prefixes,
            "verbose": self.verbose,
            "max_nesting_depth": self.max_nesting_depth,
        }
