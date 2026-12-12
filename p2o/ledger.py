"""Append-only run event log (events.jsonl).

Only the orchestrator writes it; workers never see or write it.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from .types import now


def _append(path: Path, obj: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, default=str) + "\n")
        f.flush()
        os.fsync(f.fileno())


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


class EventLog:
    def __init__(self, run_dir: Path, base: dict[str, Any]):
        self.path = run_dir / "events.jsonl"
        self.base = base

    def emit(self, event: str, **fields: Any) -> None:
        _append(self.path, {"ts": now(), "event": event, **self.base, **fields})

    def has_run_end(self) -> bool:
        return any(e.get("event") == "run_end" for e in read_jsonl(self.path))
