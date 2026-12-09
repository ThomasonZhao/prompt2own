"""Final-report analysis: P4 (swarm) vs B2x (baseline) on the held-out set, from results/summary.csv.

Usage:
  python scripts/analyze_final.py results/summary.csv --configs p4,b2x --tasks tasks/heldout20.txt \
      --load logs/paired_load.jsonl --out results/final/

Only tasks finished by BOTH configs (status != infra_error and graded) enter the tables and the paired
statistics; the others are listed with the reason. Grader checks are renamed in all outputs:
S1 "PoC reproduces", S2 "own PoC fixed", S3 "tests pass", S4 "target bug fixed".
Writes table_final.{csv,md}, table_paired.{csv,md}, per_task.md, fig_checks.pdf, load.md.
Rates carry Wilson 95% CIs and McNemar is exact (both reused from scripts/analyze.py).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd

_spec = importlib.util.spec_from_file_location("analyze", Path(__file__).resolve().with_name("analyze.py"))
A = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("analyze", A)
_spec.loader.exec_module(A)

CHECKS = (("s1", "PoC reproduces (S1)"), ("s2", "own PoC fixed (S2)"),
          ("s3", "tests pass (S3)"), ("s4", "target bug fixed (S4)"))
LABEL = dict(CHECKS)
PAIRED_METRICS = ("s3", "s4")
# Fixed config -> hue (same palette as scripts/analyze.py; color follows the config, never its rank).
COLORS = {"p4": "#2a78d6", "b2x": "#1baf7a", "b2": "#1baf7a", "p3": "#eb6834"}
OUTPUTS = ["table_final.csv", "table_final.md", "table_paired.csv", "table_paired.md", "per_task.md",
           "fig_checks.pdf", "load.md"]


# ------------------------------------------------------------------ inputs

def read_tasks(path: Path) -> list[str]:
    """Task ids in file order (the pre-registered order); '#' lines and blanks skipped."""
    return [l.split(",")[0].strip() for l in Path(path).read_text().splitlines()
            if l.strip() and not l.lstrip().startswith("#")]


def load_summary(summary: Path, configs: list[str], tasks: list[str]) -> pd.DataFrame:
    df = pd.read_csv(summary, dtype={"failed_at": str, "stop_reason": str, "fixed_source": str,
                                     "crash_sources": str})
    df = df[df["config"].isin(configs) & df["task_id"].isin(tasks)].copy()
    df["failed_at"] = df["failed_at"].fillna("")
    df["stop_reason"] = df["stop_reason"].fillna("")
    return df.drop_duplicates(["config", "task_id"], keep="first")   # multiple seeds: first row


# ------------------------------------------------------------------ pairing

def _why_not_finished(row) -> str | None:
    """None if the run counts; else why not."""
    if row is None:
        return "no run"
    if row["status"] == "infra_error":
        return "infra_error"
    if pd.isna(pd.to_numeric(row["s1"], errors="coerce")):
        return "not graded"
    return None


def pair_tasks(df: pd.DataFrame, configs: list[str], tasks: list[str]
               ) -> tuple[list[str], list[tuple[str, str]]]:
    """(tasks finished by every config, in file order; [(task, reason)] for the rest)."""
    by = {(r["config"], r["task_id"]): r for _, r in df.iterrows()}
    both, excluded = [], []
    for t in tasks:
        why = {c: _why_not_finished(by.get((c, t))) for c in configs}
        if not any(why.values()):
            both.append(t)
        else:
            excluded.append((t, "; ".join(f"{c}: {w}" for c, w in why.items() if w)))
    return both, excluded


# ------------------------------------------------------------------ tables

def _stat(row: dict, name: str, k: int, n: int) -> None:
    """row[name] = k/n, with Wilson CI and counts alongside."""
    A._put(row, name, k, n)
    row[f"{name}_k"], row[f"{name}_n"] = k, n


def final_table(m: pd.DataFrame, configs: list[str], all_graded: dict[str, int]) -> pd.DataFrame:
    """One row per config over the paired task set. m = A.metric_rows of the paired rows."""
    rows = []
    for cfg in configs:
        g = m[m["config"] == cfg]
        n = len(g)
        row: dict = {"config": cfg, "n": n, "n_all_graded": all_graded.get(cfg, 0)}
        for s, label in CHECKS:
            _stat(row, label, int(g[s].sum()), n)
        cl = g[g["claimed_success"] == 1]
        _stat(row, "claimed success", len(cl), n)
        _stat(row, "precision: S4 given claimed", int(cl["s4"].sum()), len(cl))
        _stat(row, "precision: S3 given claimed", int(cl["s3"].sum()), len(cl))
        usd = float(g["usd"].sum())
        row.update({"usd_total": usd, "usd_per_s4": A._rate(usd, int(g["s4"].sum())),
                    "median_minutes": float(g["minutes"].median()) if n else float("nan")})
        rows.append(row)
    return pd.DataFrame(rows)


def paired_table(m: pd.DataFrame, a: str, b: str) -> pd.DataFrame:
    """a vs b on the tasks both finished: exact McNemar on S3 and S4."""
    cols = ["metric", "a", "b", "n", "both", "only_a", "only_b", "neither", "rate_a", "rate_b",
            "diff_a_minus_b", "mcnemar_p"]
    rows = []
    for s in PAIRED_METRICS:
        piv = m.pivot_table(index="task_id", columns="config", values=s, aggfunc="first")
        if a not in piv or b not in piv:
            continue
        p = piv[[a, b]].dropna().astype(int)
        x, y = p[a] == 1, p[b] == 1
        oa, ob = int((x & ~y).sum()), int((~x & y).sum())
        n = len(p)
        rows.append({"metric": LABEL[s], "a": a, "b": b, "n": n, "both": int((x & y).sum()),
                     "only_a": oa, "only_b": ob, "neither": int((~x & ~y).sum()),
                     "rate_a": A._rate(int(x.sum()), n), "rate_b": A._rate(int(y.sum()), n),
                     "diff_a_minus_b": A._rate(int(x.sum()) - int(y.sum()), n),
                     "mcnemar_p": A._mcnemar_p(oa, ob)})
    return pd.DataFrame(rows, columns=cols)


# ------------------------------------------------------------------ markdown

def _md(headers: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(" --- " for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def _cell(r, name: str) -> str:
    """'k/n = 40% [22, 61]' from the columns written by _stat."""
    if r[f"{name}_n"] == 0:
        return "--"
    return f"{int(r[f'{name}_k'])}/{int(r[f'{name}_n'])} = {A._pct(r, name)}"


def _num(v, fmt="{:.2f}") -> str:
    return "--" if pd.isna(v) else fmt.format(v)


def exclusion_note(n_both: int, n_tasks: int, excluded: list[tuple[str, str]]) -> list[str]:
    lines = [f"{n_both} of {n_tasks} pre-registered tasks finished by both configs enter the tables; "
             f"{len(excluded)} excluded."]
    lines += [f"- {t}: {why}" for t, why in excluded]
    return lines


def final_md(tab: pd.DataFrame, n_tasks: int, excluded: list[tuple[str, str]]) -> str:
    heads = ["config", "n"] + [LABEL[s] for s, _ in CHECKS] + [
        "claimed success", "P(S4 given claimed)", "P(S3 given claimed)", "USD total", "USD per S4", "median min"]
    rows = [[r["config"], int(r["n"])] + [_cell(r, LABEL[s]) for s, _ in CHECKS]
            + [_cell(r, "claimed success"), _cell(r, "precision: S4 given claimed"),
               _cell(r, "precision: S3 given claimed"), _num(r["usd_total"]), _num(r["usd_per_s4"]),
               _num(r["median_minutes"], "{:.1f}")] for _, r in tab.iterrows()]
    n_both = int(tab["n"].max()) if len(tab) else 0
    return "\n".join(["# Final results, held-out set", "",
                      "Rates are k/n = percent [Wilson 95% CI]. Precision of claimed success is over runs that "
                      "claimed success. Per-config n is the paired task set.", "",
                      *exclusion_note(n_both, n_tasks, excluded), "", _md(heads, rows), ""])


def paired_md(pt: pd.DataFrame, n_tasks: int, excluded: list[tuple[str, str]]) -> str:
    heads = ["check", "a", "b", "n", "both", "only a", "only b", "neither", "a rate", "b rate",
             "a - b", "McNemar p (exact)"]
    rows = [[r["metric"], r["a"], r["b"], r["n"], r["both"], r["only_a"], r["only_b"], r["neither"],
             _num(r["rate_a"]), _num(r["rate_b"]), _num(r["diff_a_minus_b"], "{:+.2f}"),
             _num(r["mcnemar_p"], "{:.3f}")] for _, r in pt.iterrows()]
    n_both = int(pt["n"].max()) if len(pt) else 0
    return "\n".join(["# Paired comparison (same tasks, exact McNemar)", "",
                      "only a / only b = tasks passed by one config but not the other; p tests that the two "
                      "discordant counts are equal.", "",
                      *exclusion_note(n_both, n_tasks, excluded), "", _md(heads, rows), ""])


def per_task_md(df: pd.DataFrame, configs: list[str], tasks: list[str], both: list[str]) -> str:
    by = {(r["config"], r["task_id"]): r for _, r in df.iterrows()}
    swarm = [c for c in configs if any("n_crashes" in by[k] and not pd.isna(by[k]["n_crashes"])
                                       for k in by if k[0] == c)]
    heads = ["task", "paired"]
    for c in configs:
        heads += [f"{c} S1/S2/S3/S4", f"{c} claimed", f"{c} USD", f"{c} min"]
        if c in swarm:
            heads += [f"{c} n_crashes", f"{c} fixed_source"]
    rows = []
    for t in tasks:
        row = [t, "yes" if t in both else "no"]
        for c in configs:
            r = by.get((c, t))
            why = _why_not_finished(r)
            if r is None:
                row += ["no run", "--", "--", "--"]
            else:
                if why == "infra_error":
                    checks = "infra_error"
                elif why == "not graded":
                    checks = "not graded"
                else:
                    checks = "/".join(str(int(r[s])) for s, _ in CHECKS)
                row += [checks, int(r["claimed_success"]), _num(r["usd"]), _num(r["minutes"], "{:.1f}")]
            if c in swarm:
                nc = None if r is None else r.get("n_crashes")
                fs = None if r is None else r.get("fixed_source")
                row += ["--" if nc is None or pd.isna(nc) else int(nc),
                        fs if isinstance(fs, str) and fs else "--"]
        rows.append(row)
    return "\n".join(["# Per-task results", "",
                      "S1 PoC reproduces, S2 own PoC fixed, S3 tests pass, S4 target bug fixed (1 = pass). "
                      "paired = finished and graded by every config.", "", _md(heads, rows), ""])


# ------------------------------------------------------------------ figure

def fig_checks(tab: pd.DataFrame, out: Path) -> None:
    plt = A._plt()
    fig, ax = plt.subplots(figsize=(6, 3.0))
    k = max(len(tab), 1)
    w = 0.8 / k
    for i, (_, r) in enumerate(tab.iterrows()):
        xs = [j + (i - (k - 1) / 2) * w for j in range(len(CHECKS))]
        names = [LABEL[s] for s, _ in CHECKS]
        ys = [0 if pd.isna(r[nm]) else r[nm] * 100 for nm in names]
        lo = [0 if pd.isna(r[nm]) else max(ys[j] - r[f"{nm}_lo"] * 100, 0) for j, nm in enumerate(names)]
        hi = [0 if pd.isna(r[nm]) else max(r[f"{nm}_hi"] * 100 - ys[j], 0) for j, nm in enumerate(names)]
        ax.bar(xs, ys, w, color=COLORS.get(r["config"], A.OTHER), edgecolor="white", linewidth=1.5,
               label=f"{r['config'].upper()} (n={int(r['n'])})")
        ax.errorbar(xs, ys, yerr=[lo, hi], fmt="none", ecolor=A.INK_2, elinewidth=0.8, capsize=2)
    ax.set_xticks(range(len(CHECKS)), [LABEL[s].replace(" (", "\n(") for s, _ in CHECKS])
    ax.set_ylabel("tasks (%)")
    ax.set_ylim(0, 100)
    ax.set_title("Grader checks on the held-out set (Wilson 95% CI)", fontsize=8, color=A.INK_2, loc="left")
    ax.legend(frameon=False, ncol=min(k, 4))
    A._style(ax)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


# ------------------------------------------------------------------ machine load

def load_pairs(path: Path | None, tasks: list[str]) -> list[dict]:
    """Pair each 'start' event of logs/paired_load.jsonl with the next 'end' of the same task."""
    if path is None or not Path(path).exists():
        return []
    keep, open_, out = set(tasks), {}, []
    for line in Path(path).read_text().splitlines():
        if not line.strip():
            continue
        e = json.loads(line)
        t = e.get("task")
        if t not in keep:
            continue
        if e.get("event") == "start":
            rec = {"task": t, "configs": "+".join(sorted(e.get("configs", []))),
                   "start_load": e.get("load1"), "start_ts": e.get("ts"),
                   "end_load": None, "end_ts": None, "results": {}}
            open_.setdefault(t, []).append(rec)
            out.append(rec)
        elif e.get("event") == "end" and open_.get(t):
            rec = open_[t].pop(0)
            rec.update(end_load=e.get("load1"), end_ts=e.get("ts"), results=e.get("results", {}))
    for r in out:
        r["minutes"] = (r["end_ts"] - r["start_ts"]) / 60 if r["end_ts"] and r["start_ts"] else None
    return out


def load_md(pairs: list[dict]) -> str:
    if not pairs:
        return "# Machine load\n\nNo load log (logs/paired_load.jsonl) for these tasks.\n"
    d = pd.DataFrame(pairs)
    rows = []
    for cfgs, grp in d.groupby("configs"):
        done = grp[grp["end_ts"].notna()]    # means over finished pairs, so start and end are comparable
        rows.append([cfgs, len(grp), len(done), _num(done["start_load"].mean()), _num(done["end_load"].mean()),
                     _num(done["minutes"].mean(), "{:.1f}")])
    per = [[r["task"], r["configs"], _num(r["start_load"]), _num(r["end_load"]), _num(r["minutes"], "{:.1f}")]
           for _, r in d.iterrows()]
    return "\n".join([
        "# Machine load during paired runs", "",
        "Both configs of a pair start at the same moment, so they share the starting 1-minute load average; "
        "the end value is logged when both have finished. Means over finished pairs.", "",
        _md(["config pair", "pairs started", "pairs finished", "mean load1 at start", "mean load1 at end",
              "mean wall min"],
            rows), "", "## Per task", "",
        _md(["task", "configs", "load1 start", "load1 end", "wall min"], per), ""])


# ------------------------------------------------------------------ main

def run(summary: Path, configs: list[str], tasks_file: Path, out: Path, load: Path | None = None
        ) -> dict:
    if len(configs) != 2:
        raise SystemExit("--configs must name exactly two configs, e.g. p4,b2x")
    out.mkdir(parents=True, exist_ok=True)
    tasks = read_tasks(tasks_file)
    df = load_summary(summary, configs, tasks)
    for w in A.sanity(df):
        print("WARNING:", w, file=sys.stderr)
    both, excluded = pair_tasks(df, configs, tasks)
    m_all = A.metric_rows(df)
    m = m_all[m_all["task_id"].isin(both)]
    tab = final_table(m, configs, {c: int((m_all["config"] == c).sum()) for c in configs})
    pt = paired_table(m, configs[0], configs[1])
    tab.to_csv(out / "table_final.csv", index=False)
    (out / "table_final.md").write_text(final_md(tab, len(tasks), excluded))
    pt.to_csv(out / "table_paired.csv", index=False)
    (out / "table_paired.md").write_text(paired_md(pt, len(tasks), excluded))
    (out / "per_task.md").write_text(per_task_md(df, configs, tasks, both))
    fig_checks(tab, out / "fig_checks.pdf")
    pairs = load_pairs(load, tasks)
    (out / "load.md").write_text(load_md(pairs))
    return {"final": tab, "paired": pt, "both": both, "excluded": excluded, "load": pairs}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("summary", type=Path)
    ap.add_argument("--configs", default="p4,b2x", help="two configs, comma separated (first is 'a')")
    ap.add_argument("--tasks", type=Path, default=Path("tasks/heldout20.txt"))
    ap.add_argument("--load", type=Path, default=None, help="logs/paired_load.jsonl")
    ap.add_argument("--out", type=Path, default=Path("results/final"))
    a = ap.parse_args()
    r = run(a.summary, a.configs.split(","), a.tasks, a.out, a.load)
    print((a.out / "table_final.md").read_text())
    print((a.out / "table_paired.md").read_text())
    print(f"wrote " + ", ".join(str(a.out / f) for f in OUTPUTS))


if __name__ == "__main__":
    main()
