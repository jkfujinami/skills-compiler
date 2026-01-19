"""
Path Utilities - パス操作ユーティリティ

クロスプラットフォーム対応のパス操作
"""

from __future__ import annotations

from pathlib import Path


def normalize_path(path: Path | str) -> Path:
    """
    パスを正規化

    Args:
        path: 正規化するパス

    Returns:
        正規化されたパス
    """
    return Path(path).resolve()


def relative_to_safe(path: Path, base: Path) -> Path | None:
    """
    安全に相対パスを計算

    Args:
        path: 対象パス
        base: 基準パス

    Returns:
        相対パス。計算できない場合はNone
    """
    try:
        return path.relative_to(base)
    except ValueError:
        return None


def get_nesting_depth(path: Path, base: Path) -> int:
    """
    ネストの深さを計算

    Args:
        path: 対象パス
        base: 基準パス

    Returns:
        ネストの深さ（0が直下）
    """
    rel = relative_to_safe(path, base)
    if rel is None:
        return 0
    return len(rel.parts) - 1


def singularize(word: str) -> str:
    """
    単語を単数形に変換（簡易版）

    Args:
        word: 変換する単語

    Returns:
        単数形の単語
    """
    if not word:
        return word

    # 特殊ケース
    special_cases = {
        "utilities": "utility",
        "queries": "query",
        "indices": "index",
        "matrices": "matrix",
    }
    lower_word = word.lower()
    if lower_word in special_cases:
        # 元の大文字小文字を維持しつつ変換
        if word[0].isupper():
            return special_cases[lower_word].capitalize()
        return special_cases[lower_word]

    # 通常のルール
    if word.endswith("ies"):
        return word[:-3] + "y"
    if word.endswith("es"):
        return word[:-2]
    if word.endswith("s") and not word.endswith("ss"):
        return word[:-1]

    return word


def is_protected_name(name: str, protected_prefixes: list[str]) -> bool:
    """
    保護された名前かどうかをチェック

    Args:
        name: チェックする名前
        protected_prefixes: 保護プレフィックスのリスト

    Returns:
        保護されている場合True
    """
    return any(name.startswith(prefix) for prefix in protected_prefixes)


def ensure_dir(path: Path) -> None:
    """
    ディレクトリを確実に作成

    Args:
        path: 作成するディレクトリパス
    """
    path.mkdir(parents=True, exist_ok=True)
