from __future__ import annotations

import argparse
from pathlib import Path

from .analyzer import ATPGPatternAnalyzer
from .models import AnalyzerConfig
from .parser import load_faults, load_patterns
from .report import write_reports


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Analyze ATPG/Tessent pattern quality and recommend pruning candidates.")
    parser.add_argument("--patterns", required=True, help="CSV with pattern_id, vector_id, fault_ids columns")
    parser.add_argument("--faults", required=True, help="CSV with fault_id, fault_model, site columns")
    parser.add_argument("--out", default="reports", help="Output report directory")
    parser.add_argument("--coverage-threshold", type=float, default=0.98, help="Minimum coverage to preserve after pruning")
    parser.add_argument("--min-incremental-faults", type=int, default=1, help="Max new faults for prune candidate review")
    parser.add_argument("--allow-high-criticality-prune", action="store_true", help="Allow pruning vectors touching high-criticality faults")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config = AnalyzerConfig(
        coverage_threshold=args.coverage_threshold,
        min_incremental_faults=args.min_incremental_faults,
        preserve_high_criticality=not args.allow_high_criticality_prune,
    )
    patterns = load_patterns(args.patterns)
    faults = load_faults(args.faults)
    analyzer = ATPGPatternAnalyzer(patterns, faults, config)
    write_reports(analyzer, Path(args.out))
    summary = analyzer.summary()
    print(f"Analyzed {summary['total_patterns']} patterns")
    print(f"Coverage: {summary['coverage']:.2%}")
    print(f"Recommended pruning: {summary['recommended_pruned_patterns']} vectors")
    print(f"Reports written to: {Path(args.out).resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
