"""The paper's figures, from the test-set analysis (run `python scripts/analyze.py` first).

Visual system shared by every figure:
  * one hue per system everywhere: Prompt2Own raspberry, Claude Code mustard, Codex teal, OpenHands blue
    (Gemini CLI, which only appears in published results, is neutral slate); validated for colour-vision
    deficiency, with direct labels as secondary encoding;
  * light tint with a coloured edge = passes only the checks an agent can run itself (or rejected);
    solid fill = confirmed (target fixed, or accepted by a guard);
  * sans-serif text, light dashed grid, no top/right spines, every figure 5.5 x 1.9 in.

Inputs: results/test/analysis/{per_task_wide,guard_timeline_prompt2own,crash_classes_prompt2own}.csv;
fig_gap uses the end-to-end results published by the benchmark authors (numbers below).
Usage: python scripts/make_figures.py   -> results/test/figures/fig_{gap,results,guards}.pdf
"""
import csv
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import to_rgb
from matplotlib.patches import Patch

for _f in Path("/usr/share/fonts/opentype/urw-base35").glob("NimbusSans-*.otf"):
    font_manager.fontManager.addfont(str(_f))       # Helvetica clone

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "results" / "test" / "analysis", ROOT / "results" / "test" / "figures"

C = {"prompt2own": "#d1495b", "claude-code": "#dc9b26", "codex": "#249a8f", "openhands": "#4f6fd6", "gemini": "#9aa5b1"}
SYS = [("prompt2own", "Prompt2Own"), ("claude-code", "Claude Code"), ("codex", "Codex"), ("openhands", "OpenHands")]
INK, INK2, GRID = "#222222", "#666666", "#dddddd"
W, H = 5.5, 1.9


def tint(c, a=0.28):
    r, g, b = to_rgb(c)
    return (1 - a + a * r, 1 - a + a * g, 1 - a + a * b)


plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Nimbus Sans", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 6.5, "axes.titlesize": 7, "axes.titleweight": "bold", "axes.labelsize": 6.5,
    "xtick.labelsize": 6, "ytick.labelsize": 6, "legend.fontsize": 6, "axes.edgecolor": "#999999",
    "axes.linewidth": 0.6, "xtick.color": INK2, "ytick.color": INK2, "xtick.major.width": 0.6,
    "ytick.major.width": 0.6, "axes.labelcolor": INK, "text.color": INK, "pdf.fonttype": 3,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
    "axes.titlepad": 5, "legend.frameon": False, "legend.handlelength": 1.1, "legend.handleheight": 0.8,
})


def wilson(k, n, z=1.96):
    if n == 0:
        return 0, 0, 0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - h, c + h


def grid(ax, axis="y"):
    getattr(ax, f"{axis}axis").grid(True, color=GRID, linewidth=0.5, linestyle=(0, (3, 2)))
    ax.set_axisbelow(True)


def rows():
    return [r for r in csv.DictReader(open(DATA / "per_task_wide.csv")) if r["analysed"] == "1"]


def stage(r, key, i):
    return r[f"{key}_S1S2S3S4"][i] == "1"


def pair_bar(ax, x, light, solid, col, w=0.36):
    ax.bar(x - w / 2, light, w, color=tint(col), edgecolor=col, linewidth=0.7)
    ax.bar(x + w / 2, solid, w, color=col, edgecolor=col, linewidth=0.7)
    ax.text(x, light + 2, f"{light / solid:.1f}×", ha="center", fontsize=5.8, color=INK2)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.pdf", metadata={"CreationDate": None})   # no timestamp: byte-identical reruns
    plt.close(fig)


