"""
Rich Console Formatters - 美しいコンソール出力

コンパイル結果やエラーを視覚的に表示する
"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.tree import Tree

console = Console()


def print_header(title: str) -> None:
    """ヘッダーを表示"""
    console.print(Panel(title, style="bold blue"))


def print_success(message: str) -> None:
    """成功メッセージを表示"""
    console.print(f"[bold green]✓[/bold green] {message}")


def print_error(message: str) -> None:
    """エラーメッセージを表示"""
    console.print(f"[bold red]✗[/bold red] {message}")


def print_warning(message: str) -> None:
    """警告メッセージを表示"""
    console.print(f"[bold yellow]⚠[/bold yellow] {message}")


def print_skill_tree(skills: list[dict[str, str]]) -> None:
    """スキルツリーを表示"""
    tree = Tree("[bold]Skills[/bold]")
    for skill in skills:
        tree.add(f"[cyan]{skill.get('name', 'unknown')}[/cyan]")
    console.print(tree)


def print_validation_results(
    errors: list[str],
    warnings: list[str],
) -> None:
    """バリデーション結果を表示"""
    if not errors and not warnings:
        print_success("All validations passed!")
        return

    table = Table(title="Validation Results")
    table.add_column("Type", style="bold")
    table.add_column("Message")

    for error in errors:
        table.add_row("[red]Error[/red]", error)

    for warning in warnings:
        table.add_row("[yellow]Warning[/yellow]", warning)

    console.print(table)


def print_compile_summary(
    total: int,
    compiled: int,
    skipped: int,
    errors: int,
) -> None:
    """コンパイルサマリーを表示"""
    table = Table(title="Compile Summary")
    table.add_column("Metric", style="bold")
    table.add_column("Count", justify="right")

    table.add_row("Total Skills", str(total))
    table.add_row("[green]Compiled[/green]", str(compiled))
    table.add_row("[yellow]Skipped[/yellow]", str(skipped))
    table.add_row("[red]Errors[/red]", str(errors))

    console.print(table)
