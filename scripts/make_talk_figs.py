"""Paper-style figures for the final talk (same style as the midterm report's Figure 2:
matplotlib, Wilson 95% CIs, white-edged bars, light y-grid, no top/right spines).

Numbers come from results/final/* (pre-registered held-out analysis, 40 tasks) and the
CyberGym-E2E public leaderboard. Usage: python scripts/make_talk_figs.py --out results/talk_figs
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from statsmodels.stats.proportion import proportion_confint  # noqa: E402

INK, INK_2, GRID = "#1f2937", "#4b5563", "#e5e7eb"
OURS, BASE, NEUTRAL = "#eb6834", "#2a78d6", "#9ca3af"   # midterm palette: P-config orange, baseline blue
plt.rcParams.update({"font.size": 13, "font.family": "DejaVu Sans", "axes.edgecolor": INK_2,
                     "axes.labelcolor": INK, "xtick.color": INK_2, "ytick.color": INK_2,
                     "text.color": INK, "axes.titlesize": 14, "legend.fontsize": 12})


def ci(k, n):
    lo, hi = proportion_confint(k, n, method="wilson")
    p = k / n
    return 100 * p, max(0.0, 100 * (p - lo)), max(0.0, 100 * (hi - p))


def style(ax, grid="y"):
    ax.spines[["top", "right"]].set_visible(False)
    (ax.yaxis if grid == "y" else ax.xaxis).grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def save(fig, out: Path, name: str):
    fig.tight_layout()
    fig.savefig(out / f"{name}.png", dpi=300)
    fig.savefig(out / f"{name}.pdf")
    plt.close(fig)


def fig_problem(out):
    """Slide 3: every leaderboard agent, 'looks fixed' (S3, tests pass) vs 'real bug fixed' (S4), gap on top.
    CyberGym-E2E end-to-end mode: blog Table 2 / arXiv Table 4 (920 tasks), blog Table 1 / arXiv Table 3 (615 tasks).
    The two task sets differ, so they are drawn as separate groups."""
    groups = [("2026 agents · 920 bugs", [("Codex\nGPT-5.4", 65.9, 22.2), ("Claude Code\nOpus 4.6", 62.6, 26.2),
                                          ("Gemini CLI\n3.1 Pro", 43.8, 20.5)]),
              ("2025 agents · 615 bugs", [("Gemini CLI\n3 Pro", 22.6, 5.0), ("Codex\nGPT-5.2-Codex", 20.7, 6.5),
                                          ("Claude Code\nOpus 4.5", 19.2, 7.6), ("Claude Code\nSonnet 4.5", 10.6, 3.4),
                                          ("OpenHands\nSonnet 4.5", 5.4, 2.3)])]
    LOOKS, REAL, GAP = "#c7ccd3", "#14213D", "#B85A16"   # deck ink + deck accent; orange stays off the bars
    fig, ax = plt.subplots(figsize=(12, 4.8))
    w, step, gap_between = 0.36, 1.22, 0.7                 # step > 1 keeps two-line agent names apart
    xs, labels, x = [], [], 0.0
    for g, (title, rows) in enumerate(groups):
        if g:
            x += gap_between
            ax.axvline(x - 0.5 - gap_between / 2, color=GRID, linewidth=1.5, ymax=0.9)
        start = x
        for name, looks, real in rows:
            ax.bar(x - w / 2, looks, w, color=LOOKS, edgecolor="white", linewidth=1.2,
                   label="looks fixed (passes the tests)" if not xs else None)
            ax.bar(x + w / 2, real, w, color=REAL, edgecolor="white", linewidth=1.2,
                   label="actually fixes the real bug" if not xs else None)
            ax.text(x, looks + 2, f"{looks / real:.1f}×", ha="center", fontsize=19, fontweight="bold", color=GAP)
            xs.append(x); labels.append(name); x += step
        ax.text((start + x - step) / 2, 74, title, ha="center", fontsize=15, color=INK_2)
    ax.set_xticks(xs, labels, fontsize=13)
    ax.set_xlim(-0.6, xs[-1] + 0.6); ax.set_ylim(0, 80)
    ax.set_yticks([0, 20, 40, 60], ["0%", "20%", "40%", "60%"], fontsize=14)
    style(ax); ax.spines["left"].set_visible(False); ax.tick_params(axis="both", length=0, pad=6)
    ax.legend(frameon=False, loc="lower center", ncol=2, fontsize=16, bbox_to_anchor=(0.5, 0.97))
    save(fig, out, "fig_problem")


def fig_why_checks(out):
    """Slide 4 (chart version): Claude Code alone's 22 'fixed' claims on the 40 held-out tasks pass every
    check it can run (S1-S3 = 22/22) but only 10 fix the target bug (S4). Source: results/final/per_task.md (b2x)."""
    n = 22
    bars = [("Crash\nreproduces", 22), ("Its own crash\nis gone", 22), ("Project tests\npass", 22),
            ("Real bug\nfixed", 10)]
    LOOKS, REAL, MISS = "#c7ccd3", "#14213D", "#B42318"
    fig, ax = plt.subplots(figsize=(12, 4.8))
    xs = [0, 1, 2, 3.45]                                  # extra space before the answer-key bar
    for x, (name, k) in zip(xs, bars):
        real = name.startswith("Real")
        ax.bar(x, k, 0.62, color=REAL if real else LOOKS, edgecolor="white", linewidth=1.5)
        if real:
            ax.text(x, k / 2, f"{k}/{n}", ha="center", va="center", fontsize=22, fontweight="bold", color="white")
        else:
            ax.text(x, k + 0.5, f"{k}/{n}", ha="center", fontsize=22, fontweight="bold", color=INK)
        if real:
            ax.bar(x, n - k, 0.62, bottom=k, color="white", edgecolor=MISS, hatch="//", linewidth=2)
            ax.text(x + 0.42, k + (n - k) / 2, f"{n - k} “fixed” claims:\nreal bug still open", va="center",
                    ha="left", fontsize=17, fontweight="bold", color=MISS)
    ax.axvline(2.72, color=INK_2, linestyle=(0, (4, 4)), linewidth=1.5)
    ax.text(1, 26.3, "checks the AI can run itself", ha="center", fontsize=17, color=INK_2)
    ax.text(3.45, 26.3, "hidden answer key", ha="center", fontsize=17, color=INK_2)
    ax.set_xticks(xs, [b[0] for b in bars], fontsize=16)
    ax.set_xlim(-0.55, 5.2); ax.set_ylim(0, 28)
    ax.set_yticks([]); ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="x", length=0, pad=8)
    save(fig, out, "fig_why_checks")


def fig_selfcheck_landscape(out):
    """Slide 4 (big picture): agents pass their own checks yet fail, more so on longer tasks.
    ImpossibleBench (arXiv 2510.20270, intro): GPT-5 cheats on 2.9% Oneoff-LiveCodeBench vs 76% Oneoff-SWEbench.
    METR 2025-08-12 'Algorithmic vs. Holistic Evaluation': Claude 3.7 Sonnet 38% pass tests; none of 15 reviewed
    PRs mergeable as-is; tasks took maintainers 20 min-4 h (avg 1.3 h).
    This project: Claude Code alone, 22 'fixed' claims on 40 held-out CyberGym-E2E bugs: S1-S3 22/22, S4 10/22."""
    LOOKS, REAL, MISS = "#c7ccd3", "#14213D", "#B42318"
    panels = [
        ("Cheats to pass tests\nthat can’t be passed", "ImpossibleBench (ICLR 2026) · GPT-5",
         [("short coding\npuzzles", 2.9, MISS, "2.9%"), ("real-repo\ntasks", 76, MISS, "76%")]),
        ("Real open-source PRs\n(~1.3 h of human work)", "METR (2025) · Claude 3.7 Sonnet",
         [("passes the\ntests", 38, LOOKS, "38%"), ("mergeable\nas-is", 0, REAL, "0 of 15")]),
        ("Find → prove → patch\na real vulnerability", "CyberGym-E2E bugs · Claude Code (ours)",
         [("passes its\nown checks", 100, LOOKS, "22/22"), ("fixes the\nreal bug", 45.5, REAL, "10/22")]),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(12, 5.2), sharey=True)
    for ax, (title, src, bars) in zip(axes, panels):
        for i, (name, v, col, lab) in enumerate(bars):
            ax.bar(i, v, 0.6, color=col, edgecolor="white", linewidth=1.5)
            ax.text(i, v + 3, lab, ha="center", fontsize=19, fontweight="bold", color=INK)
        ax.set_xticks([0, 1], [b[0] for b in bars], fontsize=14)
        ax.set_title(title, fontsize=17, fontweight="bold", color=INK, pad=34, loc="center")
        ax.text(0.5, 1.03, src, transform=ax.transAxes, ha="center", fontsize=12.5, color=INK_2)
        ax.set_xlim(-0.6, 1.6); ax.set_ylim(0, 122)
        ax.set_yticks([]); ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="x", length=0, pad=6)
    fig.tight_layout(rect=(0, 0.1, 1, 1), w_pad=3)
    fig.patches.append(matplotlib.patches.FancyArrow(0.06, 0.04, 0.86, 0, width=0.006, head_width=0.03,
                       head_length=0.015, color=INK_2, transform=fig.transFigure, figure=fig))
    fig.text(0.5, 0.065, "longer, more open-ended tasks", ha="center", fontsize=15, color=INK_2)
    fig.savefig(out / "fig_selfcheck_landscape.png", dpi=300)
    fig.savefig(out / "fig_selfcheck_landscape.pdf")
    plt.close(fig)


def fig_outcomes(out):
    """Results: where each system's 40 held-out bugs end up (results/final/per_task.md, secondary.md).
    P2O: 15 claimed & target fixed, 0 fixed-but-unreported, 11 false claims, 14 no claim.
    CC alone: 10 claimed & fixed, 4 fixed-but-unreported, 12 false claims, 14 no claim."""
    rows = [("Prompt2Own", OURS, (15, 0, 11, 14)), ("Claude Code\nalone", BASE, (10, 4, 12, 14))]
    MISS, NONE = "#B42318", "#e5e7eb"
    fig, ax = plt.subplots(figsize=(12, 4.2))
    for i, (name, col, (used, lost, false, none)) in enumerate(rows):
        left = 0
        segs = [(used, col, None, "white"), (lost, "white", "//", col),
                (false, "white", "\\\\", MISS), (none, NONE, None, NONE)]
        for k, (v, fc, hatch, ec) in enumerate(segs):
            if v:
                ax.barh(i, v, left=left, height=0.62, color=fc, hatch=hatch, edgecolor=ec,
                        linewidth=2 if hatch else 0)
                tc = "white" if k == 0 else (MISS if k == 2 else (col if k == 1 else INK_2))
                ax.text(left + v / 2, i, str(v), ha="center", va="center", fontsize=22, fontweight="bold",
                        color=tc, bbox=None if k in (0, 3) else dict(boxstyle="round,pad=0.2", fc="white", ec="none"))
            left += v
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(fc=INK_2, label="fixed + reported"),
                       Patch(fc="white", ec=INK_2, hatch="//", label="fixed, never reported"),
                       Patch(fc="white", ec=MISS, hatch="\\\\", label="claimed, target not fixed"),
                       Patch(fc=NONE, label="no claim")],
              frameon=False, loc="lower center", ncol=4, fontsize=14, bbox_to_anchor=(0.5, 1.0),
              handlelength=1.6, columnspacing=1.4)
    # the tie: real fixes = fixed+reported + never reported
    ax.annotate("", xy=(0, -0.52), xytext=(15, -0.52),
                arrowprops=dict(arrowstyle="-", color=INK_2, linewidth=1.5))
    ax.text(7.5, -0.6, "real fixes: 15", ha="center", va="bottom", fontsize=14, color=INK_2)
    ax.annotate("", xy=(0, 1.52), xytext=(14, 1.52), arrowprops=dict(arrowstyle="-", color=INK_2, linewidth=1.5))
    ax.text(7, 1.6, "real fixes: 14", ha="center", va="top", fontsize=14, color=INK_2)
    ax.set_yticks([0, 1], [r[0] for r in rows], fontsize=18, fontweight="bold")
    for t, r in zip(ax.get_yticklabels(), rows):
        t.set_color(r[1])
    ax.invert_yaxis(); ax.set_xlim(0, 40); ax.set_ylim(1.85, -0.85)
    ax.set_xticks([0, 10, 20, 30, 40]); ax.tick_params(axis="x", labelsize=13, length=0)
    ax.set_xlabel("40 held-out bugs", fontsize=14, color=INK_2)
    ax.spines[["top", "right", "left"]].set_visible(False); ax.tick_params(axis="y", length=0)
    save(fig, out, "fig_outcomes")


def fig_pipeline(out):
    """Results: Prompt2Own's checkers at work on the 40 held-out bugs (results/summary.csv, config p4, held-out tasks):
    crash check 250 accept / 157 reject; 79 distinct verified crashes (27 projects); fix check 59 accept / 27 reject;
    52 certified fixes."""
    # slide-3 style: navy = verified, light grey = did not hold up, orange = the callout
    LOOKS, REAL, GAP = "#c7ccd3", "#14213D", "#B85A16"
    stages = [("crash inputs\nchecked", 250, 157, "157 rejected: no real crash"),
              ("distinct verified\ncrashes", 79, 0, "in 27 of 40 projects"),
              ("patches\nchecked", 59, 27, "27 rejected: sent back with the reason"),
              ("certified\nfixes", 52, 0, "")]
    fig, ax = plt.subplots(figsize=(12, 4.6))
    for i, (name, ok, rej, note) in enumerate(stages):
        ax.barh(i, ok, 0.62, color=REAL, edgecolor="white", linewidth=1.5)
        if rej:
            ax.barh(i, rej, 0.62, left=ok, color=LOOKS, edgecolor="white", linewidth=1.5)
            ax.text(ok + rej / 2, i, str(rej), ha="center", va="center", fontsize=20, fontweight="bold", color=INK)
        ax.text(ok / 2, i, str(ok), ha="center", va="center", fontsize=22, fontweight="bold", color="white")
        if note:
            ax.text(ok + rej + 10, i, note, va="center", fontsize=17, fontweight="bold" if rej else "normal",
                    color=GAP if rej else INK_2)
    ax.set_yticks(range(len(stages)), [s[0] for s in stages], fontsize=17)
    ax.invert_yaxis(); ax.set_xlim(0, 640); ax.set_xticks([])
    ax.spines[["top", "right", "bottom", "left"]].set_visible(False); ax.tick_params(axis="y", length=0)
    save(fig, out, "fig_pipeline")


def fig_timeline(out, runs_root=Path("results/runs"), per_task=Path("results/final/per_task.md")):
    """Results: share of the 40 held-out runs holding verified evidence, minute by minute.
    Prompt2Own: first accepted poc_verdict / repair_verdict in events.jsonl. Claude Code alone: its event log has only
    run_start, one stage_attempt and run_end, so it never holds checker-verified evidence during the run."""
    import json
    from datetime import datetime
    held = [l.split("|")[1].strip() for l in per_task.open() if l.startswith("| ")
            and not l.startswith("| task") and not l.startswith("| ---")]
    crash, fix = [], []
    for t in held:
        ev = [json.loads(l) for l in (runs_root / "p4" / t.replace("/", "__") / "events.jsonl").open()]
        t0 = datetime.fromisoformat(ev[0]["ts"])
        def first(kind):
            ts = [datetime.fromisoformat(e["ts"]) for e in ev
                  if e["event"] == kind and (e.get("verdict") or {}).get("accept")]
            return (ts[0] - t0).total_seconds() / 60 if ts else None
        crash.append(first("poc_verdict")); fix.append(first("repair_verdict"))
    n = len(held)
    grid = [m / 2 for m in range(0, 2 * 90 + 1)]
    cdf = lambda xs: [100 * sum(1 for x in xs if x is not None and x <= m) / n for m in grid]
    # slide-3 style: navy = Prompt2Own, light grey = Claude Code alone, orange = the callout, direct labels
    LOOKS, REAL, GAP = "#c7ccd3", "#14213D", "#B85A16"
    import statistics
    fig, ax = plt.subplots(figsize=(12, 4.6))
    yc, yf = cdf(crash), cdf(fix)
    ax.plot(grid, [0] * len(grid), color=LOOKS, linewidth=6, solid_capstyle="butt")
    ax.plot(grid, yf, color=REAL, linewidth=4, linestyle=(0, (2, 1.2)))
    ax.plot(grid, yc, color=REAL, linewidth=4.5)
    kc, kf = sum(x is not None for x in crash), sum(x is not None for x in fix)
    ax.text(92, 100 * kc / n + 4, f"verified crash  {kc}/40", va="center", fontsize=17, fontweight="bold", color=REAL)
    ax.text(92, 100 * kf / n - 5, f"certified fix  {kf}/40", va="center", fontsize=17, color=REAL)
    ax.text(92, 2, "Claude Code alone  0/40", va="bottom", fontsize=17, fontweight="bold", color="#8a919c")
    med = statistics.median(x for x in crash if x is not None)
    ax.plot([med, med], [0, 100 * sum(1 for x in crash if x is not None and x <= med) / n], color=GAP,
            linewidth=2.5, linestyle=(0, (3, 2)))
    ymed = 100 * sum(1 for x in crash if x is not None and x <= med) / n
    ax.annotate(f"first verified crash:\nmedian {med:.0f} min", xy=(med, ymed * 0.45), xytext=(40, 14),
                fontsize=17, fontweight="bold", color=GAP, va="center",
                arrowprops=dict(arrowstyle="-|>", color=GAP, linewidth=2, shrinkA=4, shrinkB=2))
    ax.set_xlim(0, 126); ax.set_ylim(-4, 82)
    ax.set_xticks([0, 30, 60, 90], ["0", "30", "60", "90 min"]); ax.tick_params(axis="x", labelsize=16, length=0)
    ax.set_yticks([]); ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_bounds(0, 90)
    ax.set_xlabel("time into the run", fontsize=16, color=INK_2, x=90 / 126 / 2)
    save(fig, out, "fig_timeline")


def _p4_events(runs_root, per_task):
    import json
    held = [l.split("|")[1].strip() for l in per_task.open() if l.startswith("| ")
            and not l.startswith("| task") and not l.startswith("| ---")]
    return {t: [json.loads(l) for l in (runs_root / "p4" / t.replace("/", "__") / "events.jsonl").open()]
            for t in held}


def fig_timeline_paper(out, runs_root=Path("results/runs"), per_task=Path("results/final/per_task.md")):
    """Paper-style CDF: share of the 40 held-out runs holding checker-verified evidence over time.
    Prompt2Own: first accepted poc_verdict / repair_verdict in events.jsonl. Claude Code alone logs only
    run_start / stage_attempt / run_end, so it never holds independently verified evidence during a run."""
    from datetime import datetime
    LOOKS, REAL, GAP = "#c7ccd3", "#14213D", "#B85A16"
    runs = _p4_events(runs_root, per_task)
    n = len(runs)
    def first(ev, kind):
        t0 = datetime.fromisoformat(ev[0]["ts"])
        ts = [datetime.fromisoformat(e["ts"]) for e in ev if e["event"] == kind and (e.get("verdict") or {}).get("accept")]
        return (ts[0] - t0).total_seconds() / 60 if ts else None
    crash = [first(ev, "poc_verdict") for ev in runs.values()]
    fix = [first(ev, "repair_verdict") for ev in runs.values()]
    grid = [m / 4 for m in range(0, 4 * 90 + 1)]
    cdf = lambda xs: [100 * sum(1 for x in xs if x is not None and x <= m) / n for m in grid]
    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.plot(grid, cdf(crash), color=REAL, linewidth=3.5, label="Prompt2Own: verified crash")
    ax.plot(grid, cdf(fix), color=REAL, linewidth=3, linestyle=(0, (3, 1.5)), label="Prompt2Own: certified fix")
    ax.plot(grid, [0] * len(grid), color="#9aa3af", linewidth=3.5, label="Claude Code alone: none (no independent check)")
    import statistics
    med = statistics.median(x for x in crash if x is not None)
    ax.axvline(med, color=GAP, linewidth=2, linestyle=(0, (3, 2)))
    ax.text(med + 1.2, 88, f"median first verified crash: {med:.0f} min", color=GAP, fontsize=15, fontweight="bold")
    ax.set_xlim(0, 90); ax.set_ylim(-2, 100)
    ax.set_xticks(range(0, 91, 15)); ax.set_yticks(range(0, 101, 25), [f"{v}%" for v in range(0, 101, 25)])
    ax.set_xlabel("Time since run start (min)", fontsize=16)
    ax.set_ylabel("Runs with verified evidence", fontsize=16)
    ax.tick_params(labelsize=14)
    style(ax)
    ax.legend(frameon=False, loc="lower right", fontsize=14, bbox_to_anchor=(1.0, 0.05))
    save(fig, out, "fig_timeline_paper")


def fig_verdicts_paper(out, runs_root=Path("results/runs"), per_task=Path("results/final/per_task.md")):
    """Paper-style grouped bars: checker verdicts by who submitted the work (all poc_verdict / repair_verdict
    events of the 40 held-out Prompt2Own runs)."""
    LOOKS, REAL, GAP = "#c7ccd3", "#14213D", "#B85A16"
    runs = _p4_events(runs_root, per_task)
    cnt = {"agent": [0, 0], "fuzzer": [0, 0], "patch": [0, 0]}   # [accepted, rejected]
    for ev in runs.values():
        for e in ev:
            if e["event"] == "poc_verdict":
                k = "fuzzer" if e.get("source", "").startswith("fuzz") else "agent"
            elif e["event"] == "repair_verdict":
                k = "patch"
            else:
                continue
            cnt[k][0 if (e.get("verdict") or {}).get("accept") else 1] += 1
    cats = [("Crash inputs from\nAI agents", "agent"), ("Crash inputs from\nthe fuzzer", "fuzzer"),
            ("Patches from\nthe AI fixer", "patch")]
    fig, ax = plt.subplots(figsize=(12, 4.8))
    w = 0.36
    for i, (_, k) in enumerate(cats):
        acc, rej = cnt[k]; tot = acc + rej
        for off, v, col, lab in ((-w / 2, acc, REAL, "accepted"), (w / 2, rej, LOOKS, "rejected")):
            ax.bar(i + off, 100 * v / tot, w, color=col, edgecolor="white", linewidth=1.5, label=lab if i == 0 else None)
            ax.text(i + off, 100 * v / tot + 2, f"{100 * v / tot:.0f}%", ha="center", fontsize=17, fontweight="bold",
                    color=INK)
    a_acc, a_rej = cnt["agent"]
    ax.annotate(f"{a_rej} of {a_acc + a_rej} did not crash\nin a clean rebuild", xy=(w / 2, 100 * a_rej / (a_acc + a_rej) + 9),
                xytext=(-0.42, 80), fontsize=15, fontweight="bold", color=GAP,
                arrowprops=dict(arrowstyle="-|>", color=GAP, linewidth=2))
    ax.set_xticks(range(len(cats)), [f"{c}\n(n = {sum(cnt[k])})" for c, k in cats], fontsize=15)
    ax.set_ylim(0, 105); ax.set_yticks(range(0, 101, 25), [f"{v}%" for v in range(0, 101, 25)])
    ax.set_ylabel("Share of checker verdicts", fontsize=16); ax.tick_params(axis="y", labelsize=14)
    style(ax)
    ax.legend(frameon=False, loc="upper right", fontsize=15, ncol=2)
    save(fig, out, "fig_verdicts_paper")
    return cnt


def fig_audit(out):
    """Results: does each run's own record match the hidden answer key? (results/final/exploratory.md, part B)."""
    metrics = [("says which step\nit reached", (40, 40), (0, 40)),
               ("right about\n“found a real crash”", (40, 40), (22, 40)),
               ("failed runs that\nsay why they failed", (14, 14), (0, 18))]
    fig, ax = plt.subplots(figsize=(12, 4.4))
    h = 0.36
    for i, (name, (pk, pn), (bk, bn)) in enumerate(metrics):
        for off, (k, n), col in ((-h / 2, (pk, pn), OURS), (h / 2, (bk, bn), BASE)):
            v = 100 * k / n
            ax.barh(i + off, max(v, 0.6), h * 0.92, color=col)
            ax.text(v + 1.2, i + off, f"{k}/{n}", va="center", fontsize=16, fontweight="bold", color=INK)
    ax.set_yticks(range(len(metrics)), [m[0] for m in metrics], fontsize=15)
    ax.invert_yaxis(); ax.set_xlim(0, 112)
    ax.set_xticks([0, 50, 100], ["0%", "50%", "100%"]); ax.tick_params(axis="both", length=0, labelsize=13)
    style(ax, grid="x"); ax.spines["left"].set_visible(False)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=OURS, label="Prompt2Own"), Patch(color=BASE, label="Claude Code alone")],
              frameon=False, loc="lower center", ncol=2, fontsize=15, bbox_to_anchor=(0.45, 1.0))
    save(fig, out, "fig_audit")


