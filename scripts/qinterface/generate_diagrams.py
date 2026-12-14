#!/usr/bin/env python3
"""QUANTUM INTERFACE — section diagrams.

  focus-1..4 : research-focus panels (illustration + title + one-line summary)
  terminal   : section-01 researcher information panel (whoami)
  timeline   : section-05 academic record
  toolkit    : section-04 capability directory

Output: variants/<variant>/assets/diagrams/<name>-{dark,light}.svg
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pathlib import Path
from theme import theme, variants, TYPE
import components as C

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "variants"

PW, PH = 1200, 170          # focus panel
TW, TH = 1200, 128          # timeline
KW, KH = 1200, 216          # toolkit
TERM_W, TERM_H = 560, 240   # terminal panel


# ---------------------------------------------------------------- chrome
def chrome_a(x, y, w, h, t):
    """Chamfered HUD panel + corner crosshair."""
    b = [C.panel(x, y, w, h, t, fill=t["panel"], ch=(10, 10, 10, 10))]
    b.append(C.crosshair(x + w - 16, y + 16, 4, t["muted"], 0.45, 0.9))
    return b


def chrome_b(x, y, w, h, t):
    """Terminal window chrome: double border + top strip."""
    b = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.4"/>',
         f'<rect x="{x+4}" y="{y+4}" width="{w-8}" height="{h-8}" fill="none" stroke="{t["border2"]}" stroke-width="0.9"/>']
    return b


def chrome_c(x, y, w, h, t):
    """Engineering frame: thin border + amber corner ticks."""
    amber = t.get("amber", t["cyan"])
    b = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="0.9"/>']
    tl, ln = 8, 9
    for (cx, cy, sx, sy) in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        b.append(f'<line x1="{cx}" y1="{cy}" x2="{cx+sx*ln}" y2="{cy}" stroke="{amber}" stroke-width="1.2"/>')
        b.append(f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy+sy*ln}" stroke="{amber}" stroke-width="1.2"/>')
    _ = tl
    return b


CHROME = {"quantum-cyberpunk": chrome_a, "retro-terminal": chrome_b, "interstellar-lab": chrome_c}


# ---------------------------------------------------------------- focus panels
FOCUS = [
    ("F.01", "QUANTUM COMPUTING", "right", "circuit",
     "Variational quantum algorithms for spectral properties of correlated lattice models.",
     "SSVQE-style ans\u00e4tze \u00b7 PennyLane circuit simulation \u00b7 exact-diagonalization baselines."),
    ("F.02", "QUANTUM MANY-BODY PHYSICS", "left", "spin",
     "Exact diagonalization of t\u2013J and Hubbard chains \u2014 Green's functions, sum rules,",
     "and spectral properties of strongly correlated lattice systems."),
    ("F.03", "CONDENSED MATTER PHYSICS", "right", "lattice",
     "Charge and optical response of correlated lattice models \u2014 Kubo-formula",
     "conductivity computed from exact many-body spectra."),
    ("F.04", "SCIENTIFIC COMPUTING", "left", "mesh",
     "Reproducible numerical pipelines \u2014 sparse Hamiltonians, Lehmann sums,",
     "GPU-accelerated PyTorch training, validated end to end."),
]


def focus_illustration(kind, w, h, t):
    if kind == "circuit":
        return C.circuit(w, h, t, label="SSVQE-STYLE ANSATZ \u00b7 ILLUSTRATIVE")
    if kind == "spin":
        return C.spin_chain(w, h, t, n=6)
    if kind == "lattice":
        return C.lattice_patch(w, h, t, rows=3, cols=4)
    return C.mesh_vis(w, h, t)


def focus_panel(v, t, idx):
    tag, title, side, kind, l1, l2 = FOCUS[idx]
    b = CHROME[v](16, 8, PW - 32, PH - 16, t)
    # illustration zone (fixed 430x130 box)
    iz_x = PW - 16 - 24 - 430 if side == "right" else 16 + 24
    iz_y = 8 + (PH - 16 - 130) / 2
    b.append(f'<g transform="translate({iz_x:.0f},{iz_y:.0f})">')
    b.append(f'<rect x="0" y="0" width="430" height="130" fill="{t["bg2"]}" stroke="{t["border2"]}" stroke-width="0.8"/>')
    b.append(focus_illustration(kind, 430, 130, t))
    b.append('</g>')
    # text zone
    tx = 16 + 34 if side == "right" else iz_x + 430 + 40
    accent = t["cyan"] if t.get("accent") == "cyan" else t.get("amber", t["cyan"])
    b.append(C.txt(tx, 52, tag, 10.5, accent, ls="1.8", weight="bold"))
    b.append(f'<line x1="{tx}" y1="60" x2="{tx+42}" y2="60" stroke="{accent}" stroke-width="1.4" opacity="0.8"/>')
    b.append(C.txt(tx, 92, title, 17, t["text"], weight="bold", ls="1.4"))
    b.append(C.txt(tx, 118, l1, 12, t["text2"]))
    b.append(C.txt(tx, 137, l2, 12, t["text2"]))
    return C.svg_doc(PW, PH, "".join(b), bg=t["bg"])


# ---------------------------------------------------------------- terminal panel
def terminal_panel(v, t):
    lines = [
        ("name", "Pratik Oli"),
        ("position", "Postbaccalaureate Physics Researcher"),
        ("affiliation", "St. Olaf College"),
        "",
        ("degree", "B.A. Physics \u00b7 Reed College, 2026"),
        ("focus", "Quantum many-body systems \u00b7 spectral methods"),
        ("thesis", "Where the Poles Lie \u2014 VQE for spectral functions"),
    ]
    body = C.terminal_block(TERM_W, TERM_H, t, prompt="pratik@quantum:~$", cmd="whoami",
                            lines=lines, title="SESSION \u00b7 RESEARCHER", cursor=True)
    return C.svg_doc(TERM_W, TERM_H, body, bg=t["bg"])


# ---------------------------------------------------------------- timeline
def timeline_panel(v, t):
    entries = [
        ("2022 \u2014 2026", "Reed College", "B.A. Physics \u00b7 undergraduate thesis"),
        ("2026 \u2014 PRESENT", "St. Olaf College", "postbaccalaureate physics research"),
    ]
    b = CHROME[v](16, 8, TW - 32, TH - 16, t)
    b.append('<g transform="translate(0,4)">')
    b.append(C.timeline(TW, TH - 8, t, entries))
    b.append('</g>')
    return C.svg_doc(TW, TH, "".join(b), bg=t["bg"])


# ---------------------------------------------------------------- toolkit
TOOLKIT = [
    ("SCIENTIFIC COMPUTING", ["Python", "NumPy", "SciPy", "Matplotlib"]),
    ("QUANTUM COMPUTING", ["PennyLane", "VQE / SSVQE", "Circuit simulation"]),
    ("HIGH-PERFORMANCE", ["PyTorch", "CUDA GPU training", "Sparse spectra"]),
    ("MACHINE LEARNING", ["Physics-informed models", "Ill-posed inversion", "Analytic continuation"]),
    ("SOFTWARE & QA", ["LaTeX", "Git", "pytest suites"]),
]


def toolkit_panel(v, t):
    b = CHROME[v](16, 8, KW - 32, KH - 16, t)
    accent = t["cyan"] if t.get("accent") == "cyan" else t.get("amber", t["cyan"])
    b.append(C.txt(40, 40, "CAPABILITY DIRECTORY", 11, accent, ls="2.2", weight="bold"))
    b.append(C.txt(40, 58, "VERIFIED AGAINST PUBLIC WORK \u00b7 NO UNVERIFIED TOOLS LISTED", 9, t["text2"], ls="1.4"))
    b.append(f'<line x1="40" y1="70" x2="{KW-40}" y2="70" stroke="{t["border"]}" stroke-width="1"/>')
    col_w = (KW - 80) / 5
    for i, (cat, items) in enumerate(TOOLKIT):
        cx = 40 + i * col_w
        if i > 0:
            b.append(f'<line x1="{cx-14:.0f}" y1="84" x2="{cx-14:.0f}" y2="{KH-30}" stroke="{t["border2"]}" stroke-width="0.8"/>')
        b.append(C.txt(cx, 96, cat, 10, t["text"], ls="1.2", weight="bold"))
        b.append(f'<line x1="{cx}" y1="104" x2="{cx+col_w-34:.0f}" y2="104" stroke="{accent}" stroke-width="1" opacity="0.5"/>')
        ly = 126
        for it in items:
            b.append(C.txt(cx, ly, "\u203a " + it, 11, t["text2"]))
            ly += 21
    return C.svg_doc(KW, KH, "".join(b), bg=t["bg"])


def main():
    for v in variants():
        for mode in ("dark", "light"):
            t = theme(v, mode)
            d = OUT / v / "assets" / "diagrams"
            d.mkdir(parents=True, exist_ok=True)
            for i in range(4):
                (d / f"focus-{i+1}-{mode}.svg").write_text(focus_panel(v, t, i))
            (d / f"terminal-{mode}.svg").write_text(terminal_panel(v, t))
            (d / f"timeline-{mode}.svg").write_text(timeline_panel(v, t))
            (d / f"toolkit-{mode}.svg").write_text(toolkit_panel(v, t))
            print(f"wrote {d} ({mode})")


if __name__ == "__main__":
    main()
