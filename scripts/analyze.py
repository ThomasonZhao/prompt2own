"""Tables of the held-out evaluation, from the committed run records.

    python scripts/analyze.py                      # results/test -> results/test/analysis/

Reads <root>/runs/<config>/<task>/run.json and <root>/grades/<config>/<task>.json for every config and
every task of the tasks file (lines `task_id,project`, file order = the pre-registered order). Tasks that
some config did not finish or was not graded on are listed and left out of the paired statistics.

Outputs (CSV + Markdown):
  table_final     S1-S4 per config with Wilson 95% CIs, claims, P(S4 | claimed), P(S4 | S3), cost, time
  primary         the two pre-registered primary tests (docs/preregistration.md), first config of --primary
                  vs the second: S4 McNemar (exact) with a project-clustered bootstrap CI of the difference,
                  and a sign test on the paired claim scores; Holm over the two; minimum detectable effect
  secondary       every primary config vs every other config (S4 and claim score), unadjusted
  paired_stages   every pair of configs x S1-S4, exact McNemar (descriptive)
  right_target    P(S4 | S3): self-consistent patches that also fix the target (descriptive)
  per_task, per_task_wide   one row per task
  crash_classes_<config>.csv    (Prompt2Own configs) verified crash groups (distinct signatures per run) by
                  bug class
  guard_timeline_<config>.csv   (Prompt2Own configs) per run: minutes to the first verified crash and the
                  first certified fix, crash-guard verdicts by submitter, patch-guard verdicts, pool size
Bootstrap: 10,000 resamples, seed 0. Grader checks: S1 "PoC reproduces", S2 "own PoC fixed",
S3 "tests pass", S4 "target bug fixed".
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binom
from statsmodels.stats.proportion import proportion_confint

CONFIGS = "prompt2own,claude-code,codex,openhands"
PRIMARY = "prompt2own,claude-code"
def ci(k: int, n: int) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    lo, hi = proportion_confint(k, n, method="wilson")
    return float(lo), float(hi)


def _rate(num: float, den: float) -> float:
    return num / den if den else float("nan")


def _put(row: dict, name: str, k: int, n: int) -> None:
    """row[name] = k/n with Wilson CI in name_lo / name_hi."""
    row[name] = _rate(k, n)
    row[f"{name}_lo"], row[f"{name}_hi"] = ci(k, n)


def _mcnemar_p(only_a: int, only_b: int) -> float:
    if only_a + only_b == 0:
        return 1.0
    from statsmodels.stats.contingency_tables import mcnemar
    return float(mcnemar([[0, only_a], [only_b, 0]], exact=True).pvalue)


def _pct(r, k: str) -> str:
    v = r[k]
    if pd.isna(v):
        return "--"
    return f"{100 * v:.0f} [{100 * r[k + '_lo']:.0f}, {100 * r[k + '_hi']:.0f}]"


CHECKS = (("s1", "PoC reproduces (S1)"), ("s2", "own PoC fixed (S2)"),
          ("s3", "tests pass (S3)"), ("s4", "target bug fixed (S4)"))


LABEL = dict(CHECKS)


N_BOOT, BOOT_SEED, ALPHA, POWER = 10_000, 0, 0.05, 0.80


def read_tasks(path: Path) -> list[str]:
    """Task ids in file order (the pre-registered order); '#' lines and blanks skipped."""
    return [l.split(",")[0].strip() for l in Path(path).read_text().splitlines()
            if l.strip() and not l.lstrip().startswith("#")]


def _stat(row: dict, name: str, k: int, n: int) -> None:
    """row[name] = k/n, with Wilson CI and counts alongside."""
    _put(row, name, k, n)
    row[f"{name}_k"], row[f"{name}_n"] = k, n


def _md(headers: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(" --- " for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def _cell(r, name: str) -> str:
    """'k/n = 40% [22, 61]' from the columns written by _stat."""
    if r[f"{name}_n"] == 0:
        return "--"
    return f"{int(r[f'{name}_k'])}/{int(r[f'{name}_n'])} = {_pct(r, name)}"


def _num(v, fmt="{:.2f}") -> str:
    return "--" if pd.isna(v) else fmt.format(v)


def exclusion_note(n_both: int, n_tasks: int, excluded: list[tuple[str, str]]) -> list[str]:
    lines = [f"{n_both} of {n_tasks} pre-registered tasks finished by both configs enter the tables; "
             f"{len(excluded)} excluded."]
    lines += [f"- {t}: {why}" for t, why in excluded]
    return lines


def mcnemar_exact_p(b: int, c: int) -> float:
    """Exact two-sided McNemar p from the discordant counts (b only-a, c only-b)."""
    return _mcnemar_p(int(b), int(c))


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
        row.update({"usd_total": usd, "usd_per_s4": _rate(usd, int(g["s4"].sum())) if usd_ok else float("nan"),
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


def run_study(root: Path, configs: list[str], primary: list[str] | None, tasks_file: Path, out: Path) -> dict:
    """N-config analysis from <root>/runs/*/*/run.json and <root>/grades/*/*.json.
    primary=None: descriptive tables only (no primary / secondary tests)."""
    if primary is not None and (len(primary) != 2 or not set(primary) <= set(configs)):
        raise SystemExit("--primary must name two of --configs, e.g. prompt2own,claude-code")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    tasks = read_tasks(tasks_file)
    projects = read_task_projects(tasks_file)
    df = load_study_rows(Path(root), configs, tasks)
    both, excluded = study_pair_tasks(df, configs, tasks)
    m = df[df["task_id"].isin(both)].copy()
    if primary is not None and m[m["config"].isin(primary)]["claimed_success"].isna().any():
        raise SystemExit(f"primary pair {','.join(primary)} needs claimed_success in every run.json "
                         "(claim-score sign test)")
    tab = study_table(m, configs)
    tab.to_csv(out / "table_final.csv", index=False)
    (out / "table_final.md").write_text(study_table_md(tab, len(tasks), excluded))
    pr = cl = sp = None
    if primary is not None:
        pr, cl, sp = _tests(m, projects, configs, primary, len(tasks), excluded, out)
    rest = _descriptive(df, m, configs, tasks, projects, both, excluded, out)
    timelines = {}
    for c in configs:
        tl = guard_timeline(Path(root), c, tasks)
        if tl is not None:
            tl.to_csv(out / f"guard_timeline_{c}.csv", index=False)
            crash_classes(Path(root), c, tasks).to_csv(out / f"crash_classes_{c}.csv", index=False)
            timelines[c] = tl
    return {"final": tab, "primary": pr, "primary_cluster": cl, "secondary_pairs": sp, **rest,
            "both": both, "excluded": excluded, "timelines": timelines}


def _tests(m, projects, configs, primary, n_tasks, excluded, out):
    """The pre-registered primary tests (first vs second config of `primary`) and the secondary pairs."""
    a, b = primary
    mp = m[m["config"].isin(primary)].copy()
    pr = primary_table(mp, a, b)
    w = _wide(mp, a, b)
    cl = cluster_bootstrap_ci((w["s4_a"] - w["s4_b"]).to_numpy(), [projects.get(t, t.split("/")[0]) for t in w.index])
    primary_frame(pr, cl).to_csv(out / "primary.csv", index=False)
    (out / "primary.md").write_text(primary_md(pr, n_tasks, excluded, cl))
    others = [c for c in configs if c not in primary]
    sp = pd.DataFrame([study_pair(m, projects, p, o) for p in primary for o in others])
    sp.to_csv(out / "secondary.csv", index=False)
    (out / "secondary.md").write_text(secondary_pairs_md(sp))
    return pr, cl, sp


def _descriptive(df, m, configs, tasks, projects, both, excluded, out):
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
    return {"per_task": pt, "paired_stages": ps, "right_target": rt, "per_task_wide": pw}


# ------------------------------------------------------------------ Prompt2Own guard timeline

TIMELINE_COLUMNS = ["task", "first_verified_crash_min", "first_certified_fix_min", "end_min", "lane_accept",
                    "lane_reject", "fuzz_accept", "fuzz_reject", "patch_accept", "patch_reject", "pool_size",
                    "certified", "claimed"]


def _minutes(ts: str, t0: datetime) -> float:
    return (datetime.fromisoformat(ts) - t0).total_seconds() / 60


# sanitizer crash type (first part of a crash signature) -> bug class, in reporting order
BUG_CLASSES = [
    ("uninitialized read", ("MemorySanitizer:use-of-uninitialized-value",)),
    ("heap buffer overflow", ("AddressSanitizer:heap-buffer-overflow",)),
    ("invalid memory access", ("AddressSanitizer:SEGV", "MemorySanitizer:SEGV")),
    ("undefined behaviour", ("UndefinedBehaviorSanitizer:shift", "UndefinedBehaviorSanitizer:division")),
    ("abort, FPE, stack exhaustion", ("AddressSanitizer:ABRT", "AddressSanitizer:FPE",
                                      "UndefinedBehaviorSanitizer:stack-overflow", "AddressSanitizer:stack-overflow")),
    ("other out-of-bounds", ("AddressSanitizer:global-buffer-overflow", "AddressSanitizer:stack-buffer-overflow",
                             "UndefinedBehaviorSanitizer:index")),
    ("use after free", ("AddressSanitizer:heap-use-after-free",)),
]


def crash_classes(root: Path, config: str, tasks: list[str]) -> pd.DataFrame:
    """Verified crash groups (distinct signatures in each run's pool.jsonl) per bug class; crash types not
    listed in BUG_CLASSES are counted as 'other: <type>'."""
    kind = {t: name for name, types in BUG_CLASSES for t in types}
    counts = {name: 0 for name, _ in BUG_CLASSES}
    for t in tasks:
        p = Path(root) / "runs" / config / t.replace("/", "__") / "pool.jsonl"
        if not p.exists():
            continue
        for sig in {json.loads(l)["sig"] for l in p.read_text().splitlines() if l.strip()}:
            ct = sig.split("|")[0]
            name = kind.get(ct, f"other: {ct}")
            counts[name] = counts.get(name, 0) + 1
    return pd.DataFrame([{"bug_class": k, "groups": v} for k, v in counts.items() if v],
                        columns=["bug_class", "groups"])


def guard_timeline(root: Path, config: str, tasks: list[str]) -> pd.DataFrame | None:
    """One row per Prompt2Own run (events.jsonl): minutes from the run start to the first crash the crash
    guard accepted and to the first patch the patch guard certified; crash-guard verdicts on inputs submitted
    by the agent lanes and by the fuzzer (re-submissions of identical bytes included); patch-guard verdicts on
    repair attempts; verified clusters, certified clusters, claim. None if the config is not Prompt2Own."""
    rows = []
    for t in tasks:
        p = Path(root) / "runs" / config / t.replace("/", "__") / "events.jsonl"
        if not p.exists():
            continue
        ev = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
        if not ev or ev[0].get("event") != "run_start" or ev[0].get("mode") != "swarm":
            return None
        t0 = datetime.fromisoformat(ev[0]["ts"])
        r = {"task": t, "first_verified_crash_min": "", "first_certified_fix_min": "", "end_min": ""}
        c = {k: 0 for k in TIMELINE_COLUMNS[4:10]}
        end = {}
        for e in ev:
            v = e.get("verdict") or {}
            if e["event"] == "poc_verdict":
                kind = "lane" if str(e.get("source", "")).startswith("lane") else "fuzz"
                c[f"{kind}_{'accept' if v.get('accept') else 'reject'}"] += 1
                if v.get("accept") and r["first_verified_crash_min"] == "":
                    r["first_verified_crash_min"] = round(_minutes(e["ts"], t0), 2)
            elif e["event"] == "repair_verdict":
                c[f"patch_{'accept' if v.get('accept') else 'reject'}"] += 1
                if v.get("accept") and r["first_certified_fix_min"] == "":
                    r["first_certified_fix_min"] = round(_minutes(e["ts"], t0), 2)
            elif e["event"] == "run_end":
                end = e
                r["end_min"] = round(e["seconds"] / 60, 2)
        rows.append({**r, **c, "pool_size": end.get("pool_size", ""),
                     "certified": len(end.get("certified") or []), "claimed": int(bool(end.get("claimed_success")))})
    return pd.DataFrame(rows, columns=TIMELINE_COLUMNS) if rows else None


# ------------------------------------------------------------------ main

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--results-root", type=Path, default=Path("results/test"),
                    help="holds runs/<config>/ and grades/<config>/")
    ap.add_argument("--configs", default=CONFIGS, help="comma-separated config ids (directories under runs/)")
    ap.add_argument("--primary", default=PRIMARY, help="the primary pair: two of --configs")
    ap.add_argument("--descriptive-only", action="store_true",
                    help="no primary / secondary tests (exploratory comparisons)")
    ap.add_argument("--tasks", type=Path, default=Path("tasks/test.txt"))
    ap.add_argument("--out", type=Path, default=Path("results/test/analysis"))
    a = ap.parse_args()
    cfgs = a.configs.split(",")
    r = run_study(a.results_root, cfgs, None if a.descriptive_only else a.primary.split(","), a.tasks, a.out)
    shown = ("table_final.md",) if a.descriptive_only else ("table_final.md", "primary.md", "secondary.md")
    for f in shown:
        print((a.out / f).read_text())
    written = [f for f in STUDY_OUTPUTS if (a.out / f).exists()] + [f"guard_timeline_{c}.csv" for c in r["timelines"]]
    print("wrote " + ", ".join(str(a.out / f) for f in written))


if __name__ == "__main__":
    main()
