#!/usr/bin/env python3
"""QUANTUM INTERFACE — section headers (01..06) + footer graphic.

Variant-specific chrome on a shared 1200-wide grid:
  A quantum-cyberpunk : HUD rule, accent underline under the number
  B retro-terminal    : boxed [ NN ] tag, double rule, cursor block
  C interstellar-lab  : engineering tag, dimension-slash rule, stamped sub-box

Output: variants/<variant>/assets/headers/{h01..h06,footer}-{dark,light}.svg
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pathlib import Path
from theme import theme, variants, TYPE
import components as C

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "variants"
W = 1200
HH = 64          # header height
FH = 72          # footer height

SECTIONS = [
    ("01", "RESEARCHER PROFILE", "IDENTITY \u00b7 AFFILIATION"),
    ("02", "RESEARCH FOCUS", "QUANTUM \u00b7 CONDENSED MATTER \u00b7 COMPUTATION"),
    ("03", "RESEARCH ARCHIVE", "PUBLIC RESEARCH REPOSITORIES"),
    ("04", "COMPUTATIONAL TOOLKIT", "CAPABILITY DIRECTORY"),
    ("05", "ACADEMIC RECORD", "EDUCATION TIMELINE"),
    ("06", "CONNECTIONS", "VERIFIED PUBLIC LINKS"),
]
FOOTER_TEXT = "QUANTUM PHYSICS / SCIENTIFIC COMPUTING / RESEARCH"


# ---------------------------------------------------------------- headers
def header_a(t, num, title, sub):
    """HUD-style header: base section header + accent underline + node."""
    b = [C.section_header(W, num, title, sub, t, y=5, h=54)]
    cy = HH / 2
    accent = t["cyan"] if t.get("accent") == "cyan" else t["violet"]
    b.append(f'<line x1="0" y1="{cy+16:.0f}" x2="46" y2="{cy+16:.0f}" stroke="{accent}" stroke-width="2" opacity="0.85"/>')
    b.append(f'<line x1="0" y1="{cy+21:.0f}" x2="22" y2="{cy+21:.0f}" stroke="{t["violet"]}" stroke-width="1" opacity="0.6"/>')
    return C.svg_doc(W, HH, "".join(b), bg=None)


def header_b(t, num, title, sub):
    """Terminal-style header: boxed [ NN ] tag, double rule with end caps, cursor."""
    cy = HH / 2
    b = []
    # boxed tag
    b.append(f'<rect x="0" y="{cy-15:.0f}" width="58" height="30" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.1"/>')
    b.append(C.txt(29, cy + 4.5, f"[{num}]", 12.5, t["cyan_bright"], anchor="middle", ls="1.0", weight="bold"))
    # title
    tx = 74
    b.append(C.txt(tx, cy + 7, title, 19, t["text"], weight="bold", ls="1.2"))
    title_w = len(title) * (19 * 0.62 + 1.2)
    # rule (single with end caps) — stops before the sub text
    sub_w = len(sub) * (10 * 0.62 + 1.4)
    rx0 = tx + title_w + 20
    rx1 = W - 20 - sub_w - 18
    b.append(f'<line x1="{rx0:.0f}" y1="{cy:.0f}" x2="{rx1:.0f}" y2="{cy:.0f}" stroke="{t["border"]}" stroke-width="1.2"/>')
    b.append(f'<line x1="{rx0:.0f}" y1="{cy-4:.0f}" x2="{rx0:.0f}" y2="{cy+4:.0f}" stroke="{t["border"]}" stroke-width="1.2"/>')
    b.append(f'<rect x="{rx1-3:.0f}" y="{cy-3:.0f}" width="6" height="6" fill="{t.get("amber", t["cyan"])}" transform="rotate(45 {rx1:.0f} {cy:.0f})"/>')
    # sub + cursor block
    b.append(C.txt(W - 20, cy + 3.5, sub, 10, t["muted"], anchor="end", ls="1.4"))
    return C.svg_doc(W, HH, "".join(b), bg=None)


def header_c(t, num, title, sub):
    """Engineering-style header: amber tag square, dimension-slash rule, stamped sub."""
    cy = HH / 2
    amber = t.get("amber", t["cyan"])
    ice = t["cyan"]
    b = []
    b.append(f'<rect x="0" y="{cy-3.5:.0f}" width="7" height="7" fill="{amber}"/>')
    b.append(C.txt(17, cy + 7, num, 20, amber, weight="bold", ls="1.0"))
    nw = len(num) * (20 * 0.62 + 1.0)
    tx = 17 + nw + 10
    b.append(C.txt(tx, cy + 7, title, 19, t["text"], weight="bold", ls="1.2"))
    title_w = len(title) * (19 * 0.62 + 1.2)
    sub_w = len(sub) * (9.5 * 0.62 + 1.0) + 20      # stamped box width padding
    rx0 = tx + title_w + 22
    rx1 = W - sub_w - 26
    b.append(f'<line x1="{rx0:.0f}" y1="{cy:.0f}" x2="{rx1:.0f}" y2="{cy:.0f}" stroke="{t["border"]}" stroke-width="1"/>')
    # 45-degree dimension slashes at both ends
    for x in (rx0, rx1):
        b.append(f'<line x1="{x-4:.0f}" y1="{cy+4:.0f}" x2="{x+4:.0f}" y2="{cy-4:.0f}" stroke="{ice}" stroke-width="1.1" opacity="0.8"/>')
    # stamped sub box (keep an 18px right margin)
    bx = W - 18 - sub_w
    b.append(f'<rect x="{bx:.0f}" y="{cy-11:.0f}" width="{sub_w:.0f}" height="22" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="0.9"/>')
    b.append(C.txt(bx + sub_w / 2, cy + 3.5, sub, 9.5, t["muted"], anchor="middle", ls="1.0"))
    return C.svg_doc(W, HH, "".join(b), bg=None)


HEADER_FN = {"quantum-cyberpunk": header_a, "retro-terminal": header_b, "interstellar-lab": header_c}


# ---------------------------------------------------------------- footer
def footer_a(t):
    b = []
    b.append(C.divider(W, t, y=18))
    b.append(C.txt(W / 2, 50, FOOTER_TEXT, 11.5, t["text2"], anchor="middle", ls="2.6"))
    b.append(C.crosshair(64, 46, 4.5, t["cyan"], 0.7, 0.9))
    b.append(C.crosshair(W - 64, 46, 4.5, t["cyan"], 0.7, 0.9))
    b.append(f'<line x1="{W/2-len(FOOTER_TEXT)*(11.5*0.62+2.6)/2-14:.0f}" y1="46" x2="{W/2-len(FOOTER_TEXT)*(11.5*0.62+2.6)/2-6:.0f}" y2="46" stroke="{t["cyan"]}" stroke-width="1" opacity="0.7"/>')
    return C.svg_doc(W, FH, "".join(b), bg=None)


def footer_b(t):
    b = []
    b.append(f'<line x1="0" y1="14" x2="{W}" y2="14" stroke="{t["border"]}" stroke-width="1.2"/>')
    b.append(f'<line x1="0" y1="18" x2="{W}" y2="18" stroke="{t["border2"]}" stroke-width="1"/>')
    prompt = f'$ echo "{FOOTER_TEXT}"'
    b.append(f'<text x="0" y="50" font-size="12.5" font-weight="bold" fill="{t["cyan"]}">$ <tspan fill="{t["text2"]}">echo "{FOOTER_TEXT}"</tspan></text>')
    cur_x = 14 + len(prompt) * (12.5 * 0.602) + 6
    b.append(f'<rect x="{cur_x:.0f}" y="38" width="8" height="14" fill="{t["cyan"]}" opacity="0.85"/>')
    return C.svg_doc(W, FH, "".join(b), bg=None)


def footer_c(t):
    amber = t.get("amber", t["cyan"])
    x0, y0, sw, sh = 20, 16, W - 40, 44
    cw = sw / 3
    cells = [
        ("SYSTEM", "QUANTUM INTERFACE"),
        ("RESEARCHER", "PRATIK OLI \u00b7 PHYSICS"),
        ("SHEET", "01 \u00b7 END OF RECORD"),
    ]
    b = []
    b.append(f'<line x1="{x0}" y1="8" x2="{x0+sw}" y2="8" stroke="{amber}" stroke-width="1" opacity="0.55"/>')
    b.append(f'<rect x="{x0}" y="{y0}" width="{sw}" height="{sh}" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>')
    for i in (1, 2):
        b.append(f'<line x1="{x0+i*cw:.1f}" y1="{y0}" x2="{x0+i*cw:.1f}" y2="{y0+sh}" stroke="{t["border"]}" stroke-width="0.9"/>')
    for i, (k, v) in enumerate(cells):
        cx = x0 + i * cw
        b.append(C.txt(cx + 10, y0 + 17, k, 8.5, amber, ls="1.4", weight="bold"))
        b.append(C.txt(cx + 10, y0 + 34, v, 10.5, t["text"], ls="0.6", weight="bold"))
    return C.svg_doc(W, FH, "".join(b), bg=None)


FOOTER_FN = {"quantum-cyberpunk": footer_a, "retro-terminal": footer_b, "interstellar-lab": footer_c}


def main():
    for v in variants():
        for mode in ("dark", "light"):
            t = theme(v, mode)
            d = OUT / v / "assets" / "headers"
            d.mkdir(parents=True, exist_ok=True)
            fn = HEADER_FN[v]
            for i, (num, title, sub) in enumerate(SECTIONS, 1):
                svg = fn(t, num, title, sub)
                p = d / f"h{i:02d}-{mode}.svg"
                p.write_text(svg)
            svg = FOOTER_FN[v](t)
            p = d / f"footer-{mode}.svg"
            p.write_text(svg)
            print(f"wrote {d} ({mode})")


if __name__ == "__main__":
    main()
