---
license: mit
language:
  - en
tags:
  - reproducibility
  - agent-trace
  - neurips-2026-repro
pretty_name: "Agent trace: reproduction of arXiv:2508.18741 Table 6"
---

# Agent trace — reproduction of arXiv:2508.18741, Table 6

Full trace of an autonomous agent reproducing Table 6 (p. 28) of
[*Statistical Complexity of Soft Bellman Residual Minimization*](https://arxiv.org/abs/2508.18741),
including the failures, not just the final run.

**Verdict: VERIFIED.** Slope −1.001 (paper −1.00), CI [−1.048, −0.954]
(paper [−1.05, −0.95]), `n × excess MSBE` exactly [0.385, 0.443], all 4 regimes
exclude −½.

* Code and results: <https://github.com/jomasego/repro-2508.18741>
* Rendered result: <https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/neurips26-repro-2508.18741-jomasego>

## What is here

| File | What it is |
|---|---|
| `TRACE.md` | The narrative trace: every step in order, including the two failed Modal runs |
| `commands.md` | The exact commands, in order, with what each established |
| `logs/` | Raw logs: local runs, seed runs, and the Modal container/app logs |
| `logs/modal_run.log` | The stack trace of the **first failure** (client DNS death) |
| `logs/modal_detach_launch.log` | The second failure (`--detach` cancelled mid-flight) |
| `LEDGER.md`, `ledger.csv` | Billed compute per app, from Modal's own billing report |
| `results/per_repetition.json` | Per-repetition values behind every reported mean |
| `claim.py` | The claim constants and the mechanical verdict rule |
| `modal_app.py`, `reproduce.sh` | The runner and the end-to-end script |
| `SUMMARY.md` | One-page numbers: paper vs measured, wall time, spend |

## Honest notes

* The reproduction is **deterministic**: re-running reproduces the authors' committed
  `summary.json` to 2.2×10⁻¹² relative. That verifies the table is what the pinned code
  produces; it is not independent statistical evidence. A 3-seed robustness check is
  included and reported alongside, not instead.
* Two Modal attempts failed for reasons unrelated to the science (a local DNS failure
  killed attempt 1; attempt 2's `--detach` run was cancelled). Both are logged here and
  both are billed in the ledger. **$0.0955 of the $0.2756 total bought no results.**
* No GPU was used at any point. Every container was `cpu=2`, 4 GiB.

## Cite this trace

```
jomasego (2026). Agent trace: reproduction of arXiv:2508.18741 Table 6.
Hugging Face dataset. https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/neurips26-repro-2508.18741-trace
```