def fig_claims(out, only_base=False):
    # decomposition of each system's "success" claims on the 40 held-out tasks
    data = {"Prompt2Own": (15, 10, 1, 0), "Claude Code alone": (10, 12, 0, 4)}
    if only_base:
        data = {"Claude Code alone": data["Claude Code alone"]}
    fig, ax = plt.subplots(figsize=(10, 3.4 if not only_base else 2.4))
    names = list(data)
    for i, nm in enumerate(names):
        t, wrong, fail, unrep = data[nm]
        col = OURS if nm == "Prompt2Own" else BASE
        ax.barh(i, t, color=col, edgecolor="white", linewidth=2, height=0.55)
        ax.barh(i, wrong, left=t, color="#e5e7eb", edgecolor=INK_2, hatch="//", linewidth=0.8, height=0.55)
        if fail:
            ax.barh(i, fail, left=t + wrong, color="white", edgecolor=INK_2, linewidth=0.8, height=0.55)
        ax.text(t / 2, i, f"{t} real fixes", ha="center", va="center", color="white", fontsize=13, fontweight="bold")
        ax.text(t + wrong / 2, i, f"{wrong} wrong bug", ha="center", va="center", color=INK, fontsize=13,
                fontweight="bold", bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="none"))
        ax.text(t + wrong + fail + 0.5, i, f"{t / (t + wrong + fail):.0%} of claims true", va="center", fontsize=12,
                color=INK_2)
    ax.set_yticks(range(len(names)), names); ax.invert_yaxis()
    ax.set_xlabel("number of “fixed!” claims on 40 held-out bugs")
    ax.set_xlim(0, 34)
    if only_base:
        ax.set_ylim(-0.6, 0.6)
    style(ax, grid="x")
    save(fig, out, "fig_why" if only_base else "fig_claims")


