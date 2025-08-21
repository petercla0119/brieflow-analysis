#!/bin/bash

source $(conda info --base)/etc/profile.d/conda.sh
conda activate brieflow_main_env

# Determine repository root (one level up from this script's directory)
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# Run only the preprocess rules
snakemake --use-conda --cores all \
    --snakefile "$REPO_ROOT/brieflow/workflow/Snakefile" \
    --configfile "$REPO_ROOT/config/config.yml" \
    --rerun-triggers mtime \
    --until all_preprocess \
    "$@"
