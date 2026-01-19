"""
Output Service Tests - 出力サービスのテスト
"""

from pathlib import Path

from skill_compiler.models.config import CompilerConfig
from skill_compiler.models.skill import CompiledSkill, SourceSkill
from skill_compiler.services.output import OutputService


def create_source_skill(name: str, category: str | None = None) -> SourceSkill:
    """テスト用ソーススキルを作成"""
    return SourceSkill(
        path=Path(f"/test/{category or 'root'}/{name}"),
        category=category,
        original_name=name,
        frontmatter={"description": "Test"},
        body="# Test",
        resources=[],
    )


def create_compiled_skill(name: str, source: SourceSkill) -> CompiledSkill:
    """テスト用コンパイル済みスキルを作成"""
    return CompiledSkill(
        name=name,
        frontmatter={"name": name, "description": "Test"},
        body="# Test Body",
        source=source,
    )


class TestOutputService:
    """OutputServiceのテスト"""

    def test_write_single_skill(self, tmp_path: Path) -> None:
        """単一スキルの出力"""
        config = CompilerConfig(output_dir=tmp_path / "output")
        service = OutputService(config)

        source = create_source_skill("my-skill", "tools")
        compiled = create_compiled_skill("tool-my-skill", source)

        paths = service.write([compiled])

        assert len(paths) == 1
        skill_dir = paths[0]
        assert skill_dir.exists()
        assert (skill_dir / "SKILL.md").exists()

        content = (skill_dir / "SKILL.md").read_text()
        assert "name: tool-my-skill" in content

    def test_write_multiple_skills(self, tmp_path: Path) -> None:
        """複数スキルの出力"""
        config = CompilerConfig(output_dir=tmp_path / "output")
        service = OutputService(config)

        skills = [
            create_compiled_skill("skill-a", create_source_skill("a")),
            create_compiled_skill("skill-b", create_source_skill("b")),
        ]

        paths = service.write(skills)

        assert len(paths) == 2
        assert all(p.exists() for p in paths)

    def test_clean_build(self, tmp_path: Path) -> None:
        """クリーンビルド"""
        output_dir = tmp_path / "output"
        output_dir.mkdir()
        (output_dir / "old-skill").mkdir()
        (output_dir / "old-skill" / "SKILL.md").write_text("old")

        config = CompilerConfig(output_dir=output_dir, clean_build=True)
        service = OutputService(config)

        source = create_source_skill("new-skill")
        compiled = create_compiled_skill("new-skill", source)

        service.write([compiled])

        # 古いスキルは削除される
        assert not (output_dir / "old-skill").exists()
        # 新しいスキルは作成される
        assert (output_dir / "new-skill").exists()

    def test_protected_prefixes(self, tmp_path: Path) -> None:
        """保護プレフィックスの除外"""
        output_dir = tmp_path / "output"
        output_dir.mkdir()
        (output_dir / "_config.yaml").write_text("config")
        (output_dir / "user-custom").mkdir()

        config = CompilerConfig(output_dir=output_dir, clean_build=True)
        service = OutputService(config)

        source = create_source_skill("new-skill")
        compiled = create_compiled_skill("new-skill", source)

        service.write([compiled])

        # 保護対象は残る
        assert (output_dir / "_config.yaml").exists()
        assert (output_dir / "user-custom").exists()

    def test_dry_run(self, tmp_path: Path) -> None:
        """ドライランモード"""
        output_dir = tmp_path / "output"

        config = CompilerConfig(output_dir=output_dir, dry_run=True)
        service = OutputService(config)

        source = create_source_skill("my-skill")
        compiled = create_compiled_skill("my-skill", source)

        paths = service.write([compiled])

        # パスは返されるが、実際には作成されない
        assert len(paths) == 1
        assert not output_dir.exists()
