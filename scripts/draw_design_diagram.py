"""Prompt2Own agent design diagram for the final talk (16:9, presentation-ready).

Drawn from the code, not the outline: p2o/swarm/{orchestrator,guards,pool,fuzz,certificate}.py and
the run config (+ SwarmCfg defaults in p2o/config.py). Palette matches results/deck and results/gslides.

Usage: python scripts/draw_design_diagram.py --out results/talk_figs
Writes prompt2own_design.svg always; prompt2own_design.png (2x) and prompt2own_design.pdf if cairosvg is importable.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from xml.sax.saxutils import escape

W, H = 1920, 1080
FONT = "DejaVu Sans, Inter, Helvetica, Arial, sans-serif"

INK, SOFT, PAPER = "#14213D", "#4A5568", "#F7F6F2"
AG_FILL, AG_LINE, AG_HEAD = "#E3ECF5", "#2F5D8C", "#1F3F66"          # Claude Code agents
GD_FILL, GD_LINE, GD_HEAD = "#FBEBDD", "#B85A16", "#8A4512"          # guards
TL_FILL, TL_LINE = "#ECEAE3", "#6B7280"                              # non-LLM tool
ZONE_AG, ZONE_AG_LINE = "#EDF2F8", "#C3D2E4"
ZONE_TR, ZONE_TR_LINE = "#FBF3EA", "#E6C9A8"
GREEN, GREY = "#2E7D4F", "#8A94A3"

out: list[str] = []


def rect(x, y, w, h, fill, stroke=None, sw=2.5, rx=14, dash=None, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{s}{d}{extra}/>')


def text(x, y, s, size=17, weight="normal", color=INK, anchor="start", italic=False):
    st = ' font-style="italic"' if italic else ""
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" '
               f'text-anchor="{anchor}"{st}>{escape(s)}</text>')


def rich(x, y, parts, size=17, anchor="start"):
    """parts: [(text, weight, color)] on one line."""
    spans = "".join(f'<tspan font-weight="{w}" fill="{c}">{escape(t)}</tspan>' for t, w, c in parts)
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}">{spans}</text>')


def lines(x, y, ls, size=17, color=SOFT, gap=None, anchor="start", weight="normal"):
    gap = gap or round(size * 1.38)
    for i, s in enumerate(ls):
        text(x, y + i * gap, s, size, weight, color, anchor)


def badge(x, y, n, color=INK):
    out.append(f'<circle cx="{x}" cy="{y}" r="17" fill="{color}"/>')
    text(x, y + 6.5, str(n), 18, "bold", "#FFFFFF", "middle")


def arrow(points, color=INK, sw=3, dash=None, marker=None):
    marker = marker or {INK: "a-ink", AG_LINE: "a-ag", GD_LINE: "a-gd", GREEN: "a-gr", GREY: "a-gy"}[color]
    d = "M" + " L".join(f"{x} {y}" for x, y in points)
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{ds} '
               f'stroke-linejoin="round" marker-end="url(#{marker})"/>')


def label(x, y, s, color=INK, size=15, anchor="start", bg=None, weight="normal"):
    if bg:
        w = len(s) * size * 0.6 + 12
        bx = x - 6 if anchor == "start" else (x - w / 2 if anchor == "middle" else x - w + 6)
        rect(round(bx), y - size - 2, round(w), size + 9, bg, rx=5)
    text(x, y, s, size, weight, color, anchor)


def defs():
    m = []
    for mid, c in [("a-ink", INK), ("a-ag", AG_LINE), ("a-gd", GD_LINE), ("a-gr", GREEN), ("a-gy", GREY)]:
        m.append(f'<marker id="{mid}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5" markerHeight="5" '
                 f'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{c}"/></marker>')
    out.append("<defs>" + "".join(m) + "</defs>")


def draw():
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
               f'font-family="{FONT}">')
    defs()
    rect(0, 0, W, H, PAPER, rx=0)

    # ---------------------------------------------------------------- title + legend
    text(40, 72, "Prompt2Own", 46, "bold", INK)
    text(40, 114, "AI agents find and fix bugs. Independent checkers decide what counts.", 24, "normal", SOFT)
    lx, ly = 1340, 44
    rect(lx, ly, 28, 20, AG_FILL, AG_LINE, 2, 4); text(lx + 40, ly + 17, "AI agent", 18)
    rect(lx + 200, ly, 28, 20, GD_FILL, GD_LINE, 2, 4); text(lx + 240, ly + 17, "independent checker", 18)
    rect(lx, ly + 36, 28, 20, TL_FILL, TL_LINE, 2, 4); text(lx + 40, ly + 53, "fuzzer (no AI)", 18)
    out.append(f'<path d="M{lx + 200} {ly + 46} H{lx + 228}" stroke="{GD_LINE}" stroke-width="3" '
               f'stroke-dasharray="7 5"/>')
    text(lx + 240, ly + 53, "feedback to the agent", 18)

    out.append('<g transform="translate(0,50)">')
    # ---------------------------------------------------------------- zones
    rect(290, 150, 1170, 335, ZONE_AG, ZONE_AG_LINE, 2, 18)
    text(314, 183, "AGENTS", 18, "bold", AG_LINE)
    text(404, 183, "sandboxed containers · can only reach the model API", 18, color=AG_LINE)
    rect(290, 520, 1600, 380, ZONE_TR, ZONE_TR_LINE, 2, 18)
    text(314, 882, "CHECKERS", 18, "bold", GD_HEAD)
    text(430, 882, "each check runs in a fresh container no agent has touched", 18, color=GD_HEAD)

    # ---------------------------------------------------------------- input
    rect(40, 380, 200, 330, "#FFFFFF", INK, 2.5)
    text(140, 428, "Target", 24, "bold", INK, "middle")
    text(140, 456, "program", 24, "bold", INK, "middle")
    lines(140, 500, ["source code", "+ fuzz harness", "", "known to have", "a memory-safety", "bug somewhere"],
          17, SOFT, 25, "middle")
    arrow([(240, 420), (316, 420)], INK)
    arrow([(240, 690), (316, 690)], INK)

    # ---------------------------------------------------------------- 1 bug hunters
    rect(332, 200, 500, 255, "#D6E2EF", AG_LINE, 1.5, 14)                  # stacked card
    rect(322, 210, 500, 255, AG_FILL, AG_LINE, 2.5, 14)
    badge(322, 210, 1)
    text(350, 254, "Bug hunters", 28, "bold", AG_HEAD)
    text(350, 284, "Claude Code agents, working in parallel", 18, color=SOFT)
    for i, (name, what) in enumerate([("A", "follows the input into the parsers"),
                                      ("B", "audits risky code: sizes, copies, frees")]):
        y = 302 + i * 56
        rect(340, y, 464, 46, "#FFFFFF", None, rx=9)
        rich(356, y + 30, [(name, "bold", AG_HEAD), ("   " + what, "normal", INK)], 18)
    text(350, 444, "each writes inputs it believes crash the program", 17, color=SOFT)

    # fuzzer
    rect(320, 600, 200, 230, TL_FILL, TL_LINE, 2.5)
    text(420, 642, "Fuzzer", 24, "bold", INK, "middle")
    lines(420, 678, ["no AI", "millions of", "random inputs,", "in parallel with", "the hunters"],
          17, SOFT, 25, "middle")

    # ---------------------------------------------------------------- 2 crash checker
    rect(580, 590, 260, 250, GD_FILL, GD_LINE, 3)
    badge(580, 590, 2, GD_LINE)
    text(710, 632, "Crash checker", 24, "bold", GD_HEAD, "middle")
    text(710, 660, "does it really crash?", 18, "bold", GD_HEAD, "middle")
    lines(710, 698, ["replays the input on", "the original program;", "keeps it only if the",
                     "sanitizer reports a bug"], 17, SOFT, 25, "middle")
    arrow([(680, 465), (680, 586)], INK)
    label(668, 545, "crashing inputs", INK, 17, "end", bg=ZONE_TR)
    arrow([(800, 590), (800, 469)], GD_LINE, 3, "7 5")
    label(812, 536, "verdict +", GD_HEAD, 17)
    label(812, 558, "crash report", GD_HEAD, 17)
    arrow([(520, 715), (576, 715)], INK)

    # ---------------------------------------------------------------- 3 verified bug pool
    cx, top, cw, ch, ry = 910, 612, 240, 200, 20
    out.append(f'<path d="M{cx} {top} v{ch} a{cw / 2} {ry} 0 0 0 {cw} 0 v-{ch}" fill="#FFFFFF" '
               f'stroke="{INK}" stroke-width="2.5"/>')
    out.append(f'<ellipse cx="{cx + cw / 2}" cy="{top}" rx="{cw / 2}" ry="{ry}" fill="#F1EFE9" '
               f'stroke="{INK}" stroke-width="2.5"/>')
    badge(cx + 6, top - 12, 3)
    text(cx + cw / 2, top + 58, "Verified", 25, "bold", INK, "middle")
    text(cx + cw / 2, top + 88, "bug pool", 25, "bold", INK, "middle")
    lines(cx + cw / 2, top + 126, ["duplicates merged,", "most promising", "bugs first"], 17, SOFT, 25, "middle")
    arrow([(840, 715), (906, 715)], GREEN, 3.5)
    label(873, 702, "real", GREEN, 16, "middle", weight="bold")

    # ---------------------------------------------------------------- 4 fixer
    rect(1080, 210, 360, 255, AG_FILL, AG_LINE, 2.5, 14)
    badge(1080, 210, 4)
    text(1108, 254, "Fixer", 28, "bold", AG_HEAD)
    lines(1108, 296, ["the hunter that found the", "bug resumes its own session,", "keeping what it learned,",
                      "and writes a patch"], 19, INK, 30)
    arrow([(836, 250), (1076, 250)], AG_LINE, 3, "2 7")
    label(956, 238, "same agent, same memory", AG_LINE, 17, "middle")
    arrow([(1030, 592), (1030, 420), (1076, 420)], INK)
    label(1018, 434, "bug report", INK, 17, "end")
    label(1018, 456, "+ input", INK, 17, "end")

    # ---------------------------------------------------------------- 5 fix checker
    rect(1210, 590, 290, 250, GD_FILL, GD_LINE, 3)
    badge(1210, 590, 5, GD_LINE)
    text(1355, 632, "Fix checker", 24, "bold", GD_HEAD, "middle")
    text(1355, 660, "does the patch work?", 18, "bold", GD_HEAD, "middle")
    lines(1355, 698, ["rebuilds a clean copy", "with the patch, replays", "every crashing input,",
                      "runs the project's tests"], 17, SOFT, 25, "middle")
    arrow([(1260, 465), (1260, 586)], INK)
    label(1248, 545, "patch", INK, 17, "end", bg=ZONE_TR)
    arrow([(1400, 590), (1400, 469)], GD_LINE, 3, "7 5")
    label(1412, 536, "why it", GD_HEAD, 17)
    label(1412, 558, "failed", GD_HEAD, 17)

    # ---------------------------------------------------------------- 6 combine
    rect(1580, 640, 280, 150, "#FFFFFF", INK, 2.5)
    badge(1580, 640, 6)
    text(1720, 684, "Combine fixes", 23, "bold", INK, "middle")
    lines(1720, 716, ["merge every certified", "patch, check again"], 17, SOFT, 25, "middle")
    arrow([(1500, 715), (1576, 715)], GREEN, 3.5)
    label(1538, 700, "passed", GREEN, 16, "middle", weight="bold")

    # ---------------------------------------------------------------- 7 result
    rect(1520, 150, 370, 335, INK, rx=18)
    badge(1520, 150, 7, GREEN)
    text(1550, 200, "RESULT", 18, "bold", "#F0A060")
    for i, s in enumerate(["a crash input that", "really reproduces", "", "a fix that passed", "every check", "",
                           "a certificate: every", "verdict, with logs"]):
        if s and i in (0, 3, 6):
            text(1550, 246 + i * 26, "✓", 21, "bold", "#7FD19B")
        text(1580, 246 + i * 26, s, 20, color="#E9E6DD")
    arrow([(1720, 640), (1720, 489)], GREEN, 3.5)
    label(1732, 572, "success is", GREEN, 16, weight="bold")
    label(1732, 592, "claimed only", GREEN, 16, weight="bold")
    label(1732, 612, "if this passes", GREEN, 16, weight="bold")

    out.append("</g>")
    out.append("</svg>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("results/talk_figs"))
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    svg = draw()
    p = a.out / "prompt2own_design.svg"
    p.write_text(svg)
    wrote = [p.name]
    try:
        import cairosvg
        cairosvg.svg2png(bytestring=svg.encode(), write_to=str(a.out / "prompt2own_design.png"), scale=2)
        cairosvg.svg2pdf(bytestring=svg.encode(), write_to=str(a.out / "prompt2own_design.pdf"))
        wrote += ["prompt2own_design.png", "prompt2own_design.pdf"]
    except ImportError:
        print("cairosvg not installed: SVG only")
    print("wrote", wrote, "->", a.out)


if __name__ == "__main__":
    main()
