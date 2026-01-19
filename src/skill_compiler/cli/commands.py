"""
CLI Commands - コマンドラインインターフェース

Click ベースのCLI実装
"""

from __future__ import annotations

from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.tree import Tree

from skill_compiler.core.engine import CompilerEngine
from skill_compiler.models.config import CompilerConfig

console = Console()


def load_config(config_path: str | None, source: str, output: str) -> CompilerConfig:
    """設定を読み込み"""
    config = CompilerConfig()

    # 設定ファイルがあれば読み込み
    if config_path:
        config_file = Path(config_path)
        if config_file.exists():
            config = CompilerConfig.from_yaml(config_file)

    # コマンドライン引数で上書き
    config.source_dir = Path(source)
    config.output_dir = Path(output)

    return config


@click.group()
@click.version_option(version="0.1.0", prog_name="skill-compiler")
@click.option("--verbose", "-v", is_flag=True, help="詳細ログを出力")
@click.pass_context
def cli(ctx: click.Context, verbose: bool) -> None:
    """
    Antigravity Skills Compiler

    ネストされたスキル構造をフラットな形式にコンパイルするツール
    """
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose


@cli.command()
@click.option(
    "--source",
    "-s",
    type=click.Path(exists=True),
    default="skills-src",
    help="ソースディレクトリ",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(),
    default=".agent/skills",
    help="出力ディレクトリ",
)
@click.option("--config", "-c", type=click.Path(), default=None, help="設定ファイル")
@click.option("--dry-run", is_flag=True, help="実際には出力せず、結果のみ表示")
@click.option("--only", type=str, default=None, help="特定のスキルのみ処理")
@click.pass_context
def compile(
    ctx: click.Context,
    source: str,
    output: str,
    config: str | None,
    dry_run: bool,
    only: str | None,
) -> None:
    """ソーススキルをコンパイル"""
    verbose = ctx.obj.get("verbose", False)

    console.print(Panel("[bold blue]Skill Compiler[/bold blue]", expand=False))

    # 設定を読み込み
    compiler_config = load_config(config, source, output)
    compiler_config.dry_run = dry_run
    compiler_config.verbose = verbose

    if verbose:
        console.print(f"  Source: {compiler_config.source_dir}")
        console.print(f"  Output: {compiler_config.output_dir}")
        if dry_run:
            console.print("  [yellow]Dry run mode[/yellow]")

    # コンパイル実行
    engine = CompilerEngine.create(compiler_config)
    result = engine.compile(only=only)

    # 結果を表示
    if result.success:
        console.print(f"\n[bold green]✓ Compiled {result.compiled_count} skills[/bold green]")

        if verbose and result.skills:
            tree = Tree("[bold]Compiled Skills[/bold]")
            for skill in result.skills:
                tree.add(f"[cyan]{skill.name}[/cyan] ← {skill.source.full_source_name}")
            console.print(tree)

        if result.warning_count > 0:
            console.print(f"[yellow]⚠ {result.warning_count} warnings[/yellow]")
            for warning in result.validation.warnings:
                console.print(f"  [dim]{warning}[/dim]")
    else:
        console.print("\n[bold red]✗ Compilation failed[/bold red]")
        for error in result.validation.errors:
            console.print(f"  [red]• {error}[/red]")
        raise SystemExit(1)


@cli.command()
@click.option(
    "--source",
    "-s",
    type=click.Path(exists=True),
    default="skills-src",
    help="ソースディレクトリ",
)
@click.option("--config", "-c", type=click.Path(), default=None, help="設定ファイル")
@click.pass_context
def validate(ctx: click.Context, source: str, config: str | None) -> None:
    """ソーススキルの検証のみ実行"""
    console.print(Panel("[bold blue]Skill Validator[/bold blue]", expand=False))

    # 設定を読み込み
    compiler_config = load_config(config, source, ".agent/skills")

    # バリデーション実行
    engine = CompilerEngine.create(compiler_config)
    result = engine.validate_only()

    # 結果を表示
    if result.is_valid:
        console.print("\n[bold green]✓ All validations passed[/bold green]")
        if result.warnings:
            console.print(f"[yellow]⚠ {len(result.warnings)} warnings[/yellow]")
            for warning in result.warnings:
                console.print(f"  [dim]{warning}[/dim]")
    else:
        console.print("\n[bold red]✗ Validation failed[/bold red]")
        for error in result.errors:
            console.print(f"  [red]• {error}[/red]")
        raise SystemExit(1)


