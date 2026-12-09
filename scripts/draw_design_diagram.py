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


def ic_robot(cx, cy, sc=1.0, c=AG_HEAD, face="#FFFFFF"):
    k = sc
    out.append(f'<path d="M{cx} {cy - 9 * k} V{cy - 15 * k}" stroke="{c}" stroke-width="{2.6 * k}" stroke-linecap="round"/>')
    out.append(f'<circle cx="{cx}" cy="{cy - 16.5 * k}" r="{2.8 * k}" fill="{c}"/>')
    rect(cx - 17 * k, cy - 3 * k, 4 * k, 9 * k, c, rx=1.5 * k)
    rect(cx + 13 * k, cy - 3 * k, 4 * k, 9 * k, c, rx=1.5 * k)
    rect(cx - 13 * k, cy - 9 * k, 26 * k, 21 * k, face, c, 2.6 * k, 5 * k)
    out.append(f'<circle cx="{cx - 5.5 * k}" cy="{cy}" r="{2.8 * k}" fill="{c}"/>')
    out.append(f'<circle cx="{cx + 5.5 * k}" cy="{cy}" r="{2.8 * k}" fill="{c}"/>')
    out.append(f'<path d="M{cx - 5 * k} {cy + 6.5 * k} H{cx + 5 * k}" stroke="{c}" stroke-width="{2.4 * k}" stroke-linecap="round"/>')


def agent_badge(cx, cy, r=27):
    """solid robot: this component is an LLM agent."""
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{AG_LINE}" stroke="#FFFFFF" stroke-width="3"/>')
    ic_robot(cx, cy + 2, r / 27 * 1.05, "#FFFFFF", AG_LINE)


PROG = "#4B5563"     # program (no LLM) badge colour


def ic_gear(cx, cy, r, c="#FFFFFF", hole=PROG):
    tw, th = r * 0.42, r * 0.5
    teeth = "".join(f'<rect x="{cx - tw / 2}" y="{cy - r - th * 0.35}" width="{tw}" height="{th}" rx="{tw * 0.2}" '
                    f'fill="{c}" transform="rotate({i * 45} {cx} {cy})"/>' for i in range(8))
    out.append(teeth + f'<circle cx="{cx}" cy="{cy}" r="{r * 0.82}" fill="{c}"/>'
               f'<circle cx="{cx}" cy="{cy}" r="{r * 0.36}" fill="{hole}"/>')


def program_badge(cx, cy, r=27):
    """gear: this component is a plain program (no LLM)."""
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PROG}" stroke="#FFFFFF" stroke-width="3"/>')
    ic_gear(cx, cy, r * 0.5)


MONO = "DejaVu Sans Mono, Menlo, Consolas, monospace"
TERM_BG, TERM_FG, TERM_DIM, TERM_RED, TERM_GREEN = "#1E2433", "#E5E7EB", "#8B93A3", "#F87171", "#86EFAC"


