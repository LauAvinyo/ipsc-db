#!/bin/bash
# Complete workflow: Recreate DB, add species, add SOX2, and visualize MSA

set -e  # Exit on error

cd "$(dirname "$0")/.."

echo "=========================================="
echo "Step 1: Recreating database..."
echo "=========================================="
python scripts/recreate_db.py <<EOF
yes
EOF

echo ""
echo "=========================================="
echo "Step 2: Populating species table..."
echo "=========================================="
python scripts/populate_species.py species_list.txt

echo ""
echo "=========================================="
echo "Step 3: Adding SOX2 protein and sequences..."
echo "=========================================="
python scripts/populate_proteins.py SOX2

echo ""
echo "=========================================="
echo "Step 4a: Exporting sequences to FASTA..."
echo "=========================================="
python cli.py msa export-fasta SOX2_PROTEIN --output unaligned.fasta

echo ""
echo "=========================================="
echo "Step 4b: Aligning sequences..."
echo "=========================================="
python cli.py msa align unaligned.fasta --output aligned.fasta

echo ""
echo "=========================================="
echo "Step 4c: Visualizing alignment..."
echo "=========================================="
python cli.py msa visualize aligned.fasta --output sox2_msa.png

echo ""
echo "=========================================="
echo "✅ Complete! MSA visualization saved to: sox2_msa.png"
echo "=========================================="
