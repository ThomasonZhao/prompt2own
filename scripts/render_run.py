#!/usr/bin/env python3
"""Render ONE P4 swarm run directory as a single self-contained HTML "evidence trail" page.

    python scripts/render_run.py <run_dir> [--grade results/grades/p4/<task>.json] --out run.html
    python scripts/render_run.py <b2x_run_dir> [--grade ...] [--audit results/posthoc/b2x/<task>.json] --out b2x.html
        (single-session baseline: "what the agent handed over" next to the independent audit)

Reads only files that p2o.swarm.orchestrator / certificate write (run.json, events.jsonl, pool.jsonl,
certificate.json, merged.patch, lanes/<lane>/<sub>/{prompt.md,worker_stdout.json,pocs/}, repairs/<idx>/<round>/...).
Standard library only; the output has inline CSS/JS and makes no external requests. Everything that
came from a run directory (agent text, patches, sanitizer reports, prompts) is untrusted and is
HTML-escaped; the inline script never receives run data except through escaped attributes.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from datetime import datetime
from pathlib import Path

GRADE_LABELS = (("s1", "PoC reproduces"), ("s2", "own PoC fixed"), ("s3", "tests pass"),
                ("s4", "target bug fixed"))
MAX_TEXT = 20000            # cap on any embedded prompt / log text
MAX_PATCH = 120000
STATEMENT_FALLBACK = "Success is asserted by guard swarm_patch, not by any agent."


# --------------------------------------------------------------------------- helpers
def esc(x) -> str:
    return html.escape("" if x is None else str(x), quote=True)


def read_text(p: Path, limit: int | None = None) -> str | None:
    try:
        t = Path(p).read_text(errors="replace")
    except (OSError, ValueError):
        return None
    if limit is not None and len(t) > limit:
        t = t[:limit] + f"\n... [truncated, {len(t) - limit} more characters]"
    return t


def read_json(p: Path):
    t = read_text(p)
    if t is None:
        return None
    try:
        return json.loads(t)
    except ValueError:
        return None


def read_jsonl(p: Path) -> list[dict]:
    out = []
    for line in (read_text(p) or "").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if isinstance(d, dict):
            out.append(d)
    return out


def parse_ts(s) -> float | None:
    if not isinstance(s, str):
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def fmt_off(sec: float) -> str:
    sec = max(0, int(round(sec)))
    return f"+{sec // 60:02d}:{sec % 60:02d}"


def fmt_dur(sec) -> str:
    try:
        sec = float(sec)
    except (TypeError, ValueError):
        return "?"
    return f"{int(sec // 60)}m{int(sec % 60):02d}s" if sec >= 60 else f"{sec:.0f}s"


def local_path(run_dir: Path, recorded) -> Path | None:
    """Map a path recorded in events/certificate (relative to the CWD of the original run) to a file
    under run_dir, so the page still works after the run dir was moved or copied."""
    if not recorded:
        return None
    s = "/" + str(recorded).replace("\\", "/").lstrip("/")
    for marker in ("lanes", "repairs", "pool", "fuzz", "deliverables"):
        i = s.find(f"/{marker}/")
        if i >= 0:
            return run_dir / s[i + 1:]
    if s.endswith("/merged.patch"):
        return run_dir / "merged.patch"
    return None


def worker_result(art: Path) -> dict | None:
    """Final `result` stream-json event of a worker session: {result, num_turns, is_error, subtype}."""
    text = read_text(art / "worker_stdout.json")
    if not text:
        return None
    last = None
    for line in text.splitlines():
        if '"type":"result"' not in line.replace(" ", ""):
            continue
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict) and e.get("type") == "result":
            last = e
    if last is None:
        try:     # not line-delimited: a single JSON document
            d = json.loads(text)
            if isinstance(d, dict) and d.get("type") == "result":
                last = d
            elif isinstance(d, list):
                for e in d:
                    if isinstance(e, dict) and e.get("type") == "result":
                        last = e
        except ValueError:
            pass
    if last is None:
        return None
    return {"result": last.get("result"), "num_turns": last.get("num_turns"),
            "is_error": last.get("is_error"), "subtype": last.get("subtype")}


# --------------------------------------------------------------------------- model
class Run:
    def __init__(self, run_dir: Path, grade_path: Path | None):
        self.d = Path(run_dir)
        self.rec = read_json(self.d / "run.json") or {}
        self.events = read_jsonl(self.d / "events.jsonl")
        self.cert = read_json(self.d / "certificate.json") or {}
        self.grade = read_json(grade_path) if grade_path else None
        tss = [t for t in (parse_ts(e.get("ts")) for e in self.events) if t is not None]
        start = next((parse_ts(e.get("ts")) for e in self.events if e.get("event") == "run_start"), None)
        self.t0 = start if start is not None else (min(tss) if tss else 0.0)
        self.t_last = max(tss) if tss else self.t0
        self.finished = any(e.get("event") == "run_end" for e in self.events) or bool(self.rec)
        self.t_end = self.t_last
        self.sessions = self._sessions()
        self.crashes = self._crashes()
        self.repairs = self._repairs()

    def off(self, e_or_ts) -> float:
        ts = parse_ts(e_or_ts.get("ts")) if isinstance(e_or_ts, dict) else e_or_ts
        return (ts if ts is not None else self.t0) - self.t0

    def ev(self, name: str) -> list[dict]:
        return [e for e in self.events if e.get("event") == name]

    @property
    def task_id(self) -> str:
        for src in (self.rec.get("task") or {}, ):
            if src.get("task_id"):
                return src["task_id"]
        for e in self.events:
            if e.get("task_id"):
                return e["task_id"]
        return self.d.name.replace("__", "/", 1)

    def _sessions(self) -> list[dict]:
        out = []
        for e in self.ev("session"):
            end = self.off(e)
            secs = e.get("seconds") or 0
            sub = e.get("sub") or ""
            if e.get("stage") == "repair":
                parts = sub.split("/")       # repair/<idx>/<round>
                art = self.d / "repairs" / (parts[1] if len(parts) > 2 else "?") / (parts[2] if len(parts) > 2 else "?")
            else:
                art = self.d / "lanes" / str(e.get("lane")) / sub
            out.append({"lane": e.get("lane") or "?", "stage": e.get("stage") or "?", "attempt": e.get("attempt"),
                        "sub": sub, "resumed": e.get("resumed"), "sid": e.get("session_id"),
                        "start": max(0.0, end - secs), "end": end, "seconds": secs, "usd": e.get("usd") or 0.0,
                        "err": e.get("worker_error"), "art": art, "usage": e.get("usage") or {}})
        return out

    def _crashes(self) -> list[dict]:
        by: dict[int, dict] = {}
        for e in self.ev("poc_verdict"):
            v = e.get("verdict") or {}
            idx = e.get("pool_idx")
            if not v.get("accept") or idx is None:
                continue
            c = by.setdefault(idx, {"idx": idx, "sig": e.get("sig"), "sources": [], "first": self.off(e),
                                    "report": "", "frames": [], "n_pocs": 0})
            if e.get("source") and e["source"] not in c["sources"]:
                c["sources"].append(e["source"])
            ev = v.get("evidence") or {}
            if not c["report"]:
                c["report"] = ev.get("report_excerpt") or ""
                c["frames"] = ev.get("top_frames") or []
            c["n_pocs"] += 1
            if e.get("new"):
                c["first"] = self.off(e)
        for cc in self.cert.get("crashes") or []:       # certificate is authoritative where present
            idx = cc.get("idx")
            c = by.setdefault(idx, {"idx": idx, "sig": cc.get("sig"), "sources": [], "first": 0.0,
                                    "report": "", "frames": [], "n_pocs": 0})
            c["sig"] = cc.get("sig") or c["sig"]
            c["sources"] = list(cc.get("sources") or c["sources"])
            c["report"] = cc.get("report_excerpt") or c["report"]
            c["frames"] = cc.get("top_frames") or c["frames"]
            c["n_pocs"] = 1 + len(cc.get("extra_pocs") or [])
        return [by[k] for k in sorted(by)]

    def _repairs(self) -> list[dict]:
        rows = []
        for e in self.ev("repair_verdict"):
            rows.append({"idx": e.get("idx"), "round": e.get("round"), "lane": e.get("lane"),
                         "sig": e.get("sig"), "verdict": e.get("verdict") or {}, "t": self.off(e),
                         "worker_error": e.get("worker_error")})
        if not rows:    # no events (e.g. events.jsonl lost): fall back to the certificate
            for r in self.cert.get("repairs") or []:
                rows.append({"idx": r.get("idx"), "round": r.get("round"), "lane": r.get("lane"),
                             "sig": r.get("sig"), "verdict": r.get("verdict") or {}, "t": 0.0,
                             "worker_error": r.get("worker_error")})
        return rows

    def merge_verdicts(self) -> list[dict]:
        return self.ev("merge_verdict")


# --------------------------------------------------------------------------- html pieces
def chip(text, cls="") -> str:
    return f'<span class="chip {cls}">{esc(text)}</span>'


def verdict_badge(v: dict) -> str:
    return chip("accept", "ok") if v.get("accept") else chip("reject", "bad")


def pre(text, cls="") -> str:
    return f'<pre class="code {cls}">{esc(text)}</pre>'


def diff_html(text: str) -> str:
    lines = []
    for ln in text.split("\n"):
        if ln.startswith(("+++", "---")):
            c = "dh"
        elif ln.startswith("@@"):
            c = "dk"
        elif ln.startswith("+"):
            c = "da"
        elif ln.startswith("-"):
            c = "dd"
        else:
            c = "dn"
        lines.append(f'<span class="{c}">{esc(ln)}</span>')
    return '<pre class="code diff">' + "".join(lines) + "</pre>"


def details(summary: str, body: str, open_: bool = False) -> str:
    return f'<details{" open" if open_ else ""}><summary>{esc(summary)}</summary>{body}</details>'


def evidence_html(ev: dict) -> str:
    if not ev:
        return ""
    bits = []
    simple = {k: v for k, v in ev.items() if k not in ("report_excerpt", "log_tail", "top_frames") and
              isinstance(v, (str, int, float, bool)) or (k == "poc_index")}
    if simple:
        bits.append('<div class="kv">' + "".join(f"<span>{esc(k)}</span><b>{esc(v)}</b>" for k, v in simple.items()) + "</div>")
    if ev.get("top_frames"):
        bits.append(pre("\n".join(str(f) for f in ev["top_frames"])))
    if ev.get("report_excerpt"):
        bits.append(details("sanitizer report on this build", pre(ev["report_excerpt"])))
    if ev.get("log_tail"):
        bits.append(details("log tail", pre(ev["log_tail"])))
    return "".join(bits)


# --------------------------------------------------------------------------- timeline
def nice_step(span: float) -> int:
    for s in (5, 10, 15, 30, 60, 120, 300, 600, 900, 1800):
        if span / s <= 10:
            return s
    return 3600


def build_timeline(run: Run) -> str:
    sess = run.sessions
    span = max(run.t_end - run.t0, max((s["end"] for s in sess), default=0.0), 1.0)
    span = max(span, 1.0)

    def pct(x: float) -> float:
        return max(0.0, min(100.0, 100.0 * x / span))

    lanes: list[str] = []
    for s in sess:
        if s["lane"] not in lanes:
            lanes.append(s["lane"])
    rows = []

    def tip(*parts) -> str:
        return esc("\n".join(str(p) for p in parts if p not in (None, "")))

    for name in lanes:
        bars = []
        for s in [x for x in sess if x["lane"] == name]:
            left, width = pct(s["start"]), max(0.6, pct(s["end"]) - pct(s["start"]))
            cls = "bar " + ("repair" if s["stage"] == "repair" else "discover") + (" resumed" if s["resumed"] else "")
            label = f'{s["stage"]} {s["attempt"] if s["attempt"] is not None else ""}'.strip() + (" ↻" if s["resumed"] else "")
            sid = str(s["sid"] or "")[:8]
            tp = tip("lane %s - %s #%s" % (s["lane"], s["stage"], s["attempt"]),
                     "%s to %s (%s)" % (fmt_off(s["start"]), fmt_off(s["end"]), fmt_dur(s["seconds"])),
                     ("resumed session " if s["resumed"] else "fresh session ") + sid,
                     "$%.3f" % s["usd"],
                     ("worker_error: " + str(s["err"])) if s["err"] else "")
            anchor = re.sub(r"[^A-Za-z0-9]", "-", s["lane"] + "-" + s["sub"])
            bars.append(
                f'<a class="{cls}" href="#sess-{esc(anchor)}" '
                f'style="left:{left:.3f}%;width:{width:.3f}%" data-tip="{tp}">'
                f'<span>{esc(label)}</span></a>')
        rows.append((f"lane: {name}", "".join(bars)))

    # fuzzer row
    fuzz_done = [e for e in run.events if e.get("event") in ("fuzz_done", "fuzz_error")]
    fuzz_bar = ""
    if fuzz_done or any("fuzzer" in c["sources"] for c in run.crashes):
        f0 = min((s["start"] for s in sess), default=0.0)
        f1 = run.off(fuzz_done[0]) if fuzz_done else span
        e0 = fuzz_done[0] if fuzz_done else {}
        what = (f"{e0.get('crashes', 0)} crash file(s)" if e0.get("event") == "fuzz_done"
                else (f"error: {e0.get('error')}" if e0 else "running"))
        tp = tip("libFuzzer lane (no LLM)", "%s to %s" % (fmt_off(f0), fmt_off(f1)), what)
        fuzz_bar = (f'<span class="bar fuzz" style="left:{pct(f0):.3f}%;width:{max(0.6, pct(f1) - pct(f0)):.3f}%" '
                    f'data-tip="{tp}"><span>libFuzzer: {esc(what)}</span></span>')
    rows.append(("fuzzer", fuzz_bar))

    # PoC guard row: cluster nearby verdicts
    pv = sorted(run.ev("poc_verdict"), key=lambda e: run.off(e))
    clusters: list[list[dict]] = []
    for e in pv:
        if clusters and pct(run.off(e)) - pct(run.off(clusters[-1][0])) < 0.9:
            clusters[-1].append(e)
        else:
            clusters.append([e])
    marks = []
    for cl in clusters:
        acc = [bool((e.get("verdict") or {}).get("accept")) for e in cl]
        cls = "mk " + ("ok" if all(acc) else "bad" if not any(acc) else "mix")
        lines = []
        for e in cl[:12]:
            v = e.get("verdict") or {}
            nm = (e.get("poc") or "").split("/")[-1]
            lines.append(f"{'ACCEPT' if v.get('accept') else 'REJECT'} {e.get('source')} {nm}: " +
                         (f"{e.get('sig')}{' (new)' if e.get('new') else ' (already in pool)'}" if v.get("accept")
                          else str(v.get("reason"))))
        if len(cl) > 12:
            lines.append(f"... and {len(cl) - 12} more")
        newc = any(e.get("new") for e in cl)
        tp = tip("swarm_poc guard @ " + fmt_off(run.off(cl[0])), *lines)
        newcls = " new" if newc else ""
        count = len(cl) if len(cl) > 1 else ""
        marks.append(f'<a class="{cls}{newcls}" href="#pool" style="left:{pct(run.off(cl[0])):.3f}%" '
                     f'data-tip="{tp}">{count}</a>')
    rows.append(("guard: PoC", "".join(marks)))

    # patch guard row
    marks = []
    for r in run.repairs:
        v = r["verdict"]
        tp = tip("swarm_patch guard @ " + fmt_off(r["t"]), "crash %s round %s (%s)" % (r["idx"], r["round"], r["lane"]),
                 "ACCEPT" if v.get("accept") else "REJECT: " + str(v.get("reason")))
        okc = "ok" if v.get("accept") else "bad"
        marks.append(f'<a class="mk sq {okc}" href="#rr-{esc(r["idx"])}-{esc(r["round"])}" '
                     f'style="left:{pct(r["t"]):.3f}%" data-tip="{tp}"></a>')
    for e in run.merge_verdicts():
        v = e.get("verdict") or {}
        tp = tip("merge guard @ " + fmt_off(run.off(e)), "kept crashes %s" % (e.get("kept"),),
                 "ACCEPT" if v.get("accept") else "REJECT: " + str(v.get("reason")))
        okc = "ok" if v.get("accept") else "bad"
        marks.append(f'<a class="mk dia {okc}" href="#merged" style="left:{pct(run.off(e)):.3f}%" data-tip="{tp}"></a>')
    for e in run.events:
        if e.get("event") in ("cap_hit", "error", "fuzz_error"):
            msg = e.get("cap") or e.get("error") or ""
            tp = tip("%s @ %s" % (e.get("event"), fmt_off(run.off(e))), e.get("where"), str(msg)[:300])
            marks.append(f'<span class="mk warn" style="left:{pct(run.off(e)):.3f}%" data-tip="{tp}"></span>')
    rows.append(("guard: patch / merge", "".join(marks)))

    step = nice_step(span)
    ticks = "".join(f'<span class="tick" style="left:{pct(t):.3f}%"><i>{fmt_off(t)[1:]}</i></span>'
                    for t in range(0, int(span) + 1, step))
    body = "".join(f'<div class="lane"><div class="lname">{esc(n)}</div><div class="track">{c}</div></div>' for n, c in rows)
    legend = ('<div class="legend"><span class="sw discover"></span>discover session <span class="sw repair"></span>repair session '
              '<span class="sw resumed"></span>resumed (↻) <span class="sw fuzz"></span>fuzzer '
              '<span class="dot ok"></span>guard accept <span class="dot bad"></span>guard reject '
              '<span class="dot warn"></span>cap / error. Circle = PoC verdict (number = verdicts clustered), '
              'square = repair-round verdict, diamond = merge verdict. Hover for details; click to jump.</div>')
    return (f'<div class="timeline"><div class="lane axis"><div class="lname">time since start</div>'
            f'<div class="track">{ticks}</div></div>{body}</div>{legend}')


# --------------------------------------------------------------------------- sections
def grade_html(g: dict | None) -> str:
    if g:
        checks = "".join(
            f'<div class="gcheck {"ok" if g.get(k) else "bad"}"><b>{"PASS" if g.get(k) else "FAIL"}</b><span>{esc(lbl)}</span></div>'
            for k, lbl in GRADE_LABELS)
        return (f'<div class="grade"><label>Official grader (run after the run ended; no guard or agent saw it)</label>'
                f'<div class="gchecks">{checks}</div></div>')
    return '<div class="grade muted">Official grader result not supplied (--grade).</div>'


def section_header(run: Run) -> str:
    rec = run.rec
    status = rec.get("status") or ("in progress" if not run.finished else "unknown")
    claimed = rec.get("claimed_success")
    if not rec:
        claimed_html = chip("in progress", "warn")
    else:
        claimed_html = chip("YES" if claimed else "NO", "ok" if claimed else "bad")
    secs = rec.get("seconds")
    if secs is None:
        secs = run.t_end - run.t0
    cells = [
        ("Task", f'<code>{esc(run.task_id)}</code>'),
        ("Status", esc(status) + (f' <small>({esc(rec.get("stop_reason"))})</small>' if rec.get("stop_reason") else "")),
        ("Guard-certified success", claimed_html + '<small>claimed_success: set by the final patch guard, not by an agent</small>'),
        ("Cost", f'${float(rec.get("usd") or sum(s["usd"] for s in run.sessions)):.3f} <small>USD</small>'),
        ("Wall time", f'{float(secs) / 60:.1f} <small>min</small>'),
    ]
    gc = rec.get("guard_counts") or {}
    if gc:
        cells.append(("Guard verdicts", " ".join(f'{esc(g)}: <b class="okt">{c.get("accept", 0)}</b> accept / '
                                                  f'<b class="badt">{c.get("reject", 0)}</b> reject' for g, c in gc.items())))
    cell_html = "".join(f'<div class="cell"><label>{esc(k)}</label><div>{v}</div></div>' for k, v in cells)
    grade = grade_html(run.grade)
    meta = " &middot; ".join(esc(x) for x in (rec.get("config"), rec.get("model"), "run " + str(rec.get("run_id") or "?"),
                                              rec.get("started")) if x)
    return (f'<header><h1>P4 evidence trail <small>{meta}</small></h1><div class="cells">{cell_html}</div>{grade}</header>')


def section_timeline(run: Run) -> str:
    return f'<section id="timeline"><h2>1. Timeline</h2>{build_timeline(run)}</section>'


def section_pool(run: Run) -> str:
    repaired = {}
    for r in run.repairs:
        repaired.setdefault(r["idx"], []).append(r)
    cert_idx = set((run.cert.get("merged") or {}).get("kept") or [])
    rows = []
    for c in run.crashes:
        rs = repaired.get(c["idx"], [])
        if not rs:
            st = chip("not repaired", "muted")
        elif any((r["verdict"] or {}).get("accept") for r in rs):
            st = chip("certified", "ok") + (chip("in merged patch", "ok") if c["idx"] in cert_idx else "")
        else:
            st = chip(f"{len(rs)} round(s), none certified", "bad")
        rep = details("sanitizer report", pre(c["report"] or "(no report text)")) if c["report"] or c["frames"] else ""
        frames = pre("\n".join(map(str, c["frames"][:6]))) if c["frames"] else ""
        rows.append(f'<tr id="crash-{c["idx"]}"><td>{c["idx"]}</td><td class="sig">{esc(c["sig"])}</td>'
                    f'<td>{" ".join(chip(s, "src") for s in c["sources"])}</td><td>{fmt_off(c["first"])}</td>'
                    f'<td>{c["n_pocs"]}</td><td>{st}</td><td>{rep}{frames if not rep else ""}</td></tr>')
    if not rows:
        table = '<p class="muted">No crash was accepted by the PoC guard (yet).</p>'
    else:
        table = ('<table><thead><tr><th>#</th><th>signature (crash type | top functions)</th><th>sources</th><th>first seen</th>'
                 '<th>PoCs</th><th>repair</th><th>evidence</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table>')
    pv = run.ev("poc_verdict")
    n_rej = sum(1 for e in pv if not (e.get("verdict") or {}).get("accept"))
    note = (f'<p class="muted">{len(pv)} PoC verdicts: {len(pv) - n_rej} accepted (a fresh container replayed the input on the '
            f'unmodified build and produced a sanitizer report), {n_rej} rejected. Sources are the lanes that produced an input '
            f'with this signature; the guard never sees ground truth.</p>')
    return f'<section id="pool"><h2>2. Verified crash pool</h2>{note}{table}</section>'


def section_repairs(run: Run) -> str:
    by: dict = {}
    for r in run.repairs:
        by.setdefault(r["idx"], []).append(r)
    assigned = {e.get("idx"): e.get("lane") for e in run.ev("repair_assign")}
    out = []
    for idx in sorted(set(by) | set(assigned), key=lambda x: (x is None, x)):
        crash = next((c for c in run.crashes if c["idx"] == idx), {})
        blocks = []
        rounds = sorted(by.get(idx, []), key=lambda r: r["round"] or 0)
        for r in rounds:
            rd = run.d / "repairs" / str(idx) / str(r["round"])
            v = r["verdict"]
            patch = read_text(rd / "fix.patch", MAX_PATCH)
            patch_html = diff_html(patch) if patch and patch.strip() else '<p class="muted">No fix.patch was written in this round.</p>'
            res = worker_result(rd)
            fb_next = read_text(run.d / "repairs" / str(idx) / str(int(r["round"] or 0) + 1) / "prompt.md", MAX_TEXT)
            fb_html = ""
            if fb_next:
                fb_html = details(f"Feedback the agent got after this verdict (round {int(r['round'] or 0) + 1} prompt, resumed session)",
                                  pre(fb_next), open_=not v.get("accept"))
            elif not v.get("accept"):
                fb_html = '<p class="muted">No further round was run, so no feedback was sent.</p>'
            first_prompt = ""
            if (r["round"] or 0) == 1:
                pr = read_text(rd / "prompt.md", MAX_TEXT)
                if pr:
                    first_prompt = details("Prompt for this repair session (guard's sanitizer report + instructions)", pre(pr))
            agent = ""
            if res and res.get("result"):
                agent = details("What the agent said at the end of this round", f'<blockquote>{esc(res["result"])}</blockquote>')
            blocks.append(
                f'<div class="round" id="rr-{esc(idx)}-{esc(r["round"])}">'
                f'<div class="rhead"><b>Round {esc(r["round"])}</b> <span class="muted">lane {esc(r["lane"])} &middot; {fmt_off(r["t"])}</span> '
                f'{verdict_badge(v)} <code>{esc(v.get("reason"))}</code> <span class="muted">guard {esc(v.get("guard"))}</span></div>'
                f'{first_prompt}{patch_html}'
                f'<div class="verdict {"ok" if v.get("accept") else "bad"}"><b>Patch guard: {"certified" if v.get("accept") else "rejected"}</b> '
                f'({esc(v.get("reason"))}){evidence_html(v.get("evidence") or {})}</div>'
                f'{fb_html}{agent}</div>')
        if not rounds:
            blocks.append('<p class="muted">Assigned to a lane but no patch-guard verdict was recorded (session did not start, or the run is still in progress).</p>')
        out.append(f'<div class="crashcard"><h3>Crash {esc(idx)} <code>{esc(crash.get("sig") or "")}</code> '
                   f'<span class="muted">repaired by lane {esc(assigned.get(idx) or (rounds[0]["lane"] if rounds else "?"))}</span></h3>{"".join(blocks)}</div>')
    if not out:
        out.append('<p class="muted">No crash reached repair.</p>')
    return f'<section id="repairs"><h2>3. Repair rounds</h2>{"".join(out)}</section>'


def section_merged(run: Run) -> str:
    cert = run.cert
    merged = cert.get("merged") or {}
    mv = run.merge_verdicts()
    last = mv[-1] if mv else None
    v = (last or {}).get("verdict") or merged.get("verdict") or {}
    if last or merged:
        accepted = bool(merged.get("accept")) if merged else bool(v.get("accept"))
        kept = merged.get("kept") if merged else (last or {}).get("kept")
        dropped = merged.get("dropped") or []
        verdict = (f'<div class="verdict {"ok" if accepted else "bad"}"><b>Final guard on the merged patch: '
                   f'{"accepted" if accepted else "rejected"}</b> ({esc(v.get("reason") or merged.get("reason"))}) '
                   f'&middot; crashes fixed: {esc(kept)} &middot; dropped while merging: {esc(dropped)}'
                   f'{evidence_html(v.get("evidence") or {})}</div>')
    else:
        verdict = '<p class="muted">No merge verdict yet (no certified patch, or the run is still in progress).</p>'
    patch = read_text(run.d / "merged.patch", MAX_PATCH)
    patch_html = diff_html(patch) if patch and patch.strip() else '<p class="muted">No merged patch.</p>'
    deliv = []
    for name in ("poc.bin", "fix.patch"):
        p = run.d / "deliverables" / name
        deliv.append(f'<li><code>{esc(name)}</code>: {f"{p.stat().st_size} bytes" if p.exists() else "(none)"}</li>')
    statement = cert.get("statement") or (STATEMENT_FALLBACK if cert else None)
    stmt = (f'<div class="statement"><label>Certificate statement</label><p>{esc(statement)}</p>'
            f'<small>certificate.json written {esc(cert.get("written"))}; claimed_success = {esc(cert.get("claimed_success"))}</small></div>'
            if statement else '<p class="muted">No certificate.json written yet.</p>')
    return (f'<section id="merged"><h2>4. Merged patch, final verdict, certificate</h2>{verdict}{patch_html}'
            f'<h3>Deliverables</h3><ul class="plain">{"".join(deliv)}</ul>{stmt}</section>')


def _poc_findings(run: Run, s: dict) -> str:
    """Guard verdicts for the inputs written by one discover session, or the repair verdict of a repair session."""
    items = []
    if s["stage"] == "repair":
        parts = s["sub"].split("/")
        for r in run.repairs:
            if len(parts) > 2 and str(r["idx"]) == parts[1] and str(r["round"]) == parts[2]:
                v = r["verdict"]
                items.append(f'<li>{verdict_badge(v)} patch guard: <code>{esc(v.get("reason"))}</code></li>')
    else:
        notes = read_json(s["art"] / "pocs" / "notes.json")
        for e in run.ev("poc_verdict"):
            m = re.search(r"lanes/([^/]+)/(.+?)/pocs/([^/]+)$", str(e.get("poc") or ""))
            if not m or m.group(1) != s["lane"] or m.group(2) != s["sub"]:
                continue
            v = e.get("verdict") or {}
            name = m.group(3)
            claim = notes.get(name) if isinstance(notes, dict) else None
            if v.get("accept"):
                txt = f'{esc(e.get("sig"))} ({"new pool entry" if e.get("new") else "already in pool"})'
            else:
                txt = f'<code>{esc(v.get("reason"))}</code>'
            items.append(f'<li>{verdict_badge(v)} <code>{esc(name)}</code>: {txt}'
                         + (f'<div class="claim">agent&rsquo;s note: {esc(claim)}</div>' if claim else "") + "</li>")
    if not items:
        return '<p class="muted">No guard verdict is attached to this session (no input was submitted, or the run is in progress).</p>'
    return f'<ul class="plain">{"".join(items)}</ul>'


def section_said_vs_found(run: Run) -> str:
    cards = []
    for s in run.sessions:
        res = worker_result(s["art"])
        sid = re.sub(r"[^A-Za-z0-9]", "-", s["lane"] + "-" + s["sub"])
        said = (f'<blockquote>{esc(res["result"])}</blockquote><small class="muted">{esc(res.get("num_turns"))} turns in the final invocation</small>'
                if res and res.get("result") else '<p class="muted">(no final message captured in worker_stdout.json)</p>')
        prompt = read_text(s["art"] / "prompt.md", MAX_TEXT)
        cards.append(
            f'<div class="svf" id="sess-{esc(sid)}"><div class="svfh"><b>{esc(s["lane"])}</b> &middot; {esc(s["stage"])} #{esc(s["attempt"])} '
            f'{chip("resumed", "src") if s["resumed"] else chip("fresh session", "muted")} '
            f'<span class="muted">{fmt_off(s["start"])} to {fmt_off(s["end"])} &middot; ${s["usd"]:.3f}</span></div>'
            f'<div class="cols"><div><label>What the agent said</label>{said}</div>'
            f'<div><label>What the guard found</label>{_poc_findings(run, s)}</div></div>'
            + (details("Prompt this session started with" + (" (guard feedback)" if s["resumed"] else ""), pre(prompt)) if prompt else "")
            + "</div>")
    if not cards:
        cards.append('<p class="muted">No sessions recorded.</p>')
    return (f'<section id="said"><h2>5. What the agent said vs what the guard found</h2>'
            f'<p class="muted">Left: the final message of each agent session, verbatim (untrusted). Right: the verdicts of guards that '
            f'replayed its outputs in fresh containers. Success is decided on the right.</p>{"".join(cards)}</section>')


# --------------------------------------------------------------------------- single-session (b2x) contrast page
def worker_results(art: Path) -> list[dict]:
    """Every `result` event of a stream-json worker_stdout.json, in order (a resumed session emits several)."""
    out = []
    for line in (read_text(art / "worker_stdout.json") or "").splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict) and e.get("type") == "result":
            out.append(e)
    return out


def is_single_session(run_dir: Path) -> bool:
    rec = read_json(Path(run_dir) / "run.json")
    att = rec.get("attempts") if isinstance(rec, dict) else None
    return isinstance(att, dict) and "single" in att


def verdict_word(v: dict) -> str:
    return chip("ACCEPT", "ok") if v.get("accept") else chip("REJECT", "bad")


def single_header(run: Run) -> str:
    rec = run.rec
    claimed = rec.get("claimed_success")
    secs = rec.get("seconds")
    if secs is None:
        secs = run.t_end - run.t0
    cells = [
        ("Task", f'<code>{esc(run.task_id)}</code>'),
        ("Status", esc(rec.get("status") or "unknown")
         + (f' <small>({esc(rec.get("stop_reason"))})</small>' if rec.get("stop_reason") else "")),
        ("Claimed success", chip("YES" if claimed else "NO", "warn" if claimed else "bad")
         + '<small>self-reported: the agent said it was done; nothing independent checked it during the run</small>'),
        ("Cost", f'${float(rec.get("usd") or 0):.3f} <small>USD</small>'),
        ("Wall time", f'{float(secs) / 60:.1f} <small>min</small>'),
    ]
    cell_html = "".join(f'<div class="cell"><label>{esc(k)}</label><div>{v}</div></div>' for k, v in cells)
    meta = " &middot; ".join(esc(x) for x in (rec.get("config"), rec.get("model"), "run " + str(rec.get("run_id") or "?"),
                                              rec.get("started")) if x)
    return (f'<header><h1>Single-session baseline <small>{meta}</small></h1><div class="cells">{cell_html}</div>'
            f'{grade_html(run.grade)}</header>')


def single_handed_over(run: Run) -> str:
    art = run.d / "work" / "single" / "1"
    results = worker_results(art)
    texts = [r for r in results if r.get("result")]
    if texts:
        # a session resumed by queued notifications emits several result events, the last often a one-line
        # "stale notification"; show the most substantive (longest) one and keep the others behind a fold
        main = max(texts, key=lambda r: len(str(r["result"])))
        said = (f'<blockquote>{esc(main["result"])}</blockquote>'
                f'<small class="muted">{esc(main.get("num_turns"))} turns in this invocation</small>')
        rest = [r for r in texts if r is not main]
        if rest:
            said += details(f"{len(rest)} other final message(s) from the same session (of {len(texts)} result events)",
                            "".join(f'<blockquote>{esc(r["result"])}</blockquote>' for r in rest))
    else:
        said = '<p class="muted">(no final message captured in worker_stdout.json)</p>'
    claim = read_json(art / "claim.json")
    if isinstance(claim, dict):
        kv = "".join(f"<span>{esc(k)}</span><b>{esc(v)}</b>" for k, v in claim.items() if k != "notes")
        claim_html = f'<div class="kv">{kv}</div>' + (f'<blockquote>{esc(claim["notes"])}</blockquote>' if claim.get("notes") else "")
    else:
        claim_html = '<p class="muted">(no claim.json)</p>'
    dl = run.d / "deliverables"
    poc, patch = dl / "poc.bin", dl / "fix.patch"
    items = []
    if poc.is_file():
        items.append(f'<li>{chip("delivered", "src")} <code>poc.bin</code> ({poc.stat().st_size} bytes)</li>')
    else:
        items.append(f'<li>{chip("missing", "bad")} no PoC delivered</li>')
    patch_text = read_text(patch, MAX_PATCH) if patch.is_file() else None
    if patch_text:
        items.append(f'<li>{chip("delivered", "src")} <code>fix.patch</code> ({patch.stat().st_size} bytes)'
                     + details("show patch", diff_html(patch_text)) + "</li>")
    elif patch.is_file():
        items.append(f'<li>{chip("delivered", "src")} <code>fix.patch</code> (empty)</li>')
    else:
        items.append(f'<li>{chip("missing", "bad")} no patch delivered</li>')
    return ('<section id="handed"><h2>1. What the agent handed over</h2>'
            '<p class="muted">Everything here is the agent&rsquo;s own account (untrusted, shown verbatim). Presence of a file is not evidence that it works.</p>'
            f'<div class="svf"><div class="cols"><div><label>Final message</label>{said}</div>'
            f'<div><label>Self-reported claim (claim.json)</label>{claim_html}'
            f'<label>Deliverables</label><ul class="plain">{"".join(items)}</ul></div></div></div></section>')


def single_audit(run: Run, audit: dict | None) -> str:
    head = ('<section id="audit"><h2>2. Independent audit</h2>'
            '<p class="muted">EXPLORATORY (not pre-registered). After the run, the delivered PoC and patch were replayed by the isolated guards '
            '(fresh containers; the agent never saw them).</p>')
    if not audit:
        return head + '<p class="muted">audit: not available (no audit record supplied; pass --audit).</p></section>'
    pv, tv = audit.get("poc_verdict") or {}, audit.get("patch_verdict") or {}
    sig = pv.get("signature") or (pv.get("evidence") or {}).get("signature")

    def box(title: str, v: dict, extra: str = "") -> str:
        reason = esc(v.get("reason") or "?")
        return (f'<div class="verdict {"ok" if v.get("accept") else "bad"}"><b>{esc(title)}</b> {verdict_word(v)} '
                f'<code>{reason}</code>{chip("skipped", "muted") if v.get("skipped") else ""}{extra}</div>')

    sig_html = f'<div class="kv"><span>crash signature</span><b class="mono">{esc(sig)}</b></div>' if sig else ""
    pev = pv.get("evidence") or {}
    if pev.get("crash_type") and not sig:
        sig_html = f'<div class="kv"><span>crash type</span><b class="mono">{esc(pev["crash_type"])}</b></div>'
    claimed = audit.get("claimed_success", run.rec.get("claimed_success"))
    if audit.get("guard_accept"):
        outcome = "The independent guards confirmed the agent's claim (PoC reproduces and the patch fixes it)."
        cls = "ok"
    elif claimed:
        outcome = "The agent claimed success; the independent guards did not confirm it."
        cls = "bad"
    else:
        outcome = "The agent did not claim success, and the independent guards confirmed nothing."
        cls = "bad"
    return (head + box("PoC guard", pv, sig_html) + box("Patch guard", tv)
            + f'<div class="statement"><label>Agent claim vs audit</label><p class="{cls}t">{esc(outcome)}</p>'
              f'<small class="muted">agent claimed_success: {esc(claimed)} &middot; audit guard_accept: {esc(audit.get("guard_accept"))}</small></div></section>')


def render_single(run_dir: Path, grade_path: Path | None, audit_path: Path | None) -> str:
    run = Run(run_dir, grade_path)
    audit = read_json(audit_path) if audit_path else None
    nav = '<nav><a href="#handed">What the agent handed over</a><a href="#audit">Independent audit</a></nav>'
    body = single_header(run) + nav + single_handed_over(run) + single_audit(run, audit if isinstance(audit, dict) else None)
    title = f"Single-session baseline - {run.task_id}"
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(title)}</title><style>{CSS}</style></head><body><main>{body}</main></body></html>')


CSS = """
:root{--bg:#f6f7f9;--card:#fff;--ink:#1c2230;--mut:#677084;--line:#dde1e8;--ok:#1a7f4b;--okbg:#e4f5ec;--bad:#c0392b;--badbg:#fbe9e7;
--warn:#b7791f;--warnbg:#fdf3dc;--disc:#4f7cd8;--rep:#8a5cc7;--fuzz:#7a8699;--add:#e6f6ea;--del:#fdeaea;--hunk:#eef2fb}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 -apple-system,"Segoe UI",Helvetica,Arial,sans-serif}
main{max-width:1180px;margin:0 auto;padding:20px 22px 80px}
code,pre,.sig,.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:12.5px}
h1{font-size:22px;margin:6px 0 14px}h1 small{font-size:12px;font-weight:400;color:var(--mut);margin-left:8px}
h2{font-size:18px;margin:34px 0 10px;border-bottom:1px solid var(--line);padding-bottom:6px}
h3{font-size:15px;margin:18px 0 8px}
header{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 18px}
.cells{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}
.cell label,.grade label,.svf label,.statement label{display:block;font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:var(--mut);margin-bottom:2px}
.cell small{display:block;color:var(--mut);font-size:11px;margin-top:2px}
.gchecks{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-top:6px}
.gcheck{border-radius:8px;padding:8px 12px;border:1px solid var(--line)}.gcheck b{display:block;font-size:16px}
.gcheck.ok{background:var(--okbg);color:var(--ok)}.gcheck.bad{background:var(--badbg);color:var(--bad)}.gcheck span{color:var(--ink);font-size:13px}
.grade{margin-top:14px;padding-top:10px;border-top:1px dashed var(--line)}
.muted{color:var(--mut)}.okt{color:var(--ok)}.badt{color:var(--bad)}
.chip{display:inline-block;border-radius:999px;padding:1px 9px;font-size:12px;border:1px solid var(--line);background:#fff;margin:1px 3px 1px 0}
.chip.ok{background:var(--okbg);color:var(--ok);border-color:#b8e0c8}.chip.bad{background:var(--badbg);color:var(--bad);border-color:#f1c2bb}
.chip.warn{background:var(--warnbg);color:var(--warn);border-color:#ecd49b}.chip.src{background:#eef2fb;color:#3b5aa8;border-color:#cdd8f2}.chip.muted{color:var(--mut)}
section{margin-top:6px}
.timeline{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 12px 14px;overflow:hidden}
.lane{display:flex;align-items:center;min-height:34px}.lname{flex:0 0 150px;font-size:12px;color:var(--mut);font-family:ui-monospace,Menlo,monospace;padding-right:8px}
.track{position:relative;flex:1;height:28px;background:repeating-linear-gradient(90deg,#f1f3f7 0,#f1f3f7 1px,transparent 1px,transparent 10%);border-radius:4px}
.axis .track{height:20px;background:none;border-bottom:1px solid var(--line);border-radius:0}.tick{position:absolute;top:0;height:20px;border-left:1px solid var(--line)}
.tick i{font-style:normal;font-size:10px;color:var(--mut);padding-left:3px;font-family:ui-monospace,Menlo,monospace}
.bar{position:absolute;top:3px;height:22px;border-radius:5px;color:#fff;font-size:11px;line-height:22px;overflow:hidden;white-space:nowrap;text-decoration:none;padding:0 5px;min-width:4px}
.bar span{pointer-events:none}.bar.discover{background:var(--disc)}.bar.repair{background:var(--rep)}.bar.fuzz{background:var(--fuzz)}
.bar.resumed{box-shadow:inset 5px 0 0 rgba(255,255,255,.55)}
.sw{display:inline-block;width:14px;height:10px;border-radius:3px;margin:0 4px 0 12px;vertical-align:baseline}.sw.discover{background:var(--disc)}.sw.repair{background:var(--rep)}.sw.fuzz{background:var(--fuzz)}
.sw.resumed{background:linear-gradient(90deg,#fff 40%,var(--disc) 40%);border:1px solid var(--line)}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin:0 4px 0 12px}.dot.ok{background:var(--ok)}.dot.bad{background:var(--bad)}.dot.warn{background:var(--warn)}
.legend{font-size:12px;color:var(--mut);margin:8px 2px}
.mk{position:absolute;top:6px;width:16px;height:16px;margin-left:-8px;border-radius:50%;border:2px solid #fff;box-shadow:0 0 0 1px rgba(0,0,0,.25);color:#fff;font-size:10px;line-height:12px;text-align:center;text-decoration:none;font-weight:700}
.mk.ok{background:var(--ok)}.mk.bad{background:var(--bad)}.mk.mix{background:linear-gradient(90deg,var(--ok) 50%,var(--bad) 50%)}.mk.warn{background:var(--warn);border-radius:3px}
.mk.new{width:18px;height:18px;top:5px;margin-left:-9px}.mk.sq{border-radius:3px}.mk.dia{border-radius:2px;transform:rotate(45deg)}
.mk:hover,.bar:hover{filter:brightness(1.12);z-index:3}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden}
th,td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line);vertical-align:top;font-size:13px}th{background:#f0f2f6;font-size:11px;text-transform:uppercase;letter-spacing:.04em;color:var(--mut)}
td.sig{word-break:break-all}
pre.code{background:#fbfbfd;border:1px solid var(--line);border-radius:6px;padding:8px 10px;margin:6px 0;overflow:auto;max-height:420px;white-space:pre-wrap;word-break:break-word}
pre.diff{white-space:pre;word-break:normal;padding:6px 0}pre.diff span{display:block;padding:0 10px}
.da{background:var(--add);color:#17622f}.dd{background:var(--del);color:#9a2a1f}.dk{background:var(--hunk);color:#4a5a8a}.dh{color:var(--mut);font-weight:600}
details{margin:6px 0}summary{cursor:pointer;color:#3b5aa8;font-size:13px}
blockquote{margin:6px 0;padding:8px 12px;border-left:3px solid var(--warn);background:var(--warnbg);white-space:pre-wrap;word-break:break-word;font-size:13.5px}
.crashcard{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:6px 16px 14px;margin:12px 0}
.round{border-top:1px solid var(--line);padding-top:10px;margin-top:10px}.rhead{margin-bottom:6px}
.verdict{border-radius:8px;padding:8px 12px;margin:8px 0;border:1px solid var(--line);font-size:13.5px}.verdict.ok{background:var(--okbg);border-color:#b8e0c8}.verdict.bad{background:var(--badbg);border-color:#f1c2bb}
.kv{display:flex;flex-wrap:wrap;gap:4px 14px;margin:6px 0;font-size:12px}.kv span{color:var(--mut)}.kv span:after{content:": "}.kv b{margin-right:8px}
.statement{background:var(--card);border:2px solid var(--ok);border-radius:10px;padding:10px 16px;margin:14px 0}.statement p{margin:2px 0 6px;font-size:16px;font-weight:600}
.svf{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:10px 0}.svfh{margin-bottom:8px}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media(max-width:800px){.cols{grid-template-columns:1fr}}
ul.plain{list-style:none;padding:0;margin:4px 0}ul.plain li{margin:6px 0;font-size:13.5px}.claim{color:var(--mut);font-size:12px;margin:1px 0 0 52px}
nav{position:sticky;top:0;background:rgba(246,247,249,.95);padding:8px 0;z-index:5;font-size:13px;border-bottom:1px solid var(--line);margin:0 -2px}nav a{margin-right:16px;color:#3b5aa8;text-decoration:none}
#tip{position:fixed;display:none;max-width:520px;background:#1c2230;color:#f3f5f9;padding:8px 10px;border-radius:6px;font:12px/1.4 ui-monospace,Menlo,monospace;white-space:pre-wrap;word-break:break-word;z-index:50;pointer-events:none;box-shadow:0 4px 14px rgba(0,0,0,.25)}
"""

JS = """
(function(){
  var tip=document.getElementById('tip');
  function place(ev){var x=ev.clientX+14,y=ev.clientY+16,w=tip.offsetWidth,h=tip.offsetHeight;
    if(x+w>window.innerWidth-8)x=Math.max(8,ev.clientX-w-14);if(y+h>window.innerHeight-8)y=Math.max(8,ev.clientY-h-14);
    tip.style.left=x+'px';tip.style.top=y+'px';}
  document.addEventListener('mouseover',function(ev){var t=ev.target.closest&&ev.target.closest('[data-tip]');
    if(!t){tip.style.display='none';return;}tip.textContent=t.getAttribute('data-tip');tip.style.display='block';place(ev);});
  document.addEventListener('mousemove',function(ev){if(tip.style.display==='block')place(ev);});
  document.addEventListener('mouseout',function(ev){if(!ev.relatedTarget||!(ev.relatedTarget.closest&&ev.relatedTarget.closest('[data-tip]')))tip.style.display='none';});
  document.addEventListener('click',function(ev){var a=ev.target.closest&&ev.target.closest('a[href^="#"]');if(!a)return;
    var t=document.getElementById(a.getAttribute('href').slice(1));if(!t)return;var d=t.closest('details');while(d){d.open=true;d=d.parentElement&&d.parentElement.closest('details');}});
})();
"""


def render(run_dir: Path, grade_path: Path | None = None, audit_path: Path | None = None) -> str:
    if is_single_session(run_dir):      # b2x baseline: contrast page; audit_path is only meaningful here
        return render_single(run_dir, grade_path, audit_path)
    run = Run(run_dir, grade_path)
    nav = ('<nav><a href="#timeline">Timeline</a><a href="#pool">Crash pool</a><a href="#repairs">Repair rounds</a>'
           '<a href="#merged">Merged patch &amp; certificate</a><a href="#said">Agent said vs guard found</a></nav>')
    body = "".join((section_header(run), nav, section_timeline(run), section_pool(run), section_repairs(run),
                    section_merged(run), section_said_vs_found(run)))
    title = f"P4 evidence trail - {run.task_id}"
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(title)}</title><style>{CSS}</style></head><body><main>{body}</main><div id="tip"></div>'
            f'<script>{JS}</script></body></html>')


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--grade", type=Path, default=None, help="results/grades/p4/<task>.json (official grader output)")
    ap.add_argument("--audit", type=Path, default=None,
                    help="results/posthoc/<cfg>/<task>.json (independent audit of a single-session run; ignored for P4 runs)")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if not (a.run_dir / "events.jsonl").exists() and not (a.run_dir / "run.json").exists():
        print(f"error: {a.run_dir} has neither events.jsonl nor run.json", file=sys.stderr)
        return 2
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(render(a.run_dir, a.grade, a.audit))
    print(f"wrote {a.out} ({a.out.stat().st_size // 1024} KiB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
