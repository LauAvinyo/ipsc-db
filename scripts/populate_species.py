#!/usr/bin/env python3
"""Script to populate species table from a text file using GBIF API."""
import sys
import time
import warnings
from datetime import datetime
from pathlib import Path
from typing import Optional
from urllib3.exceptions import InsecureRequestWarning

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
from sqlmodel import Session, select

from db import engine, init_db
from models import Species

# Suppress SSL warnings if certificate verification is disabled
warnings.filterwarnings('ignore', category=InsecureRequestWarning)


def generate_species_id(scientific_name: str) -> str:
    """Generate a species_id from scientific name."""
    parts = scientific_name.split()
    if len(parts) >= 2:
        genus = parts[0][:3].upper()
        species = parts[1][:3].upper()
        return f"{genus}{species}"
    return scientific_name.replace(" ", "")[:6].upper()


def fetch_taxonomy_from_gbif(scientific_name: str) -> Optional[dict]:
    """Fetch taxonomic information and common name from GBIF API."""
    url = "https://api.gbif.org/v1/species/match"
    params = {"name": scientific_name, "verbose": "true"}
    
    try:
        # Use verify=False to bypass SSL certificate issues, or set to True if certificates are properly configured
        response = requests.get(url, params=params, timeout=10, verify=False)
        response.raise_for_status()
        data = response.json()
        
        if data.get("matchType") in ["EXACT", "FUZZY"]:
            species_key = data.get("speciesKey") or data.get("key")
            common_name = None
            
            # Fetch common name from GBIF vernacular names API
            if species_key:
                try:
                    vern_url = f"https://api.gbif.org/v1/species/{species_key}/vernacularNames"
                    vern_response = requests.get(vern_url, timeout=10, verify=False)
                    if vern_response.status_code == 200:
                        vern_data = vern_response.json()
                        # Get English common name (preferred) or first available
                        for item in vern_data.get("results", []):
                            if item.get("language") == "eng":
                                common_name = item.get("vernacularName")
                                break
                        # If no English, use first available
                        if not common_name and vern_data.get("results"):
                            common_name = vern_data["results"][0].get("vernacularName")
                except requests.RequestException:
                    pass  # Common name is optional
            
            return {
                "scientific_name": " ".join(data.get("scientificName").split(" ")[:2]),
                "common_name": common_name,
                "kingdom": data.get("kingdom"),
                "class": data.get("class"),
                "order": data.get("order"),
                "family": data.get("family"),
                "genus": data.get("genus"),
            }
    except requests.RequestException as e:
        print(f"  ⚠️  API error for {scientific_name}: {e}")
    
    return None


def read_species_file(file_path: Path) -> list[str]:
    """Read species names from text file, one per line."""
    with open(file_path, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]
    return lines


def populate_species(species_file: Path) -> None:
    """Populate species table from text file using GBIF API."""
    init_db()
    
    species_names = read_species_file(species_file)
    print(f"Found {len(species_names)} species in file\n")
    
    added_count = 0
    skipped_count = 0
    error_count = 0
    
    with Session(engine) as session:
        for scientific_name in species_names:
            print(f"Processing: {scientific_name}")
            
            # Generate species_id
            species_id = generate_species_id(scientific_name)
            
            # Check if species already exists
            existing = session.exec(
                select(Species).where(Species.species_id == species_id)
            ).first()
            
            if existing:
                print(f"  ⚠️  Skipping (ID: {species_id} already exists)\n")
                skipped_count += 1
                continue
            
            # Fetch taxonomy from GBIF API
            taxonomy = fetch_taxonomy_from_gbif(scientific_name)
            
            if not taxonomy:
                print("  ❌ Could not fetch taxonomy data\n")
                error_count += 1
                time.sleep(0.5)  # Rate limiting
                continue
            
            # Create species with full taxonomy
            species = Species(
                species_id=species_id,
                scientific_name=taxonomy.get("scientific_name") or scientific_name,
                common_name=taxonomy.get("common_name"),
                kingdom=taxonomy.get("kingdom"),
                class_=taxonomy.get("class"),
                order=taxonomy.get("order"),
                family=taxonomy.get("family"),
                genus=taxonomy.get("genus"),
                created_at=datetime.now(),
                updated_at=datetime.now(),
            )
            
            session.add(species)
            print(f"  ✅ Added: {taxonomy.get('scientific_name')} | Kingdom: {taxonomy.get('kingdom')} | Class: {taxonomy.get('class')}\n")
            added_count += 1
            
            # Rate limiting - be nice to the API
            time.sleep(0.5)
        
        session.commit()
    
    print(f"📊 Summary: {added_count} added, {skipped_count} skipped, {error_count} errors")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python scripts/populate_species.py <species_file.txt>")
        sys.exit(1)
    
    species_file = Path(sys.argv[1])
    if not species_file.exists():
        print(f"❌ Error: File '{species_file}' not found")
        sys.exit(1)
    
    populate_species(species_file)

