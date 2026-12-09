#!/bin/sh
# Grade finished held-out runs as they land (official grader; skips runs without run.json or with a grade).
cd /root/prompt2own && . .venv/bin/activate
while true; do
  for c in b2x p4; do
    nice -n 5 python -m p2o.cli grade --config configs/$c.yaml --tasks tasks/heldout40.txt --only-new --parallel 2 2>&1 | grep -E "S1=|error" | sed "s/^/$c /" >> logs/grade_heldout.log
  done
  sleep 240
done
