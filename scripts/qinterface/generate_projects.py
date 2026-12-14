#!/usr/bin/env python3
"""QUANTUM INTERFACE — section-03 project graphics.

  P01 where-the-poles-lie        : schematic spectral-peak/pole diagram + circuit
                                   (thesis repo has no numeric data -> labelled SCHEMATIC)
  P02 KuboExact                  : REAL sigma(omega) recomputed by importing the
                                   repository's own physics code, + real H sparsity view
  P03 hubbard-analytic-continuation : real validation figure (PDF -> restyled SVG ink
                                   remap), transfer schematic, real validation readouts

Output: variants/<variant>/assets/projects/p0{1,2,3}-{dark,light}.svg
"""
import sys, os, re, json, math, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from pathlib import Path
from theme import theme, variants, TYPE
import components as C
from generate_diagrams import CHROME

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "variants"
KUBO_DIR = ROOT / "repos" / "KuboExact"
HAC = ROOT / "repos" / "hubbard-analytic-continuation"

PW = 1200
H1, H2, H3 = 340, 320, 340          # panel heights (P01, P02, P03)

TS = [0.15, 0.30, 0.60, 1.00]       # T/t values used by the repository's main()


# ---------------------------------------------------------------- curve colors
# redundant per-series dash encoding: curves stay separable when hue or
# luminance alone is weak (monochrome themes, flat plateau regions)
SERIES_DASH = [None, "10 4", "7 3.5 1.8 3.5", "1.8 3.4"]


def curve_colors(t):
    """4 distinguishable series colors per variant (dark and light aware)."""
    v = t.get("accent", "cyan")
    if v == "phosphor":
        # B: green-only palette -> luminance ramp; amber stays reserved for
        # the disclaimer row. Light mode: four distinct dark greens.
        return [t["text"], t["text2"], t["cyan"], t["muted"]]
    if v == "amber":
        # C: white / amber / ice / steel
        return [t["text"], t.get("amber", t["cyan"]), t["cyan_bright"], t["muted"]]
    # quantum-cyberpunk / A: cyan / violet / green / steel
    return [t["cyan_bright"], t["violet"], t["green"], t["muted"]]


# ---------------------------------------------------------------- P02 real data
_KUBO = {}


def kubo_recompute():
    """Import the repository's physics code and recompute sigma(omega). Real data."""
    if _KUBO:
        return _KUBO
    sys.path.insert(0, str(KUBO_DIR))
    import KuboExact as K
    t, J = 1.0, 0.4
    st, Jop, E, V = K.solve(8, 4, 3, t=t, J=J)
    bw_ref = float(E[-1] - E[0])
    wmax = bw_ref + 2.0
    st2, w, sig = K.sigmas_for_Ts(8, 4, 3, t=t, J=J, Ts=TS, wmax=wmax, nw=1400, eta=0.08)
    basis, idx = K.make_basis(8, 4, 3)
    H = K.H_tJ(8, basis, idx, t=t, J=J)
    rows, cols = H.nonzero()
    _KUBO.update(dict(w=w, sig=sig, wmax=wmax, dim=len(st), rows=rows, cols=cols))
    return _KUBO


