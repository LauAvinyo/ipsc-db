"""CLI commands for each resource."""
import typer
from rich.console import Console
from rich.table import Table
from sqlmodel import Session, select

from db import engine, init_db
from models import Species, Protein, ProteinSeq
from cli.utils import format_table, get_by_id, print_details

console = Console()

# Initialize sub-apps
species_app = typer.Typer(name="species", help="Manage species")
proteins_app = typer.Typer(name="proteins", help="Manage proteins")
protein_seqs_app = typer.Typer(name="protein-seqs", help="Manage protein sequences")
animals_app = typer.Typer(name="animals", help="Manage animals")
tissues_app = typer.Typer(name="tissues", help="Manage tissues")
samples_app = typer.Typer(name="samples", help="Manage samples")
experiments_app = typer.Typer(name="experiments", help="Manage experiments")
msa_app = typer.Typer(name="msa", help="Multiple Sequence Alignment pipeline")


# ============================================================================
# SPECIES COMMANDS
# ============================================================================

@species_app.command()
def list(
    limit: int = typer.Option(100, "--limit", "-l", help="Maximum number of results"),
    kingdom: str = typer.Option(None, "--kingdom", "-k", help="Filter by kingdom"),
):
    """List all species."""
    init_db()
    
    with Session(engine) as session:
        statement = select(Species)
        
        if kingdom:
            statement = statement.where(Species.kingdom == kingdom)
        
        statement = statement.limit(limit)
        results = session.exec(statement)
        species_list = results.all()
        
        columns = [
            ("species_id", "ID"),
            ("scientific_name", "Scientific Name"),
            ("kingdom", "Kingdom"),
            ("class_", "Class"),
            ("order", "Order"),
            ("family", "Family"),
            ("genus", "Genus"),
        ]
        format_table(species_list, "Species", columns)
        console.print(f"\n[green]Found {len(species_list)} species(s)[/green]")


@species_app.command()
def get(
    species_id: str = typer.Argument(..., help="Species ID"),
):
    """Get a species by ID."""
    init_db()
    
    with Session(engine) as session:
        species = get_by_id(Species, species_id, session)
        
        if not species:
            console.print(f"[red]Species with ID '{species_id}' not found.[/red]")
            raise typer.Exit(1)
        
        fields = [
            ("species_id", "ID"),
            ("scientific_name", "Scientific Name"),
            ("kingdom", "Kingdom"),
            ("class_", "Class"),
            ("order", "Order"),
            ("family", "Family"),
            ("genus", "Genus"),
            ("created_at", "Created At"),
        ]
        print_details(species, fields)


@species_app.command()
def search(
    query: str = typer.Argument(..., help="Search term"),
    limit: int = typer.Option(20, "--limit", "-l", help="Maximum results"),
):
    """Search species by name."""
    init_db()
    
    with Session(engine) as session:
        statement = select(Species).where(
            Species.scientific_name.contains(query)
        ).limit(limit)
        
        results = session.exec(statement)
        species_list = results.all()
        
        if not species_list:
            console.print(f"[yellow]No species found matching '{query}'[/yellow]")
            return
        
        columns = [
            ("species_id", "ID"),
            ("scientific_name", "Scientific Name"),
            ("kingdom", "Kingdom"),
        ]
        format_table(species_list, f"Species matching '{query}'", columns)
        console.print(f"\n[green]Found {len(species_list)} matching species(s)[/green]")


@species_app.command()
def count():
    """Count total species."""
    init_db()
    
    with Session(engine) as session:
        count = len(session.exec(select(Species)).all())
        console.print(f"[bold green]Total species: {count}[/bold green]")


