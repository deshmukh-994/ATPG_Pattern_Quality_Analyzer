from __future__ import annotations

from collections import Counter, defaultdict
from typing import Dict, Iterable, List, Set

import pandas as pd

from .models import AnalyzerConfig, Fault, Pattern


class ATPGPatternAnalyzer:
    def __init__(self, patterns: List[Pattern], faults: Dict[str, Fault], config: AnalyzerConfig | None = None):
        self.patterns = patterns
        self.faults = faults
        self.config = config or AnalyzerConfig()
        self.detectable_faults = {
            fid for fid, fault in faults.items() if fault.status in {"detected", "testable", "covered"}
        }
        pattern_faults = set().union(*(p.fault_ids for p in patterns)) if patterns else set()
        self.analysis_universe = self.detectable_faults | pattern_faults

    def pattern_metrics(self) -> pd.DataFrame:
        seen: Set[str] = set()
        rows = []
        total = max(len(self.analysis_universe), 1)

        for index, pattern in enumerate(self.patterns, start=1):
            valid_faults = pattern.fault_ids & self.analysis_universe
            new_faults = valid_faults - seen
            overlap_faults = valid_faults & seen
            seen |= valid_faults
            covered_count = len(valid_faults)

            rows.append({
                "order": index,
                "pattern_id": pattern.pattern_id,
                "vector_id": pattern.vector_id,
                "covered_faults": covered_count,
                "new_faults": len(new_faults),
                "overlap_faults": len(overlap_faults),
                "cumulative_faults": len(seen),
                "cumulative_coverage": round(len(seen) / total, 6),
                "incremental_coverage": round(len(new_faults) / total, 6),
                "redundancy_ratio": round(len(overlap_faults) / covered_count, 6) if covered_count else 0.0,
                "new_fault_ids": ";".join(sorted(new_faults)),
                "overlap_fault_ids": ";".join(sorted(overlap_faults)),
            })

        return pd.DataFrame(rows)

    def _fault_coverage_counts(self) -> Counter:
        counts = Counter()
        for pattern in self.patterns:
            for fault_id in pattern.fault_ids & self.analysis_universe:
                counts[fault_id] += 1
        return counts

    def prune_recommendations(self) -> pd.DataFrame:
        metrics = self.pattern_metrics()
        counts = self._fault_coverage_counts()
        retained_faults = set().union(*(p.fault_ids for p in self.patterns)) if self.patterns else set()
        retained_pattern_ids = {p.pattern_id for p in self.patterns}
        target_fault_count = int(round(len(self.analysis_universe) * self.config.coverage_threshold + 0.499999))

        # Review highest redundancy and lowest contribution first.
        candidates = metrics.sort_values(
            ["new_faults", "redundancy_ratio", "covered_faults"],
            ascending=[True, False, True],
        )

        prune_ids: Set[str] = set()
        fault_to_patterns = defaultdict(set)
        for pattern in self.patterns:
            for fid in pattern.fault_ids & self.analysis_universe:
                fault_to_patterns[fid].add(pattern.pattern_id)

        high_critical_faults = {
            fid for fid, fault in self.faults.items()
            if fault.criticality == "high" and fid in self.analysis_universe
        }

        for _, row in candidates.iterrows():
            pattern = next(p for p in self.patterns if p.pattern_id == row["pattern_id"])
            pattern_faults = pattern.fault_ids & self.analysis_universe
            if len(retained_faults) < target_fault_count:
                continue
            if row["new_faults"] > self.config.min_incremental_faults:
                continue
            if self.config.preserve_high_criticality and pattern_faults & high_critical_faults:
                unique_high = [
                    fid for fid in (pattern_faults & high_critical_faults)
                    if len(fault_to_patterns[fid] - prune_ids) <= 1
                ]
                if unique_high:
                    continue

            removable = all(counts[fid] > 1 for fid in pattern_faults)
            projected_faults = retained_faults - {fid for fid in pattern_faults if counts[fid] == 1}
            if removable and len(projected_faults) >= target_fault_count:
                prune_ids.add(pattern.pattern_id)
                retained_pattern_ids.remove(pattern.pattern_id)
                for fid in pattern_faults:
                    counts[fid] -= 1
                retained_faults = projected_faults

        metrics["prune_candidate"] = metrics["pattern_id"].isin(prune_ids)
        metrics["recommendation"] = metrics["prune_candidate"].map({True: "prune", False: "retain"})
        return metrics.sort_values("order")

    def summary(self) -> dict:
        metrics = self.prune_recommendations()
        covered = set().union(*(p.fault_ids for p in self.patterns)) & self.analysis_universe if self.patterns else set()
        uncovered = self.analysis_universe - covered
        by_model = defaultdict(lambda: {"total": 0, "covered": 0})
        for fid in self.analysis_universe:
            fault = self.faults.get(fid)
            model = fault.fault_model if fault else "unknown"
            by_model[model]["total"] += 1
            if fid in covered:
                by_model[model]["covered"] += 1

        prune_count = int(metrics["prune_candidate"].sum()) if not metrics.empty else 0
        retained_count = len(self.patterns) - prune_count
        return {
            "total_patterns": len(self.patterns),
            "recommended_pruned_patterns": prune_count,
            "recommended_retained_patterns": retained_count,
            "total_faults_in_scope": len(self.analysis_universe),
            "covered_faults": len(covered),
            "uncovered_faults": len(uncovered),
            "coverage": round(len(covered) / max(len(self.analysis_universe), 1), 6),
            "average_redundancy_ratio": round(float(metrics["redundancy_ratio"].mean()), 6) if not metrics.empty else 0.0,
            "fault_model_breakdown": {
                model: {
                    "total": values["total"],
                    "covered": values["covered"],
                    "coverage": round(values["covered"] / max(values["total"], 1), 6),
                }
                for model, values in sorted(by_model.items())
            },
            "top_prune_candidates": metrics[metrics["prune_candidate"]]
                .sort_values(["redundancy_ratio", "covered_faults"], ascending=[False, True])
                .head(10)[["pattern_id", "vector_id", "covered_faults", "new_faults", "redundancy_ratio"]]
                .to_dict(orient="records"),
            "uncovered_fault_ids": sorted(uncovered),
        }

    def retained_patterns(self) -> List[Pattern]:
        metrics = self.prune_recommendations()
        pruned = set(metrics.loc[metrics["prune_candidate"], "pattern_id"])
        return [p for p in self.patterns if p.pattern_id not in pruned]
