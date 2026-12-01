# Compute ledger

Account: Modal workspace `jomasego`, environment `main`. All runs CPU-only, `cpu=2` (2 physical cores), 4 GiB, **no GPU at any point**.
Rates from Modal's published pricing on 2026-12-01: $0.0000131/physical-core/s and $0.00000222/GiB/s.

Figures below are **billed amounts from Modal's own billing report**, not estimates. Generated 2026-12-01 22:18 UTC on macOS-27.2.1-arm64-arm-64bit-Mach-O.


## Modal — every app, including failures

| app | what it was | wall | cores (measured) | CPU | mem | total |
|---|---|---|---|---|---|---|
| `ap-D8ojSQv7B48jD0Zur9X7vf` | CANONICAL: deployed app, submitted via spawn() | 4982s | 2.07 | $0.13508 | $0.04515 | **$0.18023** |
| `ap-zVjmTk0y4m14l5eytXICmp` | attempt 1: full run, killed by client DNS failure | 2133s | 2.03 | $0.05659 | $0.01892 | **$0.07550** |
| `ap-6vugi2nOMaIvAkE8bkmCqB` | attempt 2: --detach run, cancelled mid-flight | 438s | 2.02 | $0.01160 | $0.00384 | **$0.01544** |
| `ap-jh3OiPOVJfOCfgueGbMNu1` | smoke: volume + streaming validation | 73s | 1.74 | $0.00166 | $0.00056 | **$0.00222** |
| `ap-KKdmKyGopDXlF0RW6PmbAY` | smoke: first end-to-end check of the runner | — | — | $0.00142 | $0.00048 | **$0.00190** |
| `ap-WZSwfhF12zcVNWTujLZsTW` | smoke: startup check after fixing the mount path | — | — | $0.00022 | $0.00002 | **$0.00025** |
| | **total for this paper** | | | | | **$0.27555** |

**Canonical run**: $0.1802 over 4982s of wall time on 2.07 cores (i.i.d. 3607s, trajectory 1226s, constants 115s, analyze 35s).

**Failed attempts and smoke tests**: $0.0953 over 2644s of container wall time. They produced no numbers used in the results.

## Local (no Modal, no cost)

| run | wall | workers | core-seconds |
|---|---|---|---|
| local: i.i.d. run (12 workers) | 540s | 12 | 6480 |
| local: trajectory run (12 workers) | 240s | 12 | 2880 |
| local: seed sensitivity, 3 seeds (4 workers) | 559s | 4 | 2236 |

Local runs used this machine's own cores and are not billed.

## Excluded

Other apps in this Modal workspace belong to a different project (`recmas-*`, including A100 GPU work) and are excluded by the `softbrm-repro-2508.18741` description filter, so every dollar above is attributable to this reproduction.
