# One-page summary

**Paper**: *Statistical Complexity of Soft Bellman Residual Minimization*, arXiv:2508.18741, NeurIPS 2026.
**Target**: Table 6, p. 28. **Upstream**: `jajajang/soft-brm-stability` @ `9694ceb6a0213187a74880d7ace3773975bb3f95`.

## Verdict: VERIFIED

| quantity | unit | paper | measured | agree |
|---|---|---|---|---|
| fitted log-log slope, i.i.d., H=16, n ≥ 200 | log-log exponent | −1.00 | **−1.001** | ✅ |
| 95% bootstrap CI | log-log exponent | [−1.05, −0.95] | **[−1.048, −0.954]** | ✅ |
| `n × excess MSBE`, min | dimensionless | 0.385 | **0.385** | ✅ |
| `n × excess MSBE`, max | dimensionless | 0.443 | **0.443** | ✅ |
| regimes with CI excluding −½ | count | all | **4 of 4** | ✅ |

## Cost and wall time

| | |
|---|---|
| Canonical run | 1 CPU container, `cpu=2` (2 physical cores), 4 GiB, no GPU |
| Canonical wall time | **4982 s** (i.i.d. 3607 s, trajectory 1226 s, constants 115 s, analyze 35 s) |
| Canonical cost | **$0.1802** |
| Total for this paper (incl. 2 failed attempts + 4 smokes) | **$0.2756** |
| Wasted on failures | $0.0955 |

## Caveats, stated plainly

* The pipeline is deterministic; re-running reproduces the authors' committed numbers to
  2.2×10⁻¹² relative. This proves the table is what the pinned code produces, not that
  the scaling holds for every seed.
* A 3-seed check (7 configurations each, i.i.d. width-16 only — reduced scope, stated
  here) gives slopes −0.959, −1.000, −0.986: the claim's substance holds, the exact CI
  band does not.
* One randomly drawn 5-state/3-action MDP instance only; nothing outside the tested grid.