def sigma_plot(w, h, t, data):
    """Axes-styled plot of the real sigma(omega) curves (4 temperatures)."""
    wgrid, sig = data["w"], data["sig"]
    x0, y0, x1, y1 = 46, h - 30, w - 12, 34          # plot frame
    wmax = float(wgrid[-1])
    # round-number y ceiling + tick step (data-driven: 0.42 -> ceiling 0.50, step 0.10)
    smax_raw = float(sig.max())
    step_y = 10 ** math.floor(math.log10(smax_raw)) / 2
    while smax_raw / step_y > 4.2:
        step_y *= 2
    smax = math.ceil(smax_raw * 1.12 / step_y) * step_y
    cols = curve_colors(t)

    def X(om): return x0 + (x1 - x0) * om / wmax
    def Y(s): return y0 - (y0 - y1) * s / smax   # peaks point UP

    b = []
    # grid + x ticks
    step = 2.0 if wmax > 6 else 1.0
    om = step
    while om < wmax:
        b.append(f'<line x1="{X(om):.1f}" y1="{y1}" x2="{X(om):.1f}" y2="{y0}" stroke="{t["grid"]}" stroke-width="0.7"/>')
        b.append(f'<line x1="{X(om):.1f}" y1="{y0}" x2="{X(om):.1f}" y2="{y0+4}" stroke="{t["muted"]}" stroke-width="0.9"/>')
        b.append(C.txt(X(om), y0 + 16, f"{om:.0f}", 9, t["muted"], anchor="middle"))
        om += step
    # y ticks (round step values)
    yfmt = (lambda v: f"{v:.3f}") if smax < 0.12 else ((lambda v: f"{v:.2f}") if smax < 1.2 else (lambda v: f"{v:.1f}"))
    val = step_y
    while val < smax - 1e-9:
        b.append(f'<line x1="{x0}" y1="{Y(val):.1f}" x2="{x1}" y2="{Y(val):.1f}" stroke="{t["grid"]}" stroke-width="0.7"/>')
        b.append(C.txt(x0 - 6, Y(val) + 3, yfmt(val), 9, t["muted"], anchor="end"))
        val += step_y
    # axes + top/right frame (bounded instrument look)
    b.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{t["muted"]}" stroke-width="1"/>')
    b.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{t["muted"]}" stroke-width="1"/>')
    b.append(f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{t["border"]}" stroke-width="0.9"/>')
    b.append(f'<line x1="{x1}" y1="{y1}" x2="{x1}" y2="{y0}" stroke="{t["border"]}" stroke-width="0.9"/>')
    # curves (subsampled)
    idx = np.arange(0, len(wgrid), 4)
    for i in range(sig.shape[0]):
        pts = " ".join(f"{X(wgrid[j]):.1f},{Y(sig[i][j]):.1f}" for j in idx)
        dashattr = f' stroke-dasharray="{SERIES_DASH[i]}"' if SERIES_DASH[i] else ""
        b.append(f'<polyline points="{pts}" fill="none" stroke="{cols[i]}" stroke-width="1.9" stroke-linejoin="round"{dashattr}/>')
    # axis labels
    b.append(C.txt(x1, y0 + 16, "\u03c9 / t", 9.5, t["text2"], anchor="end"))
    b.append(C.txt(x0 + 6, y1 + 13, "\u03c3(\u03c9)", 9.5, t["text2"]))
    # legend (top, horizontal)
    lx = x0 + 8
    for i, T in enumerate(TS):
        dashattr = f' stroke-dasharray="{SERIES_DASH[i]}"' if SERIES_DASH[i] else ""
        b.append(f'<line x1="{lx}" y1="16" x2="{lx+16}" y2="16" stroke="{cols[i]}" stroke-width="2"{dashattr}/>')
        b.append(C.txt(lx + 21, 19.5, f"T/t = {T:.2f}", 9, t["text2"]))
        lx += 96
    return "".join(b)


def sparsity_plot(w, h, t, data):
    """Block-sparsity view of the real Hamiltonian (20x20 basis blocks)."""
    dim, B = data["dim"], 20
    nb = dim // B
    pat = np.zeros((nb, nb), dtype=bool)
    pat[data["rows"] // B, data["cols"] // B] = True
    x0, y0 = 6, 6
    cw, ch = (w - 12) / nb, (h - 30) / nb
    b = []
    diag = np.arange(nb)
    for r in range(nb):
        for c in range(nb):
            if not pat[r, c]:
                continue
            fill = t["cyan_bright"] if r == c else t["cyan"]
            op = "0.9" if r == c else "0.5"
            b.append(f'<rect x="{x0+c*cw:.2f}" y="{y0+r*ch:.2f}" width="{cw:.2f}" height="{ch:.2f}" fill="{fill}" opacity="{op}"/>')
    _ = diag
    b.append(f'<rect x="{x0}" y="{y0}" width="{w-12}" height="{h-30}" fill="none" stroke="{t["border"]}" stroke-width="0.9"/>')
    b.append(C.txt(w / 2, h - 8, f"H sparsity \u00b7 dim {dim} \u00b7 {B}\u00d7{B} blocks", 9, t["muted"], anchor="middle"))
    return "".join(b)


# ---------------------------------------------------------------- P01 schematic
def schematic_spectrum(w, h, t):
    """Labelled illustrative spectral function with pole markers (no data claims)."""
    x0, y0, x1, y1 = 40, h - 34, w - 14, 26
    oms = np.linspace(-3, 3, 600)
    eps = [-1.8, -0.6, 0.5, 1.7]
    wts = [0.9, 0.55, 0.75, 0.45]
    eta = 0.14
    A = sum(wt * eta / np.pi / ((oms - e) ** 2 + eta ** 2) for e, wt in zip(eps, wts))
    Am = A.max() * 1.15

    def X(om): return x0 + (x1 - x0) * (om + 3) / 6
    def Y(a): return y0 - (y0 - y1) * a / Am   # Lorentzian peaks point UP

    b = []
    for om in range(-2, 3):
        b.append(f'<line x1="{X(om):.1f}" y1="{y1}" x2="{X(om):.1f}" y2="{y0}" stroke="{t["grid"]}" stroke-width="0.7"/>')
        b.append(C.txt(X(om), y0 + 15, f"{om}", 9, t["muted"], anchor="middle"))
    b.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{t["muted"]}" stroke-width="1"/>')
    b.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{t["muted"]}" stroke-width="1"/>')
    # curve + soft fill
    pts = " ".join(f"{X(o):.1f},{Y(a):.1f}" for o, a in zip(oms, A))
    b.append(f'<polygon points="{X(-3):.1f},{y0:.1f} {pts} {X(3):.1f},{y0:.1f}" fill="{t["cyan"]}" opacity="0.07"/>')
    b.append(f'<polyline points="{pts}" fill="none" stroke="{t["cyan"]}" stroke-width="1.6" stroke-linejoin="round"/>')
    # poles
    for e in eps:
        b.append(f'<line x1="{X(e):.1f}" y1="{y0}" x2="{X(e):.1f}" y2="{y1}" stroke="{t["violet"]}" stroke-width="0.8" stroke-dasharray="3 3" opacity="0.55"/>')
        b.append(f'<circle cx="{X(e):.1f}" cy="{y0}" r="3" fill="{t["violet"]}"/>')
    b.append(C.txt(x1, y0 + 15, "\u03c9", 9.5, t["text2"], anchor="end"))
    b.append(C.txt(x0 + 4, y1 + 12, "arb. units", 8.5, t["muted"]))
    b.append(C.txt(x0, 14, "A(\u03c9) = \u03a3\u1d62 w\u1d62\u03b7 / [\u03c0((\u03c9\u2212\u03b5\u1d62)\u00b2 + \u03b7\u00b2)]", 11, t["text2"]))
    b.append(C.txt(x1 - 2, 14, "poles \u2192 spectral peaks", 8.5, t["violet"], anchor="end"))
    return "".join(b)


# ---------------------------------------------------------------- P03 pieces
def restyled_figure(pdf: Path, target_w: float, t: dict, x: float, y: float):
    """Convert a real repository PDF figure and remap its ink to the theme palette.

    Curves/axes are preserved exactly; only colors change. Glyph ids are namespaced
    so the fragment can nest inside the panel SVG safely. Returns (fragment, height).
    """
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "fig.svg"
        subprocess.run(["pdftocairo", "-svg", str(pdf), str(out)], check=True, capture_output=True)
        raw = out.read_text()
    m = re.search(r"<svg[^>]*>", raw)
    assert m, f"no root <svg> in {pdf}"
    head = m.group(0)
    inner = raw[m.end(): raw.rfind("</svg>")]
    vb = re.search(r'viewBox="([\d.\s-]+)"', head)
    if vb:
        vw, vh = float(vb.group(1).split()[2]), float(vb.group(1).split()[3])
    else:
        wm = re.search(r'width="([\d.]+)', head)
        hm = re.search(r'height="([\d.]+)', head)
        assert wm and hm, f"no viewBox/size in {pdf}"
        vw = float(wm.group(1))
        vh = float(hm.group(1))
    scale = target_w / vw
    target_h = vh * scale

    mpl = {"C0": (31, 119, 180), "C1": (255, 127, 14), "C2": (44, 160, 44), "C3": (214, 39, 40)}
    cols = curve_colors(t)
    colmap = {"C0": cols[0], "C1": cols[1], "C2": cols[2], "C3": cols[3]}

    def _lum(hexstr):
        h = hexstr.lstrip("#")
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        return 0.299 * r + 0.587 * g + 0.114 * b

    dark_bg = _lum(t["bg"]) < 128

    def snap(r, g, b):
        for name, (mr, mg, mb) in mpl.items():
            if abs(r - mr) <= 5 and abs(g - mg) <= 5 and abs(b - mb) <= 5:
                return name
        if r < 10 and g < 10 and b < 10:
            return "K"
        if r > 245 and g > 245 and b > 245:
            return "W"
        if dark_bg and (0.299 * r + 0.587 * g + 0.114 * b) < 115:
            return "K"
        return None

    def sub_attr(mo):
        attr, rs, gs, bs = mo.group(1), float(mo.group(2)), float(mo.group(3)), float(mo.group(4))
        r, g, b = round(rs * 2.55), round(gs * 2.55), round(bs * 2.55)
        name = snap(r, g, b)
        if name is None:
            return mo.group(0)
        if name == "K":
            return f'{attr}="{t["text"] if attr == "fill" else t["muted"]}"'
        if name == "W":
            return f'{attr}="{t["panel2"]}"'
        return f'{attr}="{colmap[name]}"'

    inner = re.sub(r'(fill|stroke)="rgb\(\s*([\d.]+)%\s*,\s*([\d.]+)%\s*,\s*([\d.]+)%\s*\)"', sub_attr, inner)
    # namespace ids/refs (hrefs first, then ids, to avoid double-prefixing)
    inner = re.sub(r'(xlink:href|href)="(#)([^"]+)"', r'\1="\2fx-\3"', inner)
    inner = re.sub(r'id="([^"]+)"', r'id="fx-\1"', inner)
    viewBox = vb.group(1) if vb else f"0 0 {vw} {vh}"
    return (f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<svg width="{target_w:.1f}" height="{target_h:.1f}" viewBox="{viewBox}">'
            f'{inner}</svg></g>'), target_h


def transfer_schematic(w, h, t):
    """i\u03c9 \u2192 \u03c9 transformation diagram (illustrative, not data)."""
    cols = curve_colors(t)
    b = []
    bw_, bh = 74, 54
    yb = 46
    boxes = [(8, "G(\u03c4)", "imaginary time"), (w / 2 - bw_ / 2, "ML MAP", "physics-informed"), (w - 8 - bw_, "A(\u03c9)", "real frequency")]
    for i, (bx, lab, sub) in enumerate(boxes):
        stroke = t["violet"] if i == 1 else t["border2"]
        b.append(f'<rect x="{bx}" y="{yb}" width="{bw_}" height="{bh}" fill="{t["bg2"]}" stroke="{stroke}" stroke-width="1.1" rx="3"/>')
        b.append(C.txt(bx + bw_ / 2, yb + 17, lab, 10.5, t["text"], anchor="middle", weight="bold"))
        b.append(C.txt(bx + bw_ / 2, yb + bh + 12, sub, 7.8, t["muted"], anchor="middle"))
        # mini curve inside outer boxes
        if i == 0:
            xs = np.linspace(0, 1, 40)
            ys = np.exp(-3 * xs)
            p = " ".join(f"{bx+8+xs[k]*(bw_-16):.1f},{yb+bh-8-ys[k]*(bh-32):.1f}" for k in range(40))
            b.append(f'<polyline points="{p}" fill="none" stroke="{cols[0]}" stroke-width="1.2"/>')
        if i == 2:
            xs = np.linspace(-2.2, 2.2, 60)
            ys = 0.28 / ((xs - 0.3) ** 2 + 0.16)
            ys /= ys.max()
            p = " ".join(f"{bx+8+(k/59)*(bw_-16):.1f},{yb+bh-8-ys[k]*(bh-32):.1f}" for k in range(60))
            b.append(f'<polyline points="{p}" fill="none" stroke="{cols[1]}" stroke-width="1.2"/>')
    # arrows
    for ax0, ax1 in ((8 + bw_ + 4, w / 2 - bw_ / 2 - 4), (w / 2 + bw_ / 2 + 4, w - 8 - bw_ - 4)):
        b.append(f'<line x1="{ax0}" y1="{yb+bh/2}" x2="{ax1}" y2="{yb+bh/2}" stroke="{t["cyan"]}" stroke-width="1.2"/>')
        b.append(f'<polygon points="{ax1},{yb+bh/2} {ax1-6},{yb+bh/2-3.4} {ax1-6},{yb+bh/2+3.4}" fill="{t["cyan"]}"/>')
    b.append(C.txt(w / 2, yb - 12, "trained on exact-diagonalization data", 8.5, t["muted"], anchor="middle"))
    b.append(C.txt(w / 2, h - 10, "TRANSFORMATION SCHEMATIC \u00b7 ILLUSTRATIVE", 8.5, t["muted"], anchor="middle"))
    return "".join(b)


def readouts_panel(w, h, t):
    """Real validation numbers, read live from the repository JSON files."""
    dv = json.loads((HAC / "results" / "validation" / "dataset_validation.json").read_text())
    ed = json.loads((HAC / "results" / "validation" / "ed_validation.json").read_text())
    sp = dv["observation_split_counts"]
    rows = [
        ("spectra in dataset", f'{dv["n_spectra"]}'),
        ("observations", f'{dv["n_observations"]:,}'),
        ("train / val / test", f'{sp["train"]:,} \u00b7 {sp["validation"]:,} \u00b7 {sp["test"]:,}'),
        ("spectral integral (min\u2013max)", f'{dv["spectral_integral_min"]:.5f} \u2013 {dv["spectral_integral_max"]:.5f}'),
        ("ED sum-rule error", f'\u2264 {sci(ed["free_dispersion_max_sum_rule_error"])}'),
        ("U=4 endpoint error", f'\u2264 {sci(ed["U4_max_endpoint_error"])}'),
    ]
    b = []
    b.append(C.txt(0, 16, "VALIDATION \u00b7 PUBLIC RESULTS", 10, t["cyan"], ls="1.4", weight="bold"))
    b.append(f'<line x1="0" y1="24" x2="{w}" y2="24" stroke="{t["border"]}" stroke-width="1"/>')
    y = 44
    for lab, val in rows:
        b.append(C.txt(0, y, lab, 9.5, t["muted"]))
        b.append(C.txt(w, y, val, 10.5, t["text"], anchor="end", weight="bold"))
        b.append(f'<line x1="0" y1="{y+7}" x2="{w}" y2="{y+7}" stroke="{t["border2"]}" stroke-width="0.6" opacity="0.6"/>')
        y += 24
    b.append(C.txt(0, h - 4, "source: results/validation/*.json (this repository)", 8, t["muted"]))
    return "".join(b)


# ---------------------------------------------------------------- panel assembly
def _accent(t):
    return t.get("amber") if t.get("accent") == "amber" else t["cyan"]


def title_row(b, t, num, title, sub, right_tag):
    accent = _accent(t)
    b.append(C.txt(40, 44, f"{num}  {title}", 18, t["text"], weight="bold", ls="1.2"))
    b.append(C.txt(1160, 42, right_tag, 8.8, t["muted"], anchor="end", ls="0.8"))
    b.append(C.txt(40, 64, sub, 10, accent, ls="1.8", weight="bold"))
    b.append(f'<line x1="40" y1="76" x2="1160" y2="76" stroke="{t["border"]}" stroke-width="1"/>')
    b.append(f'<rect x="40" y="74.6" width="34" height="2.8" fill="{accent}"/>')


def methods_row(b, t, y, left, right):
    b.append(C.txt(40, y, left, 8.8, t["text2"], ls="0.8"))
    b.append(C.txt(1160, y, right, 8.8, t.get("amber", t["muted"]), anchor="end", ls="0.8"))


_SUP = str.maketrans("0123456789-", "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207b")


def sci(x):
    mant, exp = f"{x:.2e}".split("e")
    return f"{mant}\u00d710{exp.translate(_SUP)}"


def p01(v, t):
    b = CHROME[v](16, 8, PW - 32, H1 - 16, t)
    title_row(b, t, "01", "WHERE THE POLES LIE", "VARIATIONAL QUANTUM ALGORITHMS \u00b7 SPECTRAL FUNCTIONS",
              "UNDERGRADUATE THESIS \u00b7 REED COLLEGE, 2026")
    b.append(f'<g transform="translate(52,92)">{schematic_spectrum(600, 190, t)}</g>')
    b.append(f'<g transform="translate(688,96)">{C.circuit(456, 120, t, label="SSVQE-STYLE ANSATZ \u00b7 ILLUSTRATIVE")}</g>')
    b.append(f'<rect x="688" y="228" width="456" height="54" fill="{t["bg2"]}" stroke="{t["border2"]}" stroke-width="0.8"/>')
    b.append(C.txt(700, 250, "Green's-function spectral peaks from variational", 9.5, t["text2"]))
    b.append(C.txt(700, 266, "circuit evaluations \u2014 exact-diagonalization baselines.", 9.5, t["text2"]))
    methods_row(b, t, 316, "EXACT DIAGONALIZATION \u00b7 GREEN'S FUNCTIONS \u00b7 VQE / SSVQE \u00b7 PENNYLANE",
                "SCHEMATIC \u2014 ILLUSTRATIVE GRAPHIC, NOT SIMULATION DATA")
    return C.svg_doc(PW, H1, "".join(b), bg=t["bg"])


def p02(v, t):
    data = kubo_recompute()
    b = CHROME[v](16, 8, PW - 32, H2 - 16, t)
    title_row(b, t, "02", "KuboExact", "EXACT DIAGONALIZATION \u00b7 QUANTUM TRANSPORT",
              "PUBLIC REPOSITORY \u00b7 PYTHON \u00b7 NUMPY / SCIPY")
    b.append(f'<g transform="translate(44,86)">{sigma_plot(660, 186, t, data)}</g>')
    b.append(f'<rect x="742" y="86" width="402" height="186" fill="{t["bg2"]}" stroke="{t["border2"]}" stroke-width="0.8"/>')
    b.append(f'<g transform="translate(823,92)">{sparsity_plot(240, 150, t, data)}</g>')
    b.append(C.txt(943, 262, "sparse Hamiltonian, charge-current operator Lehmann sum", 8.5, t["muted"], anchor="middle"))
    methods_row(b, t, 296, "8-SITE t\u2013J \u00b7 t = 1, J = 0.4 \u00b7 1 HOLE \u00b7 SECTOR (N\u2191=4, N\u2193=3) \u00b7 LEHMANN SUM \u00b7 \u03b7 = 0.08",
                "REAL DATA \u2014 \u03c3(\u03c9) RECOMPUTED WITH THE REPOSITORY'S PHYSICS CODE")
    return C.svg_doc(PW, H2, "".join(b), bg=t["bg"])


def p03(v, t):
    b = CHROME[v](16, 8, PW - 32, H3 - 16, t)
    title_row(b, t, "03", "HUBBARD ANALYTIC CONTINUATION", "MACHINE LEARNING \u00b7 GREEN'S FUNCTIONS",
              "PUBLIC REPOSITORY \u00b7 PYTHON \u00b7 PYTORCH")
    pdf = HAC / "figures" / "validation" / "interacting_spectra_U4.pdf"
    frag, fh = restyled_figure(pdf, 252, t, 44, 88)
    b.append(frag)
    b.append(C.txt(44 + 126, 88 + fh + 14, "interacting spectra, U=4 \u00b7 repository validation figure", 8.3, t["muted"], anchor="middle"))
    b.append(f'<g transform="translate(330,96)">{transfer_schematic(330, 180, t)}</g>')
    b.append(f'<g transform="translate(700,96)">{readouts_panel(444, 186, t)}</g>')
    methods_row(b, t, 316, "EXACT DIAGONALIZATION (L=6) \u00b7 PYTORCH \u00b7 CUDA TRAINING \u00b7 PHYSICS-INFORMED MODELS",
                "REAL FIGURES \u2014 REPOSITORY VALIDATION PLOTS, RE-STYLED")
    return C.svg_doc(PW, H3, "".join(b), bg=t["bg"])


BUILDERS = {"p01": p01, "p02": p02, "p03": p03}


def main():
    kubo_recompute()
    print("kubo recompute cached:", {k: (np.shape(v) if hasattr(v, "shape") else v) for k, v in _KUBO.items() if k != "rows" and k != "cols"})
    for v in variants():
        for mode in ("dark", "light"):
            t = theme(v, mode)
            d = OUT / v / "assets" / "projects"
            d.mkdir(parents=True, exist_ok=True)
            for name, fn in BUILDERS.items():
                (d / f"{name}-{mode}.svg").write_text(fn(v, t))
            print(f"wrote {d} ({mode})")


if __name__ == "__main__":
    main()
