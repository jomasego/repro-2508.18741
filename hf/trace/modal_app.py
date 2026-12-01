"""One-command reproduction of Table 6 (p. 28) of arXiv:2508.18741 on Modal.

    modal run modal_app.py

Runs the authors' own four commands, unmodified, in a single CPU container
(cpu=2, no GPU), prints the replicated table and the verdict against the claim,
and persists the raw artifacts to a Modal Volume.

For a long run over a flaky connection, detach so a client disconnect cannot kill
the job:

    modal run --detach modal_app.py
    modal volume get softbrm-repro-results latest ./results_modal

Set SMOKE=1 for a ~1 min end-to-end check of the plumbing (not a verdict).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone

import modal

import claim

UPSTREAM_COMMIT = "9694ceb6a0213187a74880d7ace3773975bb3f95"
REPO = "https://github.com/jajajang/soft-brm-stability"
VOLUME_NAME = "softbrm-repro-results"

app = modal.App("softbrm-repro-2508.18741")
volume = modal.Volume.from_name(VOLUME_NAME, create_if_missing=True)

image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install("numpy==2.0.2", "matplotlib==3.9.2")
    .add_local_dir("upstream", "/work/upstream", copy=True)
    .add_local_file("claim.py", "/work/claim.py", copy=True)
    .env({"PYTHONPATH": "/work"})
)

WORK = "/work/run"


def sh(cmd: list[str], log) -> float:
    """Run a command, streaming its output to stdout and to the log."""
    t0 = time.time()
    print(f"$ {' '.join(cmd)}", flush=True)
    p = subprocess.Popen(cmd, cwd=WORK, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, bufsize=1,
                         env={**os.environ, "OMP_NUM_THREADS": "1", "PYTHONUNBUFFERED": "1"})
    for line in p.stdout:                      # stream, so progress is visible in the logs
        line = line.rstrip("\n")
        if "RuntimeWarning" in line or line.startswith("  g["):
            continue                           # upstream's benign matmul warnings
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()
    p.wait()
    dt = time.time() - t0
    print(f"  exit={p.returncode} in {dt:.0f}s", flush=True)
    if p.returncode != 0:
        raise RuntimeError(f"command failed ({p.returncode}): {' '.join(cmd)}")
    return dt


@app.function(image=image, cpu=2.0, memory=4096, timeout=14400, volumes={"/vol": volume})
def reproduce(smoke: bool = False) -> dict:
    os.makedirs(WORK, exist_ok=True)
    os.chdir(WORK)

    if smoke:
        cmds = [
            ("brm_stability.py", ["--widths", "16", "--ns", "200", "800",
                                  "--reps", "2", "--procs", "2", "--data", "iid",
                                  "--out", "results_iid.jsonl"]),
            ("brm_stability.py", ["--widths", "16", "--ns", "200", "800",
                                  "--reps", "2", "--procs", "2", "--data", "trajectory",
                                  "--out", "results_traj.jsonl"]),
        ]
    else:
        cmds = [
            ("brm_stability.py", ["--widths", "8", "16", "32", "--data", "iid",
                                  "--procs", "2", "--out", "results_iid.jsonl"]),
            ("brm_stability.py", ["--widths", "16", "--data", "trajectory",
                                  "--procs", "2", "--out", "results_traj.jsonl"]),
            ("constants.py", ["16", "800", "constants_H16_n800.json"]),
        ]
    cmds.append(("analyze.py", ["results_iid.jsonl", "results_traj.jsonl"]))

    t0 = time.time()
    durations = {}
    with open(f"{WORK}/run.log", "w") as log:
        log.write(f"upstream {REPO} @ {UPSTREAM_COMMIT}\n")
        for script, args in cmds:
            key = script if script != "brm_stability.py" else f"{script} {' '.join(args[args.index('--data') + 1:args.index('--data') + 2])}"
            durations[key] = sh([sys.executable, os.path.join("/work/upstream", script)] + args, log)
    wall = time.time() - t0

    # persist artifacts so they can be pulled with `modal volume get`
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dests = ("smoke", f"smoke-{stamp}") if smoke else ("latest", f"run-{stamp}")
    for dest in dests:
        target = os.path.join("/vol", dest)
        os.makedirs(target, exist_ok=True)
        for name in ("results_iid.jsonl", "results_traj.jsonl", "summary.json", "run.log",
                     "tables.tex", "stability_vs_n.pdf", "stability_vs_n.png"):
            src = os.path.join(WORK, name)
            if os.path.exists(src):
                shutil.copy(src, os.path.join(target, name))
        with open(os.path.join(target, "compute.json"), "w") as fh:
            json.dump({"wall_seconds": wall, "per_command_seconds": durations,
                       "cpu": 2.0, "memory_gib": 4, "gpu": None, "smoke": smoke}, fh, indent=1)
    volume.commit()

    summary = json.load(open(f"{WORK}/summary.json"))
    return {"wall_seconds": wall, "summary": summary, "smoke": smoke,
            "per_command_seconds": durations,
            "analyze_log": open(f"{WORK}/run.log").read()[-6000:]}


@app.local_entrypoint()
def main(smoke: bool = False):
    smoke = smoke or os.environ.get("SMOKE") == "1"
    t0 = time.time()
    res = reproduce.remote(smoke=smoke)
    print(res["analyze_log"])

    rows = claim.rows_from_summary(res["summary"])
    print("\n" + "=" * 78)
    print("Replicated: excess population MSBE scaling with n (author's code, unmodified)")
    print("=" * 78)
    print(claim.render(rows))

    if smoke:
        print("\nSMOKE RUN: plumbing only, not a verdict.")
        return True

    verdict, notes = claim.decide(rows)
    print("\nClaim (Table 6, p. 28): slope = -1.00, CI [-1.05, -0.95]; "
          "n*excess in [0.385, 0.443];\n"
          "every width/data regime has a slope interval excluding -1/2.")
    for n in notes:
        print("  - " + n)
    print(f"\nVERDICT: {verdict}")
    print(f"\ncontainer wall time: {res['wall_seconds']:.0f}s "
          f"(cpu=2, one container, no GPU); total {time.time() - t0:.0f}s")
    return verdict == "VERIFIED"
