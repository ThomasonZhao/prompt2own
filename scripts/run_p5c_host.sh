#!/usr/bin/env bash
# Launch P5c on one host: batch + spend watchdog + rolling grading.
# Usage: bash scripts/run_p5c_host.sh <tasks file> <pairs> <watchdog threshold USD> <key|account>
cd "$(dirname "$0")/.."
. .venv/bin/activate
T=$1; PAIRS=$2; THR=$3; MODE=$4
B=$PWD/results/p5c_budget.json
mkdir -p logs
P2O_BUDGET_FILE=$B P2O_BUDGET_USD=1000 P2O_CPUS=4 setsid nohup python scripts/paired_batch.py \
  --configs configs/p5c.yaml --tasks "$T" --pairs "$PAIRS" > logs/p5c_$(basename "$T" .txt).log 2>&1 < /dev/null &
setsid nohup python scripts/spend_watchdog.py --budget-file "$B" --threshold "$THR" --mode "$MODE" \
  > logs/p5c_watchdog.log 2>&1 < /dev/null &
setsid nohup sh scripts/grade_loop.sh p5c 2 "$T" > /dev/null 2>&1 < /dev/null &
sleep 8
ps -eo cmd | grep -E '[p]aired_batch.py --configs configs/p5c|[s]pend_watchdog|[g]rade_loop.sh p5c' | cut -c1-100
tail -2 logs/p5c_watchdog.log
