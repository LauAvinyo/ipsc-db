"""Shared utilities for CLI commands."""
from typing import TypeVar, Generic, Optional
from rich.console import Console
from rich.table import Table
from sqlmodel import SQLModel, Session, select

from db import engine

console = Console()
T = TypeVar("T", bound=SQLModel)


def format_table(
    items: list[SQLModel],
    title: str,
    columns: list[tuple[str, str]],  # (field_name, display_name)
) -> None:
    """Generic table formatter."""
    if not items:
        console.print(f"[yellow]No {title.lower()} found.[/yellow]")
        return
    
    table = Table(title=title, show_header=True, header_style="bold magenta")
    
    for field_name, display_name in columns:
        table.add_column(display_name, style="cyan")
    
    for item in items:
        row = []
        for field_name, _ in columns:
            value = getattr(item, field_name, None)
            row.append(str(value) if value is not None else "")
        table.add_row(*row)
    
    console.print(table)


def get_by_id(model_class: type[T], id_value: str, session: Session) -> Optional[T]:
    """Get a record by ID."""
    return session.get(model_class, id_value)


def print_details(item: SQLModel, fields: list[tuple[str, str]]) -> None:
    """Print detailed view of a record."""
    console.print(f"\n[bold green]Details:[/bold green]")
    for field_name, display_name in fields:
        value = getattr(item, field_name, None)
        console.print(f"  [cyan]{display_name}:[/cyan] {value or 'N/A'}")

