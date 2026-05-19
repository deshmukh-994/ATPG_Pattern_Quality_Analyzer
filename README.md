# ATPG Pattern Quality Analyzer | Tessent | Python

A project-ready Python tool that evaluates ATPG pattern effectiveness against fault models. It detects overlapping fault coverage, identifies inefficient vectors, recommends pruning candidates, and produces actionable reports to help refine constraints and stabilize test coverage closure.

The sample format is intentionally simple and works well for exported or post-processed Tessent ATPG coverage data.

## Features

- Analyze ATPG pattern effectiveness against fault metadata and fault models
- Measure incremental and cumulative fault coverage per vector
- Detect overlapping/redundant coverage across pattern sets
- Recommend vectors to prune while preserving a target coverage threshold
- Flag low-value vectors and uncovered/unstable fault classes
- Export reports as Markdown, JSON, and CSV
- Includes sample data and unit tests

## Project layout

```text
atpg_pattern_quality_analyzer/
├── atpg_analyzer/
│   ├── analyzer.py
│   ├── cli.py
│   ├── models.py
│   ├── parser.py
│   └── report.py
├── data/
│   ├── sample_faults.csv
│   └── sample_patterns.csv
├── examples/
│   └── run_sample.sh
├── tests/
│   └── test_analyzer.py
├── requirements.txt
├── pyproject.toml
└── README.md
```

## Input files

### `patterns.csv`

Required columns:

```csv
pattern_id,vector_id,fault_ids
P001,V001,F001;F002;F003
P002,V002,F003;F004
```

### `faults.csv`

Required columns:

```csv
fault_id,fault_model,site,status,criticality
F001,stuck-at,U_CORE/u1/A,detected,high
F002,transition,U_CORE/u2/Z,detected,medium
```

`status` may be `detected`, `undetected`, `unobservable`, `aborted`, or any project-specific label.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .

atpg-analyze \
  --patterns data/sample_patterns.csv \
  --faults data/sample_faults.csv \
  --out reports \
  --coverage-threshold 0.98 \
  --min-incremental-faults 2
```

Or run directly without installing:

```bash
python -m atpg_analyzer.cli --patterns data/sample_patterns.csv --faults data/sample_faults.csv --out reports
```

## Outputs

The analyzer writes:

- `summary.md` — human-readable quality report
- `summary.json` — machine-readable metrics
- `pattern_metrics.csv` — per-vector incremental, overlap, and pruning information
- `pruned_patterns.csv` — recommended retained pattern set

## Example interpretation

Key fields in `pattern_metrics.csv`:

- `covered_faults`: faults covered by the vector
- `new_faults`: faults first detected by this vector in input order
- `overlap_faults`: faults already covered by previous vectors
- `incremental_coverage`: `new_faults / total detected faults`
- `redundancy_ratio`: `overlap_faults / covered_faults`
- `prune_candidate`: whether the vector can likely be removed while preserving target coverage

## Notes for Tessent flows

Most Tessent environments can export or derive pattern-to-fault coverage from simulation or report data. Convert those reports into the simple CSV schema above, then run this analyzer as a post-ATPG quality gate. The project is intentionally dependency-light so it can run in CI or EDA farm environments.