@species_app.command()
def clear(
    confirm: bool = typer.Option(
        False, "--confirm", "-y", 
        help="Skip confirmation prompt"
    ),
):
    """Delete all species from the database."""
    init_db()
    
    with Session(engine) as session:
        # Get all species
        species_list = session.exec(select(Species)).all()
        count = len(species_list)
        
        if count == 0:
            console.print("[yellow]No species to delete.[/yellow]")
            return
        
        # Confirmation prompt
        if not confirm:
            console.print(f"[yellow]⚠️  This will delete {count} species record(s).[/yellow]")
            response = typer.confirm("Are you sure you want to continue?", default=False)
            if not response:
                console.print("[yellow]Cancelled.[/yellow]")
                return
        
        # Delete all species
        for species in species_list:
            session.delete(species)
        
        session.commit()
        console.print(f"[green]✓ Deleted {count} species record(s)[/green]")


# ============================================================================
# PROTEINS COMMANDS
# ============================================================================

@proteins_app.command()
def list(
    limit: int = typer.Option(100, "--limit", "-l", help="Maximum number of results"),
):
    """List all proteins."""
    init_db()
    
    with Session(engine) as session:
        statement = select(Protein).limit(limit)
        results = session.exec(statement)
        protein_list = results.all()
        
        columns = [
            ("protein_id", "ID"),
        ]
        format_table(protein_list, "Proteins", columns)
        console.print(f"\n[green]Found {len(protein_list)} protein(s)[/green]")


@proteins_app.command()
def get(
    protein_id: str = typer.Argument(..., help="Protein ID"),
):
    """Get a protein by ID."""
    init_db()
    
    with Session(engine) as session:
        protein = get_by_id(Protein, protein_id, session)
        
        if not protein:
            console.print(f"[red]Protein with ID '{protein_id}' not found.[/red]")
            raise typer.Exit(1)
        
        fields = [
            ("protein_id", "ID"),
        ]
        print_details(protein, fields)


@proteins_app.command()
def search(
    query: str = typer.Argument(..., help="Search term (protein ID)"),
    limit: int = typer.Option(20, "--limit", "-l", help="Maximum results"),
):
    """Search proteins by protein ID."""
    init_db()
    
    with Session(engine) as session:
        statement = select(Protein).where(
            Protein.protein_id.contains(query.upper())
        ).limit(limit)
        
        results = session.exec(statement)
        protein_list = results.all()
        
        if not protein_list:
            console.print(f"[yellow]No proteins found matching '{query}'[/yellow]")
            return
        
        columns = [
            ("protein_id", "ID"),
        ]
        format_table(protein_list, f"Proteins matching '{query}'", columns)
        console.print(f"\n[green]Found {len(protein_list)} matching protein(s)[/green]")


@proteins_app.command()
def count():
    """Count total proteins."""
    init_db()
    
    with Session(engine) as session:
        count = len(session.exec(select(Protein)).all())
        console.print(f"[bold green]Total proteins: {count}[/bold green]")


# ============================================================================
# PROTEIN SEQUENCES COMMANDS
# ============================================================================

@protein_seqs_app.command()
def list(
    limit: int = typer.Option(100, "--limit", "-l", help="Maximum number of results"),
    protein_id: str = typer.Option(None, "--protein", "-p", help="Filter by protein ID"),
    species_id: str = typer.Option(None, "--species", "-s", help="Filter by species ID"),
):
    """List all protein sequences."""
    init_db()
    
    with Session(engine) as session:
        statement = select(ProteinSeq)
        
        if protein_id:
            statement = statement.where(ProteinSeq.protein_id == protein_id)
        if species_id:
            statement = statement.where(ProteinSeq.species_id == species_id)
        
        statement = statement.limit(limit)
        results = session.exec(statement)
        seq_list = results.all()
        
        # Create table with sequence preview
        if not seq_list:
            console.print("[yellow]No protein sequences found.[/yellow]")
            return
        
        table = Table(title="Protein Sequences", show_header=True, header_style="bold magenta")
        table.add_column("Sample ID", style="cyan")
        table.add_column("Protein ID", style="green")
        table.add_column("Species ID", style="blue")
        table.add_column("UniProt ID", style="yellow")
        table.add_column("Length", style="magenta")
        table.add_column("Quality", style="blue")
        table.add_column("Sequence (first 50)", style="white")
        
        for seq in seq_list:
            sequence_preview = (seq.sequence[:50] + "...") if seq.sequence and len(seq.sequence) > 50 else (seq.sequence or "")
            table.add_row(
                seq.sample_id or "",
                seq.protein_id or "",
                seq.species_id or "",
                seq.uniprot_id or "",
                str(seq.sequence_length) if seq.sequence_length else "",
                seq.quality or "",
                sequence_preview,
            )
        
        console.print(table)
        console.print(f"\n[green]Found {len(seq_list)} sequence(s)[/green]")


