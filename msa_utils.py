"""MSA utilities - functions for exporting, aligning, and visualizing protein sequences."""
import subprocess
from sqlmodel import Session, select

try:
    from Bio.Seq import Seq
    from Bio.SeqRecord import SeqRecord
    from Bio import AlignIO, SeqIO
    from Bio.Align import MultipleSeqAlignment, PairwiseAligner
    BIOPYTHON_AVAILABLE = True
except ImportError:
    BIOPYTHON_AVAILABLE = False

try:
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

try:
    from pymsaviz import MsaViz
    PYMSAVIZ_AVAILABLE = True
except ImportError:
    PYMSAVIZ_AVAILABLE = False

from db import engine, init_db
from models import Protein, ProteinSeq, Species

# Taylor color scheme for amino acids (standard in bioinformatics)
AA_COLORS = {
    'A': '#CCFF00', 'C': '#FFFF00', 'D': '#FF0000', 'E': '#FF0066',
    'F': '#00FF66', 'G': '#FF9900', 'H': '#0066FF', 'I': '#66FF00',
    'K': '#6600FF', 'L': '#33FF00', 'M': '#00FF00', 'N': '#CC00FF',
    'P': '#FFCC00', 'Q': '#FF00CC', 'R': '#0000FF', 'S': '#FF3300',
    'T': '#FF6600', 'V': '#99FF00', 'W': '#00CCFF', 'Y': '#00FFCC',
    '-': '#FFFFFF', 'X': '#CCCCCC', '*': '#000000'
}


def get_protein_sequences(protein_id: str) -> list[ProteinSeq]:
    """Get all sequences for a protein from database."""
    init_db()
    
    with Session(engine) as session:
        protein = session.get(Protein, protein_id)
        if not protein:
            raise ValueError(f"Protein {protein_id} not found")
        
        sequences = session.exec(
            select(ProteinSeq).where(ProteinSeq.protein_id == protein_id)
        ).all()
        
        return sequences


def export_fasta(protein_id: str, output_file: str) -> int:
    """Export unaligned sequences from database to FASTA file.
    
    Args:
        protein_id: Protein ID to export sequences for
        output_file: Path to output FASTA file
        
    Returns:
        Number of sequences exported
    """
    if not BIOPYTHON_AVAILABLE:
        raise ImportError("BioPython not available. Install with: pip install biopython")
    
    sequences = get_protein_sequences(protein_id)
    
    if not sequences:
        raise ValueError(f"No sequences found for {protein_id}")
    
    seq_records = _create_seq_records_from_db(sequences)
    
    if not seq_records:
        raise ValueError("No valid sequences found")
    
    SeqIO.write(seq_records, output_file, "fasta")
    return len(seq_records)


def _create_seq_records_from_db(sequences: list[ProteinSeq]) -> list[SeqRecord]:
    """Convert database ProteinSeq objects to BioPython SeqRecord objects.
    
    Uses common names when available for better MSA visualization.
    """
    seq_records = []
    # Cache species lookups
    species_cache = {}
    
    with Session(engine) as session:
        for seq in sequences:
            if not seq.sequence:
                continue
            
            seq_id = seq.uniprot_id or seq.sample_id
            species_id = seq.species_id or "unknown"
            
            # Get species info (with caching)
            if species_id not in species_cache:
                species = session.get(Species, species_id)
                if species:
                    # Use common name if available, otherwise scientific name, fallback to species_id
                    display_name = species.common_name or species.scientific_name or species_id
                    # Replace spaces with underscores for FASTA ID compatibility
                    display_name = display_name.replace(" ", "_") if display_name else species_id
                    species_cache[species_id] = display_name
                else:
                    species_cache[species_id] = species_id
            else:
                display_name = species_cache[species_id]
            
            # Create readable ID: UniProtID|CommonName or UniProtID|ScientificName
            # Use underscore instead of space for FASTA compatibility
            record_id = f"{seq_id}|{display_name}"
            record = SeqRecord(
                Seq(seq.sequence),
                id=record_id,
                description=f"{seq.protein_id} length={seq.sequence_length}"
            )
            seq_records.append(record)
    
    return seq_records


