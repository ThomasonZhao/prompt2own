#!/bin/sh
# Grade finished held-out runs of ONE config as they land: scripts/grade_loop.sh <config> [parallel]
cd /root/prompt2own && . .venv/bin/activate
c=$1; par=${2:-2}
while true; do
  python -m p2o.cli grade --config configs/$c.yaml --tasks tasks/heldout40.txt --only-new --parallel $par 2>&1 | grep -E "S1=|error" | sed "s/^/$c /" >> logs/grade_heldout.log
  sleep 120
done
