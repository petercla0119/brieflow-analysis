#!/bin/bash

# Fixed preprocessing script that ensures correct directory and paths
# Date: 2025-08-05
# Enhanced: Added dry-run option for previewing workflow execution

set -e  # Exit on any error

# Default values
DRY_RUN=false

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -n|--dry-run)
            DRY_RUN=true
            shift
            ;;
        -h|--help)
            echo "Usage: $0 [-n|--dry-run] [-h|--help]"
            echo ""
            echo "Options:"
            echo "  -n, --dry-run    Run in dry-run mode (show what would be done without executing)"
            echo "  -h, --help       Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0              # Run preprocessing workflow"
            echo "  $0 -n           # Preview preprocessing workflow (dry-run)"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use -h or --help for usage information"
            exit 1
            ;;
    esac
done

# Logging function
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

# Error handling function
handle_error() {
    log "ERROR: An error occurred on line $1"
    log "ERROR: Command that failed: $2"
    exit 1
}

# Set up error handling
trap 'handle_error $LINENO "$BASH_COMMAND"' ERR

# Display execution mode
if [ "$DRY_RUN" = true ]; then
    log "Starting BrieFlow preprocessing in DRY-RUN mode (preview only)..."
else
    log "Starting BrieFlow preprocessing..."
fi

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
log "Script directory: $SCRIPT_DIR"

# Change to the script directory to ensure we're in the right place
cd "$SCRIPT_DIR"
log "Changed to directory: $(pwd)"

# Check if we're in the correct directory
if [ ! -f "config/config.yml" ]; then
    log "ERROR: config.yml not found. Current directory: $(pwd)"
    log "ERROR: Please ensure this script is run from the analysis directory."
    exit 1
fi

# Check if conda is available
if ! command -v conda &> /dev/null; then
    log "ERROR: conda is not installed or not in PATH"
    exit 1
fi

# Activate the conda environment
log "Activating conda environment: brieflow_main_env"
source $(conda info --base)/etc/profile.d/conda.sh
conda activate brieflow_main_env

# Verify snakemake is available
if ! command -v snakemake &> /dev/null; then
    log "ERROR: snakemake not found in brieflow_main_env environment"
    exit 1
fi

log "Snakemake version: $(snakemake --version)"

# Check if required files exist
log "Checking required files..."
if [ ! -f "../brieflow/workflow/Snakefile" ]; then
    log "ERROR: Snakefile not found at ../brieflow/workflow/Snakefile"
    exit 1
fi

if [ ! -f "config/sbs_combo.tsv" ]; then
    log "ERROR: sbs_combo.tsv not found"
    exit 1
fi

if [ ! -f "config/phenotype_combo.tsv" ]; then
    log "ERROR: phenotype_combo.tsv not found"
    exit 1
fi

log "All required files found"

# Validate combo files before proceeding
log "Validating combo file structure..."
if command -v python3 &> /dev/null; then
    if [ -f "validate_combo_files.py" ]; then
        if python3 validate_combo_files.py; then
            log "✅ Combo file validation passed"
        else
            log "❌ Combo file validation failed"
            log "Please fix the validation errors before proceeding"
            log "Run: python3 validate_combo_files.py for details"
            exit 1
        fi
    else
        log "⚠️  Validation script not found, skipping validation"
    fi
else
    log "⚠️  Python3 not available, skipping validation"
fi

# Get absolute paths to ensure they work from any directory
SNAKEFILE_PATH="$(cd "$SCRIPT_DIR/../brieflow/workflow" && pwd)/Snakefile"
CONFIG_PATH="$(cd "$SCRIPT_DIR/config" && pwd)/config.yml"

log "Using Snakefile: $SNAKEFILE_PATH"
log "Using config: $CONFIG_PATH"

# Build snakemake command with appropriate flags
SNAKEMAKE_CMD="snakemake --use-conda --cores all \
    --snakefile \"$SNAKEFILE_PATH\" \
    --configfile \"$CONFIG_PATH\" \
    --rerun-triggers mtime \
    --until all_preprocess"

# Add dry-run flag if requested
if [ "$DRY_RUN" = true ]; then
    SNAKEMAKE_CMD="$SNAKEMAKE_CMD -n"
    log "DRY-RUN MODE: Workflow will be previewed but not executed"
fi

# Run actual preprocessing
log "Starting preprocessing..."
log "Command: $SNAKEMAKE_CMD"

eval $SNAKEMAKE_CMD

if [ $? -eq 0 ]; then
    if [ "$DRY_RUN" = true ]; then
        log "DRY-RUN completed successfully!"
        log "Review the output above to see what would be executed."
        log "Run without -n flag to execute the actual workflow."
    else
        log "Preprocessing completed successfully!"
        log "Output files generated in brieflow_output/preprocess/"
    fi
else
    log "ERROR: Preprocessing failed. Please check the logs."
    exit 1
fi

log "Preprocessing script completed successfully." 