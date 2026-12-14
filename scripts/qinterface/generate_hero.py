#!/usr/bin/env python3
"""QUANTUM INTERFACE — hero banner generator (1200 x 360).

Three visual languages, two modes each:
  A quantum-cyberpunk : navy HUD, cyan/violet glow, iso lattice, spectral strip
  B retro-terminal    : phosphor green terminal window, scanlines, monochrome
  C interstellar-lab  : engineering drawing sheet, ice line work, amber accents,
                        dimension lines + title block

Output: variants/<variant>/assets/hero-{dark,light}.svg
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pathlib import Path
from theme import theme, variants, TYPE, MONO
import components as C

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "variants"
W, H = 1200, 360

# Shared lattice parameters (all variants use the same 4x6 array)
LW = {"cx": 890, "cy": 150, "rows": 4, "cols": 6, "dx": 42, "dy": 22}
# Visual center of the isometric array (sx spans cx-3dx .. cx+5dx)
LVC_X = LW["cx"] + (LW["cols"] - LW["rows"]) / 2.0 * LW["dx"]   # 932
SELECTED = ((1, 2), (2, 4), (0, 5))


def lattice_sx(c, r):
    return LW["cx"] + (c - r) * LW["dx"]


def lattice_sy(c, r):
    return LW["cy"] + (c + r) * LW["dy"] * 0.5 - (LW["cols"] + LW["rows"] - 2) * LW["dy"] * 0.25


# ------------------------------------------------------------------ Variant A
def hero_a(t, mode):
    defs = C.glow_defs(("glowA", t["glow"], 0.15 if mode == "dark" else 0.10),
                       ("glowB", t["glow2"], 0.10 if mode == "dark" else 0.07))
    b = []
    b.append(C.grid_rect(16, 16, W - 32, H - 32, 40, t["grid"], opacity=0.5, sw=0.5))
    b.append(f'<circle cx="{LVC_X:.0f}" cy="{LW["cy"]+10}" r="250" fill="url(#glowA)"/>')
    b.append('<circle cx="150" cy="300" r="190" fill="url(#glowB)"/>')
    b.append(C.frame(16, 16, W - 32, H - 32, t))
    b.append(C.reg_marks(16, 16, W - 32, H - 32, t["muted"], length=12, opacity=0.75))
    # top-right footer label (clear of corner registration marks)
    b.append(C.txt(W - 52, 44, "QUANTUM MANY-BODY SYSTEMS // SPECTRAL METHODS",
                   9.5, t["muted"], anchor="end", ls="1.8"))
    # ---- left: researcher identity
    b.append(C.crosshair(52, 58, 5, t["cyan"], 0.9, 1.0))
    b.append(C.txt(70, 63, "RESEARCH INTERFACE / 001", 12, t["cyan"], ls="2.6", weight="bold"))
    b.append(f'<line x1="70" y1="78" x2="318" y2="78" stroke="{t["cyan"]}" stroke-width="1" opacity="0.55"/>')
    b.append(f'<rect x="316" y="76" width="4" height="4" fill="{t["cyan"]}" transform="rotate(45 318 78)"/>')
    b.append(C.txt(68, 142, "PRATIK OLI", 68, t["hero_name"], weight="bold", ls="1.5"))
    b.append(C.txt(70, 176, "PHYSICS / QUANTUM SYSTEMS", 14.5, t["cyan"], ls="3.4", weight="bold"))
    b.append(f'<line x1="70" y1="198" x2="500" y2="198" stroke="{t["border"]}" stroke-width="1"/>')
    b.append(C.txt(70, 224, "POSTBACCALAUREATE PHYSICS RESEARCHER", 13, t["hero_role"], ls="1.8"))
    b.append(C.txt(70, 246, "ST. OLAF COLLEGE", 12, t["muted"], ls="1.6"))
    # ---- right: quantum lattice (illustrative schematic)
    b.append(C.txt(LVC_X, 84, "t–J SPIN LATTICE · ILLUSTRATIVE SCHEMATIC",
                   9.5, t["muted"], anchor="middle", ls="1.4"))
    b.append(C.iso_lattice(LW["cx"], LW["cy"], LW["rows"], LW["cols"], t,
                           dx=LW["dx"], dy=LW["dy"], site_r=4.2, selected=SELECTED))
    # annotation: leader from selected site (2,4) into clear space below-right
    ax, ay = lattice_sx(4, 2), lattice_sy(4, 2)          # (974, 172)
    lx, ly = ax + 50, ay + 40                            # (1024, 212)
    b.append(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{lx:.1f}" y2="{ly:.1f}" '
             f'stroke="{t["muted"]}" stroke-width="0.8" opacity="0.9"/>')
    b.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="1.6" fill="{t["muted"]}"/>')
    b.append(C.txt(lx + 6, ly + 4, "SELECTED SITE", 9.5, t["muted"], ls="0.8"))
    # ---- bottom: spectral strip (illustrative Lorentzian sum)
    b.append('<g transform="translate(40, 264)">')
    b.append(C.spectral_strip(1120, 76, t, eps=(-2.4, -0.7, 0.8, 2.3),
                              weights=(0.85, 0.55, 0.7, 0.45), eta=0.28, wlim=4.0,
                              label="A(\u03c9) — ILLUSTRATIVE SPECTRAL SUM",
                              show_formula=True, pad=30, scale=0.88))
    b.append('</g>')
    return C.svg_doc(W, H, "".join(b), defs=defs, bg=t["bg"])


# ------------------------------------------------------------------ Variant B
def hero_b(t, mode):
    fx, fy, fw, fh = 24, 20, W - 48, 320          # terminal window frame
    b = []
    b.append(C.grid_rect(fx, fy, fw, fh, 48, t["grid"], opacity=0.55, sw=0.5))
    # double-line terminal border
    b.append(f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" fill="none" stroke="{t["border"]}" stroke-width="1.6"/>')
    b.append(f'<rect x="{fx+5}" y="{fy+5}" width="{fw-10}" height="{fh-10}" fill="none" stroke="{t["border2"]}" stroke-width="1"/>')
    # title bar
    b.append(f'<line x1="{fx}" y1="{fy+32}" x2="{fx+fw}" y2="{fy+32}" stroke="{t["border"]}" stroke-width="1.2"/>')
    for i in range(3):
        b.append(f'<circle cx="{fx+22+i*16}" cy="{fy+16}" r="3.4" fill="none" stroke="{t["muted"]}" stroke-width="1.1"/>')
    b.append(C.txt(fx + 76, fy + 20, "QUANTUM LAB · RESEARCH TERMINAL", 10, t["muted"], ls="2.2"))
    b.append(C.txt(fx + fw - 18, fy + 20, "SESSION 001", 10, t.get("amber", t["cyan"]), anchor="end", ls="2.2"))
    # ---- left: prompt + identity
    b.append(f'<text x="56" y="96" font-size="12.5" font-weight="bold" fill="{t["cyan"]}">pratik@quantum-lab:~$ '
             f'<tspan fill="{t["cyan_bright"]}">whoami</tspan></text>')
    b.append(f'<rect x="274" y="84" width="9" height="15" fill="{t["cyan"]}" opacity="0.9"/>')
    b.append(C.txt(54, 150, "PRATIK OLI", 52, t["hero_name"], weight="bold", ls="1.5"))
    b.append(C.txt(56, 184, "PHYSICS / QUANTUM SYSTEMS", 13.5, t["cyan_bright"], ls="3.2", weight="bold"))
    # column-defining rule with end ticks
    b.append(f'<line x1="56" y1="206" x2="540" y2="206" stroke="{t["border"]}" stroke-width="1"/>')
    b.append(f'<line x1="56" y1="202" x2="56" y2="210" stroke="{t["border"]}" stroke-width="1"/>')
    b.append(f'<line x1="540" y1="202" x2="540" y2="210" stroke="{t["border"]}" stroke-width="1"/>')
    b.append(C.txt(56, 232, "POSTBACCALAUREATE PHYSICS RESEARCHER", 12.5, t["hero_role"], ls="1.6"))
    b.append(C.txt(56, 252, "ST. OLAF COLLEGE", 11.5, t["muted"], ls="1.4"))
    # ---- right: monochrome lattice (heavier line work for legibility)
    b.append(C.txt(LVC_X, 84, "SPIN LATTICE — ILLUSTRATIVE", 9.5, t["muted"],
                   anchor="middle", ls="1.4"))
    b.append(C.iso_lattice(LW["cx"], LW["cy"], LW["rows"], LW["cols"], t,
                           dx=LW["dx"], dy=LW["dy"], site_r=5.0, sw=1.3,
                           selected=SELECTED,
                           sel_color=t.get("amber", t["cyan"]),
                           bond_color=t["muted"], bond_opacity=0.5,
                           site_color=t["cyan"]))
    # ---- bottom: green spectral trace
    b.append('<g transform="translate(56, 264)">')
    b.append(C.spectral_strip(1088, 68, t, eps=(-2.4, -0.7, 0.8, 2.3),
                              weights=(0.85, 0.55, 0.7, 0.45), eta=0.28, wlim=4.0,
                              label="A(\u03c9) — ILLUSTRATIVE", show_formula=True,
                              grid_color=t["grid"], pad=0, scale=0.88,
                              formula_size=12))
    b.append('</g>')
    b.append(C.scanlines(W, H, t, opacity=0.03))
    return C.svg_doc(W, H, "".join(b), bg=t["bg"])


# ------------------------------------------------------------------ Variant C
def hero_c(t, mode):
    fx, fy, fw, fh = 20, 18, W - 40, 324
    ice = t["cyan"]          # line work color (ice blue / dark navy ink)
    amber = t.get("amber", t["cyan"])
    b = []
    b.append(C.grid_rect(fx, fy, fw, fh, 30, t["grid"], opacity=0.5, sw=0.5))
    b.append(f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>')
    b.append(C.reg_marks(fx, fy, fw, fh, amber, length=12, opacity=0.8))
    # dash-dot center lines through the lattice visual center (symmetric)
    lcy = LW["cy"] - 2                      # lattice vertical visual center ~148
    b.append(f'<line x1="{LVC_X-190:.0f}" y1="{lcy}" x2="{LVC_X+190:.0f}" y2="{lcy}" '
             f'stroke="{ice}" stroke-width="0.8" stroke-dasharray="14 4 2 4" opacity="0.45"/>')
    b.append(f'<line x1="{LVC_X:.0f}" y1="84" x2="{LVC_X:.0f}" y2="198" '
             f'stroke="{ice}" stroke-width="0.8" stroke-dasharray="14 4 2 4" opacity="0.45"/>')
    # ---- left: identity (drawing label style, unified 56px column)
    b.append(f'<rect x="56" y="56" width="7" height="7" fill="{amber}"/>')
    b.append(C.txt(72, 64, "RESEARCH INTERFACE · SHEET 01", 11, amber, ls="2.4", weight="bold"))
    b.append(C.txt(56, 148, "PRATIK OLI", 60, t["hero_name"], weight="bold", ls="1.5"))
    b.append(C.txt(56, 180, "PHYSICS / QUANTUM SYSTEMS", 13.5, ice, ls="3.4", weight="bold"))
    b.append(f'<line x1="56" y1="196" x2="440" y2="196" stroke="{t["border"]}" stroke-width="1"/>')
    b.append(C.txt(56, 224, "POSTBACCALAUREATE PHYSICS RESEARCHER", 12.5, t["hero_role"], ls="1.6"))
    b.append(C.txt(56, 248, "ST. OLAF COLLEGE", 11.5, t["muted"], ls="1.4"))
    # ---- right: lattice as precise line drawing + dimension line
    b.append(C.txt(LVC_X, 76, "QUANTUM LATTICE — ENGINEERING SCHEMATIC", 9.5,
                   t["muted"], anchor="middle", ls="1.4"))
    b.append(C.iso_lattice(LW["cx"], LW["cy"] - 2, LW["rows"], LW["cols"], t,
                           dx=LW["dx"], dy=LW["dy"], site_r=4.0,
                           selected=SELECTED, sel_color=amber,
                           bond_color=ice, bond_opacity=0.55, sw=1.1,
                           site_color=ice))
    # extension lines from the extreme lattice sites down to the dimension line
    dim_y = 216
    x_left = lattice_sx(0, 3)          # 764  (leftmost site)
    x_right = lattice_sx(5, 0)         # 1100 (rightmost site)
    b.append(f'<line x1="{x_left}" y1="{lattice_sy(0,3)+6:.1f}" x2="{x_left}" y2="{dim_y+5}" stroke="{t["muted"]}" stroke-width="0.7" opacity="0.8"/>')
    b.append(f'<line x1="{x_right}" y1="{lattice_sy(5,0)+6:.1f}" x2="{x_right}" y2="{dim_y+5}" stroke="{t["muted"]}" stroke-width="0.7" opacity="0.8"/>')
    b.append(C.dim_line(x_left, x_right, dim_y, t,
                        "SCHEMATIC · 4 × 6 SITE ARRAY", color=t["muted"]))
    # ---- bottom-left: spectral trace with axis frame (aligned to 56 column)
    b.append('<g transform="translate(56, 264)">')
    b.append(C.spectral_strip(744, 74, t, eps=(-2.4, -0.7, 0.8, 2.3),
                              weights=(0.85, 0.55, 0.7, 0.45), eta=0.28, wlim=4.0,
                              label="A(\u03c9) — ILLUSTRATIVE SPECTRAL SUM",
                              show_formula=False, pad=0, scale=0.88))
    b.append('</g>')
    # ---- bottom-right: engineering title block (clear of corner marks)
    b.append(C.title_block(824, 262, 320, 70, t, [
        ("SHEET", "01 / QUANTUM INTERFACE"),
        ("TITLE", "PRATIK OLI — PHYSICS RESEARCH"),
        ("AFFILIATION", "ST. OLAF COLLEGE"),
        ("STATUS", "ILLUSTRATIVE SCHEMATIC"),
    ]))
    return C.svg_doc(W, H, "".join(b), bg=t["bg"])


GEN = {"quantum-cyberpunk": hero_a, "retro-terminal": hero_b, "interstellar-lab": hero_c}


def main():
    for v in variants():
        for mode in ("dark", "light"):
            t = theme(v, mode)
            svg = GEN[v](t, mode)
            d = OUT / v / "assets"
            d.mkdir(parents=True, exist_ok=True)
            p = d / f"hero-{mode}.svg"
            p.write_text(svg)
            print(f"wrote {p} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