def align_fasta_muscle(input_fasta: str, output_fasta: str) -> None:
    """Align sequences using MUSCLE (default, better quality).
    
    Args:
        input_fasta: Path to input FASTA file with unaligned sequences
        output_fasta: Path to output FASTA file for aligned sequences
    """
    if not BIOPYTHON_AVAILABLE:
        raise ImportError("BioPython not available. Install with: pip install biopython")
    
    import os
    
    # Try to find muscle in PATH or use full path
    muscle_path = os.path.expanduser("~/bin/muscle")
    if not os.path.exists(muscle_path):
        # Fallback to system PATH
        muscle_path = "muscle"
        # Verify it exists in PATH
        import shutil
        muscle_path = shutil.which("muscle") or muscle_path
    
    if not os.path.exists(muscle_path):
        raise FileNotFoundError(
            f"MUSCLE binary not found at {muscle_path}\n"
            "Install MUSCLE v5: Download from https://github.com/rcedgar/muscle/releases\n"
            "Place binary in ~/bin/ or PATH and make it executable."
        )
    
    # MUSCLE v5 uses -align and -output (NOT -in and -out like v3)
    # Use subprocess directly - BioPython wrapper doesn't support v5 syntax
    cmd = [muscle_path, "-align", input_fasta, "-output", output_fasta]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=300)
        
        # Verify MUSCLE actually produced output
        if not os.path.exists(output_fasta) or os.path.getsize(output_fasta) == 0:
            raise RuntimeError(
                f"MUSCLE did not produce output file.\n"
                f"Command: {' '.join(cmd)}\n"
                f"stderr: {result.stderr}\n"
                f"stdout: {result.stdout}"
            )
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"MUSCLE alignment timed out after 5 minutes. Command: {' '.join(cmd)}")
    except FileNotFoundError:
        raise RuntimeError(
            f"MUSCLE binary not found at {muscle_path}\n"
            "Install MUSCLE v5: Download from https://github.com/rcedgar/muscle/releases\n"
            "Place binary in ~/bin/ or PATH and make it executable.\n"
            "See: https://www.drive5.com/muscle/index.htm"
        )
    except subprocess.CalledProcessError as e:
        raise RuntimeError(
            f"MUSCLE alignment failed: {e.stderr}\n"
            f"Command: {' '.join(cmd)}\n"
            "Install MUSCLE v5: Download from https://github.com/rcedgar/muscle/releases"
        ) from e
    except Exception as e:
        raise RuntimeError(
            f"MUSCLE alignment failed: {e}\n"
            "Install MUSCLE v5: Download from https://github.com/rcedgar/muscle/releases\n"
            "Place binary in ~/bin/ or PATH and make it executable.\n"
            "See: https://www.drive5.com/muscle/index.htm"
        ) from e


