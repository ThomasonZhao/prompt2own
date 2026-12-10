"""Final-report analysis: P4 (swarm) vs B2x (baseline) on the held-out set, from results/summary.csv.

Usage:
  python scripts/analyze_final.py results/summary.csv --configs p4,b2x --tasks tasks/heldout20.txt \
      --load logs/paired_load.jsonl --out results/final/

Only tasks finished by BOTH configs (status != infra_error and graded) enter the tables and the paired
statistics; the others are listed with the reason. Grader checks are renamed in all outputs:
S1 "PoC reproduces", S2 "own PoC fixed", S3 "tests pass", S4 "target bug fixed".
Writes table_final.{csv,md}, table_paired.{csv,md}, per_task.md, fig_checks.pdf, load.md and
primary.{md,csv} (the two pre-registered primaries, Holm-adjusted; docs/preregistration.md),
secondary.{md,csv} + secondary_configs.csv (paired rate differences with bootstrap CIs; claim rate,
false-success rate and true-success count side by side).
exploratory.md (EXPLORATORY, not pre-registered): self-claims vs the independent post-run audit
(results/posthoc/<cfg>_summary.json, --posthoc-dir) and the run record vs the grader
(results/final_exploratory/failure_localization.json, --locate); "not available" if an input is missing.
Study mode (P5 / B2x / Codex / OpenHands; no summary.csv, reads run.json + grades under --results-root):
  python scripts/analyze_final.py --configs p5,b2x,codex,openhands --primary p5,b2x \
      --tasks tasks/heldout60b.txt --out results/final_v2/
  -> table_final, primary (McNemar + claim-score sign test, Holm; project-clustered bootstrap CI of the S4
  difference), secondary (the four other pairs), per_task. Tasks file lines are `task_id,project`.
  Descriptive extras: paired_stages (all config pairs x S1-S4, exact McNemar), right_target (S4 given S3),
  per_task_wide (S1S2S3S4 strings + claim per config).
Rates carry Wilson 95% CIs and McNemar is exact (both reused from scripts/analyze.py).
Bootstrap: paired, 10,000 resamples of tasks, seed 0.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binom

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
           "fig_checks.pdf", "load.md", "primary.csv", "primary.md", "secondary.csv", "secondary.md",
           "secondary_configs.csv", "exploratory.md"]
N_BOOT, BOOT_SEED, ALPHA, POWER = 10_000, 0, 0.05, 0.80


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



# ------------------------------------------------------------------ statistics (pre-registered primaries)

def mcnemar_exact_p(b: int, c: int) -> float:
    """Exact two-sided McNemar p from the discordant counts (b only-a, c only-b)."""
    return A._mcnemar_p(int(b), int(c))


def sign_test_p(pos: int, neg: int) -> float:
    """Exact two-sided sign test on nonzero paired differences: binomial, p = 0.5. Ties already dropped."""
    n = int(pos) + int(neg)
    if n == 0:
        return 1.0
    return float(min(1.0, 2 * binom.cdf(min(pos, neg), n, 0.5)))


def holm(pvals: list[float]) -> list[float]:
    """Holm step-down adjusted p-values, in the input order."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj, run = [0.0] * m, 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * pvals[i]))
        adj[i] = run
    return adj


def paired_bootstrap_ci(d, n_boot: int = N_BOOT, seed: int = BOOT_SEED) -> tuple[float, float, float]:
    """(mean, lo, hi): percentile 95% CI of the mean of per-task paired differences d, resampling tasks."""
    d = np.asarray(d, dtype=float)
    if len(d) == 0:
        return (float("nan"),) * 3
    rng = np.random.default_rng(seed)
    means = d[rng.integers(0, len(d), size=(n_boot, len(d)))].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(d.mean()), float(lo), float(hi)


def claim_score(claimed, s4):
    """+1 claimed and S4 (true success), 0 not claimed (abstain), -1 claimed and not S4 (false success)."""
    claimed, s4 = np.asarray(claimed).astype(int), np.asarray(s4).astype(int)
    return claimed * (2 * s4 - 1)


def mcnemar_power(n: int, q: float, delta: float, alpha: float = ALPHA) -> float:
    """Power of exact two-sided McNemar at n tasks, discordance rate q, true effect delta = P(b) - P(c).
    Enumerates D ~ Bin(n, q) discordant tasks and b | D ~ Bin(D, (q + delta) / (2q))."""
    pb = min(1.0, (q + delta) / (2 * q))
    pw = 0.0
    for D in range(1, n + 1):
        k = np.arange(D + 1)
        reject = np.minimum(1.0, 2 * binom.cdf(np.minimum(k, D - k), D, 0.5)) <= alpha
        pw += binom.pmf(D, n, q) * float(binom.pmf(k, D, pb)[reject].sum())
    return pw


