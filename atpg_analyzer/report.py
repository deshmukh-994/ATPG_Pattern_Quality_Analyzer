from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from .analyzer import ATPGPatternAnalyzer


def write_reports(analyzer: ATPGPatternAnalyzer, out_dir: str | Path) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    metrics = analyzer.prune_recommendations()
    summary = analyzer.summary()

    metrics.to_csv(out / "pattern_metrics.csv", index=False)
    with (out / "summary.json").open("w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)

    retained_rows = []
    for pattern in analyzer.retained_patterns():
        retained_rows.append({
            "pattern_id": pattern.pattern_id,
            "vector_id": pattern.vector_id,
            "fault_ids": ";".join(sorted(pattern.fault_ids)),
        })
    pd.DataFrame(retained_rows).to_csv(out / "pruned_patterns.csv", index=False)

    lines = [
        "# ATPG Pattern Quality Report",
        "",
        f"Total patterns analyzed: **{summary['total_patterns']}**",
        f"Recommended vectors to prune: **{summary['recommended_pruned_patterns']}**",
        f"Recommended retained vectors: **{summary['recommended_retained_patterns']}**",
        f"Faults in scope: **{summary['total_faults_in_scope']}**",
        f"Covered faults: **{summary['covered_faults']}**",
        f"Uncovered faults: **{summary['uncovered_faults']}**",
        f"Overall coverage: **{summary['coverage']:.2%}**",
        f"Average redundancy ratio: **{summary['average_redundancy_ratio']:.2%}**",
        "",
        "## Fault model breakdown",
        "",
        "| Fault model | Total | Covered | Coverage |",
        "|---|---:|---:|---:|",
    ]
    for model, values in summary["fault_model_breakdown"].items():
        lines.append(f"| {model} | {values['total']} | {values['covered']} | {values['coverage']:.2%} |")

    lines.extend(["", "## Top prune candidates", ""])
    if summary["top_prune_candidates"]:
        lines.extend(["| Pattern | Vector | Covered | New | Redundancy |", "|---|---|---:|---:|---:|"])
        for row in summary["top_prune_candidates"]:
            lines.append(
                f"| {row['pattern_id']} | {row['vector_id']} | {row['covered_faults']} | "
                f"{row['new_faults']} | {row['redundancy_ratio']:.2%} |"
            )
    else:
        lines.append("No safe pruning candidates found for the configured threshold.")

    lines.extend(["", "## Actionable insights", ""])
    if summary["recommended_pruned_patterns"] > 0:
        lines.append("- Remove or demote recommended prune candidates before re-running fault simulation to reduce runtime and test application cost.")
    if summary["uncovered_faults"] > 0:
        lines.append("- Review uncovered faults for constraint masking, unreachable logic, X-propagation, or test point opportunities.")
    if summary["average_redundancy_ratio"] > 0.5:
        lines.append("- Pattern set has high overlap; review ATPG compaction settings and constraint aggressiveness.")
    lines.append("- Track this report in CI to catch coverage instability across ATPG regressions.")

    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
