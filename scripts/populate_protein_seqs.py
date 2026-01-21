#!/usr/bin/env python3
"""Script to populate ProteinSeq table with sequences from UniProt."""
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


def populate_protein_seqs(protein_id: str | None = None, reviewed_only: bool = True) -> None:
    """Populate ProteinSeq table for proteins."""
    init_db()
    
    with Session(engine) as session:
        # Get proteins to process
        if protein_id:
            proteins = [session.get(Protein, protein_id)]
            if not proteins[0]:
                print(f"❌ Protein {protein_id} not found")
                return
        else:
            # Get all proteins
            proteins = session.exec(select(Protein)).all()
        
        if not proteins:
            print("❌ No proteins found in database")
            print("   Run: python scripts/populate_proteins.py <gene_symbol> first")
            return
        
        print(f"Found {len(proteins)} protein(s) to process\n")
        
        total_added = 0
        total_skipped = 0
        total_no_species = 0
        
        for protein in proteins:
            # Extract gene symbol from protein_id (e.g., "SOX2_PROTEIN" -> "SOX2")
            gene_symbol = protein.protein_id.replace("_PROTEIN", "").upper()
            
            print(f"Processing: {protein.protein_id} (gene: {gene_symbol})")
            
            # Query UniProt for this gene
            uniprot_results = query_uniprot(gene_symbol, reviewed=reviewed_only)
            
            if not uniprot_results:
                print(f"  ⚠️  No UniProt results found\n")
                continue
            
            print(f"  Found {len(uniprot_results)} UniProt entries\n")
            
            added = 0
            skipped = 0
            no_species = 0
            
            for entry in uniprot_results:
                uniprot_id = entry["uniprot_id"]
                organism_name = entry["organism_name"]
                
                # Check if ProteinSeq already exists for this UniProt ID
                existing = session.exec(
                    select(ProteinSeq).where(ProteinSeq.uniprot_id == uniprot_id)
                ).first()
                
                if existing:
                    print(f"    ⚠️  Skipping {uniprot_id} ({organism_name}) - already exists")
                    skipped += 1
                    continue
                
                # Find species in database
                species = find_species_by_name(session, organism_name)
                
                if not species:
                    print(f"    ⚠️  Skipping {uniprot_id} ({organism_name}) - species not found in database")
                    no_species += 1
                    continue
                
                # Create ProteinSeq entry
                seq_id = str(uuid.uuid4())
                quality = "reviewed" if entry["reviewed"] else "unreviewed"
                
                protein_seq = ProteinSeq(
                    sample_id=seq_id,
                    protein_id=protein.protein_id,
                    species_id=species.species_id,
                    uniprot_id=uniprot_id if uniprot_id else None,
                    sequence=entry["sequence"],
                    sequence_length=entry["sequence_length"],
                    quality=quality,
                    created_at=datetime.now(),
                    updated_at=datetime.now(),
                )
                
                session.add(protein_seq)
                print(f"    ✅ Added: {organism_name} | UniProt: {uniprot_id} | Length: {entry['sequence_length']} | Quality: {quality}")
                added += 1
                
                # Rate limiting
                time.sleep(0.3)
            
            session.commit()
            
            print(f"\n  Summary for {protein.protein_id}:")
            print(f"    ✅ Added: {added}")
            print(f"    ⚠️  Skipped (duplicates): {skipped}")
            print(f"    ⚠️  Skipped (species not found): {no_species}\n")
            
            total_added += added
            total_skipped += skipped
            total_no_species += no_species
        
        print(f"📊 Overall Summary:")
        print(f"  ✅ Total sequences added: {total_added}")
        print(f"  ⚠️  Total skipped (duplicates): {total_skipped}")
        print(f"  ⚠️  Total skipped (species not found): {total_no_species}")
        print(f"\n💡 Tip: Make sure species are in your database first!")
        print(f"   Run: python scripts/populate_species.py species_list.txt")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Populate ProteinSeq table from UniProt")
    parser.add_argument("--protein-id", help="Process specific protein ID (optional)")
    parser.add_argument("--include-unreviewed", action="store_true", help="Include TrEMBL entries")
    
    args = parser.parse_args()
    
    populate_protein_seqs(
        protein_id=args.protein_id,
        reviewed_only=not args.include_unreviewed
    )

