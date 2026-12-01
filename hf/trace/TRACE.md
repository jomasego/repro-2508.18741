# Agent trace

Honest record of how this reproduction was produced, in order, including the
failure. Times are local (Europe/CEST) on 2026-12-01. The agent is an autonomous
coding agent working from a written mission brief; every command below ran in a
shell it controlled, and its output is in `logs/`.

## 1. Reconnaissance and credential gate (18:02–18:10)

* Cloned the pinned upstream at `9694ceb6a0213187a74880d7ace3773975bb3f95` and read
  `README.md`, `brm_stability.py`, `analyze.py`. Established that the claim maps onto
  `analyze.py`'s outputs: the summary key `msbe` is what the paper calls "excess
  population MSBE", and `analyze.py` prints `n*msbe` and the bootstrap slope/CI the
  claim quotes.
* Checked credentials before spending anything. Found `GITHUB_TOKEN` returned 401 and
  no Modal service token was present, so execution stopped and the user was asked
  rather than falling back to the personal token on disk.
* User supplied a working GitHub token and authorised use of the existing
  user-scoped Modal token (`research_token`, workspace `jomasego`). **This is a
  deliberate exception to the mission's "service user token" rule, made by the user
  on the record.**

## 2. Local validation (18:10–18:25)

* Smoke test at `--T 500` exposed an upstream edge case: `checkpoints` is filtered to
  `<= T`, so a tiny `T` leaves it empty and the progress print raises `IndexError`.
  Not a bug at the real `T=40000`; we did not need to patch upstream.
* Probe at `H=16, n=200, reps=1, T=40000`: 5.8 s, gradient check 1.19e-09. Confirmed
  the code runs unmodified on this machine (Python 3.9, numpy 2.0.2).
* Mapped the claim's 5-state / 3-action MDP onto the code and confirmed seeds are fixed per
  `(width, n)` job as `seed + 1000*width + n`, so parallelism cannot change results.
* Ran the authors' four commands locally with `--procs 12` (i.i.d. 18:10–18:19,
  trajectory 18:19–18:23, constants 18:23–18:25, `analyze.py` 18:25). Verdict computed
  at 18:25: **VERIFIED**.

## 3. Cheap cross-check against the authors' own artifact (18:26)

Compared our `summary.json` to the one committed upstream: every `msbe_mean` matches
bit-for-bit and every slope/CI matches to all reported digits. This is the strongest
possible reproducibility check here — and also its limit, since identical seeds
reproduce identical numbers. That limit motivated step 5.

## 4. First Modal attempt — FAILED (18:16:40 → 18:52:13, 2133 s)

Launched `modal run modal_app.py` with two defects, both mine:

1. The container captured each subprocess's output instead of streaming it, so the run
   reported nothing until a command finished — no way to see progress.
2. The run was not detached. At 18:52:13 the local client hit a DNS failure
   (`socket.gaierror: nodename nor servname provided`) while heartbeating, and the
   remote job was torn down with it. `modal app list` confirmed the app
   (`ap-zVjmTk0y4m14l5eytXICmp`) stopped 2133 s after creation, mid-way through the
   first command.

**Wasted compute: 2133 s on one `cpu=2` container, $0.075, producing no artifacts.**
No numbers from this attempt are used anywhere in this repository.

A second attempt with `modal run --detach` (app `ap-6vugi2nOMaIvAkE8bkmCqB`,
20:17:18 → 20:24:36, 438 s) was also cancelled — the container logged
`Received a cancellation signal while processing input`. Detaching did not survive
this client being moved to the background.

Fixed properly for the canonical run: `modal deploy` the app, then `submit.py` calls
`Function.spawn()` so the job is a server-side input with no waiting client, and
results are committed to a Modal Volume. Full accounting in `LEDGER.md`.

## 5. Seed sensitivity (18:25–18:55)

Because step 3 shows only that the pipeline is deterministic, ran the i.i.d. width-16
regime (the claimed one) under three fresh base seeds, 7 configurations each, on the
same protocol. Slopes: −1.001 (seed 0), −0.959, −1.000, −0.986. All far from −½, so the
substantive claim is robust; the exact CI endpoints and the `n × msbe` band are not
seed-invariant. Reported in the README rather than used to soften the verdict.

## 6. Canonical Modal run (20:1x, detached)

Rewrote `modal_app.py` to stream, detach safely, and persist artifacts to the
`softbrm-repro-results` volume. Validated with two smoke runs (55 s and ~1 min,
`CPU=2`), then launched the full detached run recorded in `LEDGER.md`.

## What the agent did not do

* Did not modify any upstream file. `upstream/` is byte-identical to the pinned commit.
* Did not tune, filter, or reseed anything to reach the claim.
* Did not use a GPU at any point; all runs were CPU-only, `cpu=2`.
* Did not re-run the failed attempt's numbers into the results; it contributed nothing.
