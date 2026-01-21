#!/usr/bin/env python3
"""Script to recreate database with updated schema."""
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from db import DB_PATH, engine, init_db
from sqlmodel import text

# Import models to register them
import models  # noqa: F401


def recreate_db() -> None:
    """Drop and recreate all tables."""
    print("⚠️  This will DELETE all data in the database!")
    response = input("Are you sure? Type 'yes' to continue: ")
    
    if response.lower() != 'yes':
        print("Cancelled.")
        return
    
    print("\nDropping all tables...")
    
    # Drop all tables
    with engine.connect() as conn:
        # Get all table names
        result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))
        tables = [row[0] for row in result if row[0] != 'sqlite_sequence']
        
        for table in tables:
            print(f"  Dropping table: {table}")
            conn.execute(text(f"DROP TABLE IF EXISTS {table}"))
        
        conn.commit()
    
    print("\nCreating new tables...")
    init_db()
    
    print("✅ Database recreated successfully!")
    print("\n💡 Next steps:")
    print("   1. Repopulate species: python scripts/populate_species.py species_list.txt")
    print("   2. Repopulate proteins: python scripts/populate_proteins.py SOX2")
    print("   3. Populate sequences: python scripts/populate_protein_seqs.py")


if __name__ == "__main__":
    recreate_db()

