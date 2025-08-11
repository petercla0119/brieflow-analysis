#!/usr/bin/env python3
"""
Validation script for combo files before Snakemake workflow execution.
This script checks the structure and content of combo files to prevent wildcard errors.
"""

import sys
import pandas as pd
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ComboFileValidator:
    """Validator for combo files to ensure they meet Snakemake wildcard requirements."""
    
    def __init__(self, config_dir: Path):
        self.config_dir = config_dir
        self.required_columns = {
            'sbs_combo.tsv': ['plate', 'cycle', 'well', 'point', 'tile', 'channel'],
            'phenotype_combo.tsv': ['plate', 'round', 'well', 'point', 'tile', 'channel']
        }
        self.expected_data_types = {
            'plate': int,
            'well': int,
            'point': int,
            'tile': int,
            'cycle': int,
            'round': int,
            'channel': str
        }
    
    def validate_file_structure(self, filename: str) -> Tuple[bool, List[str]]:
        """Validate that a combo file has the required structure."""
        file_path = self.config_dir / filename
        
        if not file_path.exists():
            return False, [f"File {filename} does not exist"]
        
        try:
            df = pd.read_csv(file_path, sep='\t')
        except Exception as e:
            return False, [f"Failed to read {filename}: {str(e)}"]
        
        errors = []
        
        # Check required columns
        required_cols = self.required_columns.get(filename, [])
        missing_cols = set(required_cols) - set(df.columns)
        if missing_cols:
            errors.append(f"Missing required columns: {list(missing_cols)}")
        
        # Check for unexpected columns
        unexpected_cols = set(df.columns) - set(required_cols)
        if unexpected_cols:
            errors.append(f"Unexpected columns found: {list(unexpected_cols)}")
        
        # Check data types
        for col in df.columns:
            if col in self.expected_data_types:
                expected_type = self.expected_data_types[col]
                if not self._check_column_type(df[col], expected_type):
                    errors.append(f"Column '{col}' has incorrect data type. Expected {expected_type.__name__}")
        
        # Check for empty data
        if df.empty:
            errors.append("File contains no data")
        
        # Check for missing values in critical columns
        critical_cols = ['plate', 'well', 'tile']
        for col in critical_cols:
            if col in df.columns and df[col].isnull().any():
                errors.append(f"Column '{col}' contains missing values")
        
        return len(errors) == 0, errors
    
    def _check_column_type(self, series: pd.Series, expected_type: type) -> bool:
        """Check if a pandas series matches the expected data type."""
        if expected_type == int:
            # Check if all non-null values can be converted to int
            try:
                series.dropna().astype(int)
                return True
            except (ValueError, TypeError):
                return False
        elif expected_type == str:
            # Check if all non-null values are strings
            return series.dropna().apply(lambda x: isinstance(x, str)).all()
        return True
    
    def validate_wildcard_consistency(self) -> Tuple[bool, List[str]]:
        """Validate that wildcard combinations are consistent across files."""
        errors = []
        
        # Load both files
        try:
            sbs_df = pd.read_csv(self.config_dir / 'sbs_combo.tsv', sep='\t')
            phenotype_df = pd.read_csv(self.config_dir / 'phenotype_combo.tsv', sep='\t')
        except Exception as e:
            return False, [f"Failed to load combo files: {str(e)}"]
        
        # Check that plate values are consistent
        if 'plate' in sbs_df.columns and 'plate' in phenotype_df.columns:
            sbs_plates = set(sbs_df['plate'].unique())
            phenotype_plates = set(phenotype_df['plate'].unique())
            
            if sbs_plates != phenotype_plates:
                errors.append(f"Plate values inconsistent: SBS has {sbs_plates}, Phenotype has {phenotype_plates}")
        
        # Check that well values are consistent
        if 'well' in sbs_df.columns and 'well' in phenotype_df.columns:
            sbs_wells = set(sbs_df['well'].unique())
            phenotype_wells = set(phenotype_df['well'].unique())
            
            if sbs_wells != phenotype_wells:
                errors.append(f"Well values inconsistent: SBS has {sbs_wells}, Phenotype has {phenotype_wells}")
        
        return len(errors) == 0, errors
    
    def generate_validation_report(self) -> Dict[str, any]:
        """Generate a comprehensive validation report."""
        report = {
            'overall_status': 'PASS',
            'files_validated': [],
            'errors': [],
            'warnings': []
        }
        
        # Validate individual files
        for filename in self.required_columns.keys():
            is_valid, errors = self.validate_file_structure(filename)
            file_report = {
                'filename': filename,
                'valid': is_valid,
                'errors': errors
            }
            report['files_validated'].append(file_report)
            
            if not is_valid:
                report['overall_status'] = 'FAIL'
                report['errors'].extend([f"{filename}: {error}" for error in errors])
        
        # Validate wildcard consistency
        is_consistent, consistency_errors = self.validate_wildcard_consistency()
        if not is_consistent:
            report['overall_status'] = 'FAIL'
            report['errors'].extend(consistency_errors)
        
        return report
    
    def print_validation_report(self, report: Dict[str, any]):
        """Print a formatted validation report."""
        print("=" * 60)
        print("COBO FILES VALIDATION REPORT")
        print("=" * 60)
        print(f"Overall Status: {report['overall_status']}")
        print()
        
        # File validation results
        print("File Validation Results:")
        print("-" * 30)
        for file_report in report['files_validated']:
            status = "✅ PASS" if file_report['valid'] else "❌ FAIL"
            print(f"{file_report['filename']}: {status}")
            if file_report['errors']:
                for error in file_report['errors']:
                    print(f"  └─ {error}")
        print()
        
        # Overall errors
        if report['errors']:
            print("Validation Errors:")
            print("-" * 20)
            for error in report['errors']:
                print(f"❌ {error}")
            print()
        
        # Recommendations
        if report['overall_status'] == 'FAIL':
            print("Recommendations:")
            print("-" * 20)
            print("1. Fix the errors listed above")
            print("2. Ensure all required columns are present")
            print("3. Check data types match expected values")
            print("4. Verify wildcard consistency across files")
            print("5. Run validation again before executing workflow")
        else:
            print("✅ All validation checks passed! You can now run the Snakemake workflow.")
        
        print("=" * 60)

def main():
    """Main validation function."""
    config_dir = Path("config")
    
    if not config_dir.exists():
        logger.error("Config directory not found. Please run from the analysis directory.")
        sys.exit(1)
    
    validator = ComboFileValidator(config_dir)
    report = validator.generate_validation_report()
    validator.print_validation_report(report)
    
    # Exit with appropriate code
    if report['overall_status'] == 'FAIL':
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main() 