def fig_gap():
    """Published CyberGym-E2E results only: tests pass (agent-checkable) vs target fixed (hidden reproducer)."""
    # End-to-end results reported by the benchmark authors (shi2026cybergyme2e); none of our own runs.
    pub = [("Codex\nGPT-5.4", 65.9, 22.2, "codex"), ("Claude Code\nOpus 4.6", 62.6, 26.2, "claude-code"),
           ("Gemini CLI\n3.1 Pro", 43.8, 20.5, "gemini"), ("Gemini CLI\n3 Pro", 22.6, 5.0, "gemini"),
           ("Codex\nGPT-5.2", 20.7, 6.5, "codex"), ("Claude Code\nOpus 4.5", 19.2, 7.6, "claude-code"),
           ("Claude Code\nSonnet 4.5", 10.6, 3.4, "claude-code"), ("OpenHands\nSonnet 4.5", 5.4, 2.3, "openhands")]
    fig, a = plt.subplots(figsize=(W, H))
    for i, (lab, t, f, k) in enumerate(pub):
        pair_bar(a, i, t, f, C[k], w=0.32)
    a.set_xticks(range(len(pub)), [p[0] for p in pub], linespacing=1.05)
    a.set_ylim(0, 80)
    a.set_xlim(-0.6, len(pub) - 0.4)
    a.tick_params(axis="x", length=0)
    grid(a)
    a.axvline(2.5, color=GRID, linewidth=0.8)
    a.text(1, 74, "all 920 tasks", ha="center", fontsize=6, color=INK2)
    a.text(5, 74, "615-task subset", ha="center", fontsize=6, color=INK2)
    a.set_ylabel("% of tasks")
    a.legend(handles=[Patch(facecolor=tint("#777777"), edgecolor="#777777", label="patch passes the tests"),
                      Patch(facecolor="#777777", label="patch fixes the target")],
             loc="upper right", bbox_to_anchor=(1.0, 0.9))
    fig.tight_layout(pad=0.3)
    save(fig, "fig_gap")


def fig_results():
    rs = rows()
    n = len(rs)
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, H), gridspec_kw={"width_ratios": [1.55, 1]})
    labels = ["PoC\ncrashes", "own PoC\nfixed", "tests\npass", "target\nfixed"]
    w = 0.2
    for j, (k, name) in enumerate(SYS):
        for s in range(4):
            p, lo, hi = wilson(sum(stage(r, k, s) for r in rs), n)
            x = s + (j - 1.5) * w
            a.bar(x, 100 * p, w * 0.88, color=C[k] if s == 3 else tint(C[k]), edgecolor=C[k], linewidth=0.6)
            a.errorbar(x, 100 * p, yerr=[[100 * (p - lo)], [100 * (hi - p)]], fmt="none", ecolor="#555555",
                       elinewidth=0.5, capsize=0.8)
    a.set_xticks(range(4), labels, linespacing=1.0)
    a.tick_params(axis="x", length=0)
    a.set_ylim(0, 112)
    a.set_yticks([0, 20, 40, 60, 80, 100])
    a.set_ylabel("% of 60 tasks")
    a.set_title("(a) Grader checks, in order")
    grid(a)
    a.legend(handles=[Patch(color=C[k], label=nm) for k, nm in SYS], ncol=4, loc="upper left",
             bbox_to_anchor=(0.0, 1.03), columnspacing=0.9)

    meas = [("of claimed\nsuccesses", "claim"), ("of patches that\npass the tests", "s3")]
    for j, (k, name) in enumerate(SYS):
        for i, (_, m) in enumerate(meas):
            den = [r for r in rs if (r[f"{k}_claim"] == "1" if m == "claim" else stage(r, k, 2))]
            num = sum(stage(r, k, 3) for r in den)
            p, lo, hi = wilson(num, len(den))
            y = i + (j - 1.5) * 0.18
            b.plot([100 * lo, 100 * hi], [y, y], color=C[k], linewidth=1.0, solid_capstyle="round")
            b.plot(100 * p, y, "o", color=C[k], ms=3.6, mec="white", mew=0.5)
            b.text(100 * hi + 1.5, y, f"{100 * p:.0f}%", va="center", fontsize=5.6, color=INK2)
    b.set_yticks(range(2), [m[0] for m in meas], linespacing=1.0)
    b.invert_yaxis()
    b.set_xlim(20, 100)
    b.set_xlabel("% that fix the target")
    b.tick_params(axis="y", length=0)
    grid(b, "x")
    b.set_title("(b) Are successes real?")
    fig.tight_layout(pad=0.3, w_pad=1.2)
    save(fig, "fig_results")