@protein_seqs_app.command()
def get(
    sample_id: str = typer.Argument(..., help="Sample ID (sequence ID)"),
):
    """Get a protein sequence by sample ID."""
    init_db()
    
    with Session(engine) as session:
        seq = get_by_id(ProteinSeq, sample_id, session)
        
        if not seq:
            console.print(f"[red]Sequence with ID '{sample_id}' not found.[/red]")
            raise typer.Exit(1)
        
        fields = [
            ("sample_id", "Sample ID"),
            ("protein_id", "Protein ID"),
            ("species_id", "Species ID"),
            ("uniprot_id", "UniProt ID"),
            ("sequence_length", "Sequence Length"),
            ("quality", "Quality"),
            ("created_at", "Created At"),
        ]
        print_details(seq, fields)
        
        # Show full sequence
        if seq.sequence:
            console.print(f"\n[cyan]Full Sequence:[/cyan]")
            console.print(f"  {seq.sequence}")
        else:
            console.print(f"\n[yellow]No sequence data available[/yellow]")


@protein_seqs_app.command()
def search(
    query: str = typer.Argument(..., help="Search term (UniProt ID or protein ID)"),
    limit: int = typer.Option(20, "--limit", "-l", help="Maximum results"),
):
    """Search protein sequences by UniProt ID or protein ID."""
    init_db()
    
    with Session(engine) as session:
        statement = select(ProteinSeq).where(
            (ProteinSeq.uniprot_id.contains(query)) | 
            (ProteinSeq.protein_id.contains(query))
        ).limit(limit)
        
        results = session.exec(statement)
        seq_list = results.all()
        
        if not seq_list:
            console.print(f"[yellow]No sequences found matching '{query}'[/yellow]")
            return
        
        columns = [
            ("sample_id", "Sample ID"),
            ("protein_id", "Protein ID"),
            ("species_id", "Species ID"),
            ("uniprot_id", "UniProt ID"),
            ("sequence_length", "Length"),
        ]
        format_table(seq_list, f"Sequences matching '{query}'", columns)
        console.print(f"\n[green]Found {len(seq_list)} matching sequence(s)[/green]")


@protein_seqs_app.command()
def count():
    """Count total protein sequences."""
    init_db()
    
    with Session(engine) as session:
        count = len(session.exec(select(ProteinSeq)).all())
        console.print(f"[bold green]Total protein sequences: {count}[/bold green]")


# ============================================================================
# ANIMALS COMMANDS (placeholder - uncomment when Animal model is active)
# ============================================================================

@animals_app.command()
def list(
    limit: int = typer.Option(100, "--limit", "-l"),
):
    """List all animals."""
    console.print("[yellow]Animal model not yet active. Uncomment in models.py to enable.[/yellow]")


@animals_app.command()
def get(
    animal_id: str = typer.Argument(..., help="Animal ID"),
):
    """Get an animal by ID."""
    console.print("[yellow]Animal model not yet active. Uncomment in models.py to enable.[/yellow]")


# ============================================================================
# TISSUES COMMANDS (placeholder)
# ============================================================================

@tissues_app.command()
def list(
    limit: int = typer.Option(100, "--limit", "-l"),
):
    """List all tissues."""
    console.print("[yellow]Tissue model not yet active. Uncomment in models.py to enable.[/yellow]")


