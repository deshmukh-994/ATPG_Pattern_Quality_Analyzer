# ATPG Pattern Quality Report

Total patterns analyzed: **10**
Recommended vectors to prune: **5**
Recommended retained vectors: **5**
Faults in scope: **11**
Covered faults: **11**
Uncovered faults: **0**
Overall coverage: **100.00%**
Average redundancy ratio: **58.33%**

## Fault model breakdown

| Fault model | Total | Covered | Coverage |
|---|---:|---:|---:|
| bridging | 2 | 2 | 100.00% |
| path-delay | 2 | 2 | 100.00% |
| stuck-at | 3 | 3 | 100.00% |
| transition | 4 | 4 | 100.00% |

## Top prune candidates

| Pattern | Vector | Covered | New | Redundancy |
|---|---|---:|---:|---:|
| P010 | V010 | 1 | 0 | 100.00% |
| P006 | V006 | 2 | 0 | 100.00% |
| P003 | V003 | 3 | 0 | 100.00% |
| P009 | V009 | 3 | 0 | 100.00% |
| P004 | V004 | 2 | 1 | 50.00% |

## Actionable insights

- Remove or demote recommended prune candidates before re-running fault simulation to reduce runtime and test application cost.
- Pattern set has high overlap; review ATPG compaction settings and constraint aggressiveness.
- Track this report in CI to catch coverage instability across ATPG regressions.