def term_line(x, y, s, color=TERM_FG, size=15):
    if s.startswith("$ "):
        out.append(f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}">'
                   f'<tspan fill="{TERM_DIM}">$ </tspan><tspan fill="{color}">{escape(s[2:])}</tspan></text>')
    else:
        out.append(f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" fill="{color}">{escape(s)}</text>')


def mono(x, y, s, color=INK, anchor="start", size=15):
    out.append(f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" fill="{color}" '
               f'text-anchor="{anchor}">{escape(s)}</text>')


def check_box(x, y, w, h, title, question, lines_):
    """a checker = a script run by the orchestrator inside a fresh container."""
    rect(x, y, w, h, GD_FILL, GD_LINE, 3)
    ic_box(x + 38, y + 44)
    text(x + 72, y + 46, title, 24, "bold", GD_HEAD)
    text(x + 72, y + 71, question, 16, "normal", GD_HEAD, italic=True)
    tx, ty, tw, th = x + 16, y + 92, w - 32, h - 108
    rect(tx, ty, tw, th, TERM_BG, rx=8)
    for i, c in enumerate(("#F87171", "#FBBF24", "#34D399")):
        out.append(f'<circle cx="{tx + 16 + i * 14}" cy="{ty + 14}" r="4.5" fill="{c}"/>')
    for i, (ln, col) in enumerate(lines_):
        term_line(tx + 14, ty + 50 + i * 31, ln, col)


def agent_box(x, y, w, h, name, glyph):
    rect(x, y, w, h, AG_FILL, AG_LINE, 2.5)
    cx, cy = x + w / 2, y + 82
    ic_robot(cx, cy, 2.7, AG_HEAD, "#FFFFFF")
    gx, gy = cx + 44, cy + 30          # role glyph held at the robot's side
    out.append(f'<circle cx="{gx}" cy="{gy}" r="24" fill="#FFFFFF" stroke="{AG_LINE}" stroke-width="2.5"/>')
    out.append(f'<g transform="translate({gx} {gy}) scale(0.42) translate({-gx} {-gy})">')
    glyph(gx, gy)
    out.append('</g>')
    text(cx, y + h - 30, name, 26, "bold", AG_HEAD, "middle")


def ic_noai(cx, cy):
    out.append(f'<circle cx="{cx}" cy="{cy}" r="20" fill="#FFFFFF" stroke="{GD_HEAD}" stroke-width="3"/>')
    text(cx, cy + 6, "AI", 16, "bold", GD_HEAD, "middle")
    out.append(f'<path d="M{cx - 14} {cy + 14} L{cx + 14} {cy - 14}" stroke="#C0392B" stroke-width="4" '
               f'stroke-linecap="round"/>')


def ic_box(cx, cy):
    out.append(f'<path d="M{cx} {cy - 20} L{cx + 20} {cy - 10} V{cy + 12} L{cx} {cy + 22} L{cx - 20} {cy + 12} '
               f'V{cy - 10} Z M{cx - 20} {cy - 10} L{cx} {cy} L{cx + 20} {cy - 10} M{cx} {cy} V{cy + 22}" '
               f'fill="#FFFFFF" stroke="{GD_HEAD}" stroke-width="3" stroke-linejoin="round"/>')


def ic_equal(cx, cy):
    out.append(f'<circle cx="{cx}" cy="{cy}" r="20" fill="#FFFFFF" stroke="{GD_HEAD}" stroke-width="3"/>')
    out.append(f'<path d="M{cx - 9} {cy - 5} H{cx + 9} M{cx - 9} {cy + 5} H{cx + 9}" stroke="{GD_HEAD}" '
               f'stroke-width="3.5" stroke-linecap="round"/>')


def draw():
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
               f'font-family="{FONT}">')
    defs()
    rect(0, 0, W, H, PAPER, rx=0)
    text(40, 76, "Prompt2Own", 50, "bold", INK)
    out.append('<g transform="translate(0,40)">')

    # zones
    rect(290, 138, 1170, 312, ZONE_AG, ZONE_AG_LINE, 2, 18)
    rich(314, 172, [("AGENTS", "bold", AG_LINE), ("   Claude Code sessions", "normal", AG_LINE)], 18)
    rect(290, 490, 1600, 420, ZONE_TR, ZONE_TR_LINE, 2, 18)
    rich(314, 892, [("CHECKERS", "bold", GD_HEAD), ("   run automatically, each in a fresh container", "normal", GD_HEAD)], 18)

    # target
    rect(50, 340, 190, 390, "#FFFFFF", INK, 2.5)
    ic_code(145, 490)
    text(145, 588, "Target", 24, "bold", INK, "middle")
    text(145, 618, "program", 24, "bold", INK, "middle")
    arrow([(240, 370), (326, 370)], INK)
    arrow([(240, 690), (316, 690)], INK)

    # agents: one robot each, holding its role
    agent_box(330, 195, 200, 220, "Hunter A", lambda x, y: ic_magnifier(x, y))
    agent_box(570, 195, 200, 220, "Hunter B", lambda x, y: ic_magnifier(x, y))
    agent_box(1150, 195, 290, 220, "Fixer", ic_bandage)
    arrow([(770, 245), (1146, 245)], AG_LINE, 3, "2 7")
    text(958, 231, "same session", 19, "normal", AG_LINE, "middle")

    # fuzzer
    rect(320, 600, 150, 180, TL_FILL, TL_LINE, 2.5)
    ic_dice(395, 670)
    text(395, 750, "Fuzzer", 23, "bold", INK, "middle")

    # crash check
    CY, CH = 580, 272
    check_box(510, CY, 350, CH, "Crash check", "is it a real crash?",
              [("$ build original code", TERM_FG), ("$ run input.bin", TERM_FG),
               ("AddressSanitizer: ERROR", TERM_RED), ("✓ real · fingerprinted", TERM_GREEN)])
    arrow([(430, 415), (430, 470), (615, 470), (615, 576)], INK)
    arrow([(660, 415), (660, 576)], INK)
    chip(520, 470); chip(660, 530)
    mono(520, 503, "pocs/*.bin", INK, "middle")
    arrow([(470, 690), (506, 690)], INK)
    arrow([(740, 580), (740, 419)], GD_LINE, 3, "7 5")
    mark(740, 535, ok=False)

    # verified bug pool
    cx, top, cw, ch, ry = 945, 620, 160, 200, 18
    out.append(f'<path d="M{cx} {top} v{ch} a{cw / 2} {ry} 0 0 0 {cw} 0 v-{ch}" fill="#FFFFFF" '
               f'stroke="{INK}" stroke-width="2.5"/>')
    out.append(f'<ellipse cx="{cx + cw / 2}" cy="{top}" rx="{cw / 2}" ry="{ry}" fill="#F1EFE9" '
               f'stroke="{INK}" stroke-width="2.5"/>')
    for i, c in enumerate(["#C0392B", "#B85A16", "#7A4BA8"]):
        x = cx + 35 + i * 45
        for dy in (-7, 0, 7):
            out.append(f'<path d="M{x - 19} {top + 62 + dy} H{x + 19}" stroke="{c}" stroke-width="2.5"/>')
        out.append(f'<circle cx="{x}" cy="{top + 62}" r="13" fill="{c}"/>')
    text(cx + cw / 2, top + 125, "Verified", 23, "bold", INK, "middle")
    text(cx + cw / 2, top + 153, "bugs", 23, "bold", INK, "middle")
    text(cx + cw / 2, top + 184, "one per fingerprint", 13, "normal", SOFT, "middle")
    arrow([(860, 740), (941, 740)], GREEN, 3.5)
    mark(897, 740)
    arrow([(1025, 602), (1025, 370), (1146, 370)], INK)
    chip(1025, 480)

    # fix check
    check_box(1150, CY, 350, CH, "Fix check", "does the patch fix it?",
              [("$ apply fix.patch, rebuild", TERM_FG), ("$ replay every input", TERM_FG),
               ("$ run project tests", TERM_FG), ("✓ no crash · tests pass", TERM_GREEN)])
    arrow([(1220, 415), (1220, 576)], INK)
    chip(1220, 500, "patch")
    mono(1198, 505, "fix.patch", INK, "end")
    # the agent's own claim: drawn, but connected to nothing
    bx, by, bw, bh = 958, 288, 165, 54
    out.append(f'<path d="M{bx + 12} {by} H{bx + bw - 12} Q{bx + bw} {by} {bx + bw} {by + 12} V{by + 18} '
               f'L{bx + bw + 22} {by + 27} L{bx + bw} {by + 34} V{by + bh - 12} Q{bx + bw} {by + bh} '
               f'{bx + bw - 12} {by + bh} H{bx + 12} Q{bx} {by + bh} {bx} {by + bh - 12} V{by + 12} '
               f'Q{bx} {by} {bx + 12} {by} Z" fill="#FFFFFF" stroke="{GREY}" stroke-width="2" '
               f'stroke-dasharray="6 4"/>')
    text(bx + bw / 2, by + 35, "“Fixed it!”", 21, "normal", GREY, "middle", italic=True)
    text(bx - 14, by + 33, "ignored", 16, "bold", GREY, "end")
    arrow([(1410, 580), (1410, 419)], GD_LINE, 3, "7 5")
    mark(1410, 535, ok=False)

    # combine
    rect(1605, 610, 200, 180, "#FFFFFF", INK, 2.5)
    for y in (648, 680, 712):
        chip(1645, y, "patch", 0.8)
        out.append(f'<path d="M1659 {y} C1695 {y} 1705 680 1735 680" fill="none" stroke="{SOFT}" stroke-width="2.5"/>')
    chip(1757, 680, "patch", 1.15)
    text(1705, 760, "Combine", 23, "bold", INK, "middle")
    text(1705, 782, "and check again", 14, "normal", SOFT, "middle")
    arrow([(1500, 740), (1601, 740)], GREEN, 3.5)
    mark(1552, 740)

    # result
    rect(1530, 138, 350, 312, INK, rx=18)
    text(1560, 192, "VERIFIED RESULT", 19, "bold", "#F0A060")
    rows = [("input", "crash input"), ("patch", "fix"), ("cert", "certificate")]
    for i, (kind, name) in enumerate(rows):
        y = 250 + i * 66
        if kind == "cert":
            rect(1570, y - 17, 34, 28, "#FFFFFF", None, rx=3)
            for j in range(2):
                out.append(f'<path d="M1576 {y - 9 + j * 7} H1598" stroke="{SOFT}" stroke-width="2"/>')
            out.append(f'<circle cx="1598" cy="{y + 12}" r="8" fill="#F0A060"/>')
        else:
            chip(1587, y, kind, 1.05)
        text(1630, y + 9, name, 25, "normal", "#E9E6DD")
        text(1842, y + 10, "✓", 28, "bold", "#7FD19B", "middle")
    arrow([(1705, 610), (1705, 454)], GREEN, 3.5)
    mark(1705, 532)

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
