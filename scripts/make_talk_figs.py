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
