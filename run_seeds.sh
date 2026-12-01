#!/usr/bin/env bash
# Seed-sensitivity check: same pipeline, different base seeds, iid H=16 only.
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1
for s in 1 2 3; do
  ( cd upstream && python3 brm_stability.py --widths 16 --data iid --seed "$s" --procs 4 \
      --out "../results/seed${s}_iid.jsonl" > "../logs/seed${s}.log" 2>&1 )
done
echo DONE_SEEDS
