# Exact commands, in order

Every shell command that produced a result or a failure, in the order it ran, with what
it established. Times are Europe/CEST, 2026-12-01.

## Reconnaissance

```bash
git clone https://github.com/jajajang/soft-brm-stability
git checkout 9694ceb6a0213187a74880d7ace3773975bb3f95
```
Pinned the upstream. Confirmed in `brm_stability.py` that seeds are fixed per
`(width, n)` as `seed + 1000*width + n`, so parallelism cannot change results.

```bash
gh auth status; curl -H "Authorization: Bearer $GITHUB_TOKEN" https://api.github.com/user
modal token info
```
Gate before spending: `GITHUB_TOKEN` was 401 and no Modal service token was present, so
the run stopped and asked. The user supplied a working GitHub token and authorised the
existing user-scoped Modal token.

## Local validation

```bash
OMP_NUM_THREADS=1 python3 brm_stability.py --widths 8 --ns 100 200 --reps 2 --T 500 --out /tmp/smoke.jsonl
# FAILED: IndexError — checkpoints is filtered to <= T, so T=500 leaves it empty.
# Not a bug at T=40000; upstream was not patched.

OMP_NUM_THREADS=1 python3 brm_stability.py --widths 16 --ns 200 --reps 1 --T 40000 --procs 1 --out /tmp/probe.jsonl
# 5.8 s, gradient check 1.19e-09 -> code runs unmodified.
```

## The recorded local run (12 workers)

```bash
python3 brm_stability.py --widths 8 16 32 --data iid        --out results/results_iid.jsonl  --procs 12
python3 brm_stability.py --widths 16      --data trajectory --out results/results_traj.jsonl --procs 12
python3 constants.py 16 800 results/constants_H16_n800.json
python3 upstream/analyze.py results/results_iid.jsonl results/results_traj.jsonl
```
Verdict computed at 18:25. Cross-checked against the authors' committed `summary.json`:
every `msbe_mean` identical, every slope/CI identical to all reported digits.

## Seed sensitivity

```bash
for s in 1 2 3; do
  python3 brm_stability.py --widths 16 --data iid --seed $s --procs 4 --out results/seed${s}_iid.jsonl
done
```
Slopes: −1.001 (seed 0), −0.959, −1.000, −0.986.

## Modal attempt 1 — FAILED

```bash
modal run modal_app.py           # launched 18:16:40
```
Container captured subprocess output (no progress) and was not detached. At 18:52:13 the
client died on `socket.gaierror: nodename nor servname provided` while heartbeating and
the job was torn down with it. 2133 s, $0.0755, no artifacts.
Log: `logs/modal_run.log`.

## Modal attempt 2 — FAILED

```bash
modal run --detach modal_app.py  # launched 20:17:18
```
Container logged `Received a cancellation signal while processing input` at 20:24:36.
438 s, $0.0154. Log: `logs/modal_detach_launch.log`.

## Canonical run — succeeded

```bash
modal deploy modal_app.py
python3 submit.py                # Function.from_name(...).spawn()
# submitted 2026-12-01T19:53:24Z
modal app logs softbrm-repro-2508.18741
modal volume get softbrm-repro-results latest/compute.json -
```
No waiting client, so a local network drop cannot cancel it. 4982 s wall
(i.i.d. 3607 s, trajectory 1226 s, constants 115 s, analyze 35 s), $0.1802.
Container `cpu=2`, 4 GiB, no GPU.

Comparison of the container's `summary.json` with the local one: max relative
difference 2.2e−12 (BLAS noise); all reported slopes/CIs identical.

## Ledger

```bash
"/Users/<you>/Library/Application Support/pipx/venvs/modal/bin/python" generate_ledger.py
```
Builds `LEDGER.md` and `ledger.csv` from `Workspace.billing.report` — billed amounts,
not estimates.
