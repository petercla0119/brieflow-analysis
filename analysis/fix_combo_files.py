#!/usr/bin/env python3
"""
Script to fix missing 'plate' column in combo TSV files.
This resolves the Snakemake wildcard error: "No values given for wildcard 'plate'"
"""

import sys
from pathlib import Path

# Add the brieflow workflow lib directory to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "brieflow" / "workflow" / "lib"))

from shared.file_utils import fix_combo_file

def main():
    """Main function to fix both combo files."""
    config_dir = Path("config")
    
    # Fix SBS combo file
    sbs_input = config_dir / "sbs_combo.tsv"
    sbs_output = config_dir / "sbs_combo_fixed.tsv"
    
    if sbs_input.exists():
        fix_combo_file(sbs_input, sbs_output)
        
        # Backup original and replace with fixed version
        backup_file = config_dir / "sbs_combo.tsv.backup"
        sbs_input.rename(backup_file)
        sbs_output.rename(sbs_input)
        print(f"Original SBS file backed up to: {backup_file}")
    else:
        print(f"Warning: {sbs_input} not found")
    
    # Fix phenotype combo file
    phenotype_input = config_dir / "phenotype_combo.tsv"
    phenotype_output = config_dir / "phenotype_combo_fixed.tsv"
    
    if phenotype_input.exists():
        fix_combo_file(phenotype_input, phenotype_output)
        
        # Backup original and replace with fixed version
        backup_file = config_dir / "phenotype_combo.tsv.backup"
        phenotype_input.rename(backup_file)
        phenotype_output.rename(phenotype_input)
        print(f"Original phenotype file backed up to: {backup_file}")
    else:
        print(f"Warning: {phenotype_input} not found")
    
    print("\nCombo files fixed successfully!")
    print("You can now run the preprocessing script again.")

if __name__ == "__main__":
    main() 