@cli.command()
@click.option(
    "--source",
    "-s",
    type=click.Path(exists=True),
    default="skills-src",
    help="ソースディレクトリ",
)
@click.option("--format", "-f", type=click.Choice(["mermaid", "dot"]), default="mermaid")
@click.pass_context
def graph(ctx: click.Context, source: str, format: str) -> None:
    """依存関係グラフを生成"""
    from skill_compiler.services.discovery import DiscoveryService

    console.print(Panel("[bold blue]Dependency Graph[/bold blue]", expand=False))

    compiler_config = CompilerConfig(source_dir=Path(source))
    discovery = DiscoveryService(compiler_config)

    try:
        skills = discovery.discover()
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise SystemExit(1) from None

    if format == "mermaid":
        console.print("\n```mermaid")
        console.print("graph TD")
        for skill in skills:
            node_id = skill.full_source_name.replace("/", "_").replace("-", "_")
            console.print(f"    {node_id}[{skill.full_source_name}]")
            for dep in skill.depends_on:
                dep_id = dep.replace("/", "_").replace("-", "_")
                console.print(f"    {node_id} --> {dep_id}")
        console.print("```")
    else:
        console.print("\ndigraph skills {")
        for skill in skills:
            node_id = skill.full_source_name.replace("/", "_").replace("-", "_")
            console.print(f'    "{node_id}" [label="{skill.full_source_name}"];')
            for dep in skill.depends_on:
                dep_id = dep.replace("/", "_").replace("-", "_")
                console.print(f'    "{node_id}" -> "{dep_id}";')
        console.print("}")


@cli.command()
@click.argument("skill_name")
@click.option("--category", "-c", type=str, default=None, help="カテゴリ名")
@click.option(
    "--source",
    "-s",
    type=click.Path(),
    default="skills-src",
    help="ソースディレクトリ",
)
@click.pass_context
def init(ctx: click.Context, skill_name: str, category: str | None, source: str) -> None:
    """新しいスキルの雛形を生成"""
    source_dir = Path(source)

    if category:
        skill_dir = source_dir / category / skill_name
    else:
        skill_dir = source_dir / skill_name

    if skill_dir.exists():
        console.print(f"[red]Error: Skill already exists: {skill_dir}[/red]")
        raise SystemExit(1)

    # ディレクトリを作成
    skill_dir.mkdir(parents=True)

    # SKILL.md を作成
    skill_md_content = f"""---
description: {skill_name} の説明をここに記述
---

# {skill_name.replace("-", " ").title()}

## 概要

このスキルの概要を記述してください。

## 使用方法

使用方法を記述してください。
"""
    (skill_dir / "SKILL.md").write_text(skill_md_content, encoding="utf-8")

    console.print(f"[green]✓ Created skill: {skill_dir}[/green]")
    console.print(f"  Edit [cyan]{skill_dir / 'SKILL.md'}[/cyan] to customize")


@cli.command()
@click.option(
    "--output",
    "-o",
    type=click.Path(),
    default=".agent/skills",
    help="出力ディレクトリ",
)
@click.option("--force", "-f", is_flag=True, help="確認なしで削除")
@click.pass_context
def clean(ctx: click.Context, output: str, force: bool) -> None:
    """コンパイル済みスキルを削除"""
    output_dir = Path(output)

    if not output_dir.exists():
        console.print(f"[yellow]Output directory does not exist: {output_dir}[/yellow]")
        return

    # 削除対象をリスト
    config = CompilerConfig(output_dir=output_dir)
    from skill_compiler.utils.path_utils import is_protected_name

    to_delete = []
    protected = []
    for item in output_dir.iterdir():
        if is_protected_name(item.name, config.protected_prefixes):
            protected.append(item.name)
        else:
            to_delete.append(item.name)

    if not to_delete:
        console.print("[green]No items to clean[/green]")
        return

    # 確認
    console.print(f"[yellow]Will delete {len(to_delete)} items:[/yellow]")
    for name in to_delete[:10]:
        console.print(f"  • {name}")
    if len(to_delete) > 10:
        console.print(f"  ... and {len(to_delete) - 10} more")

    if protected:
        console.print(f"\n[dim]Protected items (will not be deleted): {', '.join(protected)}[/dim]")

    if not force:
        if not click.confirm("\n本当に削除しますか?"):
            console.print("[yellow]Cancelled[/yellow]")
            return

    # 削除実行
    import shutil

    for name in to_delete:
        item = output_dir / name
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()

    console.print(f"[green]✓ Deleted {len(to_delete)} items[/green]")


if __name__ == "__main__":
    cli()
