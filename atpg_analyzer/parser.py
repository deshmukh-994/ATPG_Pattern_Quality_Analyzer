from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List, Set

from .models import Fault, Pattern


def _split_faults(value: str) -> Set[str]:
    if value is None:
        return set()
    normalized = value.replace("|", ";").replace(",", ";")
    return {item.strip() for item in normalized.split(";") if item.strip()}


def load_patterns(path: str | Path) -> List[Pattern]:
    path = Path(path)
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        required = {"pattern_id", "vector_id", "fault_ids"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Pattern file is missing required columns: {sorted(missing)}")
        patterns = [
            Pattern(
                pattern_id=row["pattern_id"].strip(),
                vector_id=row["vector_id"].strip(),
                fault_ids=_split_faults(row.get("fault_ids", "")),
            )
            for row in reader
        ]
    if not patterns:
        raise ValueError(f"No patterns found in {path}")
    return patterns


def load_faults(path: str | Path) -> Dict[str, Fault]:
    path = Path(path)
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        required = {"fault_id", "fault_model", "site"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Fault file is missing required columns: {sorted(missing)}")
        faults: Dict[str, Fault] = {}
        for row in reader:
            fault_id = row["fault_id"].strip()
            faults[fault_id] = Fault(
                fault_id=fault_id,
                fault_model=row["fault_model"].strip(),
                site=row["site"].strip(),
                status=(row.get("status") or "detected").strip().lower(),
                criticality=(row.get("criticality") or "medium").strip().lower(),
            )
    if not faults:
        raise ValueError(f"No faults found in {path}")
    return faults
