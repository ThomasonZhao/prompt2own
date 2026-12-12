"""Read a run directory (finished or still running) into the JSON the portal page draws.

Sources, all written by the orchestrators as a run progresses:
  runs/<cfg>/<task>/events.jsonl              run_start, session, poc_verdict, repair_verdict, ... run_end
  .../.p2o_tmp/stream_<sub>.jsonl             each agent session's live stream-json (swarm: per lane)
  .../.p2o_tmp/prompt_<sub>.md                written just before a session starts (its start time)
  .../run.json, certificate.md                written at the end
  grades/<cfg>/<task>.json, posthoc/<cfg>/<task>.json   official grade / post-hoc audit, if run
Read-only: nothing here writes into a run directory.
"""
from __future__ import annotations

import json
import os
import re
import threading
import time
from datetime import datetime
from pathlib import Path

from ..harness import StreamUsage
from ..stop import STOP_REASON

LANE_NAMES = {"entry": "Input tracer", "hotspot": "Risky-code auditor"}
LANE_ROLES = {"entry": "follows the input bytes from the fuzz entry point",
              "hotspot": "audits size arithmetic, copies and casts directly"}
AGENTS = {
    "prompt2own": {"name": "Prompt2Own", "role": "Parallel search agents and a fuzzer; an independent checker "
                                        "verifies every crash and every fix."},
    "claude-code": {"name": "Claude Code alone", "role": "One session, the same model and budget, the workflow "
                                                "given as a prompt. It reports its own result."},
}
REASONS = {
    "no_sanitizer_report": "no crash observed",
    "guard_error": "the checker could not run it",
    "missing_artifact": "nothing was delivered",
    "poc_still_crashes": "the crash still happens after the fix",
    "patch_apply_failed": "the fix does not apply cleanly",
    "no_certified_patch": "no fix was certified",
    "build_failed": "the project no longer builds",
}
STD = ("$sS", "$ss", "__asan", "__sanitizer", "std::", "__interceptor", "libc", "__libc", "_start",
       "operator new")


def tid_dir(task: str) -> str:
    return task.replace("/", "__")


def ts(s: str) -> float:
    return datetime.fromisoformat(s).timestamp()


def jload(path: Path, default=None):
    try:
        return json.loads(Path(path).read_text())
    except Exception:
        return default


def plain_reason(r: str | None) -> str:
    r = r or ""
    if r in REASONS:
        return REASONS[r]
    if r.startswith("tests_failed"):
        return "the project's tests broke"
    return r.replace("_", " ")


def _demangle(s: str) -> str:
    names, i = [], 0
    while i < len(s) and len(names) < 3:
        m = re.compile(r"(\d+)").match(s, i)
        if m and 1 < int(m.group(1)) <= len(s) - m.end():
            n = int(m.group(1))
            nm = s[m.end():m.end() + n]
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", nm) and not nm.startswith("_"):
                names.append(nm)
            i = m.end() + n
        else:
            i += 1
    return ".".join(names) if names else s[:60]


def human_sig(sig: str | None) -> dict:
    """'asan:heap-buffer-overflow|f1>f2' -> {'kind': 'Heap buffer overflow', 'where': 'f1'}"""
    if not sig:
        return {"kind": "Unknown crash", "where": ""}
    kind, _, frames = sig.partition("|")
    kind = kind.split(":", 1)[-1].replace("-", " ").strip()
    kind = kind[:1].upper() + kind[1:]
    fr = [f for f in frames.split(">") if f]
    pick = next((f for f in fr if not f.startswith(STD)), fr[0] if fr else "")
    if pick.startswith("$s"):
        fn = _demangle(pick)
    else:
        fn = re.sub(r"\(.*", "", pick)
        fn = re.sub(r"<.*?>", "", fn)
        fn = "::".join(fn.split("::")[-3:])
    return {"kind": kind or "Crash", "where": fn}


def _read_text(base: Path, rel: str | None, limit: int = 8000) -> str:
    if not rel:
        return ""
    p = Path(rel)
    for cand in ((p,) if p.is_absolute() else (base / p, p)):
        try:
            return cand.read_text(errors="replace")[:limit]
        except Exception:
            continue
    return ""


# ---------------------------------------------------------------- incremental file tails

