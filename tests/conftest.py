"""
Pytest Configuration

テスト共通の設定とフィクスチャ
"""

from pathlib import Path

import pytest


@pytest.fixture
def fixtures_dir() -> Path:
    """テストフィクスチャのディレクトリパスを返す"""
    return Path(__file__).parent / "fixtures"


@pytest.fixture
def skills_src_dir(fixtures_dir: Path) -> Path:
    """テスト用skills-srcディレクトリのパスを返す"""
    return fixtures_dir / "skills-src"


@pytest.fixture
def temp_output_dir(tmp_path: Path) -> Path:
    """一時出力ディレクトリを作成して返す"""
    output_dir = tmp_path / ".agent" / "skills"
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


@pytest.fixture
def sample_skill_md() -> str:
    """サンプルのSKILL.md内容を返す"""
    return """---
description: これはサンプルスキルです
category: samples
---

# Sample Skill

これはテスト用のサンプルスキルです。

## 使い方

サンプルなので特に使い方はありません。
"""


@pytest.fixture
def sample_frontmatter() -> dict[str, str]:
    """サンプルのfrontmatterを返す"""
    return {
        "description": "これはサンプルスキルです",
        "category": "samples",
    }
