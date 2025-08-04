#!/bin/bash

# Run cluster rules
snakemake --use-conda --cores all \
    --snakefile "../analysis/seq_processing/Brieflow/workflow/Snakefile" \
    --configfile "config/config.yml" \
    --rerun-triggers mtime \
    --keep-going \
    --until all_cluster -n
