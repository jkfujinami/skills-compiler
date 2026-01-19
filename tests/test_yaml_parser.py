"""
YAML Parser Tests - YAMLパーサーのテスト
"""


import pytest

from skill_compiler.utils import (
    YamlParseError,
    generate_skill_md,
    parse_skill_md,
)


class TestParseSkillMd:
    """parse_skill_md関数のテスト"""

    def test_parse_with_frontmatter(self) -> None:
        """frontmatter付きのパース"""
        content = """---
description: Test skill
category: tools
---

# My Skill

This is the body.
"""
        result = parse_skill_md(content)
        assert result.frontmatter["description"] == "Test skill"
        assert result.frontmatter["category"] == "tools"
        assert "# My Skill" in result.body

    def test_parse_without_frontmatter(self) -> None:
        """frontmatterなしのパース"""
        content = """# Just a Title

Some content.
"""
        result = parse_skill_md(content)
        assert result.frontmatter == {}
        assert "# Just a Title" in result.body

    def test_parse_empty_content(self) -> None:
        """空コンテンツのパース"""
        result = parse_skill_md("")
        assert result.frontmatter == {}
        assert result.body == ""

    def test_parse_empty_frontmatter(self) -> None:
        """空のfrontmatterのパース"""
        content = """---
---

# Title
"""
        result = parse_skill_md(content)
        assert result.frontmatter == {}

    def test_invalid_frontmatter(self) -> None:
        """無効なfrontmatterでエラー"""
        content = """---
invalid: yaml: here
---

# Title
"""
        with pytest.raises(YamlParseError):
            parse_skill_md(content)

    def test_non_dict_frontmatter(self) -> None:
        """辞書でないfrontmatterでエラー"""
        content = """---
- list
- item
---

# Title
"""
        with pytest.raises(YamlParseError) as exc_info:
            parse_skill_md(content)
        assert "must be a mapping" in str(exc_info.value)


class TestGenerateSkillMd:
    """generate_skill_md関数のテスト"""

    def test_generate_with_frontmatter(self) -> None:
        """frontmatter付きの生成"""
        frontmatter = {"description": "Test", "category": "tools"}
        body = "# My Skill\n\nContent here."
        result = generate_skill_md(frontmatter, body)

        assert result.startswith("---\n")
        assert "description: Test" in result
        assert "# My Skill" in result

    def test_generate_without_frontmatter(self) -> None:
        """frontmatterなしの生成"""
        body = "# Just Content"
        result = generate_skill_md({}, body)
        assert result == body

    def test_roundtrip(self) -> None:
        """パースと生成の往復"""
        original = """---
description: Round trip test
---

# Test Skill

Body content.
"""
        parsed = parse_skill_md(original)
        regenerated = generate_skill_md(parsed.frontmatter, parsed.body)
        reparsed = parse_skill_md(regenerated)

        assert reparsed.frontmatter == parsed.frontmatter
        assert reparsed.body.strip() == parsed.body.strip()
