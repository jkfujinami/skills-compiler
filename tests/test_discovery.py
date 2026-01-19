"""
Discovery Service Tests - スキル検出サービスのテスト
"""

from pathlib import Path

import pytest

from skill_compiler.models.config import CompilerConfig
from skill_compiler.services.discovery import DiscoveryError, DiscoveryService


class TestDiscoveryService:
    """DiscoveryServiceのテスト"""

    @pytest.fixture
    def config(self, fixtures_dir: Path) -> CompilerConfig:
        """テスト用設定"""
        return CompilerConfig(
            source_dir=fixtures_dir / "skills-src",
            verbose=True,
        )

    @pytest.fixture
    def service(self, config: CompilerConfig) -> DiscoveryService:
        """テスト用サービス"""
        return DiscoveryService(config)

    def test_discover_all_skills(self, service: DiscoveryService) -> None:
        """全スキルの検出"""
        skills = service.discover()

        # 除外スキル以外を検出
        skill_names = {s.original_name for s in skills}
        assert "learn-your-way" in skill_names
        assert "code-reviewer" in skill_names
        assert "my-standalone-skill" in skill_names

        # 除外スキルは検出されない
        assert "hidden-skill" not in skill_names

    def test_discover_with_category(self, service: DiscoveryService) -> None:
        """カテゴリ付きスキルの検出"""
        skills = service.discover()

        # orchestrators カテゴリ
        learn_skill = next(s for s in skills if s.original_name == "learn-your-way")
        assert learn_skill.category == "orchestrators"
        assert learn_skill.full_source_name == "orchestrators/learn-your-way"

        # tools カテゴリ
        review_skill = next(s for s in skills if s.original_name == "code-reviewer")
        assert review_skill.category == "tools"

    def test_discover_without_category(self, service: DiscoveryService) -> None:
        """カテゴリなしスキルの検出"""
        skills = service.discover()

        standalone = next(s for s in skills if s.original_name == "my-standalone-skill")
        assert standalone.category is None
        assert standalone.full_source_name == "my-standalone-skill"

    def test_frontmatter_parsing(self, service: DiscoveryService) -> None:
        """フロントマターのパース"""
        skills = service.discover()

        learn_skill = next(s for s in skills if s.original_name == "learn-your-way")
        assert learn_skill.description == "Learn your way through codebase exploration"

        review_skill = next(s for s in skills if s.original_name == "code-reviewer")
        assert "orchestrator-learn-your-way" in review_skill.depends_on

    def test_body_parsing(self, service: DiscoveryService) -> None:
        """本文のパース"""
        skills = service.discover()

        learn_skill = next(s for s in skills if s.original_name == "learn-your-way")
        assert "# Learn Your Way" in learn_skill.body

    def test_exclude_underscore_directories(self, service: DiscoveryService) -> None:
        """_ で始まるディレクトリの除外"""
        skills = service.discover()

        # _internal/ 以下のスキルは除外される
        for skill in skills:
            assert not skill.original_name.startswith("hidden")

    def test_nonexistent_source_dir(self, fixtures_dir: Path) -> None:
        """存在しないソースディレクトリ"""
        config = CompilerConfig(source_dir=fixtures_dir / "nonexistent")
        service = DiscoveryService(config)

        with pytest.raises(DiscoveryError) as exc_info:
            service.discover()
        assert "not found" in str(exc_info.value)

    def test_discover_single(self, service: DiscoveryService, fixtures_dir: Path) -> None:
        """単一スキルの検出"""
        skill_path = fixtures_dir / "skills-src" / "orchestrators" / "learn-your-way"
        skill = service.discover_single(skill_path)

        assert skill.original_name == "learn-your-way"
        assert skill.category == "orchestrators"
