"""
Dependency Validator - 依存関係バリデータ

依存スキルの存在と循環依存をチェック
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from skill_compiler.models.result import ValidationResult
from skill_compiler.validators.base import SkillValidator

if TYPE_CHECKING:
    from skill_compiler.models.skill import SourceSkill


class DependencyExistsValidator(SkillValidator):
    """
    依存存在バリデータ

    depends_on で参照されているスキルが存在するかチェック
    """

    @property
    def rule_id(self) -> str:
        return "DEP001"

    @property
    def name(self) -> str:
        return "Dependency Exists Validator"

    def validate(self, skills: list[SourceSkill]) -> ValidationResult:
        result = ValidationResult()

        # 全スキル名を収集（複数の形式で）
        all_names: set[str] = set()
        for skill in skills:
            # オリジナル名
            all_names.add(skill.original_name)
            # フルソース名
            all_names.add(skill.full_source_name)
            # コンパイル後の想定名（単純化版）
            if skill.category:
                # orchestrators/learn-your-way -> orchestrator-learn-your-way
                singular = skill.category.rstrip("s")
                all_names.add(f"{singular}-{skill.original_name}")

        # 依存関係をチェック
        for skill in skills:
            for dep in skill.depends_on:
                if dep not in all_names:
                    result.add_warning(
                        f"Dependency '{dep}' does not exist",
                        skill_name=skill.full_source_name,
                        file_path=str(skill.path / "SKILL.md"),
                        rule_id=self.rule_id,
                    )

        return result


class CircularDependencyValidator(SkillValidator):
    """
    循環依存バリデータ

    依存グラフに循環がないかチェック
    """

    @property
    def rule_id(self) -> str:
        return "DEP002"

    @property
    def name(self) -> str:
        return "Circular Dependency Validator"

    def validate(self, skills: list[SourceSkill]) -> ValidationResult:
        result = ValidationResult()

        # 依存グラフを構築
        graph: dict[str, list[str]] = {}
        for skill in skills:
            graph[skill.full_source_name] = skill.depends_on

        # DFSで循環検出
        visited: set[str] = set()
        rec_stack: set[str] = set()

        def dfs(node: str, path: list[str]) -> list[str] | None:
            if node in rec_stack:
                # 循環を検出
                cycle_start = path.index(node)
                return [*path[cycle_start:], node]

            if node in visited:
                return None

            visited.add(node)
            rec_stack.add(node)
            path.append(node)

            for dep in graph.get(node, []):
                cycle = dfs(dep, path)
                if cycle:
                    return cycle

            path.pop()
            rec_stack.remove(node)
            return None

        # 全ノードからDFS
        for node in graph:
            if node not in visited:
                cycle = dfs(node, [])
                if cycle:
                    result.add_error(
                        f"Circular dependency detected: {' -> '.join(cycle)}",
                        rule_id=self.rule_id,
                    )
                    break  # 最初の循環のみ報告

        return result
