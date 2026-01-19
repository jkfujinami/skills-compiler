"""
CLI Tests - CLIコマンドのテスト
"""

from click.testing import CliRunner

from skill_compiler.cli.commands import cli


def test_cli_version() -> None:
    """バージョン表示のテスト"""
    runner = CliRunner()
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output


def test_cli_help() -> None:
    """ヘルプ表示のテスト"""
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Antigravity Skills Compiler" in result.output


def test_compile_help() -> None:
    """compileコマンドのヘルプテスト"""
    runner = CliRunner()
    result = runner.invoke(cli, ["compile", "--help"])
    assert result.exit_code == 0
    assert "ソーススキルをコンパイル" in result.output


def test_validate_help() -> None:
    """validateコマンドのヘルプテスト"""
    runner = CliRunner()
    result = runner.invoke(cli, ["validate", "--help"])
    assert result.exit_code == 0
    assert "検証のみ実行" in result.output


def test_graph_help() -> None:
    """graphコマンドのヘルプテスト"""
    runner = CliRunner()
    result = runner.invoke(cli, ["graph", "--help"])
    assert result.exit_code == 0
    assert "依存関係グラフ" in result.output


def test_init_help() -> None:
    """initコマンドのヘルプテスト"""
    runner = CliRunner()
    result = runner.invoke(cli, ["init", "--help"])
    assert result.exit_code == 0
    assert "雛形を生成" in result.output


def test_clean_help() -> None:
    """cleanコマンドのヘルプテスト"""
    runner = CliRunner()
    result = runner.invoke(cli, ["clean", "--help"])
    assert result.exit_code == 0
    assert "削除" in result.output