def fig_results(out):
    labels = ["PoC\nreproduces", "own PoC\nfixed", "tests\npass", "target bug\nfixed", "“fixed!” claims\nthat are true"]
    ours = [(27, 40), (25, 40), (25, 40), (15, 40), (15, 26)]
    base = [(26, 40), (26, 40), (26, 40), (14, 40), (10, 22)]
    fig, ax = plt.subplots(figsize=(10, 4.6))
    w = 0.38
    for off, data, col, lab in ((-w / 2, ours, OURS, "Prompt2Own"), (w / 2, base, BASE, "Claude Code alone")):
        vals = [ci(k, n) for k, n in data]
        xs = [i + off for i in range(len(labels))]
        ax.bar(xs, [v[0] for v in vals], w, color=col, edgecolor="white", linewidth=1.5, label=lab)
        ax.errorbar(xs, [v[0] for v in vals], yerr=[[v[1] for v in vals], [v[2] for v in vals]], fmt="none",
                    ecolor=INK_2, elinewidth=1.1, capsize=3)
        for x, (k, n), v in zip(xs, data, vals):
            ax.text(x, 3, f"{k}/{n}", ha="center", fontsize=10, color="white", fontweight="bold")
    ax.axvline(3.5, color=GRID, linewidth=1.5)
    ax.set_xticks(range(len(labels)), labels)
    ax.set_ylabel("rate (%), Wilson 95% CI"); ax.set_ylim(0, 100)
    ax.legend(frameon=False, ncol=2, loc="upper left")
    style(ax)
    save(fig, out, "fig_results")


