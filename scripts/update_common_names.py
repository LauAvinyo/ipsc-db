#!/usr/bin/env python3
"""Update existing species records with common names from GBIF API."""
import sys
import time
import warnings
from pathlib import Path
from typing import Optional
from urllib3.exceptions import InsecureRequestWarning

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
from sqlmodel import Session, select

from db import engine, init_db
from models import Species

# Suppress SSL warnings
warnings.filterwarnings('ignore', category=InsecureRequestWarning)


def fetch_common_name_from_gbif(scientific_name: str) -> Optional[str]:
    """Fetch common name from GBIF API."""
    url = "https://api.gbif.org/v1/species/match"
    params = {"name": scientific_name, "verbose": "true"}
    
    try:
        response = requests.get(url, params=params, timeout=10, verify=False)
        response.raise_for_status()
        data = response.json()
        
        if data.get("matchType") in ["EXACT", "FUZZY"]:
            species_key = data.get("speciesKey") or data.get("key")
            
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
                                return item.get("vernacularName")
                        # If no English, use first available
                        if vern_data.get("results"):
                            return vern_data["results"][0].get("vernacularName")
                except requests.RequestException:
                    pass
    except requests.RequestException:
        pass
    
    return None


def update_common_names() -> None:
    """Update all species records with common names from GBIF."""
    init_db()
    
    with Session(engine) as session:
        # Get all species without common names
        species_list = session.exec(
            select(Species).where(Species.common_name.is_(None))
        ).all()
        
        if not species_list:
            print("✅ All species already have common names!")
            return
        
        print(f"Found {len(species_list)} species without common names\n")
        
        updated_count = 0
        not_found_count = 0
        
        for species in species_list:
            if not species.scientific_name:
                continue
            
            print(f"Updating: {species.scientific_name} ({species.species_id})")
            
            common_name = fetch_common_name_from_gbif(species.scientific_name)
            
            if common_name:
                species.common_name = common_name
                print(f"  ✅ Added: {common_name}")
                updated_count += 1
            else:
                print(f"  ⚠️  No common name found")
                not_found_count += 1
            
            # Rate limiting
            time.sleep(0.5)
            print()
        
        session.commit()
        
        print(f"📊 Summary: {updated_count} updated, {not_found_count} not found")


if __name__ == "__main__":
    update_common_names()
