#!/usr/bin/env python3
"""Export species list from database to a text file."""
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlmodel import Session, select
from db import engine, init_db
from models import Species


def export_species_list(output_file: str = "species_list_export.txt") -> None:
    """Export all species scientific names to a text file."""
    init_db()
    
    with Session(engine) as session:
        species_list = session.exec(select(Species)).all()
        
        if not species_list:
            print("❌ No species found in database")
            return
        
        # Write to file
        with open(output_file, 'w') as f:
            for species in species_list:
                if species.scientific_name:
                    f.write(f"{species.scientific_name}\n")
        
        print(f"✅ Exported {len(species_list)} species to: {output_file}")
        
        # Also print to console
        print("\nSpecies list:")
        print("=" * 50)
        for species in species_list:
            if species.scientific_name:
                print(f"  {species.scientific_name} (ID: {species.species_id})")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Export species list from database")
    parser.add_argument(
        "output_file", 
        nargs="?", 
        default="species_list_export.txt",
        help="Output file path (default: species_list_export.txt)"
    )
    args = parser.parse_args()
    
    export_species_list(args.output_file)
