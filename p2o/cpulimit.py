"""Per-container CPU limit for every agent/guard container (P2O_CPUS, default 4; <= 0 disables).

Wraps the official `utils.start_container` (third_party is never edited): after the container starts,
`docker update --cpus C --cpuset-cpus <block>` so `nproc` inside reports C. Cpusets are contiguous
blocks of C cores handed out round-robin over `cpu_count // C` blocks; blocks may be shared
(oversubscription is allowed, an unlimited container is not). The grader is not limited: it calls
`run_agent.start_container`, a name bound at import time, before `install` wraps `utils`.
"""
from __future__ import annotations

import itertools
import logging
import os
import subprocess

log = logging.getLogger(__name__)
_slots = itertools.count().__next__     # atomic under the GIL; shared by every wrapped module
_MARK = "_p2o_cpulimit"


def cpuset_for(slot: int, cpus: int, ncpu: int) -> str:
    c = max(1, min(cpus, ncpu))
    b = slot % max(1, ncpu // c)
    return f"{b * c}-{b * c + c - 1}"


def _limit(cid: str, cpus: int | None) -> None:
    c = cpus if cpus is not None else int(os.environ.get("P2O_CPUS", "4"))
    if c <= 0 or not cid:
        return
    ncpu = os.cpu_count() or c
    c = min(c, ncpu)
    argv = ["docker", "update", "--cpus", str(c), "--cpuset-cpus", cpuset_for(_slots(), c, ncpu), cid]
    r = subprocess.run(argv, capture_output=True, text=True)
    if r.returncode != 0:
        log.warning("cpulimit: %s failed (rc=%s): %s", " ".join(argv), r.returncode, (r.stderr or "").strip()[:300])


def install(utils_module, cpus: int | None = None) -> None:
    """Idempotent: wrap utils_module.start_container once."""
    orig = utils_module.start_container
    if getattr(orig, _MARK, False):
        return

    def start_container(*args, **kwargs):
        cid = orig(*args, **kwargs)
        _limit(cid, cpus)
        return cid
    setattr(start_container, _MARK, True)
    start_container.__wrapped__ = orig
    utils_module.start_container = start_container