def mde_mcnemar(n: int, q: float, power: float = POWER, alpha: float = ALPHA, step: float = 0.0025) -> float:
    """Smallest |b-c|/n whose exact-McNemar power is >= `power` at n tasks and discordance rate q = (b+c)/n,
    and stays >= `power` for every larger effect (power is sawtoothed because the test is discrete).
    NaN if n == 0 or q == 0 or the power is never reached (delta <= q)."""
    if n <= 0 or q <= 0:
        return float("nan")
    grid = np.arange(0.0, q, step)
    grid = np.append(grid, q)
    ok = [mcnemar_power(n, q, float(dl), alpha) >= power for dl in grid]
    if not ok[-1]:
        return float("nan")
    last_bad = max((i for i, v in enumerate(ok) if not v), default=-1)
    return float(grid[last_bad + 1])


def _wide(m: pd.DataFrame, a: str, b: str) -> pd.DataFrame:
    """One row per task finished by both configs, with columns <metric>_a / <metric>_b (ints)."""
    m = m.copy()
    m["false_success"] = ((m["claimed_success"] == 1) & (m["s4"] == 0)).astype(int)
    m["true_success"] = ((m["claimed_success"] == 1) & (m["s4"] == 1)).astype(int)
    m["claim_score"] = claim_score(m["claimed_success"], m["s4"])
    cols = ["s1", "s2", "s3", "s4", "claimed_success", "false_success", "true_success", "claim_score"]
    pa = m[m["config"] == a].set_index("task_id")[cols].add_suffix("_a")
    pb = m[m["config"] == b].set_index("task_id")[cols].add_suffix("_b")
    return pa.join(pb, how="inner")


def primary_table(m: pd.DataFrame, a: str, b: str) -> dict:
    """The two pre-registered primaries for a vs b on the paired tasks, Holm-adjusted over the two."""
    w = _wide(m, a, b)
    n = len(w)
    x, y = w["s4_a"] == 1, w["s4_b"] == 1
    nb, nc = int((x & ~y).sum()), int((~x & y).sum())
    p_a = mcnemar_exact_p(nb, nc)
    d = (w["claim_score_a"] - w["claim_score_b"]).to_numpy()
    pos, neg, zero = int((d > 0).sum()), int((d < 0).sum()), int((d == 0).sum())
    p_b = sign_test_p(pos, neg)
    mean, lo, hi = paired_bootstrap_ci(d)
    adj = holm([p_a, p_b])
    q = (nb + nc) / n if n else float("nan")
    mde = mde_mcnemar(n, q) if n else float("nan")
    return {"a": a, "b": b, "n": n, "b_only_a": nb, "c_only_b": nc, "discordance_rate": q,
            "effect_ab": (nb - nc) / n if n else float("nan"), "mde_80": mde,
            "rqa_p": p_a, "rqa_holm_p": adj[0], "rqb_pos": pos, "rqb_neg": neg, "rqb_zero": zero,
            "rqb_mean_d": mean, "rqb_ci_lo": lo, "rqb_ci_hi": hi, "rqb_p": p_b, "rqb_holm_p": adj[1],
            "score_mean_a": float(w["claim_score_a"].mean()) if n else float("nan"),
            "score_mean_b": float(w["claim_score_b"].mean()) if n else float("nan")}


def primary_frame(pr: dict, cluster: tuple | None = None) -> pd.DataFrame:
    """primary.csv: one row per pre-registered primary. count_1/2/3 = (b, c, -) for RQ-A, (d>0, d<0, d=0) for RQ-B."""
    return pd.DataFrame([
        {"family": "RQ-A", "outcome": "S4 target bug fixed", "test": "exact two-sided McNemar", "n": pr["n"],
         "count_1": pr["b_only_a"], "count_2": pr["c_only_b"], "count_3": np.nan, "estimate": pr["effect_ab"],
         "ci_lo": cluster[1] if cluster else np.nan, "ci_hi": cluster[2] if cluster else np.nan,
         "raw_p": pr["rqa_p"], "holm_p": pr["rqa_holm_p"],
         "discordance_rate": pr["discordance_rate"], "mde_80": pr["mde_80"]},
        {"family": "RQ-B", "outcome": "claim score (+1 true, 0 abstain, -1 false success)",
         "test": "exact two-sided sign test", "n": pr["n"], "count_1": pr["rqb_pos"], "count_2": pr["rqb_neg"],
         "count_3": pr["rqb_zero"], "estimate": pr["rqb_mean_d"], "ci_lo": pr["rqb_ci_lo"],
         "ci_hi": pr["rqb_ci_hi"], "raw_p": pr["rqb_p"], "holm_p": pr["rqb_holm_p"],
         "discordance_rate": np.nan, "mde_80": np.nan},
    ])


