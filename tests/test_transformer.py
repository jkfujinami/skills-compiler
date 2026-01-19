"""
Transformer Service Tests - 変換サービスのテスト
"""

from pathlib import Path

from skill_compiler.models.config import CompilerConfig
from skill_compiler.models.skill import SourceSkill
from skill_compiler.services.transformer import TransformerService


def create_skill(
    name: str,
    category: str | None = None,
    description: str = "Test description",
    depends_on: list[str] | None = None,
    body: str = "# Test",
) -> SourceSkill:
    """テスト用スキルを作成"""
    fm: dict[str, object] = {"description": description}
    if depends_on:
        fm["depends_on"] = depends_on

    return SourceSkill(
        path=Path(f"/test/{category or 'root'}/{name}"),
        category=category,
        original_name=name,
        frontmatter=fm,
        body=body,
    )


class TestTransformerService:
    """TransformerServiceのテスト"""

    def test_transform_with_category(self) -> None:
        """カテゴリありスキルの変換"""
        config = CompilerConfig()
        service = TransformerService(config)

        skills = [create_skill("my-skill", "tools")]
        result = service.transform(skills)

        assert len(result) == 1
        compiled = result[0]
        # tools -> tool (単数化) + my-skill
        assert compiled.name == "tool-my-skill"

    def test_transform_without_category(self) -> None:
        """カテゴリなしスキルの変換"""
        config = CompilerConfig()
        service = TransformerService(config)

        skills = [create_skill("standalone")]
        result = service.transform(skills)

        assert len(result) == 1
        assert result[0].name == "standalone"

    def test_transform_with_custom_separator(self) -> None:
        """カスタム区切り文字"""
        config = CompilerConfig(separator="_")
        service = TransformerService(config)

        skills = [create_skill("my-skill", "tools")]
        result = service.transform(skills)

        assert result[0].name == "tool_my-skill"

    def test_transform_without_singularize(self) -> None:
        """単数形変換なし"""
        config = CompilerConfig(singularize_category=False)
        service = TransformerService(config)

        skills = [create_skill("my-skill", "tools")]
        result = service.transform(skills)

        assert result[0].name == "tools-my-skill"

    def test_transform_with_category_map(self) -> None:
        """カテゴリマッピング"""
        config = CompilerConfig(category_map={"tool": "utility"})
        service = TransformerService(config)

        skills = [create_skill("my-skill", "tools")]
        result = service.transform(skills)

        # tools -> tool -> utility (マッピング)
        assert result[0].name == "utility-my-skill"

    def test_frontmatter_update(self) -> None:
        """frontmatterの更新"""
        config = CompilerConfig()
        service = TransformerService(config)

        skills = [create_skill("my-skill", "orchestrators", description="My desc")]
        result = service.transform(skills)

        compiled = result[0]
        assert compiled.frontmatter["name"] == "orchestrator-my-skill"
        assert compiled.frontmatter["description"] == "My desc"
        assert compiled.frontmatter["_source_category"] == "orchestrators"
        assert compiled.frontmatter["_source_name"] == "my-skill"

    def test_depends_on_update(self) -> None:
        """depends_onの名前更新"""
        config = CompilerConfig()
        service = TransformerService(config)

        skills = [
            create_skill("base", "tools"),
            create_skill("dependent", "tools", depends_on=["tools/base"]),
        ]
        result = service.transform(skills)

        dependent = next(c for c in result if c.source.original_name == "dependent")
        # tools/base -> tool-base
        assert "tool-base" in dependent.frontmatter.get("depends_on", [])

    def test_to_skill_md(self) -> None:
        """SKILL.md文字列の生成"""
        config = CompilerConfig()
        service = TransformerService(config)

        skills = [create_skill("test", "tools", body="# Test Body\n\nContent")]
        result = service.transform(skills)

        skill_md = result[0].to_skill_md()
        assert skill_md.startswith("---")
        assert "name: tool-test" in skill_md
        assert "# Test Body" in skill_md

    def test_without_category_prefix(self) -> None:
        """カテゴリプレフィックスなし"""
        config = CompilerConfig(add_category_prefix=False)
        service = TransformerService(config)

        skills = [create_skill("my-skill", "tools")]
        result = service.transform(skills)

        # カテゴリプレフィックスなしなので元の名前のまま
        assert result[0].name == "my-skill"
