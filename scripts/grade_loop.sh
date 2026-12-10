#!/bin/sh
# Grade finished runs of ONE config as they land: scripts/grade_loop.sh <config> [parallel] [tasks file]
# Run from the repo root (any checkout/worktree). Log: logs/grade_<tasks basename>.log
c=$1; par=${2:-2}; tasks=${3:-tasks/heldout40.txt}
. .venv/bin/activate
log=logs/grade_$(basename "$tasks" .txt).log
while true; do
  python -m p2o.cli grade --config configs/$c.yaml --tasks "$tasks" --only-new --parallel $par 2>&1 | grep -E "S1=|error" | sed "s/^/$c /" >> "$log"
  sleep 120
done