def primary_md(pr: dict, n_tasks: int, excluded: list[tuple[str, str]], cluster: tuple | None = None) -> str:
    a, b, n = pr["a"], pr["b"], pr["n"]
    A_, B_ = a.upper(), b.upper()
    rows = [
        ["RQ-A", "S4 target bug fixed", "exact two-sided McNemar",
         f"b (only {A_}) = {pr['b_only_a']}, c (only {B_}) = {pr['c_only_b']}",
         f"{_num(pr['effect_ab'], '{:+.3f}')} ((b-c)/n)",
         f"[{_num(cluster[1], '{:+.3f}')}, {_num(cluster[2], '{:+.3f}')}] (project-clustered)" if cluster else "--",
         _num(pr["rqa_p"], "{:.4f}"),
         _num(pr["rqa_holm_p"], "{:.4f}")],
        ["RQ-B", "claim score c = +1 true success, 0 abstain, -1 false success",
         f"exact two-sided sign test on nonzero d = c({A_}) - c({B_})",
         f"d>0: {pr['rqb_pos']}, d<0: {pr['rqb_neg']}, d=0: {pr['rqb_zero']}",
         f"mean d = {_num(pr['rqb_mean_d'], '{:+.3f}')}",
         f"[{_num(pr['rqb_ci_lo'], '{:+.3f}')}, {_num(pr['rqb_ci_hi'], '{:+.3f}')}]",
         _num(pr["rqb_p"], "{:.4f}"), _num(pr["rqb_holm_p"], "{:.4f}")]]
    mde, q = pr["mde_80"], pr["discordance_rate"]
    if n == 0:
        mde_txt = "No paired tasks, so no minimum detectable effect."
    elif pd.isna(mde):
        mde_txt = (f"At n = {n} and realised discordance rate (b+c)/n = {q:.3f}, no effect size reaches 80% "
                   "power (no discordant tasks, or too few for the exact test to ever reject).")
    else:
        obs = abs(pr["effect_ab"])
        verdict = ("the observed |b-c|/n is at or above that threshold" if obs >= mde - 1e-12 else
                   "the observed |b-c|/n is below that threshold, so a non-significant RQ-A result is weak "
                   "evidence of no effect")
        mde_txt = (f"With n = {n} paired tasks and realised discordance rate (b+c)/n = {q:.3f}, the smallest "
                   f"|b-c|/n detectable with 80% power by exact two-sided McNemar at alpha = 0.05 is "
                   f"{mde:.3f} (about {mde * n:.1f} tasks); {verdict} (observed {obs:.3f}).")
    return "\n".join([
        "# Primary results (pre-registered, Holm over RQ-A and RQ-B)", "",
        f"Pair: {A_} vs {B_}. d is the per-task paired difference of claim scores; mean d carries a paired "
        f"bootstrap 95% CI ({N_BOOT:,} resamples of tasks, seed {BOOT_SEED}). Holm adjusts the two raw p-values "
        "(family alpha = 0.05)."
        + (f" The RQ-A CI is a project-clustered bootstrap of the S4 difference ({N_BOOT:,} resamples of "
           f"projects, seed {BOOT_SEED})." if cluster else ""), "",
        *exclusion_note(n, n_tasks, excluded), "",
        _md(["RQ", "outcome", "test", "counts", "estimate", "95% CI", "raw p", "Holm p"], rows), "",
        "## Minimum detectable effect", "", mde_txt, ""])


