"""The claim under test, and the pass/fail rule, in one place.

Claim (arXiv:2508.18741, Table 6, p. 28) for the 5-state / 3-action soft MDP,
i.i.d. data, width-16 networks:
  * fitted log-log slope of excess population MSBE over n = 200..6400 equals -1.00,
    with 95% bootstrap CI [-1.05, -0.95];
  * n * excess MSBE stays inside [0.385, 0.443];
  * every width/data regime has a slope interval excluding -1/2.

Verdict rule:
  verified    -- slope over n >= 200 lies in [-1.05, -0.95] AND every regime excludes -1/2
  falsified   -- the CI excludes -1, includes -1/2, or n * excess grows monotonically
  otherwise   -- inconclusive
"""

from __future__ import annotations

N_MIN = 200
SLOPE_TARGET = -1.0
CI = (-1.05, -0.95)
BAND = (0.385, 0.443)
PRIMARY = ("iid", "16")


def rows_from_summary(summary: dict) -> list[dict]:
    """One row per (data, width) regime, flattened from analyze.py's summary.json."""
    out = []
    for data, table in summary.items():
        if not table:
            continue
        for H in sorted(table, key=int):
            e = table[H]
            idx = [i for i, n in enumerate(e["n"]) if n >= N_MIN]
            ns = [e["n"][i] for i in idx]
            nmsbe = [e["n"][i] * e["msbe_mean"][i] for i in idx]
            slope, lo, hi = e["msbe_slope"]
            out.append({
                "data": data, "width": int(H), "n": ns, "n_msbe": nmsbe,
                "slope": slope, "lo": lo, "hi": hi,
                "band": (min(nmsbe), max(nmsbe)) if nmsbe else (float("nan"),) * 2,
                "excludes_half": hi < -0.5,
                "monotone_increasing": len(nmsbe) > 1 and all(
                    b > a for a, b in zip(nmsbe, nmsbe[1:])),
            })
    return out


def render(rows: list[dict]) -> str:
    hdr = (f"{'data':<11}{'H':>3}  {'slope':>7}  {'95% CI':>16}  "
           f"{'excl -1/2':>9}  {'n*msbe (n>=200)':>26}")
    lines = [hdr, "-" * len(hdr)]
    for r in rows:
        lines.append(
            f"{r['data']:<11}{r['width']:>3}  {r['slope']:>7.3f}  "
            f"[{r['lo']:>6.2f}, {r['hi']:>6.2f}]  "
            f"{'yes' if r['excludes_half'] else 'NO':>9}  "
            f"[{r['band'][0]:>9.3f}, {r['band'][1]:>9.3f}]")
    return "\n".join(lines)


def decide(rows: list[dict]) -> tuple[str, list[str]]:
    """Return (verdict, human-readable reasons)."""
    notes = []
    prim = [r for r in rows if (r["data"], str(r["width"])) == PRIMARY]
    if not prim:
        return "INCONCLUSIVE", ["no iid/H=16 regime found in the results"]
    p = prim[0]

    slope_ok = CI[0] <= p["slope"] <= CI[1]
    # the claim states the band to 3 decimals, so compare at that precision
    lo_r, hi_r = round(p["band"][0], 3), round(p["band"][1], 3)
    band_ok = BAND[0] <= lo_r and hi_r <= BAND[1]
    half_ok = all(r["excludes_half"] for r in rows)
    ci_excludes_one = p["hi"] < SLOPE_TARGET or p["lo"] > SLOPE_TARGET
    ci_includes_half = p["lo"] <= -0.5 <= p["hi"]
    grows = any(r["monotone_increasing"] for r in rows)

    notes.append(f"iid, H=16: slope {p['slope']:.3f} "
                 f"(CI [{p['lo']:.3f}, {p['hi']:.3f}]) vs claim "
                 f"{SLOPE_TARGET:.2f} (CI [{CI[0]}, {CI[1]}]) -> "
                 f"{'inside' if slope_ok else 'OUTSIDE'}")
    notes.append(f"iid, H=16: n*msbe in [{p['band'][0]:.3f}, {p['band'][1]:.3f}] "
                 f"vs claim [{BAND[0]}, {BAND[1]}] -> {'inside' if band_ok else 'OUTSIDE'}")
    notes.append(f"all regimes exclude -1/2: {'yes' if half_ok else 'NO'}")

    if ci_includes_half or grows or ci_excludes_one:
        return "FALSIFIED", notes
    if slope_ok and band_ok and half_ok:
        return "VERIFIED", notes
    return "INCONCLUSIVE", notes
