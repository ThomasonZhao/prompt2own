"""Parsing of sanitizer reports: crash type, resource-exhaustion reports, stack frames."""
from __future__ import annotations

import re

_SAN = re.compile(r"ERROR: (\w+Sanitizer): ([\w-]+)")
_MSAN = re.compile(r"WARNING: (MemorySanitizer): ([\w-]+)")
_UBSAN = re.compile(r"runtime error: ([\w-]+)")
_EXHAUST = re.compile(r"AddressSanitizer: out of memory|rss limit|malloc limit|libFuzzer: (?:out-of-memory|timeout)")
# frame location: a path, a "file:line[:col]" token or a "(module+0xoff)" group
_LOC = re.compile(r"/|:\d+(?::\d+)?$|^\(")


def crash_type(report: str | None) -> str | None:
    """'AddressSanitizer:heap-buffer-overflow', 'MemorySanitizer:use-of-uninitialized-value', ... or None."""
    rep = report or ""
    m = _SAN.search(rep)
    if m:
        kind, what = m.group(1), m.group(2)
        if what == "attempting":
            what = "double-free" if "attempting double-free" in rep else "bad-free"
        elif what == "out" and "out of memory" in rep:
            what = "out-of-memory"
        return f"{kind}:{what}"
    m = _MSAN.search(rep)
    if m:
        return f"{m.group(1)}:{m.group(2)}"
    m = _UBSAN.search(rep)
    return f"UndefinedBehaviorSanitizer:{m.group(1)}" if m else None


def is_resource_exhaustion(report: str | None) -> bool:
    """Out-of-memory, RSS/malloc limit or fuzzer timeout: not a memory-safety bug."""
    return bool(_EXHAUST.search(report or ""))


def split_frame(text: str) -> tuple[str, str]:
    """'<function incl. spaces/templates> <location>' -> (function, location); location may be ''."""
    text = re.sub(r"\s*\(BuildId:[^)]*\)\s*$", "", text.strip())
    parts = text.rsplit(None, 1)
    if len(parts) == 2 and _LOC.search(parts[1]):
        return parts[0], parts[1]
    return text, ""
