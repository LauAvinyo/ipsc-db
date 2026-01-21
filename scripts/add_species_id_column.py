#!/usr/bin/env python3
"""Add species_id column to protein_seq table without losing data."""
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlmodel import text
from db import engine

def add_species_id_column():
    """Add species_id column to protein_seq table."""
    print("Adding species_id column to protein_seq table...")
    
    with engine.connect() as conn:
        try:
            # Check if column already exists
            result = conn.execute(text("PRAGMA table_info(protein_seq)"))
            columns = [row[1] for row in result]
            
            if 'species_id' in columns:
                print("✅ Column 'species_id' already exists!")
                return
            
            # Add the column (SQLite doesn't support NOT NULL on existing tables easily)
            # So we'll add it as nullable first, then you can update values
            conn.execute(text("""
                ALTER TABLE protein_seq 
                ADD COLUMN species_id VARCHAR(50) REFERENCES species(species_id)
            """))
            conn.commit()
            
            print("✅ Column 'species_id' added successfully!")
            print("\n⚠️  Note: Existing rows will have NULL species_id.")
            print("   You may want to update them or delete and repopulate.")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            conn.rollback()

if __name__ == "__main__":
    add_species_id_column()

