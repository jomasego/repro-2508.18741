#!/usr/bin/env bash
# Run the authors' four commands locally, without Modal.
# Matches the Modal entry: cpu=2, so --procs 2 (parallelism does not change the
# numbers; every (width, n) job is seeded by seed + 1000*width + n).
#
# ~50 min on 2 cores. Raise --procs to use more local cores; results are identical.
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1
PROCS="${PROCS:-2}"
mkdir -p results logs

rm -f results/results_iid.jsonl results/results_traj.jsonl

( cd upstream
  python3 brm_stability.py --widths 8 16 32 --data iid        --procs "$PROCS" --out ../results/results_iid.jsonl
  python3 brm_stability.py --widths 16      --data trajectory --procs "$PROCS" --out ../results/results_traj.jsonl
  python3 constants.py 16 800 ../results/constants_H16_n800.json
  cd ../results
  python3 ../upstream/analyze.py results_iid.jsonl results_traj.jsonl
) 2>&1 | tee logs/run_local.log

echo
echo "Verdict:"
cd ..
python3 -c "
import json, claim
rows = claim.rows_from_summary(json.load(open('results/summary.json')))
print(claim.render(rows))
v, notes = claim.decide(rows)
for n in notes: print('  -', n)
print('VERDICT:', v)
"