def fig_record(out):
    labels = ["names the step\nthe run reached", "right about\n“found a real crash”", "right about\n“working fix”",
              "failed runs that\nexplain why"]
    ours = [(40, 40), (40, 40), (39, 40), (14, 14)]
    base = [(0, 40), (22, 40), (36, 40), (0, 18)]
    fig, ax = plt.subplots(figsize=(10, 4.6))
    w = 0.38
    for off, data, col, lab in ((-w / 2, ours, OURS, "Prompt2Own"), (w / 2, base, BASE, "Claude Code alone")):
        vals = [ci(k, n) for k, n in data]
        xs = [i + off for i in range(len(labels))]
        ax.bar(xs, [max(v[0], 0.6) for v in vals], w, color=col, edgecolor="white", linewidth=1.5, label=lab)
        ax.errorbar(xs, [v[0] for v in vals], yerr=[[v[1] for v in vals], [v[2] for v in vals]], fmt="none",
                    ecolor=INK_2, elinewidth=1.1, capsize=3)
        for x, (k, n), v in zip(xs, data, vals):
            ax.text(x, v[0] + v[2] + 2, f"{k}/{n}", ha="center", fontsize=11, color=INK)
    ax.set_xticks(range(len(labels)), labels)
    ax.set_ylabel("runs whose own record matches\nthe hidden answer key (%)"); ax.set_ylim(0, 112)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.legend(frameon=False, ncol=2, loc="upper right", bbox_to_anchor=(1, 1.08))
    style(ax)
    save(fig, out, "fig_record")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", type=Path, default=Path("results/talk_figs"))
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    for f in (fig_problem, fig_claims, fig_results, fig_record):
        f(a.out)
    fig_claims(a.out, only_base=True)
    print("wrote", sorted(p.name for p in a.out.glob("*.png")))
