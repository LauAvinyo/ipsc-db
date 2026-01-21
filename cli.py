#!/usr/bin/env python3
"""Unified CLI for database management."""
import typer
from rich.console import Console

from db import init_db
try:
    from cli.commands import species_app, proteins_app, protein_seqs_app, animals_app, tissues_app, samples_app, experiments_app, msa_app
except ImportError:
    # Fallback if running directly
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent))
    from cli.commands import species_app, proteins_app, protein_seqs_app, animals_app, tissues_app, samples_app, experiments_app, msa_app

# Main app
app = typer.Typer(
    name="dbcli",
    help="Database CLI - Manage your research database",
    add_completion=False,
)

# Add subcommands for each resource
app.add_typer(species_app, name="species", help="Manage species")
app.add_typer(proteins_app, name="proteins", help="Manage proteins")
app.add_typer(protein_seqs_app, name="protein-seqs", help="Manage protein sequences")
app.add_typer(animals_app, name="animals", help="Manage animals")
app.add_typer(tissues_app, name="tissues", help="Manage tissues")
app.add_typer(samples_app, name="samples", help="Manage samples")
app.add_typer(experiments_app, name="experiments", help="Manage experiments")
app.add_typer(msa_app, name="msa", help="Multiple Sequence Alignment pipeline")

console = Console()


@app.command()
def init():
    """Initialize database (create tables)."""
    init_db()
    console.print("[green]✓ Database initialized[/green]")


if __name__ == "__main__":
    app()

