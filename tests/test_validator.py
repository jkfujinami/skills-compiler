"""
Validator Tests - バリデータのテスト
"""

from pathlib import Path

import pytest

from skill_compiler.models.config import CompilerConfig
from skill_compiler.models.skill import SourceSkill
from skill_compiler.services.validator import ValidatorService
from skill_compiler.validators import (
    CategoryConsistencyValidator,
    CircularDependencyValidator,
    DependencyExistsValidator,
    NameDuplicateValidator,
    RequiredFieldValidator,
)


def create_skill(
    name: str,
    category: str | None = None,
    description: str = "Test",
    depends_on: list[str] | None = None,
    frontmatter_category: str | None = None,
) -> SourceSkill:
    """テスト用スキルを作成"""
    fm: dict[str, object] = {"description": description}
    if depends_on:
        fm["depends_on"] = depends_on
    if frontmatter_category:
        fm["category"] = frontmatter_category

    return SourceSkill(
        path=Path(f"/test/{category or 'root'}/{name}"),
        category=category,
        original_name=name,
        frontmatter=fm,
        body="# Test",
    )


class TestNameDuplicateValidator:
    """NameDuplicateValidatorのテスト"""

    @pytest.fixture
    def config(self) -> CompilerConfig:
        return CompilerConfig()

    def test_no_duplicates(self, config: CompilerConfig) -> None:
        """重複なし"""
        validator = NameDuplicateValidator(config)
        skills = [
            create_skill("skill-a", "tools"),
            create_skill("skill-b", "orchestrators"),
        ]
        result = validator.validate(skills)
        assert result.is_valid

    def test_duplicate_names(self, config: CompilerConfig) -> None:
        """重複あり"""
        validator = NameDuplicateValidator(config)
        # 両方とも tool-my-skill になる（toolsはtoolに単数化）
        skills = [
            create_skill("my-skill", "tools"),
            create_skill("my-skill", "tools"),  # 同じ
        ]
        result = validator.validate(skills)
        assert not result.is_valid
        assert len(result.errors) == 1
        assert "Duplicate" in result.errors[0].message


class TestRequiredFieldValidator:
    """RequiredFieldValidatorのテスト"""

    def test_all_fields_present(self) -> None:
        """必須フィールドあり"""
        validator = RequiredFieldValidator()
        skills = [create_skill("test", description="Valid description")]
        result = validator.validate(skills)
        assert not result.has_errors
        assert len(result.warnings) == 0

    def test_missing_description(self) -> None:
        """descriptionなし"""
        validator = RequiredFieldValidator()
        skill = SourceSkill(
            path=Path("/test/skill"),
            category=None,
            original_name="test",
            frontmatter={},  # descriptionなし
            body="# Test",
        )
        result = validator.validate([skill])
        assert len(result.warnings) == 1
        assert "description" in result.warnings[0].message


class TestCategoryConsistencyValidator:
    """CategoryConsistencyValidatorのテスト"""

    def test_consistent_category(self) -> None:
        """一致するカテゴリ"""
        validator = CategoryConsistencyValidator()
        skills = [create_skill("test", "tools", frontmatter_category="tools")]
        result = validator.validate(skills)
        assert len(result.warnings) == 0

    def test_inconsistent_category(self) -> None:
        """不一致カテゴリ"""
        validator = CategoryConsistencyValidator()
        skills = [create_skill("test", "tools", frontmatter_category="utilities")]
        result = validator.validate(skills)
        assert len(result.warnings) == 1
        assert "mismatch" in result.warnings[0].message


class TestDependencyExistsValidator:
    """DependencyExistsValidatorのテスト"""

    def test_existing_dependency(self) -> None:
        """存在する依存"""
        validator = DependencyExistsValidator()
        skills = [
            create_skill("base", "tools"),
            create_skill("dependent", "tools", depends_on=["base"]),
        ]
        result = validator.validate(skills)
        assert len(result.warnings) == 0

    def test_missing_dependency(self) -> None:
        """存在しない依存"""
        validator = DependencyExistsValidator()
        skills = [
            create_skill("test", "tools", depends_on=["nonexistent"]),
        ]
        result = validator.validate(skills)
        assert len(result.warnings) == 1
        assert "nonexistent" in result.warnings[0].message


class TestCircularDependencyValidator:
    """CircularDependencyValidatorのテスト"""

    def test_no_circular(self) -> None:
        """循環なし"""
        validator = CircularDependencyValidator()
        skills = [
            create_skill("a", "tools"),
            create_skill("b", "tools", depends_on=["tools/a"]),
            create_skill("c", "tools", depends_on=["tools/b"]),
        ]
        result = validator.validate(skills)
        assert result.is_valid

    def test_circular_dependency(self) -> None:
        """循環あり"""
        validator = CircularDependencyValidator()
        skills = [
            create_skill("a", "tools", depends_on=["tools/b"]),
            create_skill("b", "tools", depends_on=["tools/a"]),
        ]
        result = validator.validate(skills)
        assert not result.is_valid
        assert "Circular" in result.errors[0].message


class TestValidatorService:
    """ValidatorServiceのテスト"""

    def test_default_validators(self) -> None:
        """デフォルトバリデータの作成"""
        config = CompilerConfig()
        service = ValidatorService.create_default(config)
        assert len(service.validators) == 5

    def test_validate_all(self) -> None:
        """全バリデータの実行"""
        config = CompilerConfig()
        service = ValidatorService.create_default(config)
        skills = [create_skill("test", "tools")]
        result = service.validate(skills)
        # エラーなしで完了
        assert result.is_valid

    def test_register_validator(self) -> None:
        """バリデータの登録"""
        service = ValidatorService()
        validator = RequiredFieldValidator()
        service.register(validator)
        assert len(service.validators) == 1
