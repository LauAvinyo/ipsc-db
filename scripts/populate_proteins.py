#!/usr/bin/env python3
"""Script to populate proteins and their sequences from UniProt."""
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlmodel import Session, select

from db import engine, init_db
from models import Protein, ProteinSeq
from scripts.uniprot_utils import query_uniprot, find_species_by_name


def populate_protein(gene_symbol: str, reviewed_only: bool = True) -> None:
    """Populate protein table and sequences - creates protein entry and fetches sequences."""
    init_db()
    
    print(f"Creating protein entry for {gene_symbol}...")
    print(f"  Filter: {'Swiss-Prot (reviewed) only' if reviewed_only else 'All entries'}\n")
    
    # Generate simple protein_id
    protein_id = f"{gene_symbol.upper()}_PROTEIN"
    
    with Session(engine) as session:
        # Check if protein already exists
        existing = session.get(Protein, protein_id)
        
        if existing:
            print(f"⚠️  Protein {protein_id} already exists.")
            print(f"   Use 'python scripts/populate_protein_seqs.py --protein-id {protein_id}' to add sequences.\n")
            return
        
        # Create protein entry
        protein = Protein(protein_id=protein_id)
        session.add(protein)
        session.flush()
        print(f"✅ Created protein entry: {protein_id}\n")
        
        # Now fetch and add sequences from UniProt
        print(f"Fetching sequences from UniProt...\n")
        uniprot_results = query_uniprot(gene_symbol, reviewed=reviewed_only)
        
        if not uniprot_results:
            print(f"⚠️  No UniProt results found. Protein created but no sequences added.\n")
            session.commit()
            return
        
        print(f"Found {len(uniprot_results)} UniProt entries\n")
        
        added_seqs = 0
        skipped_seqs = 0
        no_species = 0
        
        for entry in uniprot_results:
            uniprot_id = entry["uniprot_id"]
            organism_name = entry["organism_name"]
            
            # Check if sequence already exists
            existing_seq = session.exec(
                select(ProteinSeq).where(ProteinSeq.uniprot_id == uniprot_id)
            ).first()
            
            if existing_seq:
                print(f"  ⚠️  Skipping {uniprot_id} ({organism_name}) - already exists")
                skipped_seqs += 1
                continue
            
            # Find species
            species = find_species_by_name(session, organism_name)
            
            if not species:
                print(f"  ⚠️  Skipping {uniprot_id} ({organism_name}) - species not found")
                no_species += 1
                continue
            
            # Create ProteinSeq entry
            seq_id = str(uuid.uuid4())
            quality = "reviewed" if entry["reviewed"] else "unreviewed"
            
            protein_seq = ProteinSeq(
                sample_id=seq_id,
                protein_id=protein_id,
                species_id=species.species_id,
                uniprot_id=uniprot_id,
                sequence=entry["sequence"],
                sequence_length=entry["sequence_length"],
                quality=quality,
                created_at=datetime.now(),
                updated_at=datetime.now(),
            )
            
            session.add(protein_seq)
            print(f"  ✅ Added sequence: {organism_name} | UniProt: {uniprot_id} | Length: {entry['sequence_length']}")
            added_seqs += 1
            
            time.sleep(0.3)
        
        session.commit()
        
        print(f"\n📊 Summary:")
        print(f"  ✅ Protein: {protein_id}")
        print(f"  ✅ Sequences added: {added_seqs}")
        print(f"  ⚠️  Skipped (duplicates): {skipped_seqs}")
        print(f"  ⚠️  Skipped (species not found): {no_species}\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/populate_proteins.py <gene_symbol>")
        print("\nExample:")
        print("  python scripts/populate_proteins.py SOX2")
        sys.exit(1)
    
    gene_symbol = sys.argv[1].upper()
    populate_protein(gene_symbol)