def align_fasta_biopython(input_fasta: str, output_fasta: str) -> None:
    """Align sequences using BioPython's PairwiseAligner (fallback method).
    
    Args:
        input_fasta: Path to input FASTA file with unaligned sequences
        output_fasta: Path to output FASTA file for aligned sequences
    """
    if not BIOPYTHON_AVAILABLE:
        raise ImportError("BioPython not available. Install with: pip install biopython")
    
    # Read sequences
    records = list(SeqIO.parse(input_fasta, "fasta"))
    if len(records) < 2:
        raise ValueError("Need at least 2 sequences for alignment")
    
    # Initialize pairwise aligner for protein sequences
    aligner = PairwiseAligner()
    aligner.mode = 'global'
    aligner.open_gap_score = -10.0
    aligner.extend_gap_score = -0.5
    
    # Progressive alignment: use first sequence as reference
    # Align all other sequences to the reference
    reference = records[0]
    aligned_records = [SeqRecord(reference.seq, id=reference.id, description=reference.description)]
    
    # Align each remaining sequence to the reference
    for i in range(1, len(records)):
        current_seq = records[i].seq
        
        # Align current sequence to reference
        alignments = aligner.align(reference.seq, current_seq)
        if not alignments:
            # If alignment fails, add sequence as-is (will be padded later)
            aligned_records.append(SeqRecord(current_seq, id=records[i].id, description=records[i].description))
            continue
        
        # Get the best alignment
        alignment_result = alignments[0]
        aligned_ref_str = str(alignment_result[0])  # Convert to string
        aligned_current_str = str(alignment_result[1])  # Convert to string
        
        # Convert aligned strings back to Seq objects
        aligned_ref_seq = Seq(aligned_ref_str)
        aligned_current_seq = Seq(aligned_current_str)
        
        # Update reference to include gaps from this alignment
        reference = SeqRecord(aligned_ref_seq, id=reference.id, description=reference.description)
        
        # Update all previously aligned sequences to match new reference length
        # by inserting gaps at the same positions
        ref_gap_positions = [pos for pos, char in enumerate(aligned_ref_str) if char == '-']
        updated_aligned_records = []
        
        for existing_record in aligned_records:
            seq_str = list(str(existing_record.seq))
            # Insert gaps at positions where reference has gaps
            for gap_pos in sorted(ref_gap_positions, reverse=True):
                if gap_pos < len(seq_str):
                    seq_str.insert(gap_pos, '-')
            updated_aligned_records.append(
                SeqRecord(Seq(''.join(seq_str)), id=existing_record.id, description=existing_record.description)
            )
        
        # Add the newly aligned sequence
        updated_aligned_records.append(
            SeqRecord(aligned_current_seq, id=records[i].id, description=records[i].description)
        )
        
        aligned_records = updated_aligned_records
    
    # Ensure all sequences have the same length (pad with gaps if needed)
    max_len = max(len(rec.seq) for rec in aligned_records)
    padded_records = []
    for rec in aligned_records:
        current_len = len(rec.seq)
        if current_len < max_len:
            padded_seq = str(rec.seq) + "-" * (max_len - current_len)
        else:
            padded_seq = str(rec.seq)
        padded_records.append(SeqRecord(Seq(padded_seq), id=rec.id, description=rec.description))
    
    final_alignment = MultipleSeqAlignment(padded_records)
    AlignIO.write(final_alignment, output_fasta, "fasta")


def align_fasta(input_fasta: str, output_fasta: str, tool: str = "muscle", email: str = "user@example.com") -> None:
    """Align sequences using MUSCLE by default (better quality), falls back to BioPython if MUSCLE unavailable.
    
    Args:
        input_fasta: Path to input FASTA file with unaligned sequences
        output_fasta: Path to output FASTA file for aligned sequences
        tool: "muscle" (default) or "biopython" for fallback
        email: Ignored (kept for API compatibility)
    """
    if tool == "muscle":
        try:
            align_fasta_muscle(input_fasta, output_fasta)
        except (RuntimeError, FileNotFoundError):
            # Fallback to BioPython if MUSCLE not available
            align_fasta_biopython(input_fasta, output_fasta)
    else:
        align_fasta_biopython(input_fasta, output_fasta)


def align_sequences(seq_records: list[SeqRecord]) -> MultipleSeqAlignment:
    """Align a list of SeqRecord objects using BioPython.
    
    Args:
        seq_records: List of BioPython SeqRecord objects to align
        
    Returns:
        MultipleSeqAlignment object with aligned sequences
    """
    if not BIOPYTHON_AVAILABLE:
        raise ImportError("BioPython not available. Install with: pip install biopython")
    
    if len(seq_records) < 2:
        raise ValueError("Need at least 2 sequences for alignment")
    
    import tempfile
    import os
    
    # Write sequences to temporary FASTA file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.fasta', delete=False) as tmp_input:
        tmp_input_path = tmp_input.name
        SeqIO.write(seq_records, tmp_input_path, "fasta")
    
    # Create temporary output file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.fasta', delete=False) as tmp_output:
        tmp_output_path = tmp_output.name
    
    try:
        # Run alignment using MUSCLE by default (falls back to BioPython if needed)
        align_fasta(tmp_input_path, tmp_output_path, tool="muscle")
        
        # Read aligned sequences
        aligned_records = list(SeqIO.parse(tmp_output_path, "fasta"))
        if not aligned_records:
            raise ValueError("No aligned sequences returned")
        
        return MultipleSeqAlignment(aligned_records)
    finally:
        # Clean up temporary files
        if os.path.exists(tmp_input_path):
            os.unlink(tmp_input_path)
        if os.path.exists(tmp_output_path):
            os.unlink(tmp_output_path)


