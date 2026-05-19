#!/usr/bin/env bash
set -euo pipefail
python -m atpg_analyzer.cli \
  --patterns data/sample_patterns.csv \
  --faults data/sample_faults.csv \
  --out reports \
  --coverage-threshold 0.98 \
  --min-incremental-faults 1
