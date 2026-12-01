#!/usr/bin/env bash
# End-to-end reproduction of Table 6, arXiv:2508.18741.
#
#   ./reproduce.sh          # local, ~83 min on 2 cores (PROCS=2)
#   PROCS=12 ./reproduce.sh # faster on a big machine; identical numbers
#   ./reproduce.sh --modal  # one CPU container on Modal (cpu=2, no GPU)
#
# Local path needs only numpy + matplotlib (see requirements.txt).
set -euo pipefail
cd "$(dirname "$0")"

if [[ "${1:-}" == "--modal" ]]; then
  # Detached with an explicit timeout so a dropped client cannot cancel the job.
  # The function itself also carries timeout=14400 in modal_app.py.
  modal run -d modal_app.py
  echo
  echo "Submitted. Track it with:"
  echo "  modal app list"
  echo "  modal app logs softbrm-repro-2508.18741"
  echo "Artifacts land in the 'softbrm-repro-results' volume under latest/:"
  echo "  modal volume get softbrm-repro-results latest ./results_modal"
  exit 0
fi

PROCS="${PROCS:-2}"
export OMP_NUM_THREADS=1
mkdir -p results logs

python3 -c "import numpy, matplotlib" 2>/dev/null || {
  echo "Missing dependencies. Install with: pip install -r requirements.txt" >&2
  exit 1
}

rm -f results/results_iid.jsonl results/results_traj.jsonl

( cd upstream
  python3 brm_stability.py --widths 8 16 32 --data iid        --procs "$PROCS" --out ../results/results_iid.jsonl
  python3 brm_stability.py --widths 16      --data trajectory --procs "$PROCS" --out ../results/results_traj.jsonl
  python3 constants.py 16 800 ../results/constants_H16_n800.json
  cd ../results
  python3 ../upstream/analyze.py results_iid.jsonl results_traj.jsonl
) 2>&1 | tee logs/reproduce.log

python3 make_results_json.py

echo
echo "=== verdict ==="
python3 - <<'PY'
import json, claim
rows = claim.rows_from_summary(json.load(open("results/summary.json")))
print(claim.render(rows))
v, notes = claim.decide(rows)
for n in notes:
    print("  -", n)
print("\nVERDICT:", v)
PY
