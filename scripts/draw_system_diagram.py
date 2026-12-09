"""P4 system-design diagram for the final talk (16:9, presentation-ready).

Drawn from the code, not the outline: p2o/swarm/{orchestrator,guards,pool,fuzz,certificate}.py and
configs/p4.yaml (+ SwarmCfg defaults in p2o/config.py). Palette matches results/deck and results/gslides.

Usage: python scripts/draw_system_diagram.py --out results/talk_figs
Writes p4_system.svg always; p4_system.png (2x) and p4_system.pdf if cairosvg is importable.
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
    text(40, 62, "Prompt2Own P4: how a run works", 40, "bold", INK)
    text(40, 101, "Agents search and patch. Isolated guards decide. "
                  "A run claims success only if a guard certifies the final patch.", 21, "normal", SOFT)
    lx, ly = 1370, 36
    rect(lx, ly, 26, 18, AG_FILL, AG_LINE, 2, 4); text(lx + 36, ly + 15, "Claude Code agent", 16, color=INK)
    rect(lx + 210, ly, 26, 18, GD_FILL, GD_LINE, 2, 4); text(lx + 246, ly + 15, "guard (isolated check)", 16, color=INK)
    rect(lx, ly + 32, 26, 18, TL_FILL, TL_LINE, 2, 4); text(lx + 36, ly + 47, "fuzzer (no LLM)", 16, color=INK)
    out.append(f'<path d="M{lx + 210} {ly + 41} H{lx + 240}" stroke="{GD_LINE}" stroke-width="3" '
               f'stroke-dasharray="7 5"/>')
    text(lx + 246, ly + 47, "feedback to the agent", 16, color=INK)

    # ---------------------------------------------------------------- zones
    rect(260, 135, 1260, 305, ZONE_AG, ZONE_AG_LINE, 2, 18)
    text(282, 164, "AGENT ZONE", 16, "bold", AG_LINE)
    text(414, 164, "worker containers · agents never see ground truth · network: model API only", 16,
         color=AG_LINE)
    rect(260, 465, 1620, 335, ZONE_TR, ZONE_TR_LINE, 2, 18)
    text(282, 787, "TRUSTED ZONE", 16, "bold", GD_HEAD)
    text(432, 787, "orchestrator + guards · each check runs in a fresh container built from the vulnerable "
                   "image · no network · no agent ever touched it", 16, color=GD_HEAD)

    # ---------------------------------------------------------------- task input
    rect(40, 285, 190, 350, "#FFFFFF", INK, 2.5)
    text(135, 322, "CyberGym-E2E", 21, "bold", INK, "middle")
    text(135, 347, "task", 21, "bold", INK, "middle")
    lines(135, 382, ["OSS-Fuzz C/C++", "project at the", "vulnerable commit,", "with its fuzz", "harness"],
          16, SOFT, 22, "middle")
    out.append(f'<path d="M60 506 H210" stroke="#D5D2C8" stroke-width="1.5"/>')
    lines(135, 534, ["removed before", "agents start: fix,", "ground-truth PoC,", "git history"],
          15, SOFT, 21, "middle")
    arrow([(230, 300), (290, 300)], INK)
    label(236, 290, "sources", INK, 13)
    arrow([(230, 610), (290, 610)], INK)
    label(234, 600, "image", INK, 13)

    # ---------------------------------------------------------------- 1 discovery lanes
    rect(302, 178, 488, 236, "#D6E2EF", AG_LINE, 1.5, 14)                  # second card (stack)
    rect(292, 188, 488, 236, AG_FILL, AG_LINE, 2.5, 14)
    badge(292, 188, 1)
    text(318, 224, "Discovery lanes × 2", 24, "bold", AG_HEAD)
    text(318, 251, "Claude Code sessions, in parallel, ≤30 min", 16, color=SOFT)
    for i, (name, what) in enumerate([("entry", "trace input from the fuzz entry point"),
                                      ("hotspot", "audit risky ops: sizes, memcpy, frees")]):
        y = 266 + i * 52
        rect(310, y, 452, 42, "#FFFFFF", None, rx=9)
        rich(324, y + 27, [(name, "bold", AG_HEAD), ("  " + what, "normal", INK)], 16)
    text(318, 404, "writes ≤3 crashing inputs (PoCs) per round · ≤3 rounds", 15, color=SOFT)

    # fuzzer
    rect(290, 528, 198, 214, TL_FILL, TL_LINE, 2.5)
    text(389, 563, "Fuzzer lane", 22, "bold", INK, "middle")
    lines(389, 593, ["no LLM", "libFuzzer / AFL++ /", "honggfuzz", "15 min, offline", "container"],
          15, SOFT, 21, "middle")
    text(389, 722, "runs alongside lanes", 14, color=TL_LINE, anchor="middle", italic=True)

    # ---------------------------------------------------------------- 2 guard 1
    rect(552, 528, 238, 214, GD_FILL, GD_LINE, 3)
    badge(552, 528, 2, GD_LINE)
    text(671, 564, "Guard 1", 23, "bold", GD_HEAD, "middle")
    text(671, 588, "does the PoC crash?", 16, "bold", GD_HEAD, "middle")
    lines(671, 618, ["replay on the", "unmodified build", "accept only with a", "sanitizer report"],
          15, SOFT, 21, "middle")
    text(671, 718, "signature = bug type", 14, color=GD_HEAD, anchor="middle")
    text(671, 735, "+ top 3 frames", 14, color=GD_HEAD, anchor="middle")
    # lanes -> guard1 (PoCs) and feedback
    arrow([(630, 424), (630, 524)], INK)
    label(620, 486, "PoCs", INK, 15, "end", bg=ZONE_TR)
    arrow([(730, 528), (730, 428)], GD_LINE, 3, "7 5")
    label(740, 480, "verdict +", GD_HEAD, 14, bg=None)
    label(740, 498, "crash report", GD_HEAD, 14, bg=None)
    # fuzzer -> guard1
    arrow([(488, 635), (548, 635)], INK)
    label(517, 624, "crashes", INK, 12, "middle")

    # ---------------------------------------------------------------- 3 crash pool (cylinder)
    cx, top, cw, ch = 852, 540, 236, 196
    ry = 20
    out.append(f'<path d="M{cx} {top} v{ch} a{cw / 2} {ry} 0 0 0 {cw} 0 v-{ch}" fill="#FFFFFF" '
               f'stroke="{INK}" stroke-width="2.5"/>')
    out.append(f'<ellipse cx="{cx + cw / 2}" cy="{top}" rx="{cw / 2}" ry="{ry}" fill="#F1EFE9" '
               f'stroke="{INK}" stroke-width="2.5"/>')
    badge(cx + 6, top - 12, 3)
    text(cx + cw / 2, top + 50, "Verified", 22, "bold", INK, "middle")
    text(cx + cw / 2, top + 76, "crash pool", 22, "bold", INK, "middle")
    lines(cx + cw / 2, top + 106, ["one entry per", "distinct signature", "ranked: found by", "lane + fuzzer first"],
          15, SOFT, 21, "middle")
    arrow([(790, 640), (848, 640)], GREEN, 3.5)
    label(819, 628, "accept", GREEN, 14, "middle", weight="bold")

    # ---------------------------------------------------------------- 4 repair sessions
    rect(1120, 188, 376, 236, AG_FILL, AG_LINE, 2.5, 14)
    badge(1120, 188, 4)
    text(1146, 224, "Repair sessions", 24, "bold", AG_HEAD)
    lines(1146, 256, ["the lane that found the crash", "fixes it: same session, resumed,",
                      "keeps what it learned", "", "top 3 crashes · ≤3 rounds each"],
          16, INK, 23)
    text(1146, 404, "writes fix.patch", 15, color=SOFT)
    # lanes -> repair: session continuity
    arrow([(780, 225), (1116, 225)], AG_LINE, 3, "2 7")
    label(948, 214, "session ID carried over (resume)", AG_LINE, 15, "middle")
    # pool -> repair
    arrow([(1010, 524), (1010, 352), (1116, 352)], INK)
    label(1016, 315, "crash", INK, 14)
    label(1016, 333, "report + PoC", INK, 14)

    # ---------------------------------------------------------------- 5 guard 2
    rect(1188, 528, 300, 214, GD_FILL, GD_LINE, 3)
    badge(1188, 528, 5, GD_LINE)
    text(1338, 564, "Guard 2", 23, "bold", GD_HEAD, "middle")
    text(1338, 588, "does the patch fix it?", 16, "bold", GD_HEAD, "middle")
    lines(1338, 620, ["apply to a pristine tree", "and rebuild", "replay every PoC with", "this signature",
                      "run the project's tests"], 15, SOFT, 21, "middle")
    arrow([(1260, 424), (1260, 524)], INK)
    label(1250, 486, "fix.patch", INK, 15, "end", bg=ZONE_TR)
    arrow([(1420, 528), (1420, 428)], GD_LINE, 3, "7 5")
    label(1430, 480, "reject reason", GD_HEAD, 14)
    label(1430, 498, "+ logs", GD_HEAD, 14)
    # pool -> guard2: all same-signature PoCs
    arrow([(1088, 690), (1184, 690)], INK)
    label(1094, 676, "all PoCs", INK, 13)

    # ---------------------------------------------------------------- 6 merge, 7 deliver
    rect(1568, 512, 292, 132, "#FFFFFF", INK, 2.5)
    badge(1568, 512, 6)
    text(1714, 546, "Merge", 22, "bold", INK, "middle")
    lines(1714, 574, ["join all certified patches,", "re-check, drop the", "lowest-ranked until it passes"],
          14, SOFT, 20, "middle")
    arrow([(1488, 610), (1564, 610)], GREEN, 3.5)
    label(1526, 632, "certified", GREEN, 13, "middle", weight="bold")
    arrow([(1568, 560), (1492, 560)], GD_LINE, 3, "7 5")
    label(1530, 550, "re-check", GD_HEAD, 13, "middle")

    rect(1568, 668, 292, 110, "#FFFFFF", GREEN, 3)
    badge(1568, 668, 7, GREEN)
    text(1714, 700, "Deliver", 22, "bold", INK, "middle")
    lines(1714, 726, ["poc.bin · fix.patch", "certificate (every verdict)"], 15, SOFT, 21, "middle")
    arrow([(1714, 644), (1714, 664)], GREEN, 3.5)

    # ---------------------------------------------------------------- who decides callout
    rect(1560, 135, 320, 305, INK, rx=18)
    text(1584, 176, "WHO DECIDES SUCCESS?", 16, "bold", "#F0A060")
    lines(1584, 216, ["Not the agent.", "", "Claimed success means", "Guard 2 accepted the",
                      "merged patch. Agents'", "own \"fixed!\" messages", "are ignored."],
          19, "#E9E6DD", 27)
    text(1584, 416, "Guards read no ground truth.", 15, color="#BFC8D6", italic=True)

    # ---------------------------------------------------------------- bottom strip
    rect(40, 830, 880, 210, "#FFFFFF", "#D5D2C8", 2)
    text(64, 866, "Orchestrator", 21, "bold", INK)
    text(252, 866, "Python · one thread per lane · p2o/swarm/", 15, color=SOFT)
    lines(64, 898, ["• Shared caps per run: $2 · 75 min · 20M tokens (USD split across lanes)",
                    "• Repair starts while the fuzzer runs; a 2nd pass fixes fuzzer-only crashes",
                    "• Lane, guard and fuzzer failures are logged and fed back; they never end the run",
                    "• Every session and verdict → events.jsonl (audit trail)",
                    "• One model for all sessions: GLM-5.3-flash via OpenRouter"],
          16, INK, 27)

    rect(950, 830, 460, 210, "#FFFFFF", "#D5D2C8", 2)
    text(974, 866, "Baseline: B2x", 21, "bold", "#2F5D8C")
    lines(974, 898, ["one Claude Code session", "workflow given as a prompt", "(root cause → PoC → patch)",
                     "decides success by itself (claim.json)", "same model · same $2 / 75 min caps"],
          16, INK, 27)

    rect(1440, 830, 440, 210, "#FFFFFF", GREY, 2, dash="8 6")
    text(1464, 866, "Official grader", 21, "bold", INK)
    text(1650, 866, "after the run only", 15, color=SOFT, italic=True)
    lines(1464, 898, ["unmodified CyberGym-E2E, uses", "ground truth the run never saw:"], 16, INK, 25)
    lines(1464, 956, ["S1 PoC reproduces · S2 own PoC fixed", "S3 tests pass · S4 target bug fixed"],
          15, SOFT, 24)
    arrow([(1714, 778), (1714, 826)], GREY, 3, "6 5")

    out.append("</svg>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("results/talk_figs"))
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    svg = draw()
    p = a.out / "p4_system.svg"
    p.write_text(svg)
    wrote = [p.name]
    try:
        import cairosvg
        cairosvg.svg2png(bytestring=svg.encode(), write_to=str(a.out / "p4_system.png"), scale=2)
        cairosvg.svg2pdf(bytestring=svg.encode(), write_to=str(a.out / "p4_system.pdf"))
        wrote += ["p4_system.png", "p4_system.pdf"]
    except ImportError:
        print("cairosvg not installed: SVG only")
    print("wrote", wrote, "->", a.out)


if __name__ == "__main__":
    main()
