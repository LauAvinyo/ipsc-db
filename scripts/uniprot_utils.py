"""Shared utilities for UniProt API queries and species matching."""
import sys
import warnings
from pathlib import Path
from typing import Optional
from urllib3.exceptions import InsecureRequestWarning

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
from sqlmodel import Session, select

from models import Species

# Suppress SSL warnings
warnings.filterwarnings('ignore', category=InsecureRequestWarning)


def query_uniprot(gene_symbol: str, reviewed: bool = True) -> list[dict]:
    """Query UniProt API for protein entries."""
    base_url = "https://rest.uniprot.org/uniprotkb/search"
    query = f"gene:{gene_symbol}"
    
    params = {
        "query": query,
        "format": "json",
        "size": 500,
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=30, verify=False)
        if response.status_code != 200:
            return []
        
        data = response.json()
        results = []
        
        for entry in data.get("results", []):
            entry_type = entry.get("entryType", "")
            is_reviewed = "reviewed" in entry_type.lower() or "swiss-prot" in entry_type.lower()
            
            if reviewed and not is_reviewed:
                continue
            
            organism = entry.get("organism", {})
            organism_name = organism.get("scientificName", "")
            
            sequence_data = entry.get("sequence", {})
            sequence = sequence_data.get("value", "") if isinstance(sequence_data, dict) else ""
            seq_length = sequence_data.get("length", 0) if isinstance(sequence_data, dict) else 0
            
            if not sequence:
                continue
            
            results.append({
                "uniprot_id": entry.get("primaryAccession"),
                "organism_name": organism_name,
                "sequence": sequence,
                "sequence_length": seq_length,
                "reviewed": is_reviewed,
            })
        
        return results
    except requests.RequestException:
        return []


def find_species_by_name(session: Session, organism_name: str) -> Species | None:
    """Find species in database by scientific name - tries multiple matching strategies."""
    # Try exact match first
    species = session.exec(
        select(Species).where(Species.scientific_name == organism_name)
    ).first()
    
    if species:
        return species
    
    # Try partial match (genus + species) - split by space
    parts = organism_name.split()
    if len(parts) >= 2:
        genus_species = f"{parts[0]} {parts[1]}"
        species = session.exec(
            select(Species).where(Species.scientific_name == genus_species)
        ).first()
        if species:
            return species
    
    # Try case-insensitive match
    all_species = session.exec(select(Species)).all()
    for sp in all_species:
        if sp.scientific_name and organism_name.lower() == sp.scientific_name.lower():
            return sp
        
        # Try matching just genus + species (first two words)
        if sp.scientific_name:
            sp_parts = sp.scientific_name.split()
            if len(sp_parts) >= 2 and len(parts) >= 2:
                if sp_parts[0].lower() == parts[0].lower() and sp_parts[1].lower() == parts[1].lower():
                    return sp
    
    return None
