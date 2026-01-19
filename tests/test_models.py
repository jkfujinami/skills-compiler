"""
Model Tests - データモデルのテスト
"""

from pathlib import Path

from skill_compiler.models import (
    CompiledSkill,
    CompilerConfig,
    CompileResult,
    Severity,
    SourceSkill,
    ValidationIssue,
    ValidationResult,
)


class TestSourceSkill:
    """SourceSkillモデルのテスト"""

    def test_description_property(self) -> None:
        """descriptionプロパティのテスト"""
        skill = SourceSkill(
            path=Path("/test/skill"),
            category="tools",
            original_name="my-tool",
            frontmatter={"description": "Test description"},
            body="# Test",
        )
        assert skill.description == "Test description"

    def test_description_empty(self) -> None:
        """descriptionがない場合のテスト"""
        skill = SourceSkill(
            path=Path("/test/skill"),
            category="tools",
            original_name="my-tool",
            frontmatter={},
            body="# Test",
        )
        assert skill.description == ""

    def test_depends_on_property(self) -> None:
        """depends_onプロパティのテスト"""
        skill = SourceSkill(
            path=Path("/test/skill"),
            category="tools",
            original_name="my-tool",
            frontmatter={"depends_on": ["other-skill", "another-skill"]},
            body="# Test",
        )
        assert skill.depends_on == ["other-skill", "another-skill"]

    def test_full_source_name_with_category(self) -> None:
        """カテゴリありのfull_source_nameテスト"""
        skill = SourceSkill(
            path=Path("/test/skill"),
            category="tools",
            original_name="my-tool",
            frontmatter={},
            body="# Test",
        )
        assert skill.full_source_name == "tools/my-tool"

    def test_full_source_name_without_category(self) -> None:
        """カテゴリなしのfull_source_nameテスト"""
        skill = SourceSkill(
            path=Path("/test/skill"),
            category=None,
            original_name="my-tool",
            frontmatter={},
            body="# Test",
        )
        assert skill.full_source_name == "my-tool"


class TestCompiledSkill:
    """CompiledSkillモデルのテスト"""

    def test_to_skill_md(self) -> None:
        """SKILL.md生成のテスト"""
        source = SourceSkill(
            path=Path("/test/skill"),
            category="tools",
            original_name="my-tool",
            frontmatter={},
            body="Original body",
        )
        compiled = CompiledSkill(
            name="tool-my-tool",
            frontmatter={"description": "A tool", "name": "tool-my-tool"},
            body="# My Tool\n\nThis is the body.",
            source=source,
        )

        result = compiled.to_skill_md()
        assert "---" in result
        assert "description: A tool" in result
        assert "# My Tool" in result


class TestCompilerConfig:
    """CompilerConfigモデルのテスト"""

    def test_default_values(self) -> None:
        """デフォルト値のテスト"""
        config = CompilerConfig()
        assert config.source_dir == Path("skills-src")
        assert config.output_dir == Path(".agent/skills")
        assert config.clean_build is True
        assert config.separator == "-"
        assert config.singularize_category is True

    def test_from_dict(self) -> None:
        """辞書からの生成テスト"""
        data = {
            "source_dir": "custom-src",
            "output_dir": "custom-output",
            "clean_build": False,
            "separator": "_",
        }
        config = CompilerConfig.from_dict(data)
        assert config.source_dir == Path("custom-src")
        assert config.output_dir == Path("custom-output")
        assert config.clean_build is False
        assert config.separator == "_"

    def test_to_dict(self) -> None:
        """辞書への変換テスト"""
        config = CompilerConfig()
        data = config.to_dict()
        assert data["source_dir"] == "skills-src"
        assert data["output_dir"] == ".agent/skills"


class TestValidationResult:
    """ValidationResultモデルのテスト"""

    def test_empty_result(self) -> None:
        """空の結果テスト"""
        result = ValidationResult()
        assert result.is_valid
        assert not result.has_errors
        assert len(result.errors) == 0
        assert len(result.warnings) == 0

    def test_add_error(self) -> None:
        """エラー追加テスト"""
        result = ValidationResult()
        result.add_error("Test error", skill_name="test-skill")
        assert not result.is_valid
        assert result.has_errors
        assert len(result.errors) == 1
        assert result.errors[0].message == "Test error"

    def test_add_warning(self) -> None:
        """警告追加テスト"""
        result = ValidationResult()
        result.add_warning("Test warning")
        assert result.is_valid  # 警告ではvalidは維持
        assert not result.has_errors
        assert len(result.warnings) == 1

    def test_merge(self) -> None:
        """マージテスト"""
        result1 = ValidationResult()
        result1.add_error("Error 1")

        result2 = ValidationResult()
        result2.add_warning("Warning 1")

        result1.merge(result2)
        assert len(result1.issues) == 2


class TestValidationIssue:
    """ValidationIssueモデルのテスト"""

    def test_str_format(self) -> None:
        """文字列フォーマットのテスト"""
        issue = ValidationIssue(
            severity=Severity.ERROR,
            message="Something went wrong",
            skill_name="my-skill",
            file_path="SKILL.md",
            line_number=10,
        )
        result = str(issue)
        assert "[my-skill]" in result
        assert "(SKILL.md:10)" in result
        assert "Something went wrong" in result


class TestCompileResult:
    """CompileResultモデルのテスト"""

    def test_succeeded(self) -> None:
        """成功結果テスト"""
        source = SourceSkill(
            path=Path("/test"),
            category="test",
            original_name="test",
            frontmatter={},
            body="",
        )
        skills = [
            CompiledSkill(name="test", frontmatter={}, body="", source=source)
        ]
        result = CompileResult.succeeded(skills)
        assert result.success
        assert result.compiled_count == 1

    def test_failed(self) -> None:
        """失敗結果テスト"""
        validation = ValidationResult()
        validation.add_error("Failed")
        result = CompileResult.failed(validation)
        assert not result.success
        assert result.error_count == 1
