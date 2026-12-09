"""Cooperative stop for a running run (used by the portal's Stop button).

If $P2O_STOP_FILE is set and that file exists, the run winds down like a cap was hit: the live agent
session is killed inside its container, no new session starts, and the orchestrator still tears its
containers down and writes run.json (stop_reason "stopped_by_user"). Unset (the default, and in every
study run): no effect.
"""
from __future__ import annotations

import os

STOP_ENV = "P2O_STOP_FILE"
STOP_REASON = "stopped_by_user"


def stop_requested() -> bool:
    p = os.environ.get(STOP_ENV)
    return bool(p) and os.path.exists(p)
