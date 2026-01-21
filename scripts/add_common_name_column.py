#!/usr/bin/env python3
"""Add common_name column to species table without losing data."""
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlmodel import text
from db import engine

def add_common_name_column():
    """Add common_name column to species table."""
    print("Adding common_name column to species table...")
    
    with engine.connect() as conn:
        try:
            # Check if column already exists
            result = conn.execute(text("PRAGMA table_info(species)"))
            columns = [row[1] for row in result]
            
            if 'common_name' in columns:
                print("✅ Column 'common_name' already exists!")
                return
            
            # Add the column
            conn.execute(text("""
                ALTER TABLE species 
                ADD COLUMN common_name VARCHAR(255)
            """))
            conn.commit()
            
            print("✅ Column 'common_name' added successfully!")
            print("\n💡 To populate common names, re-run:")
            print("   python scripts/populate_species.py species_list.txt")
            print("   (This will fetch common names from GBIF API)")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            conn.rollback()

if __name__ == "__main__":
    add_common_name_column()