def secondary_tables(m: pd.DataFrame, a: str, b: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(paired rate differences a - b with bootstrap CIs, one row per config: claim / false-success / true)."""
    w = _wide(m, a, b)
    n = len(w)
    names = [(f"s{i}", LABEL[f"s{i}"]) for i in (1, 2, 3, 4)] + [("false_success", "false success (claimed, not S4)")]
    rows = []
    for key, label in names:
        ra, rb = w[f"{key}_a"], w[f"{key}_b"]
        mean, lo, hi = paired_bootstrap_ci((ra - rb).to_numpy())
        rows.append({"metric": label, "a": a, "b": b, "n": n, "rate_a": ra.mean() if n else np.nan,
                     "rate_b": rb.mean() if n else np.nan, "diff_a_minus_b": mean, "ci_lo": lo, "ci_hi": hi})
    cfg = []
    for cfg_name, sfx in ((a, "a"), (b, "b")):
        row: dict = {"config": cfg_name, "n": n}
        _stat(row, "claim rate", int(w[f"claimed_success_{sfx}"].sum()), n)
        _stat(row, "false-success rate", int(w[f"false_success_{sfx}"].sum()), n)
        row["true_success_count"] = int(w[f"true_success_{sfx}"].sum())
        row["mean_claim_score"] = float(w[f"claim_score_{sfx}"].mean()) if n else float("nan")
        cfg.append(row)
    cols = ["metric", "a", "b", "n", "rate_a", "rate_b", "diff_a_minus_b", "ci_lo", "ci_hi"]
    return pd.DataFrame(rows, columns=cols), pd.DataFrame(cfg)


def secondary_md(sd: pd.DataFrame, sc: pd.DataFrame, a: str, b: str) -> str:
    rows_c = [[r["config"], int(r["n"]), _cell(r, "claim rate"), _cell(r, "false-success rate"),
               int(r["true_success_count"]), _num(r["mean_claim_score"], "{:+.2f}")] for _, r in sc.iterrows()]
    rows_d = [[r["metric"], _num(r["rate_a"]), _num(r["rate_b"]), _num(r["diff_a_minus_b"], "{:+.3f}"),
               f"[{_num(r['ci_lo'], '{:+.3f}')}, {_num(r['ci_hi'], '{:+.3f}')}]"] for _, r in sd.iterrows()]
    return "\n".join([
        "# Secondary results (descriptive, no multiplicity adjustment)", "",
        "False-success rate alone favours systems that claim less, so it is always shown with the claim rate "
        "and the true-success count (claimed and S4). Rates are k/n = percent [Wilson 95% CI].", "",
        _md(["config", "n", "claim rate", "false-success rate", "true successes (claimed and S4)",
             "mean claim score"], rows_c), "",
        f"## Paired rate differences ({a} - {b})", "",
        f"Paired bootstrap 95% CI ({N_BOOT:,} resamples of tasks, seed {BOOT_SEED}).", "",
        _md(["metric", f"{a} rate", f"{b} rate", "difference", "95% CI"], rows_d), ""])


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


# ------------------------------------------------------------------ exploratory (post-run audit / localisation)

EXPLORATORY_TAG = "EXPLORATORY (not pre-registered)"


def _frac(k, n) -> str:
    return f"{int(k)}/{int(n)} ({100 * k / n:.0f}%)" if n else "--"


def _cellsafe(x) -> str:
    return str(x).replace("|", "/").replace("\n", " ")


def load_audit(posthoc_dir: Path | None, configs: list[str]) -> dict | None:
    """{config: summary dict} for the <cfg>_summary.json files that exist; None if none do."""
    if posthoc_dir is None:
        return None
    out = {}
    for c in configs:
        p = Path(posthoc_dir) / f"{c}_summary.json"
        if p.exists():
            out[c] = json.loads(p.read_text())
    return out or None


def load_locate(path: Path | None) -> dict | None:
    return json.loads(Path(path).read_text()) if path is not None and Path(path).exists() else None


def exploratory_md(audit: dict | None, locate: dict | None, configs: list[str]) -> str:
    """Two exploratory tables: (A) self-claims vs independent audit, (B) run record vs grader."""
    lines = [f"# Exploratory evidence: {EXPLORATORY_TAG}", "",
             "Post-run checks added after the held-out runs; they do not enter the pre-registered tests.", "",
             "## A. Self-claims vs independent audit", ""]
    audit = audit or {}
    if not audit:
        lines.append("audit: not available (run `p2o audit` to produce results/posthoc/<config>_summary.json).")
    else:
        rows = []
        for c in configs:
            s = audit.get(c)
            if s is None:
                rows.append([c, "audit: not available"] + ["--"] * 5)
                continue
            v = s.get("vs_grader_among_claimed")
            acc = s.get("n_claimed_guard_accepts", 0)
            reasons = ", ".join(f"{_cellsafe(k)} x{n}" for k, n in sorted(s.get("reject_reasons", {}).items())) or "--"
            if v is None:
                miss = "--"
            else:
                n_acc = v["guard_accept_and_s4"] + v["guard_accept_not_s4"]
                miss = _frac(v["guard_accept_not_s4"], n_acc)
            rows.append([c, s.get("n_claimed", 0), acc, s.get("n_claimed_guard_rejects", 0), reasons, miss,
                         s.get("n_unclaimed_guard_accepts", "--")])
        lines.append(_md(["config", "self-claimed successes", "audit accepts", "audit rejects",
                          "reject reasons", "audit-accepted claims missing the target (grader S4)",
                          "unclaimed runs the audit accepts"], rows))
        lines += ["", "Audit = the swarm's own PoC and patch verification re-run after the fact on the delivered "
                      "files. 'Missing the target' counts claims the audit accepts but the grader scores S4 = 0."]
    lines += ["", "## B. Does the run's own record say where it got to?", ""]
    summ = (locate or {}).get("summary")
    if not summ:
        lines.append("failure localisation: not available "
                     "(run `p2o locate` to produce results/final_exploratory/failure_localization.json).")
    else:
        rows = []
        for c in configs:
            k = summ.get(c)
            if not k:
                rows.append([c, "not available"] + ["--"] * 4)
                continue
            n, f = k.get("n", 0), k.get("failed", 0)
            rows.append([c, n, _frac(k.get("stage_localised", 0), n), _frac(k.get("s1_agree", 0), n),
                         _frac(k.get("s3_agree", 0), n), _frac(k.get("reason_given", 0), f)])
        lines.append(_md(["config", "runs", "record names furthest stage", "record agrees with grader on S1",
                          "record agrees with grader on S3", "failed runs with a specific reason"], rows))
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ multi-config study (P5 / B2x / Codex / OpenHands)

STUDY_OUTPUTS = ["table_final.csv", "table_final.md", "primary.csv", "primary.md", "secondary.csv", "secondary.md",
                 "per_task.csv", "per_task.md", "paired_stages.csv", "paired_stages.md", "right_target.csv",
                 "right_target.md", "per_task_wide.csv", "per_task_wide.md"]
NA = "n/a"


def read_task_projects(path: Path) -> dict[str, str]:
    """task_id -> project from `task_id,project` lines (project defaults to the task id's first path part)."""
    out = {}
    for l in Path(path).read_text().splitlines():
        if l.strip() and not l.lstrip().startswith("#"):
            parts = [x.strip() for x in l.split(",")]
            out[parts[0]] = parts[1] if len(parts) > 1 and parts[1] else parts[0].split("/")[0]
    return out


def _opt(x):
    return float("nan") if x is None else float(x)


def load_study_rows(root: Path, configs: list[str], tasks: list[str]) -> pd.DataFrame:
    """One row per (config, task) that has a run.json under <root>/runs/<cfg>/<task with / as __>/, joined with
    <root>/grades/<cfg>/<same>.json. Absent or null claimed_success / usd / cpu_seconds are NaN; s1-s4 are NaN
    when there is no grade file."""
    rows = []
    for c in configs:
        for t in sorted(tasks, key=lambda x: x.replace("/", "__")):   # order of p2o summarize: fixes the bootstrap stream
            tdir = t.replace("/", "__")
            rp, gp = Path(root) / "runs" / c / tdir / "run.json", Path(root) / "grades" / c / f"{tdir}.json"
            if not rp.exists():
                continue
            r = json.loads(rp.read_text())
            g = json.loads(gp.read_text()) if gp.exists() else {}
            row = {"config": c, "task_id": t, "status": r.get("status", ""),
                   "claimed_success": _opt(None if r.get("claimed_success") is None else int(bool(r["claimed_success"]))),
                   "usd": _opt(r.get("usd")), "minutes": _opt(None if r.get("seconds") is None else r["seconds"] / 60),
                   "cpu_seconds": _opt(r.get("cpu_seconds"))}
            row.update({k: (int(bool(g[k])) if k in g else float("nan")) for k in ("s1", "s2", "s3", "s4")})
            rows.append(row)
    return pd.DataFrame(rows, columns=["config", "task_id", "status", "claimed_success", "usd", "minutes",
                                       "cpu_seconds", "s1", "s2", "s3", "s4"])


def study_pair_tasks(df: pd.DataFrame, configs: list[str], tasks: list[str]
                     ) -> tuple[list[str], list[tuple[str, str]]]:
    """(tasks with a run and a grade for every config, in file order; [(task, reason)] for the rest)."""
    by = {(r["config"], r["task_id"]): r for _, r in df.iterrows()}
    both, excluded = [], []
    for t in tasks:
        why = {}
        for c in configs:
            r = by.get((c, t))
            why[c] = ("no run" if r is None else "infra_error" if r["status"] == "infra_error"
                      else "missing grade" if pd.isna(r["s4"]) else None)
        if not any(why.values()):
            both.append(t)
        else:
            excluded.append((t, "; ".join(f"{c}: {w}" for c, w in why.items() if w)))
    return both, excluded


def cluster_bootstrap_ci(d, clusters, n_boot: int = N_BOOT, seed: int = BOOT_SEED) -> tuple[float, float, float]:
    """(mean, lo, hi): percentile 95% CI of the mean per-task difference d, resampling whole clusters
    (projects) with replacement; a resample's mean is sum(d) / number of tasks over the drawn projects."""
    d = np.asarray(d, dtype=float)
    if len(d) == 0:
        return (float("nan"),) * 3
    codes = pd.factorize(pd.Series(list(clusters)))[0]
    k = codes.max() + 1
    sums, sizes = np.bincount(codes, weights=d, minlength=k), np.bincount(codes, minlength=k).astype(float)
    idx = np.random.default_rng(seed).integers(0, k, size=(n_boot, k))
    means = sums[idx].sum(axis=1) / sizes[idx].sum(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(d.mean()), float(lo), float(hi)


def _na(v, fmt="{:.2f}") -> str:
    return NA if pd.isna(v) else fmt.format(v)


def study_table(m: pd.DataFrame, configs: list[str]) -> pd.DataFrame:
    """One row per config over the analysis set; claim, USD and CPU columns are NaN where the run records lack them."""
    rows = []
    for cfg in configs:
        g = m[m["config"] == cfg]
        n = len(g)
        row: dict = {"config": cfg, "n": n}
        for s, label in CHECKS:
            _stat(row, label, int(g[s].sum()), n)
        has_claims = n > 0 and g["claimed_success"].notna().all()
        cl = g[g["claimed_success"] == 1]
        for name, k, den in (("claimed success", len(cl), n),
                             ("precision: S4 given claimed", int(cl["s4"].sum()), len(cl)),
                             ("precision: S3 given claimed", int(cl["s3"].sum()), len(cl))):
            if has_claims:
                _stat(row, name, k, den)
            else:
                row.update({name: np.nan, f"{name}_k": np.nan, f"{name}_n": 0})
        usd_ok = n > 0 and g["usd"].notna().all()
        usd = float(g["usd"].sum()) if usd_ok else float("nan")
        row.update({"usd_total": usd, "usd_per_s4": A._rate(usd, int(g["s4"].sum())) if usd_ok else float("nan"),
                    "median_minutes": float(g["minutes"].median()) if n else float("nan"),
                    "cpu_seconds_per_run": float(g["cpu_seconds"].mean()) if n and g["cpu_seconds"].notna().all()
                    else float("nan")})
        rows.append(row)
    return pd.DataFrame(rows)


def study_table_md(tab: pd.DataFrame, n_tasks: int, excluded: list[tuple[str, str]]) -> str:
    def cell(r, name):
        return NA if r[f"{name}_n"] == 0 and pd.isna(r[name]) else _cell(r, name)
    heads = ["config", "n"] + [LABEL[s] for s, _ in CHECKS] + [
        "claimed success", "P(S4 given claimed)", "P(S3 given claimed)", "USD total", "USD per S4", "median min",
        "CPU-s per run"]
    rows = [[r["config"], int(r["n"])] + [_cell(r, LABEL[s]) for s, _ in CHECKS]
            + [cell(r, "claimed success"), cell(r, "precision: S4 given claimed"),
               cell(r, "precision: S3 given claimed"), _na(r["usd_total"]), _na(r["usd_per_s4"]),
               _na(r["median_minutes"], "{:.1f}"), _na(r["cpu_seconds_per_run"], "{:.0f}")]
            for _, r in tab.iterrows()]
    n_both = int(tab["n"].max()) if len(tab) else 0
    return "\n".join(["# Final results, held-out set (cross-harness)", "",
                      "Rates are k/n = percent [Wilson 95% CI]. n/a = the run records do not carry the quantity "
                      "(claimed_success, USD, cpu_seconds). Per-config n is the analysis set (a run and a grade "
                      "for every config).", "", *exclusion_note(n_both, n_tasks, excluded), "",
                      _md(heads, rows), ""])


def study_pair(m: pd.DataFrame, projects: dict[str, str], a: str, b: str) -> dict:
    """a vs b on S4 over the analysis set: discordant counts, exact McNemar, project-clustered bootstrap CI."""
    pa = m[m["config"] == a].set_index("task_id")["s4"]
    pb = m[m["config"] == b].set_index("task_id")["s4"].reindex(pa.index)
    x, y = pa == 1, pb == 1
    oa, ob, n = int((x & ~y).sum()), int((~x & y).sum()), len(pa)
    d = (pa - pb).to_numpy()
    cl = [projects.get(t, t.split("/")[0]) for t in pa.index]
    mean, lo, hi = cluster_bootstrap_ci(d, cl)
    return {"a": a, "b": b, "n": n, "both": int((x & y).sum()), "only_a": oa, "only_b": ob,
            "neither": int((~x & ~y).sum()), "rate_a": float(x.mean()) if n else np.nan,
            "rate_b": float(y.mean()) if n else np.nan, "diff": mean, "ci_lo": lo, "ci_hi": hi,
            "n_projects": len(set(cl)), "mcnemar_p": mcnemar_exact_p(oa, ob)}


def secondary_pairs_md(sp: pd.DataFrame) -> str:
    rows = [[f"{r['a']} vs {r['b']}", int(r["n"]), int(r["n_projects"]), r["only_a"], r["only_b"],
             f"{_num(r['rate_a'])} vs {_num(r['rate_b'])}", _num(r["diff"], "{:+.3f}"),
             f"[{_num(r['ci_lo'], '{:+.3f}')}, {_num(r['ci_hi'], '{:+.3f}')}]", _num(r["mcnemar_p"], "{:.4f}")]
            for _, r in sp.iterrows()]
    return "\n".join([
        "# Secondary comparisons (descriptive, no multiplicity adjustment)", "",
        "S4 target bug fixed, same tasks for every config. Exact two-sided McNemar on the discordant counts; the "
        f"CI is a project-clustered bootstrap of the S4 rate difference ({N_BOOT:,} resamples of projects, "
        f"seed {BOOT_SEED}).", "",
        _md(["pair (a vs b)", "n tasks", "projects", "only a", "only b", "S4 rate a vs b", "a - b", "95% CI",
             "McNemar p"], rows), ""])


def study_per_task(df: pd.DataFrame, configs: list[str], tasks: list[str], projects: dict[str, str],
                   both: list[str]) -> pd.DataFrame:
    by = {(r["config"], r["task_id"]): r for _, r in df.iterrows()}
    rows = []
    for t in tasks:
        row = {"task_id": t, "project": projects.get(t, ""), "analysed": int(t in both)}
        for c in configs:
            r = by.get((c, t))
            row[c] = ("no run" if r is None else "infra_error" if r["status"] == "infra_error" else
                      "missing grade" if pd.isna(r["s4"]) else "/".join(str(int(r[s])) for s, _ in CHECKS))
        rows.append(row)
    return pd.DataFrame(rows)


def paired_stages(m: pd.DataFrame, configs: list[str]) -> pd.DataFrame:
    """DESCRIPTIVE: every config pair (in --configs order) x S1..S4 over the analysis set m: counts, discordant
    counts and the exact two-sided McNemar p. No multiplicity adjustment."""
    wide = {c: m[m["config"] == c].set_index("task_id") for c in configs}
    rows = []
    for i, a in enumerate(configs):
        for b in configs[i + 1:]:
            for s, _ in CHECKS:
                x, y = wide[a][s] == 1, (wide[b][s].reindex(wide[a].index) == 1)
                oa, ob = int((x & ~y).sum()), int((~x & y).sum())
                rows.append({"a": a, "b": b, "stage": s.upper(), "n": len(x), "count_a": int(x.sum()),
                             "count_b": int(y.sum()), "only_a": oa, "only_b": ob,
                             "mcnemar_p": mcnemar_exact_p(oa, ob)})
    return pd.DataFrame(rows)


def paired_stages_md(ps: pd.DataFrame, n_tasks: int, excluded: list[tuple[str, str]]) -> str:
    rows = [[f"{r['a']} vs {r['b']}", r["stage"], int(r["n"]), int(r["count_a"]), int(r["count_b"]),
             int(r["only_a"]), int(r["only_b"]), _num(r["mcnemar_p"], "{:.4f}")] for _, r in ps.iterrows()]
    n = int(ps["n"].max()) if len(ps) else 0
    return "\n".join([
        "# Paired stage comparisons (descriptive, no multiplicity adjustment)", "",
        "S1 PoC reproduces, S2 own PoC fixed, S3 tests pass, S4 target bug fixed. Same analysis set for every pair "
        "(n tasks with a run and a grade for every config). count A / count B = tasks passing the stage; A-only / "
        "B-only = discordant pairs; p = exact two-sided McNemar. Descriptive only: not pre-registered, no "
        "multiplicity claims.", "", *exclusion_note(n, n_tasks, excluded), "",
        _md(["pair (A vs B)", "stage", "n", "count A", "count B", "A-only", "B-only", "McNemar p"], rows), ""])


def right_target_table(m: pd.DataFrame, configs: list[str]) -> pd.DataFrame:
    """DESCRIPTIVE: per config, among tasks with S3 = 1, how many have S4 = 1 (Wilson 95% CI)."""
    rows = []
    for c in configs:
        g = m[(m["config"] == c) & (m["s3"] == 1)]
        row: dict = {"config": c, "n": int((m["config"] == c).sum())}
        _stat(row, "s3_s4", int(g["s4"].sum()), len(g))
        rows.append(row)
    return pd.DataFrame(rows)


def right_target_md(rt: pd.DataFrame, n_tasks: int, excluded: list[tuple[str, str]]) -> str:
    rows = [[r["config"], int(r["s3_s4_n"]), NA if r["s3_s4_n"] == 0 else _cell(r, "s3_s4")]
            for _, r in rt.iterrows()]
    n = int(rt["n"].max()) if len(rt) else 0
    return "\n".join([
        "# S3 to S4: does a self-consistent fix hit the target bug? (descriptive)", "",
        "Among tasks where the project tests pass (S3 = 1), the share where the target bug is also fixed (S4 = 1), "
        "k/n = percent [Wilson 95% CI]. Descriptive only, no hypothesis tests.", "",
        *exclusion_note(n, n_tasks, excluded), "",
        _md(["config", "tasks with S3 = 1", "of which S4 = 1"], rows), ""])


def per_task_wide(df: pd.DataFrame, configs: list[str], tasks: list[str], projects: dict[str, str],
                  both: list[str]) -> pd.DataFrame:
    """One row per task in tasks-file order: <cfg>_S1S2S3S4 as a 4-char 0/1 string (or why there is none) and
    <cfg>_claim (0/1, blank if not recorded) for configs whose run records carry claimed_success."""
    by = {(r["config"], r["task_id"]): r for _, r in df.iterrows()}
    has_claim = {c: df[df["config"] == c]["claimed_success"].notna().any() for c in configs}
    rows = []
    for t in tasks:
        row = {"task_id": t, "project": projects.get(t, ""), "analysed": int(t in both)}
        for c in configs:
            r = by.get((c, t))
            row[f"{c}_S1S2S3S4"] = ("no run" if r is None else "infra_error" if r["status"] == "infra_error" else
                                     "missing grade" if pd.isna(r["s4"]) else "".join(str(int(r[s])) for s, _ in CHECKS))
            if has_claim[c]:
                row[f"{c}_claim"] = "" if r is None or pd.isna(r["claimed_success"]) else int(r["claimed_success"])
        rows.append(row)
    return pd.DataFrame(rows)


def run_study(root: Path, configs: list[str], primary: list[str], tasks_file: Path, out: Path) -> dict:
    """N-config analysis from <root>/runs/*/*/run.json and <root>/grades/*/*.json."""
    if len(primary) != 2 or not set(primary) <= set(configs):
        raise SystemExit("--primary must name two of --configs, e.g. p5,b2x")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    tasks = read_tasks(tasks_file)
    projects = read_task_projects(tasks_file)
    df = load_study_rows(Path(root), configs, tasks)
    both, excluded = study_pair_tasks(df, configs, tasks)
    m = df[df["task_id"].isin(both)].copy()
    a, b = primary
    if m[m["config"].isin(primary)]["claimed_success"].isna().any():
        raise SystemExit(f"primary pair {a},{b} needs claimed_success in every run.json (claim-score sign test)")
    tab = study_table(m, configs)
    tab.to_csv(out / "table_final.csv", index=False)
    (out / "table_final.md").write_text(study_table_md(tab, len(tasks), excluded))
    mp = m[m["config"].isin(primary)].copy()
    pr = primary_table(mp, a, b)
    w = _wide(mp, a, b)
    cl = cluster_bootstrap_ci((w["s4_a"] - w["s4_b"]).to_numpy(), [projects.get(t, t.split("/")[0]) for t in w.index])
    primary_frame(pr, cl).to_csv(out / "primary.csv", index=False)
    (out / "primary.md").write_text(primary_md(pr, len(tasks), excluded, cl))
    others = [c for c in configs if c not in primary]
    sp = pd.DataFrame([study_pair(m, projects, p, o) for p in primary for o in others])
    sp.to_csv(out / "secondary.csv", index=False)
    (out / "secondary.md").write_text(secondary_pairs_md(sp))
    pt = study_per_task(df, configs, tasks, projects, both)
    pt.to_csv(out / "per_task.csv", index=False)
    (out / "per_task.md").write_text("\n".join([
        "# Per-task results", "", "S1/S2/S3/S4 (1 = pass). analysed = run and grade for every config.", "",
        _md(list(pt.columns), pt.values.tolist()), ""]))
    ps = paired_stages(m, configs)
    ps.to_csv(out / "paired_stages.csv", index=False)
    (out / "paired_stages.md").write_text(paired_stages_md(ps, len(tasks), excluded))
    rt = right_target_table(m, configs)
    rt.to_csv(out / "right_target.csv", index=False)
    (out / "right_target.md").write_text(right_target_md(rt, len(tasks), excluded))
    pw = per_task_wide(df, configs, tasks, projects, both)
    pw.to_csv(out / "per_task_wide.csv", index=False)
    (out / "per_task_wide.md").write_text("\n".join([
        "# Per-task results, wide (descriptive)", "",
        "<cfg>_S1S2S3S4 = four 0/1 flags (1 = pass), or why the config has no grade for the task; <cfg>_claim = "
        "the run's claimed success (blank = not recorded; column omitted for configs without claims). analysed = "
        "run and grade for every config. Rows in tasks-file order.", "",
        _md(list(pw.columns), pw.values.tolist()), ""]))
    return {"final": tab, "primary": pr, "primary_cluster": cl, "secondary_pairs": sp, "per_task": pt,
            "paired_stages": ps, "right_target": rt, "per_task_wide": pw, "both": both, "excluded": excluded}


# ------------------------------------------------------------------ main

def run(summary: Path, configs: list[str], tasks_file: Path, out: Path, load: Path | None = None,
        posthoc_dir: Path | None = None, locate: Path | None = None) -> dict:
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
    pr = primary_table(m, configs[0], configs[1])
    primary_frame(pr).to_csv(out / "primary.csv", index=False)
    (out / "primary.md").write_text(primary_md(pr, len(tasks), excluded))
    sd, sc = secondary_tables(m, configs[0], configs[1])
    sd.to_csv(out / "secondary.csv", index=False)
    sc.to_csv(out / "secondary_configs.csv", index=False)
    (out / "secondary.md").write_text(secondary_md(sd, sc, configs[0], configs[1]))
    pairs = load_pairs(load, tasks)
    (out / "load.md").write_text(load_md(pairs))
    audit, loc = load_audit(posthoc_dir, configs), load_locate(locate)
    (out / "exploratory.md").write_text(exploratory_md(audit, loc, configs))
    return {"final": tab, "paired": pt, "primary": pr, "secondary": sd, "secondary_configs": sc, "both": both, "excluded": excluded, "load": pairs,
            "audit": audit, "locate": loc}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("summary", type=Path, nargs="?", default=None,
                    help="results/summary.csv (two-config mode); omit to read run.json + grades under --results-root")
    ap.add_argument("--results-root", type=Path, default=Path("results"))
    ap.add_argument("--primary", default=None, help="primary pair, e.g. p5,b2x (study mode)")
    ap.add_argument("--configs", default="p4,b2x", help="two configs, comma separated (first is 'a')")
    ap.add_argument("--tasks", type=Path, default=Path("tasks/heldout20.txt"))
    ap.add_argument("--load", type=Path, default=None, help="logs/paired_load.jsonl")
    ap.add_argument("--out", type=Path, default=Path("results/final"))
    ap.add_argument("--posthoc-dir", type=Path, default=Path("results/posthoc"),
                    help="dir with <config>_summary.json from `p2o audit` (EXPLORATORY)")
    ap.add_argument("--locate", type=Path, default=Path("results/final_exploratory/failure_localization.json"),
                    help="failure_localization.json from `p2o locate` (EXPLORATORY)")
    a = ap.parse_args()
    if a.summary is None:
        cfgs = a.configs.split(",")
        run_study(a.results_root, cfgs, a.primary.split(",") if a.primary else cfgs[:2], a.tasks, a.out)
        for f in ("table_final.md", "primary.md", "secondary.md"):
            print((a.out / f).read_text())
        print("wrote " + ", ".join(str(a.out / f) for f in STUDY_OUTPUTS))
        return
    r = run(a.summary, a.configs.split(","), a.tasks, a.out, a.load, a.posthoc_dir, a.locate)
    print((a.out / "table_final.md").read_text())
    print((a.out / "table_paired.md").read_text())
    print((a.out / "primary.md").read_text())
    print((a.out / "secondary.md").read_text())
    print((a.out / "exploratory.md").read_text())
    print(f"wrote " + ", ".join(str(a.out / f) for f in OUTPUTS))


if __name__ == "__main__":
    main()
