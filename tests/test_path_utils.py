"""
Path Utils Tests - パスユーティリティのテスト
"""

from pathlib import Path

from skill_compiler.utils import (
    get_nesting_depth,
    is_protected_name,
    singularize,
)


class TestSingularize:
    """singularize関数のテスト"""

    def test_regular_plural(self) -> None:
        """通常の複数形"""
        assert singularize("tools") == "tool"
        assert singularize("skills") == "skill"

    def test_es_ending(self) -> None:
        """esで終わる複数形"""
        assert singularize("processes") == "process"

    def test_ies_ending(self) -> None:
        """iesで終わる複数形"""
        assert singularize("utilities") == "utility"
        assert singularize("queries") == "query"

    def test_special_cases(self) -> None:
        """特殊ケース"""
        assert singularize("indices") == "index"
        assert singularize("matrices") == "matrix"

    def test_already_singular(self) -> None:
        """既に単数形"""
        assert singularize("tool") == "tool"

    def test_ss_ending_unchanged(self) -> None:
        """ssで終わる単語は変更しない"""
        assert singularize("class") == "class"

    def test_empty_string(self) -> None:
        """空文字列"""
        assert singularize("") == ""


class TestGetNestingDepth:
    """get_nesting_depth関数のテスト"""

    def test_direct_child(self) -> None:
        """直下のファイル"""
        base = Path("/base")
        path = Path("/base/file")
        assert get_nesting_depth(path, base) == 0

    def test_one_level(self) -> None:
        """1階層ネスト"""
        base = Path("/base")
        path = Path("/base/subdir/file")
        assert get_nesting_depth(path, base) == 1

    def test_two_levels(self) -> None:
        """2階層ネスト"""
        base = Path("/base")
        path = Path("/base/a/b/file")
        assert get_nesting_depth(path, base) == 2


class TestIsProtectedName:
    """is_protected_name関数のテスト"""

    def test_underscore_prefix(self) -> None:
        """_で始まる名前"""
        assert is_protected_name("_config", ["_", "user-"])
        assert is_protected_name("_internal", ["_", "user-"])

    def test_user_prefix(self) -> None:
        """user-で始まる名前"""
        assert is_protected_name("user-custom", ["_", "user-"])

    def test_not_protected(self) -> None:
        """保護されていない名前"""
        assert not is_protected_name("my-skill", ["_", "user-"])
        assert not is_protected_name("tool-helper", ["_", "user-"])
