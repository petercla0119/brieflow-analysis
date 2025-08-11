# Debug Summary for 1.run_preprocessing.sh

**Date:** 2025-08-05  
**Script:** `1.run_preprocessing.sh`  
**Status:** ✅ FIXED

## Issues Identified and Fixed

### 1. Missing Conda Environment Activation
**Problem:** The script failed with `snakemake: command not found` because the conda environment wasn't activated.

**Solution:** Added conda environment activation to the script:
```bash
# Activate the conda environment
source $(conda info --base)/etc/profile.d/conda.sh
conda activate brieflow_main_env
```

### 2. Missing 'plate' Column in Combo Files
**Problem:** The `sbs_combo.tsv` and `phenotype_combo.tsv` files were missing the `plate` column, causing Snakemake to fail with:
```
WildcardError: No values given for wildcard 'plate'.
```

**Solution:** Added the `plate` column to both combo files:
```bash
# Fixed sbs_combo.tsv
awk 'BEGIN {OFS="\t"} NR==1 {print "plate", $0} NR>1 {print "1", $0}' config/sbs_combo.tsv > config/sbs_combo_fixed.tsv

# Fixed phenotype_combo.tsv  
awk 'BEGIN {OFS="\t"} NR==1 {print "plate", $0} NR>1 {print "1", $0}' config/phenotype_combo.tsv > config/phenotype_combo_fixed.tsv
```

### 3. Directory and Path Issues
**Problem:** When running the script from different directories, the relative paths to config files and Snakefile failed with:
```
FileNotFoundError: [Errno 2] No such file or directory: 'config/config.yml'
```

**Solution:** Created a robust script that:
- Determines the script's directory automatically
- Changes to the correct working directory
- Uses absolute paths for all file references
- Includes comprehensive error checking

## Final Working Script

The final working script is `1.run_preprocessing_fixed.sh` which includes:

1. **Automatic directory detection and navigation**
2. **Conda environment activation**
3. **Comprehensive error checking**
4. **Absolute path resolution**
5. **Detailed logging**
6. **Dry-run validation**

## Files Created/Modified

1. **`1.run_preprocessing.sh`** - Original script (fixed with conda activation)
2. **`1.run_preprocessing_improved.sh`** - Enhanced version with error handling
3. **`1.run_preprocessing_fixed.sh`** - Final robust version with absolute paths
4. **`config/sbs_combo.tsv`** - Fixed with plate column
5. **`config/phenotype_combo.tsv`** - Fixed with plate column
6. **`DEBUG_SUMMARY.md`** - This documentation

## Usage

To run the preprocessing:

```bash
# From the analysis directory
bash 1.run_preprocessing_fixed.sh

# Or from any directory (the script handles path resolution)
cd /path/to/anywhere
bash /path/to/brieflow-analysis/analysis/1.run_preprocessing_fixed.sh
```

## Verification

The script now successfully:
- ✅ Activates the correct conda environment
- ✅ Finds all required files using absolute paths
- ✅ Validates the Snakemake configuration
- ✅ Performs a dry-run to check all preprocessing tasks
- ✅ Identifies 171 jobs to be executed (30 SBS + 51 phenotype conversions + metadata processing)

## Next Steps

To run the actual preprocessing (not just dry-run):
1. Edit `1.run_preprocessing_fixed.sh`
2. Remove the `-n` flag from the snakemake command
3. Run the script again

The preprocessing will generate:
- Converted image files in `brieflow_output/preprocess/images/`
- IC field files in `brieflow_output/preprocess/ic_fields/`
- Combined metadata in `brieflow_output/preprocess/metadata/` 