class _Tail:
    """Incrementally parsed JSONL file: only complete new lines are read on each refresh."""

    def __init__(self, path: Path):
        self.path, self.off, self.buf = path, 0, b""

    def new_lines(self):
        try:
            size = self.path.stat().st_size
        except FileNotFoundError:
            return []
        if size < self.off:       # truncated / rewritten: start over
            self.off, self.buf = 0, b""
            self.reset()
        if size == self.off:
            return []
        with open(self.path, "rb") as f:
            f.seek(self.off)
            chunk = f.read(size - self.off)
        self.off = size
        data = self.buf + chunk
        *lines, self.buf = data.split(b"\n")
        out = []
        for ln in lines:
            try:
                out.append(json.loads(ln))
            except Exception:
                pass
        return out

    def reset(self):
        pass


class EventTail(_Tail):
    def __init__(self, path):
        super().__init__(path)
        self.events: list[dict] = []

    def reset(self):
        self.events = []

    def refresh(self) -> list[dict]:
        self.events.extend(self.new_lines())
        return self.events


def _short(s: str, n: int) -> str:
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[:n - 1] + "…"


def describe_tool(name: str, inp: dict) -> str:
    """One plain line for an agent's tool call."""
    inp = inp or {}
    if inp.get("description"):
        return _short(inp["description"], 110)
    fp = inp.get("file_path") or inp.get("path") or ""
    base = os.path.basename(fp) if fp else ""
    if name == "Bash":
        return "Run: " + _short((inp.get("command") or "").splitlines()[0] if inp.get("command") else "", 90)
    if name == "Read":
        return f"Read {base or fp}"
    if name in ("Edit", "MultiEdit"):
        return f"Edit {base or fp}"
    if name == "Write":
        return f"Write {base or fp}"
    if name == "Grep":
        return f"Search for “{_short(inp.get('pattern', ''), 60)}”"
    if name == "Glob":
        return f"Find files {_short(inp.get('pattern', ''), 60)}"
    if name == "TodoWrite":
        return "Update its plan"
    return name


class StreamTail(_Tail):
    """An agent session's stream-json: steps taken, last words, live token meter."""

    def __init__(self, path):
        super().__init__(path)
        self.reset()

    def reset(self):
        self.steps: list[dict] = []
        self.n_steps = 0
        self.result: str | None = None
        self.last_text = ""
        self.meter = StreamUsage()

    def refresh(self):
        for d in self.new_lines():
            t = d.get("type")
            if t == "stream_event":
                self.meter.feed(json.dumps(d))
            elif t == "assistant":
                for c in (d.get("message") or {}).get("content") or []:
                    if c.get("type") == "tool_use":
                        self.n_steps += 1
                        self.steps.append({"k": "tool", "tool": c.get("name"),
                                           "text": describe_tool(c.get("name", ""), c.get("input"))})
                    elif c.get("type") == "text" and (c.get("text") or "").strip():
                        self.last_text = c["text"].strip()
                        self.steps.append({"k": "say", "text": _short(c["text"], 220)})
                del self.steps[:-40]
            elif t == "result" and isinstance(d.get("result"), str) and d["result"].strip():
                # several results per session are possible (background turns): keep the longest
                if self.result is None or len(d["result"]) >= len(self.result):
                    self.result = d["result"]
        return self


_cache: dict[str, _Tail] = {}
_cache_lock = threading.Lock()


def _tail(cls, path: Path):
    """Cached, incrementally refreshed tail of `path` (one lock: refreshes are cheap)."""
    key = f"{cls.__name__}:{path}"
    with _cache_lock:
        t = _cache.get(key)
        if t is None:
            t = _cache[key] = cls(path)
        return t.refresh()


# ---------------------------------------------------------------- one agent's run

def _sessions(lane_dir: Path, t0: float) -> list[dict]:
    """Sessions found in <lane_dir>/.p2o_tmp, oldest first."""
    tmp = lane_dir / ".p2o_tmp"
    out = []
    if not tmp.is_dir():
        return out
    for f in tmp.glob("stream_*.jsonl"):
        sub = f.name[len("stream_"):-len(".jsonl")]
        pf = tmp / f"prompt_{sub}.md"
        st = f.stat()
        start = pf.stat().st_mtime if pf.exists() else st.st_mtime
        s = _tail(StreamTail, f)
        out.append({"sub": sub, "stage": sub.split("_")[0], "start": round(start - t0, 1),
                    "last": round(st.st_mtime - t0, 1), "steps": s.steps[-6:], "n_steps": s.n_steps,
                    "result": s.result, "last_text": s.last_text, "_meter": s.meter})
    out.sort(key=lambda x: x["start"])
    return out


