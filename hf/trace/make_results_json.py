"""Flatten analyze.py's per-config JSONL into per-repetition JSON records.

Writes results/per_repetition.json: one record per (data, width, n), carrying the
per-repetition values at the final checkpoint, so every number in the summary can be
traced back to individual repetitions.
"""

from __future__ import annotations

import json
from pathlib import Path

FIELDS = ("msbe", "oracle_msbe", "eps_w", "eps_v", "eps_q", "gen_gap")


def load(path: Path) -> list[dict]:
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def main() -> None:
    root = Path(__file__).parent
    out = []
    for src in ("results/results_iid.jsonl", "results/results_traj.jsonl"):
        for r in load(root / src):
            c = r["config"]
            T = str(c["checkpoints"][-1])
            rec = {"data": c["data"], "width": c["width"], "n": c["n"],
                   "reps": c["reps"], "T": int(T), "mdp_seed": c["mdp_seed"],
                   "seed": c["seed"], "seconds": r.get("seconds")}
            for f in FIELDS:
                if isinstance(r.get(f), dict):
                    rec[f] = [float(x) for x in r[f][T]]
                elif isinstance(r.get(f), list):
                    rec[f] = [float(x) for x in r[f]]
            out.append(rec)

    for seed in (1, 2, 3):
        p = root / f"results/seed{seed}_iid.jsonl"
        if not p.exists():
            continue
        for r in load(p):
            c = r["config"]
            T = str(c["checkpoints"][-1])
            out.append({"data": "iid", "width": c["width"], "n": c["n"],
                        "reps": c["reps"], "T": int(T), "mdp_seed": c["mdp_seed"],
                        "seed": c["seed"], "base_seed": seed,
                        "msbe": [float(x) for x in r["msbe"][T]]})

    out.sort(key=lambda r: (r["data"], r["width"], r["n"], r.get("base_seed", 0)))
    dest = root / "results/per_repetition.json"
    dest.write_text(json.dumps(out, indent=1) + "\n")
    print(f"wrote {dest} ({len(out)} records)")


if __name__ == "__main__":
    main()
