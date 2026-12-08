# Reproduction: statistical complexity of soft Bellman residual minimization

Paper: [*Statistical Complexity of Soft Bellman Residual Minimization*](https://arxiv.org/abs/2508.18741),
NeurIPS 2026. Target: **Table 6, p. 28**. Upstream code pinned at
`9694ceb6a0213187a74880d7ace3773975bb3f95`
([jajajang/soft-brm-stability](https://github.com/jajajang/soft-brm-stability)).

## 1. Claim (verbatim)

> On the 5-state, 3-action soft MDP with i.i.d. data and width-16 networks, excess
> population MSBE decays as n⁻¹: fitted log-log slope over n = 200…6400 is −1.00, 95%
> bootstrap CI [−1.05, −0.95]; n × excess MSBE stays in [0.385, 0.443]; every
> width/data regime has a slope interval excluding −½.

Verdict rule, applied mechanically by `claim.py`: **verified** if the fitted slope over
`n ≥ 200` lies in [−1.05, −0.95] *and* every regime excludes −½; **falsified** if the
CI excludes −1, includes −½, or `n × excess` grows monotonically; otherwise
**inconclusive**.

## 2. Smallest experiment that tests it

Re-run the authors' own four commands unmodified and check the three numbers the claim
names. There is nothing to design: the claim is about a specific published table, so
the smallest faithful test is the authors' pipeline at its own settings — 5-state /
3-action MDP (`β=0.9`, `η=1`), i.i.d. data, widths {8, 16, 32}, `n ∈ {100,…,6400}`,
50 repetitions per `(width, n)`, SGDA with `B=32`, `T=40 000`.

One container, CPU only: `cpu=2`, 4 GiB, no GPU.

```bash
./reproduce.sh --modal     # or: modal run -d modal_app.py
```

The claim's quantities map onto `analyze.py` output as `msbe_slope`, its bootstrap CI,
and `n * msbe_mean` for `n ≥ 200`. We verified that mapping numerically rather than
assuming it: if "excess" meant `msbe − oracle_msbe`, `n × (msbe − oracle)` would be
~0.004 at `n=200` — three orders of magnitude below the claimed band. With
`excess = msbe` the reproduced band is 0.385–0.443 to the digit.

## 3. Paper vs measured

Excess population MSBE (dimensionless), mean over 50 repetitions, i.i.d. data:

| n | H=8 | H=16 | H=32 | `n × msbe` (H=16) | trajectory H=16 |
|---|---|---|---|---|---|
| 100 | 4.798e−03 | 8.335e−03 | 5.076e−03 | 0.834 | 8.194e−03 |
| 200 | 2.287e−03 | 2.198e−03 | 2.242e−03 | 0.440 | 2.303e−03 |
| 400 | 1.117e−03 | 9.836e−04 | 1.114e−03 | 0.393 | 1.027e−03 |
| 800 | 5.251e−04 | 5.154e−04 | 4.893e−04 | 0.412 | 5.378e−04 |
| 1600 | 2.704e−04 | 2.404e−04 | 2.395e−04 | 0.385 | 2.345e−04 |
| 3200 | 1.449e−04 | 1.237e−04 | 1.294e−04 | 0.396 | 1.342e−04 |
| 6400 | 8.227e−05 | 6.917e−05 | 7.110e−05 | 0.443 | 7.602e−05 |

Claim vs measured — the primary regime is i.i.d., width 16, `n ≥ 200`:

| quantity | unit | paper | measured | agree |
|---|---|---|---|---|
| fitted log-log slope of excess MSBE | exponent (log-log) | −1.00 | **−1.001** | ✅ |
| 95% bootstrap CI of that slope | exponent (log-log) | [−1.05, −0.95] | **[−1.048, −0.954]** | ✅ |
| `n × excess MSBE`, min | dimensionless | 0.385 | **0.385** | ✅ |
| `n × excess MSBE`, max | dimensionless | 0.443 | **0.443** | ✅ |
| regimes with slope CI excluding −½ | count | all | **4 of 4** | ✅ |

All four regimes, i.i.d. and single-trajectory (`n ≥ 200`):

| data | H | slope | 95% CI | excludes −½ |
|---|---|---|---|---|
| i.i.d. | 8 | −0.965 | [−1.010, −0.921] | yes |
| i.i.d. | 16 | −1.001 | [−1.048, −0.954] | yes |
| i.i.d. | 32 | −1.007 | [−1.042, −0.972] | yes |
| trajectory | 16 | −0.989 | [−1.033, −0.944] | yes |

## 4. Verdict

**VERIFIED.** Slope −1.001 against a claimed −1.00; CI [−1.048, −0.954] against a
claimed [−1.05, −0.95]; `n × excess MSBE` spanning exactly [0.385, 0.443]; and every
one of the four width/data regimes has a slope interval that excludes −½.

## 5. What this cannot establish

The pipeline is deterministic — every `(width, n)` job is seeded
`seed + 1000*width + n` — and our re-run reproduces the authors' committed
`summary.json` bit-for-bit at reported precision (max relative deviation 2.2e−12,
pure BLAS noise between machines). So this verifies that **the published table is
exactly what the pinned code produces**, which is the reproducibility question the
claim makes. It is not independent statistical evidence, because the same seeds are
reused; a hostile reading is "the table was computed once and we recomputed it again".

To probe that gap we re-ran the i.i.d. width-16 regime under three fresh base seeds
(same protocol, 7 configurations each — i.e. this robustness check is **4 seeds total,
not the paper's single setting repeated at full width coverage**):

| base seed | slope | 95% CI | `n × msbe`, n ≥ 200 | excludes −½ |
|---|---|---|---|---|
| 0 (published) | −1.001 | [−1.048, −0.954] | [0.385, 0.443] | yes |
| 1 | −0.959 | [−0.998, −0.920] | [0.374, 0.491] | yes |
| 2 | −1.000 | [−1.037, −0.961] | [0.372, 0.430] | yes |
| 3 | −0.986 | [−1.029, −0.945] | [0.403, 0.468] | yes |

The substantive claim survives: the slope stays in [−1.00, −0.96], consistent with
`n⁻¹`, and all four intervals sit far from −½. What is **not** seed-invariant is the
exact interval and band — seed 1's upper CI endpoint (−0.920) and its `n × msbe`
ceiling (0.491) fall slightly outside the claimed [−1.05, −0.95] and [0.385, 0.443].
That is expected for a 50-repetition bootstrap at one fixed seed, so we read the exact
interval match as a reproducibility result, not as an interval that holds for every
seed.

This also cannot establish anything about the paper's theory (the stability bounds it
derives), about widths or `n` outside the grid tested, or about the MDP family beyond
this one randomly drawn 5-state/3-action instance.

## 6. Compute ledger

| job | hardware | wall time | estimated cost |
|---|---|---|---|
| `repro-2508.18741` canonical run (`ap-D8ojSQv…`, Modal, deployed + spawned) | 1 CPU container, `cpu=2` (2 physical cores), 4 GiB, **no GPU** | **4982 s** (i.i.d. 3607 s, trajectory 1226 s, constants 115 s, analyze 35 s) | **$0.175** |

Total across all Modal apps for this paper, including the two failed attempts and four
smoke tests: **$0.28**. Local runs used this machine and cost nothing. Details, with
billed amounts taken from Modal's own billing report, are in `LEDGER.md` and
`ledger.csv`.

## Reproduce

### Modal (one command)

```bash
./reproduce.sh --modal
# or, equivalently:
modal run -d modal_app.py          # detached, explicit timeout=14400
modal app logs softbrm-repro-2508.18741
modal volume get softbrm-repro-results latest ./results_modal
```

### Local

```bash
pip install -r requirements.txt
PROCS=2 ./reproduce.sh             # ~83 min on 2 cores; PROCS=12 for faster
```

`SMOKE=1 modal run modal_app.py` runs a ~1 min plumbing check that is explicitly not a
verdict.

## Files

| Path | What it is |
|---|---|
| `reproduce.sh` | End-to-end run and verdict (local, or `--modal`) |
| `modal_app.py` | One-command Modal entry, `cpu=2`, no GPU; streams, persists to a volume |
| `claim.py` | The claim constants and the verdict rule, applied to `summary.json` |
| `upstream/` | Authors' code, byte-identical at `9694ceb` (see `upstream/NOTICE`) |
| `results/results_iid.jsonl`, `results/results_traj.jsonl` | Raw per-repetition output |
| `results/per_repetition.json` | Same, flattened: one record per (data, width, n) with all 50 values |
| `results/summary.json` | Slopes, CIs and means used above |
| `results/seed{1,2,3}_iid.jsonl` | Seed-sensitivity runs |
| `results/stability_vs_n.pdf`, `results/tables.tex` | Authors' figure and tables, regenerated |
| `logs/` | Every run's log, including the failed attempts |
| `LEDGER.md`, `ledger.csv` | Compute ledger, from Modal billing |
| `TRACE.md` | Agent trace: every step, including failures |
| `requirements.txt` | Pinned dependencies |

A Hugging Face Space renders the result
(<https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-2508.18741-jomasego>),
and the full agent trace is published as a public dataset
(<https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/neurips26-repro-2508.18741-trace>);
copies are in `hf/` here.

## Provenance and changes

`upstream/` is a verbatim copy of the authors' four scripts at the pinned commit,
included so the reproduction is self-contained. All credit for design and
implementation is theirs. We added the Modal runner, the claim checker, the ledger and
trace tooling, and the seed check; **we changed nothing about the science** and edited
no result by hand.
