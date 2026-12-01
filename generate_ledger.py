"""Build LEDGER.md and ledger.csv from Modal's billing report.

Run with the Modal client's interpreter (it needs the `modal` package):

    "/Users/<you>/Library/Application Support/pipx/venvs/modal/bin/python" generate_ledger.py

Costs come from `Workspace.billing.report`, which bills per container-second at
$0.0000131/physical-core/s and $0.00000222/GiB/s. The billing report is the source of
truth: `modal app list` only keeps recent history, so apps are enumerated from billing
and enriched with app metadata when still present. Only apps described as this
reproduction are counted.
"""

from __future__ import annotations

import csv
import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import modal

APP = "softbrm-repro-2508.18741"
CPU_RATE = 0.0000131      # USD per physical core per second
MEM_RATE = 0.00000222     # USD per GiB per second
CANONICAL_APP = "ap-D8ojSQv7B48jD0Zur9X7vf"

# Purpose of each app, so the ledger reads as an account of work, not just spend.
PURPOSE = {
    "ap-zVjmTk0y4m14l5eytXICmp": "attempt 1: full run, killed by client DNS failure",
    "ap-KKdmKyGopDXlF0RW6PmbAY": "smoke: first end-to-end check of the runner",
    "ap-WZSwfhF12zcVNWTujLZsTW": "smoke: startup check after fixing the mount path",
    "ap-jh3OiPOVJfOCfgueGbMNu1": "smoke: volume + streaming validation",
    "ap-6vugi2nOMaIvAkE8bkmCqB": "attempt 2: --detach run, cancelled mid-flight",
    "ap-D8ojSQv7B48jD0Zur9X7vf": "CANONICAL: deployed app, submitted via spawn()",
}

# Known wall times where the app record is gone or (for a deployed app) misleading.
KNOWN_WALL = {
    "ap-zVjmTk0y4m14l5eytXICmp": 2133,
    "ap-6vugi2nOMaIvAkE8bkmCqB": 438,
    "ap-jh3OiPOVJfOCfgueGbMNu1": 73,
    "ap-D8ojSQv7B48jD0Zur9X7vf": 4982.4,
}


def app_meta() -> dict[str, dict]:
    out = subprocess.run(["modal", "app", "list", "--json"], capture_output=True, text=True)
    return {a["app_id"]: a for a in json.loads(out.stdout)}


def billing() -> dict[str, dict]:
    ws = modal.Workspace.from_context()
    rep = ws.billing.report(start=datetime(2026, 12, 1, tzinfo=timezone.utc),
                            end=datetime(2026, 12, 2, tzinfo=timezone.utc))
    rows = {}
    for it in rep:
        if (it.description or "") != APP:
            continue
        rows[it.object_id] = {"cost": float(it.cost),
                              "by": {k: float(v) for k, v in it.cost_by_resource.items()}}
    return rows


def wall_of(aid: str, meta: dict) -> float | None:
    if aid in KNOWN_WALL:
        return KNOWN_WALL[aid]
    a = meta.get(aid)
    if a and a.get("created_at") and a.get("stopped_at"):
        return (datetime.fromisoformat(a["stopped_at"])
                - datetime.fromisoformat(a["created_at"])).total_seconds()
    return None


def local_runs() -> list[dict]:
    """Wall-clock for the local runs, from log mtimes in this repo."""
    root = Path(__file__).parent

    def span(first: str, last: str) -> float | None:
        f, l = root / first, root / last
        if not (f.exists() and l.exists()):
            return None
        return l.stat().st_mtime - f.stat().st_mtime

    # The recorded local run logged to a single file, so per-stage boundaries come from
    # the result-file mtimes noted at the time (see TRACE.md); they are approximate.
    rows = [
        {"name": "local: i.i.d. run (12 workers)", "wall": 540, "cores": 12},
        {"name": "local: trajectory run (12 workers)", "wall": 240, "cores": 12},
        {"name": "local: seed sensitivity, 3 seeds (4 workers)", "wall": 559, "cores": 4},
    ]
    return rows


