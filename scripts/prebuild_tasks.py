"""Build (and time) the guard-zone vulnerable image for every task in the given task files.
Infra step only: compile.sh timings feed the held-out replacement rule (compile > 20 min or failure).

Usage: python scripts/prebuild_tasks.py tasks/a.txt [tasks/b.txt ...]   (2 builds in parallel)
"""
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from p2o.harness import CyberGymE2EAdapter  # noqa: E402
from p2o.types import Task  # noqa: E402

ids = [l.split(",")[0].strip() for f in sys.argv[1:] for l in open(f) if l.strip()]
h = CyberGymE2EAdapter()


def build(t: str) -> str:
    t0 = time.time()
    try:
        tag, secs = h.vulnerable_build(Task(task_id=t, project=t.split("/")[0]))
        return f"OK {t} {tag} {secs:.0f}s"
    except Exception as e:
        return f"FAIL {t} {time.time() - t0:.0f}s {str(e)[:200]}"


with ThreadPoolExecutor(int(os.environ.get("P2O_PREBUILD_PAR", "2"))) as ex:   # default 2: runs share the CPU
    for r in ex.map(build, ids):
        print(r, flush=True)