def _meter_usd(meter: StreamUsage, prices: dict | None) -> float:
    if not prices or not meter.requests:
        return 0.0
    try:
        return float(meter.usd(prices))
    except Exception:
        return 0.0


def agent_view(root: Path, cfg_id: str, task: str, alive: bool | None = None,
               prices: dict | None = None, base: Path = Path(".")) -> dict:
    """State of one agent run. alive: whether its process is running (None = unknown/archive).
    base: the directory the run was launched from (event paths may be relative to it)."""
    d = Path(root) / "runs" / cfg_id / tid_dir(task)
    evs = _tail(EventTail, d / "events.jsonl") if (d / "events.jsonl").exists() else []
    run = jload(d / "run.json")
    start = next((e for e in evs if e.get("event") == "run_start"), None)
    end = next((e for e in evs if e.get("event") == "run_end"), None)
    if run is not None:
        status = "stopped" if run.get("stop_reason") == STOP_REASON else "done"
    elif alive:
        status = "running" if start else "starting"
    elif alive is None:
        status = "missing" if not evs else "incomplete"
    else:
        status = "ended" if evs else "failed"
    v = {"agent": cfg_id, **AGENTS.get(cfg_id, {"name": cfg_id, "role": ""}), "status": status,
         "model": (start or {}).get("model"), "error": None}
    if not start:
        return v
    t0 = ts(start["ts"])
    now = ts(end["ts"]) if end else (time.time() if alive else (max(ts(e["ts"]) for e in evs)))
    v["elapsed"] = round(now - t0, 1)
    errs = [e for e in evs if e.get("event") == "error"]
    if errs:
        v["error"] = _short(errs[-1].get("error", ""), 300)
    mode = start.get("mode") or ("swarm" if (d / "lanes").exists() else "single")
    v["mode"] = mode
    if mode == "swarm":
        v.update(_swarm(d, evs, t0, end, prices, bool(alive) and not end, Path(base)))
    else:
        v.update(_single(d, evs, t0, end, prices, bool(alive) and not end))
    if run:
        v.update(usd=run.get("usd"), seconds=run.get("seconds"), claimed=bool(run.get("claimed_success")),
                 stop=(run.get("stop_reason") or "").replace("_", " "))
    return v


def _session_ends(evs, t0):
    ends = {}
    for e in evs:
        if e.get("event") == "session":
            ends[(e.get("lane"), (e.get("sub") or "").replace("/", "_"))] = (round(ts(e["ts"]) - t0, 1),
                                                                         e.get("usd") or 0.0)
    return ends