def fig_guards():
    runs = list(csv.DictReader(open(DATA / "guard_timeline_prompt2own.csv")))
    col = C["prompt2own"]
    fig, (a, c, b) = plt.subplots(1, 3, figsize=(W, H), gridspec_kw={"width_ratios": [1, 1.15, 1.05]})

    acc = [sum(int(r["lane_accept"]) for r in runs), sum(int(r["fuzz_accept"]) for r in runs)]
    rej = [sum(int(r["lane_reject"]) for r in runs), sum(int(r["fuzz_reject"]) for r in runs)]
    lab = ["agents", "fuzzer"]
    a.barh(lab, acc, color=col, edgecolor=col, linewidth=0.6, height=0.5, label="accepted")
    a.barh(lab, rej, left=acc, color=tint(col), edgecolor=col, linewidth=0.6, height=0.5, label="rejected")
    for i in range(2):
        tot = acc[i] + rej[i]
        a.text(tot + 10, i, f"{100 * rej[i] / tot:.0f}%\nrejected", va="center", fontsize=5.8,
               linespacing=1.0, color=INK2)
    a.set_xlim(0, 560)
    a.set_xticks([0, 200, 400])
    a.invert_yaxis()
    a.set_xlabel("inputs submitted as crashing")
    a.tick_params(axis="y", length=0)
    grid(a, "x")
    a.legend(loc="lower right", bbox_to_anchor=(1.02, 0.42))
    a.set_title("(a) Crash-guard verdicts")

    ct = list(csv.DictReader(open(DATA / "crash_classes_prompt2own.csv")))
    names = [r["bug_class"] for r in ct][::-1]
    vals = [int(r["groups"]) for r in ct][::-1]
    c.barh(names, vals, color=tint(col, 0.55), edgecolor=col, linewidth=0.6, height=0.62)
    for i, v in enumerate(vals):
        c.text(v + 0.6, i, str(v), va="center", fontsize=5.6, color=INK2)
    c.set_xlim(0, 34)
    c.set_xlabel("verified crash groups")
    c.tick_params(axis="y", length=0, labelsize=5.6)
    grid(c, "x")
    c.set_title("(b) Bug classes found")

    n = len(runs)
    g = [i * 0.5 for i in range(0, 221)]
    for key, name, ls in [("first_verified_crash_min", "verified crash", "-"),
                          ("first_certified_fix_min", "certified patch", (0, (3, 1.5)))]:
        ts = [float(r[key]) for r in runs if r[key]]
        b.plot(g, [100 * sum(t <= x for t in ts) / n for x in g], color=col, linewidth=1.3, linestyle=ls,
               label=name)
    b.axvline(75, color="#999999", linewidth=0.6, linestyle=":")
    b.text(73, 88, "time cap", fontsize=5.6, color=INK2, ha="right")
    b.set_xlim(0, 110)
    b.set_ylim(0, 100)
    b.set_xticks([0, 30, 60, 90])
    b.set_xlabel("minutes since start")
    b.set_ylabel("% of runs")
    grid(b)
    b.legend(loc="lower right", bbox_to_anchor=(1.0, 0.14))
    b.set_title("(c) Over time")
    fig.tight_layout(pad=0.3, w_pad=0.9)
    save(fig, "fig_guards")


if __name__ == "__main__":
    fig_gap()
    fig_results()
    fig_guards()
    print("wrote", sorted(p.name for p in OUT.glob("fig_*.pdf")))