@tissues_app.command()
def get(
    tissue_id: str = typer.Argument(..., help="Tissue ID"),
):
    """Get a tissue by ID."""
    console.print("[yellow]Tissue model not yet active. Uncomment in models.py to enable.[/yellow]")


# ============================================================================
# SAMPLES COMMANDS (placeholder)
# ============================================================================

@samples_app.command()
def list(
    limit: int = typer.Option(100, "--limit", "-l"),
):
    """List all samples."""
    console.print("[yellow]Sample model not yet active. Uncomment in models.py to enable.[/yellow]")


@samples_app.command()
def get(
    sample_id: str = typer.Argument(..., help="Sample ID"),
):
    """Get a sample by ID."""
    console.print("[yellow]Sample model not yet active. Uncomment in models.py to enable.[/yellow]")


# ============================================================================
# EXPERIMENTS COMMANDS (placeholder)
# ============================================================================

@experiments_app.command()
def list(
    limit: int = typer.Option(100, "--limit", "-l"),
    experiment_type: str = typer.Option(None, "--type", "-t", help="Filter by type"),
):
    """List all experiments."""
    console.print("[yellow]Experiment model not yet active. Uncomment in models.py to enable.[/yellow]")


@experiments_app.command()
def get(
    experiment_id: str = typer.Argument(..., help="Experiment ID"),
):
    """Get an experiment by ID."""
    console.print("[yellow]Experiment model not yet active. Uncomment in models.py to enable.[/yellow]")


# ============================================================================
# MSA COMMANDS
# ============================================================================

@msa_app.command()
def export_fasta(
    protein_id: str = typer.Argument(..., help="Protein ID (e.g., SOX2_PROTEIN)"),
    output: str = typer.Option("unaligned.fasta", "--output", "-o", help="Output FASTA file"),
):
    """Step 1: Export unaligned sequences from database to FASTA file."""
    try:
        from msa_utils import export_fasta as export_func
        count = export_func(protein_id, output)
        console.print(f"[green]✅ Exported {count} sequences to: {output}[/green]")
    except Exception as e:
        console.print(f"[red]❌ Error: {e}[/red]")
        raise typer.Exit(1)


@msa_app.command()
def align(
    input_fasta: str = typer.Argument(..., help="Input FASTA file (unaligned)"),
    output: str = typer.Option("aligned.fasta", "--output", "-o", help="Output aligned FASTA file"),
    tool: str = typer.Option("muscle", "--tool", "-t", help="MSA tool: 'muscle' (default, better) or 'biopython' (fallback)"),
    email: str = typer.Option("user@example.com", "--email", "-e", help="Ignored (kept for compatibility)"),
):
    """Step 2: Align sequences using MUSCLE (default) or BioPython fallback."""
    try:
        from msa_utils import align_fasta as align_func
        tool_name = "MUSCLE" if tool == "muscle" else "BioPython"
        console.print(f"[cyan]🔧 Aligning sequences using {tool_name}...[/cyan]")
        align_func(input_fasta, output, tool=tool, email=email)
        console.print(f"[green]✅ Alignment saved to: {output}[/green]")
    except Exception as e:
        console.print(f"[red]❌ Error: {e}[/red]")
        raise typer.Exit(1)


@msa_app.command()
def visualize(
    aligned_fasta: str = typer.Argument(..., help="Input aligned FASTA file"),
    output: str = typer.Option("msa_visualization.png", "--output", "-o", help="Output image file"),
):
    """Step 3: Visualize aligned sequences."""
    try:
        from msa_utils import visualize_fasta as visualize_func
        console.print(f"[cyan]📊 Creating visualization...[/cyan]")
        visualize_func(aligned_fasta, output)
        console.print(f"[green]✅ Visualization saved to: {output}[/green]")
    except Exception as e:
        console.print(f"[red]❌ Error: {e}[/red]")
        raise typer.Exit(1)