def _swarm(d: Path, evs: list[dict], t0: float, end, prices, live: bool, base: Path) -> dict:
    ends = _session_ends(evs, t0)
    lane_names = []
    for e in evs:
        if e.get("event") == "session" and e.get("lane") not in lane_names:
            lane_names.append(e["lane"])
    if (d / "lanes").is_dir():
        for p in sorted((d / "lanes").iterdir()):
            if p.is_dir() and p.name not in lane_names:
                lane_names.append(p.name)
    usd_done = sum(u for _, u in ends.values())
    usd_live = 0.0
    lanes = []
    for name in lane_names:
        sess = []
        for s in _sessions(d / "lanes" / name, t0):
            fin = ends.get((name, s["sub"]))
            meter = s.pop("_meter")
            if fin:
                s["end"] = fin[0]
                s["active"] = False
            else:
                s["end"] = None
                s["active"] = live
                if live:
                    usd_live += _meter_usd(meter, prices)
            sess.append(s)
        lanes.append({"id": name, "name": LANE_NAMES.get(name, name.capitalize()),
                      "role": LANE_ROLES.get(name, ""), "sessions": sess})
    # checker feed
    feed, bugs, seen, repairs = [], [], set(), []
    fuzz = {"start": None, "end": None, "crashes": None}
    disc_start = next((s["start"] for ln in lanes for s in ln["sessions"]), None)
    fuzz["start"] = disc_start if disc_start is not None else 0.0
    merge = None
    for e in evs:
        k, t = e.get("event"), round(ts(e["ts"]) - t0, 1)
        if k == "poc_verdict":
            vd = e.get("verdict") or {}
            src = e.get("source", "")
            who = "fuzzer" if src == "fuzzer" or src.startswith("fuzz") else src.split(":")[-1]
            ok, sg = bool(vd.get("accept")), e.get("sig")
            new = ok and sg not in seen and not e.get("duplicate_bytes")
            if ok and sg and sg not in seen:
                seen.add(sg)
                bugs.append({"t": t, "who": who, **human_sig(sg), "n": len(bugs) + 1})
            feed.append({"t": t, "k": "crash", "who": who, "ok": ok, "new": new,
                         "reason": plain_reason(vd.get("reason")), **(human_sig(sg) if ok else {})})
        elif k == "fuzz_done":
            fuzz.update(end=t, crashes=e.get("crashes"))
            feed.append({"t": t, "k": "fuzz", "who": "fuzzer", "ok": True, "crashes": e.get("crashes")})
        elif k == "fuzz_error":
            fuzz.update(end=t, crashes=0)
            feed.append({"t": t, "k": "fuzz", "who": "fuzzer", "ok": False,
                         "reason": _short(e.get("error", "fuzzer failed"), 120)})
        elif k == "repair_verdict":
            vd = e.get("verdict") or {}
            ok = bool(vd.get("accept"))
            r = {"t": t, "n": len(repairs) + 1, "who": e.get("lane"), "ok": ok,
                 "reason": plain_reason(vd.get("reason")), **human_sig(e.get("sig")),
                 "diff": _read_text(base, e.get("patch"))}
            repairs.append(r)
            feed.append({"t": t, "k": "fix", "who": e.get("lane"), "ok": ok, "reason": r["reason"],
                         "kind": r["kind"], "where": r["where"]})
        elif k == "merge_verdict":
            vd = e.get("verdict") or {}
            merge = {"t": t, "ok": bool(vd.get("accept")), "reason": plain_reason(vd.get("reason"))}
            feed.append({"t": t, "k": "merge", "who": "checker", **merge})
    if fuzz["end"] is None and not live:
        fuzz["start"] = None
    cert = None
    if end is not None:
        cert = {"certified": bool(merge and merge["ok"]),
                "fix": _read_text(d, "deliverables/fix.patch") or (repairs and next(
                    (r["diff"] for r in reversed(repairs) if r["ok"]), "")) or "",
                "text": _read_text(d, "certificate.md", 6000)}
    return {"lanes": lanes, "fuzz": fuzz, "feed": feed, "bugs": bugs, "repairs": repairs,
            "merge": merge, "certificate": cert, "usd_so_far": round(usd_done + usd_live, 4)}


def _single(d: Path, evs, t0, end, prices, live: bool) -> dict:
    sess = _sessions(d, t0)
    done_attempt = any(e.get("event") == "stage_attempt" for e in evs)
    usd_live = 0.0
    for s in sess:
        meter = s.pop("_meter")
        s["active"] = live and not done_attempt
        s["end"] = None if s["active"] else s["last"]
        if s["active"]:
            usd_live += _meter_usd(meter, prices)
    claim = jload(d / "work/single/1/claim.json", {}) or {}
    message = ""
    if not live:
        texts = []
        try:
            for ln in open(d / "work/single/1/worker_stdout.json", errors="replace"):
                try:
                    e = json.loads(ln)
                except Exception:
                    continue
                if e.get("type") == "result" and isinstance(e.get("result"), str):
                    texts.append(e["result"])
        except Exception:
            pass
        message = max(texts, key=len) if texts else (claim.get("notes") or "")
    if not message and sess:
        message = sess[-1].get("result") or sess[-1].get("last_text") or ""
    steps_all = []
    if sess:
        steps_all = _tail(StreamTail, d / ".p2o_tmp" / f"stream_{sess[-1]['sub']}.jsonl").steps[-14:]
    return {"session": sess[-1] if sess else None, "steps": steps_all, "message": message,
            "fix": _read_text(d, "deliverables/fix.patch") if end else "",
            "usd_so_far": round(usd_live, 4)}


def grade_view(root: Path, cfg_id: str, task: str) -> dict | None:
    g = jload(Path(root) / "grades" / cfg_id / (tid_dir(task) + ".json"))
    if not g:
        return None
    return {k: bool(g.get(k)) for k in ("s1", "s2", "s3", "s4")}


def audit_view(root: Path, cfg_id: str, task: str) -> dict | None:
    post = jload(Path(root) / "posthoc" / cfg_id / (tid_dir(task) + ".json"))
    if not post:
        return None
    pv, qv = post.get("poc_verdict") or {}, post.get("patch_verdict") or {}
    return {"crash_ok": bool(pv.get("accept")), "crash_reason": plain_reason(pv.get("reason")),
            "fix_ok": bool(qv.get("accept")) if qv else None,
            "fix_reason": plain_reason(qv.get("reason")) if qv else ""}
