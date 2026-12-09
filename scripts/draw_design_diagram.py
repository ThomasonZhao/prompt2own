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


# ---------------------------------------------------------------- icons
def ic_magnifier(cx, cy, c=AG_HEAD):
    out.append(f'<circle cx="{cx - 8}" cy="{cy - 8}" r="24" fill="#FFFFFF" stroke="{c}" stroke-width="7"/>')
    out.append(f'<path d="M{cx + 10} {cy + 10} L{cx + 32} {cy + 32}" stroke="{c}" stroke-width="10" '
               f'stroke-linecap="round"/>')


def ic_bandage(cx, cy):
    out.append(f'<g transform="rotate(-35 {cx} {cy})">'
               f'<rect x="{cx - 46}" y="{cy - 16}" width="92" height="32" rx="16" fill="#F4D7B8" '
               f'stroke="{AG_HEAD}" stroke-width="4"/>'
               f'<rect x="{cx - 14}" y="{cy - 16}" width="28" height="32" fill="#E7BC8F" '
               f'stroke="{AG_HEAD}" stroke-width="4"/>'
               + "".join(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="2.5" fill="{AG_HEAD}"/>'
                         for dx in (-6, 6) for dy in (-6, 6)) + '</g>')


def ic_shield(cx, cy, s=74):
    h = s / 2
    out.append(f'<path d="M{cx} {cy - h} L{cx + 0.42 * s} {cy - 0.32 * s} V{cy + 0.05 * s} '
               f'Q{cx + 0.42 * s} {cy + 0.38 * s} {cx} {cy + 0.52 * s} Q{cx - 0.42 * s} {cy + 0.38 * s} '
               f'{cx - 0.42 * s} {cy + 0.05 * s} V{cy - 0.32 * s} Z" fill="#FFFFFF" stroke="{GD_LINE}" '
               f'stroke-width="5" stroke-linejoin="round"/>')
    out.append(f'<path d="M{cx - 14} {cy + 2} L{cx - 3} {cy + 13} L{cx + 16} {cy - 10}" fill="none" '
               f'stroke="{GD_LINE}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')