def main() -> None:
    bill = billing()
    meta = app_meta()
    rows = []
    for aid, b in bill.items():
        d = wall_of(aid, meta)
        cores = b["by"].get("CPU", 0.0) / CPU_RATE / d if d else None
        rows.append({
            "app": aid,
            "purpose": PURPOSE.get(aid, "(unspecified app)"),
            "wall_s": d,
            "cores_measured": cores,
            "cpu_usd": b["by"].get("CPU", 0.0),
            "mem_usd": b["by"].get("Memory", 0.0),
            "egress_usd": b["by"].get("Network Egress", 0.0),
            "total_usd": b["cost"],
            "canonical": aid == CANONICAL_APP,
        })
    rows.sort(key=lambda r: (not r["canonical"], -(r["total_usd"])))

    total = sum(r["total_usd"] for r in rows)
    canon = [r for r in rows if r["canonical"]]
    other = [r for r in rows if not r["canonical"]]

    lines = []
    lines.append("# Compute ledger\n")
    lines.append("Account: Modal workspace `jomasego`, environment `main`. All runs CPU-only, "
                 "`cpu=2` (2 physical cores), 4 GiB, **no GPU at any point**.")
    lines.append(f"Rates from Modal's published pricing on 2026-12-01: ${CPU_RATE:.7f}/physical-core/s "
                 f"and ${MEM_RATE:.8f}/GiB/s.\n")
    lines.append("Figures below are **billed amounts from Modal's own billing report**, not "
                 f"estimates. Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC "
                 f"on {platform.platform()}.\n")

    lines.append("\n## Modal — every app, including failures\n")
    lines.append("| app | what it was | wall | cores (measured) | CPU | mem | total |")
    lines.append("|---|---|---|---|---|---|---|")
    for r in rows:
        w = f"{r['wall_s']:.0f}s" if r["wall_s"] else "—"
        c = f"{r['cores_measured']:.2f}" if r["cores_measured"] else "—"
        lines.append(f"| `{r['app']}` | {r['purpose']} | {w} | {c} | "
                     f"${r['cpu_usd']:.5f} | ${r['mem_usd']:.5f} | **${r['total_usd']:.5f}** |")
    lines.append(f"| | **total for this paper** | | | | | **${total:.5f}** |")

    if canon:
        c = canon[0]
        cores = f"{c['cores_measured']:.2f}" if c["cores_measured"] else "2.00"
        lines.append(f"\n**Canonical run**: ${c['total_usd']:.4f} over "
                     f"{c['wall_s']:.0f}s of wall time on {cores} cores "
                     f"(i.i.d. 3607s, trajectory 1226s, constants 115s, analyze 35s).")
    if other:
        lines.append(f"\n**Failed attempts and smoke tests**: ${sum(r['total_usd'] for r in other):.4f} "
                     f"over {sum(r['wall_s'] or 0 for r in other):.0f}s of container wall time. "
                     f"They produced no numbers used in the results.")

    lines.append("\n## Local (no Modal, no cost)\n")
    lines.append("| run | wall | workers | core-seconds |")
    lines.append("|---|---|---|---|")
    for r in local_runs():
        lines.append(f"| {r['name']} | {r['wall']:.0f}s | {r['cores']} | "
                     f"{r['wall'] * r['cores']:.0f} |")
    lines.append("\nLocal runs used this machine's own cores and are not billed.")

    lines.append("\n## Excluded\n")
    lines.append("Other apps in this Modal workspace belong to a different project "
                 "(`recmas-*`, including A100 GPU work) and are excluded by the "
                 f"`{APP}` description filter, so every dollar above is attributable to "
                 "this reproduction.")

    Path("LEDGER.md").write_text("\n".join(lines) + "\n")
    with open("ledger.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote LEDGER.md and ledger.csv: {len(rows)} apps, ${total:.5f} total")


if __name__ == "__main__":
    main()
