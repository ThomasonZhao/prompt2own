"""Stop new P5c runs before the OpenRouter key runs dry (in-flight runs finish normally).

Polls the real remaining credit of the key in .env every 60 s. When it drops below --threshold, records a
large charge in the given p2o budget ledger, so Budget.can_start() refuses every further run start.
Recorded run USD undercounts Codex spend (~1.8x), so the real balance, not the ledger, is the trigger.

Usage: python scripts/spend_watchdog.py --budget-file results/p5c_budget.json --threshold 4 [--mode key|account]
  key:     remaining = key limit - key usage   (/api/v1/key; keys with a spend limit)
  account: remaining = account credits - usage (/api/v1/credits; works only if the key may read credits)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dotenv import load_dotenv  # noqa: E402

from p2o.budget import Budget  # noqa: E402


def remaining(mode: str) -> float | None:
    key = os.environ.get("OPENROUTER_API_KEY", "")
    url = "https://openrouter.ai/api/v1/" + ("credits" if mode == "account" else "key")
    try:
        d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": f"Bearer {key}"}),
                                             timeout=20))["data"]
    except Exception:
        return None
    if mode == "account":
        return float(d["total_credits"]) - float(d["total_usage"])
    return float(d["limit_remaining"]) if d.get("limit_remaining") is not None else None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget-file", type=Path, required=True)
    ap.add_argument("--threshold", type=float, required=True)
    ap.add_argument("--mode", choices=["key", "account"], default="key")
    ap.add_argument("--interval", type=int, default=60)
    a = ap.parse_args()
    load_dotenv()
    while True:
        r = remaining(a.mode)
        print(f"{time.strftime('%H:%M:%S')} remaining={r}", flush=True)
        if r is not None and r < a.threshold:
            Budget(a.budget_file, 1000.0).record("STOP_spend_watchdog", 99999.0)
            print(f"STOP: remaining ${r:.2f} < ${a.threshold:.2f}; no new runs will start", flush=True)
            return
        time.sleep(a.interval)


if __name__ == "__main__":
    main()