def visualize_alignment(alignment: MultipleSeqAlignment | str, output_image: str) -> None:
    """Visualize a multiple sequence alignment.
    
    Args:
        alignment: Either a MultipleSeqAlignment object or path to aligned FASTA file
        output_image: Path to output image file (PNG, JPG, or PDF)
    """
    # Handle both alignment object and file path
    if isinstance(alignment, str):
        if not BIOPYTHON_AVAILABLE:
            raise ImportError("BioPython required to read FASTA file")
        alignment = AlignIO.read(alignment, "fasta")
    
    # Try pymsaviz first (better visualization)
    if PYMSAVIZ_AVAILABLE:
        try:
            import tempfile
            import os
            # Write alignment to temporary FASTA file for pymsaviz
            with tempfile.NamedTemporaryFile(mode='w', suffix='.fasta', delete=False) as tmp_file:
                tmp_path = tmp_file.name
                AlignIO.write(alignment, tmp_path, "fasta")
            
            try:
                msa = MsaViz(
                    tmp_path,
                    color_scheme="Taylor",
                    show_consensus=True,
                    show_grid=True,
                    wrap_length=80
                )
                msa.savefig(output_image, dpi=300)
                return
            finally:
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)
        except Exception as e:
            # Log the error but fall through to matplotlib
            import warnings
            warnings.warn(f"pymsaviz visualization failed: {e}. Falling back to matplotlib.")
            pass
    
    # Fallback to matplotlib
    if not MATPLOTLIB_AVAILABLE:
        raise ImportError("Visualization libraries not available. Install with: pip install pymsaviz or matplotlib")
    
    _visualize_with_matplotlib(alignment, output_image)


def _visualize_with_matplotlib(alignment: MultipleSeqAlignment, output_image: str) -> None:
    """Create MSA visualization using matplotlib."""
    n_seqs = len(alignment)
    n_cols = alignment.get_alignment_length()
    
    if n_seqs == 0 or n_cols == 0:
        raise ValueError("Empty alignment, cannot visualize")
    
    # Create figure
    fig, ax = plt.subplots(figsize=(max(12, n_cols // 10), max(6, n_seqs * 0.5)))
    
    # Draw each sequence
    for i, record in enumerate(alignment):
        seq_str = str(record.seq)
        for j, aa in enumerate(seq_str):
            color = AA_COLORS.get(aa.upper(), '#CCCCCC')
            rect = mpatches.Rectangle((j, i), 1, 1, facecolor=color, edgecolor='gray', linewidth=0.1)
            ax.add_patch(rect)
    
    # Set labels and formatting
    ax.set_xlim(0, n_cols)
    ax.set_ylim(0, n_seqs)
    ax.set_yticks([i + 0.5 for i in range(n_seqs)])
    ax.set_yticklabels([record.id[:50] for record in alignment], fontsize=8)
    ax.set_xlabel('Position', fontsize=12, fontweight='bold')
    ax.set_ylabel('Sequence', fontsize=12, fontweight='bold')
    ax.set_title('Multiple Sequence Alignment', fontsize=14, fontweight='bold', pad=20)
    
    # Add grid
    ax.set_xticks(range(0, n_cols, max(1, n_cols // 20)))
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.invert_yaxis()  # First sequence at top
    
    plt.tight_layout()
    plt.savefig(output_image, dpi=300, bbox_inches='tight')
    plt.close()


def visualize_fasta(aligned_fasta: str, output_image: str) -> None:
    """Visualize aligned FASTA file (convenience wrapper for visualize_alignment)."""
    visualize_alignment(aligned_fasta, output_image)
