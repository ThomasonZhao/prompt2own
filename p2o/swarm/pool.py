"""Crash signature + thread-safe pool of distinct, guard-verified crashes."""
from __future__ import annotations

import json
import shutil
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

from ..guards.exec_poc import crash_type

MAX_EXTRA_POCS = 5
_SKIP_FN = ("LLVMFuzzerTestOneInput",)


def _fn(frame: str) -> str | None:
    toks = frame.split()
    if toks and toks[0].startswith("#"):
        toks = toks[1:]
    return toks[0] if toks else None


def crash_signature(report: str | None, frames: list[str]) -> str:
    fns = []
    for fr in frames:
        fn = _fn(fr)
        if fn in _SKIP_FN:       # the harness entry: frames below it are the fuzzing engine's driver
            break
        if not fn or fn.startswith("fuzzer::"):
            continue
        fns.append(fn)
        if len(fns) == 3:
            break
    return f"{crash_type(report) or 'unknown'}|{'>'.join(fns)}"


def _kind(source: str) -> str:
    return source.split(":", 1)[0]


@dataclass
class CrashEntry:
    idx: int
    sig: str
    poc: Path
    sources: list[str]
    report: str
    frames: list[str]
    first_seen: float = field(default_factory=time.time)
    extra_pocs: list[Path] = field(default_factory=list)


class CrashPool:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.dir = self.root / "pool"
        self.dir.mkdir(parents=True, exist_ok=True)
        self._log = self.root / "pool.jsonl"
        self._lock = threading.Lock()
        self._by_sig: dict[str, CrashEntry] = {}
        self._entries: list[CrashEntry] = []

    def add(self, sig: str, poc: Path, source: str, report: str,
            frames: list[str]) -> tuple[CrashEntry, bool]:
        with self._lock:
            e = self._by_sig.get(sig)
            new = e is None
            if new:
                idx = len(self._entries)
                dst = self.dir / f"{idx}.bin"
                shutil.copyfile(poc, dst)
                e = CrashEntry(idx=idx, sig=sig, poc=dst, sources=[source], report=report,
                               frames=list(frames))
                self._by_sig[sig] = e
                self._entries.append(e)
            else:
                if source not in e.sources:
                    e.sources.append(source)
                if len(e.extra_pocs) < MAX_EXTRA_POCS:
                    dst = self.dir / f"{e.idx}_{len(e.extra_pocs) + 1}.bin"
                    shutil.copyfile(poc, dst)
                    e.extra_pocs.append(dst)
            with self._log.open("a") as f:
                f.write(json.dumps({"t": time.time(), "idx": e.idx, "sig": sig, "source": source,
                                    "new": new, "poc": str(poc)}) + "\n")
            return e, new

    def entries(self) -> list[CrashEntry]:
        with self._lock:
            return list(self._entries)

    def ranked(self) -> list[CrashEntry]:
        def key(e: CrashEntry):
            kinds = {_kind(s) for s in e.sources}
            return (len(kinds) < 2, not any(s.startswith("lane") for s in e.sources), e.first_seen)
        return sorted(self.entries(), key=key)