def ic_dice(cx, cy):
    rect(cx - 30, cy - 30, 60, 60, "#FFFFFF", TL_LINE, 4, 10)
    for dx, dy in [(-14, -14), (14, -14), (0, 0), (-14, 14), (14, 14)]:
        out.append(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="5" fill="{INK}"/>')


def ic_code(cx, cy):
    rect(cx - 48, cy - 36, 96, 72, "#FFFFFF", INK, 3, 8)
    out.append(f'<path d="M{cx - 48} {cy - 20} H{cx + 48}" stroke="{INK}" stroke-width="3"/>')
    for i in range(3):
        out.append(f'<circle cx="{cx - 38 + i * 9}" cy="{cy - 28}" r="2.5" fill="{INK}"/>')
    text(cx, cy + 22, "</>", 26, "bold", AG_LINE, "middle")


def chip(cx, cy, kind="input", s=1.0):
    """small artifact riding on an arrow: input (crash file) or patch (diff)."""
    w, h, f = 24 * s, 30 * s, 8 * s
    x, y = cx - w / 2, cy - h / 2
    out.append(f'<path d="M{x} {y} H{x + w - f} L{x + w} {y + f} V{y + h} H{x} Z" fill="#FFFFFF" '
               f'stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>')
    if kind == "input":
        for i in range(3):
            out.append(f'<path d="M{x + 5 * s} {y + (11 + i * 6) * s} H{x + w - 5 * s}" stroke="{GD_LINE}" '
                       f'stroke-width="2.2"/>')
    else:
        out.append(f'<path d="M{x + 5 * s} {y + 12 * s} H{x + w - 5 * s}" stroke="#C0392B" stroke-width="2.6"/>')
        out.append(f'<path d="M{x + 5 * s} {y + 19 * s} H{x + w - 5 * s}" stroke="{GREEN}" stroke-width="2.6"/>')
        out.append(f'<path d="M{x + 5 * s} {y + 25 * s} H{x + w - 9 * s}" stroke="{GREEN}" stroke-width="2.6"/>')


def mark(cx, cy, ok=True):
    c = GREEN if ok else GD_LINE
    out.append(f'<circle cx="{cx}" cy="{cy}" r="15" fill="#FFFFFF" stroke="{c}" stroke-width="3"/>')
    text(cx, cy + 7, "✓" if ok else "✗", 20, "bold", c, "middle")


def draw():
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
               f'font-family="{FONT}">')
    defs()
    rect(0, 0, W, H, PAPER, rx=0)

    text(40, 76, "Prompt2Own", 50, "bold", INK)
    text(40, 122, "Agents find and fix. Checkers decide.", 26, "normal", SOFT)

    out.append('<g transform="translate(0,45)">')
    # zones
    rect(290, 175, 1170, 315, ZONE_AG, ZONE_AG_LINE, 2, 18)
    text(314, 209, "AGENTS", 19, "bold", AG_LINE)
    rect(290, 545, 1600, 330, ZONE_TR, ZONE_TR_LINE, 2, 18)
    text(314, 579, "CHECKERS", 19, "bold", GD_HEAD)

    # target
    rect(50, 420, 190, 260, "#FFFFFF", INK, 2.5)
    ic_code(145, 505)
    text(145, 600, "Target", 24, "bold", INK, "middle")
    text(145, 630, "program", 24, "bold", INK, "middle")
    arrow([(240, 440), (326, 440)], INK)
    arrow([(240, 665), (326, 665)], INK)

    # hunters
    for x, name in [(330, "Hunter A"), (580, "Hunter B")]:
        rect(x, 230, 210, 220, AG_FILL, AG_LINE, 2.5)
        ic_magnifier(x + 105, 312)
        text(x + 105, 405, name, 25, "bold", AG_HEAD, "middle")

    # fixer
    rect(1150, 230, 280, 220, AG_FILL, AG_LINE, 2.5)
    ic_bandage(1290, 312)
    text(1290, 405, "Fixer", 27, "bold", AG_HEAD, "middle")
    arrow([(790, 280), (1146, 280)], AG_LINE, 3, "2 7")
    text(968, 266, "same session", 19, "normal", AG_LINE, "middle")

    # fuzzer
    rect(330, 650, 170, 180, TL_FILL, TL_LINE, 2.5)
    ic_dice(415, 720)
    text(415, 800, "Fuzzer", 24, "bold", INK, "middle")

    # crash check
    rect(590, 640, 210, 200, GD_FILL, GD_LINE, 3)
    ic_shield(695, 712)
    text(695, 805, "Crash check", 23, "bold", GD_HEAD, "middle")
    arrow([(435, 450), (435, 505), (655, 505), (655, 636)], INK)
    arrow([(715, 450), (715, 636)], INK)
    chip(545, 505); chip(715, 545)
    arrow([(500, 740), (586, 740)], INK)
    chip(543, 740)
    arrow([(770, 640), (770, 454)], GD_LINE, 3, "7 5")
    mark(770, 590, ok=False)

    # verified bug pool
    cx, top, cw, ch, ry = 890, 660, 220, 165, 20
    out.append(f'<path d="M{cx} {top} v{ch} a{cw / 2} {ry} 0 0 0 {cw} 0 v-{ch}" fill="#FFFFFF" '
               f'stroke="{INK}" stroke-width="2.5"/>')
    out.append(f'<ellipse cx="{cx + cw / 2}" cy="{top}" rx="{cw / 2}" ry="{ry}" fill="#F1EFE9" '
               f'stroke="{INK}" stroke-width="2.5"/>')
    for i, c in enumerate(["#C0392B", "#B85A16", "#7A4BA8"]):
        x = cx + 55 + i * 55
        out.append(f'<circle cx="{x}" cy="{top + 62}" r="15" fill="{c}"/>')
        for dy in (-7, 0, 7):
            out.append(f'<path d="M{x - 21} {top + 62 + dy} H{x + 21}" stroke="{c}" stroke-width="2.5"/>')
        out.append(f'<circle cx="{x}" cy="{top + 62}" r="15" fill="{c}"/>')
    text(cx + cw / 2, top + 140, "Verified bugs", 23, "bold", INK, "middle")
    arrow([(800, 740), (886, 740)], GREEN, 3.5)
    mark(843, 740)

    # pool -> fixer
    arrow([(1060, 648), (1060, 400), (1146, 400)], INK)
    chip(1060, 540)

    # fix check
    rect(1200, 640, 230, 200, GD_FILL, GD_LINE, 3)
    ic_shield(1315, 712)
    text(1315, 805, "Fix check", 23, "bold", GD_HEAD, "middle")
    arrow([(1250, 450), (1250, 636)], INK)
    chip(1250, 545, "patch")
    arrow([(1390, 640), (1390, 454)], GD_LINE, 3, "7 5")
    mark(1390, 590, ok=False)

    # combine: many certified patches -> one
    rect(1600, 650, 200, 180, "#FFFFFF", INK, 2.5)
    for i, y in enumerate((688, 720, 752)):
        chip(1640, y, "patch", 0.8)
        out.append(f'<path d="M1654 {y} C1690 {y} 1700 720 1730 720" fill="none" stroke="{SOFT}" stroke-width="2.5"/>')
    chip(1752, 720, "patch", 1.15)
    text(1700, 805, "Combine", 23, "bold", INK, "middle")
    arrow([(1430, 740), (1596, 740)], GREEN, 3.5)
    mark(1513, 740)

    # result
    rect(1530, 175, 350, 315, INK, rx=18)
    text(1560, 218, "VERIFIED RESULT", 19, "bold", "#F0A060")
    rows = [("input", "crash input"), ("patch", "fix"), ("cert", "certificate")]
    for i, (kind, name) in enumerate(rows):
        y = 278 + i * 70
        if kind == "cert":
            rect(1570, y - 17, 34, 28, "#FFFFFF", None, rx=3)
            for j in range(2):
                out.append(f'<path d="M1576 {y - 9 + j * 7} H1598" stroke="{SOFT}" stroke-width="2"/>')
            out.append(f'<circle cx="1598" cy="{y + 12}" r="8" fill="#F0A060"/>')
        else:
            chip(1587, y, kind, 1.05)
        text(1630, y + 9, name, 25, "normal", "#E9E6DD")
        text(1842, y + 10, "✓", 28, "bold", "#7FD19B", "middle")
    arrow([(1700, 650), (1700, 494)], GREEN, 3.5)
    mark(1700, 572)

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
