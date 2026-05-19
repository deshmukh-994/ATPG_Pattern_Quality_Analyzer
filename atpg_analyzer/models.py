from __future__ import annotations

from dataclasses import dataclass, field
from typing import Set


@dataclass(frozen=True)
class Fault:
    fault_id: str
    fault_model: str
    site: str
    status: str = "detected"
    criticality: str = "medium"


@dataclass
class Pattern:
    pattern_id: str
    vector_id: str
    fault_ids: Set[str] = field(default_factory=set)


@dataclass
class AnalyzerConfig:
    coverage_threshold: float = 0.98
    min_incremental_faults: int = 1
    preserve_high_criticality: bool = True
