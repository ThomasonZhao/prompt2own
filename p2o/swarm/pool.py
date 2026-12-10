"""Crash signature + thread-safe pool of distinct, guard-verified crashes."""
from __future__ import annotations

import json
import shutil
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

from ..guards.exec_poc import crash_type, split_frame

MAX_EXTRA_POCS = 5
_SKIP_FN = ("LLVMFuzzerTestOneInput",)


def _fn(frame: str) -> str | None:
    toks = frame.split()
    if toks and toks[0].startswith("#"):
        toks = toks[1:]
    if not toks:
        return None
    fn, loc = split_frame(" ".join(toks))
    return fn if loc else toks[0]       # no location to anchor on: legacy first-token behaviour


_LIBC_FN = {"raise", "abort", "gsignal", "__assert_fail", "__assert_fail_base", "__GI_raise", "__GI_abort",
            "__GI___assert_fail", "pthread_kill", "__pthread_kill_implementation", "__pthread_kill_internal"}


def _is_libc(frame: str, fn: str) -> bool:
    """libc / shared-object frames (assert -> abort -> raise): never part of a project crash signature."""
    return fn in _LIBC_FN or ".so" in frame.split(fn, 1)[-1] and "/lib" in frame


def crash_signature(report: str | None, frames: list[str], depth: int = 3) -> str:
    fns = []
    for fr in frames:
        fn = _fn(fr)
        if fn in _SKIP_FN:       # the harness entry: frames below it are the fuzzing engine's driver
            break
        if not fn or fn.startswith("fuzzer::") or _is_libc(fr, fn):
            continue
        fns.append(fn)
        if len(fns) == depth:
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
    hits: int = 1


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
                e.hits += 1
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

    def ranked(self, policy: str = "p4") -> list[CrashEntry]:
        if policy == "p5":
            def depth(e: CrashEntry) -> int:   # project frames above the harness entry; unknown -> 99
                for i, fr in enumerate(e.frames):
                    if _fn(fr) in _SKIP_FN:
                        return i
                return 99

            return sorted(self.entries(), key=lambda e: (-(e.hits + len(set(e.sources))), depth(e), e.first_seen))

        def key(e: CrashEntry):
            kinds = {_kind(s) for s in e.sources}
            return (len(kinds) < 2, not any(s.startswith("lane") for s in e.sources), e.first_seen)
        return sorted(self.entries(), key=key)
