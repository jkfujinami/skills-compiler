"""
Discovery Service - スキル検出サービス

skills-src/ を探索してスキルを検出する
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from skill_compiler.models.skill import SourceSkill
from skill_compiler.utils.path_utils import get_nesting_depth
from skill_compiler.utils.yaml_parser import YamlParseError, parse_skill_md_file

if TYPE_CHECKING:
    from skill_compiler.models.config import CompilerConfig


class DiscoveryError(Exception):
    """スキル検出エラー"""


class DiscoveryService:
    """
    スキル検出サービス

    skills-src/ を探索してスキルを検出する
    """

    def __init__(self, config: CompilerConfig) -> None:
        """
        Args:
            config: コンパイラ設定
        """
        self.config = config
        self.source_dir = config.source_dir

    def discover(self) -> list[SourceSkill]:
        """
        全てのスキルを検出

        Returns:
            検出されたスキルのリスト

        Raises:
            DiscoveryError: 検出中にエラーが発生した場合
        """
        if not self.source_dir.exists():
            raise DiscoveryError(f"Source directory not found: {self.source_dir}")

        if not self.source_dir.is_dir():
            raise DiscoveryError(f"Source path is not a directory: {self.source_dir}")

        skills: list[SourceSkill] = []
        errors: list[str] = []

        # SKILL.md を含む全てのディレクトリを探索
        for skill_md_path in self.source_dir.rglob("SKILL.md"):
            skill_dir = skill_md_path.parent

            # 除外パターンをチェック
            if self._should_exclude(skill_dir):
                continue

            try:
                skill = self._parse_skill(skill_dir, skill_md_path)
                skills.append(skill)
            except (YamlParseError, OSError) as e:
                errors.append(f"{skill_dir}: {e}")

        if errors and not skills:
            raise DiscoveryError("Failed to discover skills:\n" + "\n".join(errors))

        return skills

    def _should_exclude(self, skill_dir: Path) -> bool:
        """
        除外対象かどうかをチェック

        Args:
            skill_dir: スキルディレクトリ

        Returns:
            除外する場合True
        """
        # ディレクトリ名が _ で始まる場合は除外
        for part in skill_dir.relative_to(self.source_dir).parts:
            if part.startswith("_"):
                return True
        return False

    def _parse_skill(self, skill_dir: Path, skill_md_path: Path) -> SourceSkill:
        """
        スキルをパース

        Args:
            skill_dir: スキルディレクトリ
            skill_md_path: SKILL.mdのパス

        Returns:
            パースされたSourceSkill
        """
        # SKILL.mdをパース
        parsed = parse_skill_md_file(skill_md_path)

        # ディレクトリ構造からカテゴリとスキル名を抽出
        rel_path = skill_dir.relative_to(self.source_dir)
        parts = rel_path.parts

        if len(parts) == 1:
            # skills-src/skill-name/ (カテゴリなし)
            category = None
            original_name = parts[0]
        elif len(parts) == 2:
            # skills-src/category/skill-name/ (標準構造)
            category = parts[0]
            original_name = parts[1]
        else:
            # skills-src/a/b/c/skill-name/ (深いネスト)
            # 最初のディレクトリをカテゴリ、最後をスキル名として扱う
            category = parts[0]
            original_name = parts[-1]

        # 付随リソースを検出
        resources = self._find_resources(skill_dir)

        # ネスト深度の警告チェック
        depth = get_nesting_depth(skill_dir, self.source_dir)
        if depth > self.config.max_nesting_depth and self.config.verbose:
            # 警告は発生するがスキルは処理を続行
            pass

        return SourceSkill(
            path=skill_dir,
            category=category,
            original_name=original_name,
            frontmatter=parsed.frontmatter,
            body=parsed.body,
            resources=resources,
        )

    def _find_resources(self, skill_dir: Path) -> list[Path]:
        """
        付随リソースを検出

        Args:
            skill_dir: スキルディレクトリ

        Returns:
            リソースディレクトリのリスト
        """
        resource_names = ["scripts", "examples", "resources", "templates"]
        resources: list[Path] = []

        for name in resource_names:
            resource_path = skill_dir / name
            if resource_path.is_dir():
                resources.append(resource_path)

        return resources

    def discover_single(self, skill_path: Path) -> SourceSkill:
        """
        単一のスキルを検出

        Args:
            skill_path: スキルディレクトリのパス

        Returns:
            検出されたスキル

        Raises:
            DiscoveryError: スキルが見つからない場合
        """
        skill_md_path = skill_path / "SKILL.md"
        if not skill_md_path.exists():
            raise DiscoveryError(f"SKILL.md not found in {skill_path}")

        return self._parse_skill(skill_path, skill_md_path)
