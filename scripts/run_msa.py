#!/usr/bin/env python3
"""Run Multiple Sequence Alignment (MSA) on protein sequences using BioPython."""
import sys
from io import StringIO
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from Bio import AlignIO
    BIOPYTHON_AVAILABLE = True
except ImportError as e:
    print(f"❌ BioPython import error: {e}")
    BIOPYTHON_AVAILABLE = False

# Import MSA utilities
from msa_utils import (
    get_protein_sequences,
    export_fasta,
    align_sequences,
    visualize_alignment,
    _create_seq_records_from_db
)


def run_msa(protein_id: str, output_file: str | None = None, visualize: bool = False) -> None:
    """Run MSA for a protein using BioPython.
    
    Args:
        protein_id: Protein ID to align sequences for
        output_file: Optional output file path (FASTA or image)
        visualize: Whether to create visualization
    """
    if not BIOPYTHON_AVAILABLE:
        print("❌ BioPython not available. Install with: pip install biopython")
        return
    
    print(f"Running MSA for protein: {protein_id}\n")
    
    # Get sequences from database
    sequences = get_protein_sequences(protein_id)
    
    if not sequences:
        print(f"❌ No sequences found for {protein_id}")
        return
    
    if len(sequences) < 2:
        print(f"⚠️  Need at least 2 sequences for alignment. Found {len(sequences)}")
        return
    
    print(f"Found {len(sequences)} sequences\n")
    
    # Create SeqRecord objects
    seq_records = _create_seq_records_from_db(sequences)
    
    if not seq_records:
        print("❌ No valid sequences found")
        return
    
    # Run alignment
    try:
        print(f"🔧 Aligning {len(seq_records)} sequences using BioPython...")
        alignment = align_sequences(seq_records)
        print(f"✅ Alignment complete! {len(seq_records)} sequences aligned.\n")
    except Exception as e:
        print(f"❌ Alignment failed: {e}")
        return
    
    # Output alignment
    if output_file:
        if output_file.endswith(('.png', '.jpg', '.pdf')):
            # User wants visualization
            visualize_alignment(alignment, output_file)
            print(f"✅ Visualization saved to: {output_file}")
        else:
            # User wants FASTA file
            AlignIO.write(alignment, output_file, "fasta")
            print(f"✅ Alignment saved to: {output_file}")
    else:
        # Print to stdout
        print("="*80)
        print("ALIGNED SEQUENCES (using BioPython):")
        print("="*80)
        output = StringIO()
        AlignIO.write(alignment, output, "fasta")
        print(output.getvalue())
    
    # Create visualization if requested
    if visualize:
        viz_file = f"{protein_id.lower()}_msa.png"
        visualize_alignment(alignment, viz_file)
        print(f"✅ Visualization saved to: {viz_file}")
    
    print(f"\n✅ MSA complete! {len(seq_records)} sequences processed.")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Run MSA on protein sequences using BioPython")
    parser.add_argument("protein_id", help="Protein ID (e.g., SOX2_PROTEIN)")
    parser.add_argument("output_file", nargs="?", help="Output file (FASTA or PNG/JPG/PDF for visualization)")
    parser.add_argument("--visualize", "-v", action="store_true", help="Create visualization image")
    parser.add_argument("--unaligned", "-u", action="store_true", help="Export unaligned FASTA only (no MSA)")
    args = parser.parse_args()
    
    if args.unaligned:
        output = args.output_file or f"{args.protein_id.lower()}_unaligned.fasta"
        try:
            count = export_fasta(args.protein_id, output)
            print(f"✅ Exported {count} unaligned sequences to: {output}")
        except Exception as e:
            print(f"❌ Error: {e}")
    else:
        run_msa(args.protein_id, args.output_file, args.visualize)
