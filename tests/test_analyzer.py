from atpg_analyzer.analyzer import ATPGPatternAnalyzer
from atpg_analyzer.models import AnalyzerConfig, Fault, Pattern


def test_metrics_incremental_coverage():
    faults = {
        "F1": Fault("F1", "stuck-at", "u/a"),
        "F2": Fault("F2", "stuck-at", "u/b"),
        "F3": Fault("F3", "transition", "u/c"),
    }
    patterns = [
        Pattern("P1", "V1", {"F1", "F2"}),
        Pattern("P2", "V2", {"F2", "F3"}),
    ]
    analyzer = ATPGPatternAnalyzer(patterns, faults)
    metrics = analyzer.pattern_metrics()
    assert metrics.loc[0, "new_faults"] == 2
    assert metrics.loc[1, "new_faults"] == 1
    assert metrics.loc[1, "overlap_faults"] == 1
    assert analyzer.summary()["coverage"] == 1.0


def test_prune_redundant_pattern():
    faults = {
        "F1": Fault("F1", "stuck-at", "u/a", criticality="low"),
        "F2": Fault("F2", "stuck-at", "u/b", criticality="low"),
    }
    patterns = [
        Pattern("P1", "V1", {"F1", "F2"}),
        Pattern("P2", "V2", {"F1", "F2"}),
    ]
    analyzer = ATPGPatternAnalyzer(
        patterns,
        faults,
        AnalyzerConfig(coverage_threshold=1.0, min_incremental_faults=0, preserve_high_criticality=False),
    )
    summary = analyzer.summary()
    assert summary["recommended_pruned_patterns"] == 1
    assert summary["recommended_retained_patterns"] == 1
