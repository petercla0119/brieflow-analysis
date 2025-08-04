#!/bin/bash

# Run the merge rules
snakemake --use-conda --cores all \
    --snakefile "../analysis/seq_processing/Brieflow/workflow/Snakefile" \
    --configfile "config/config.yml" \
    --rerun-triggers mtime \
    --until all_merge -n
