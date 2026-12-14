"""QUANTUM INTERFACE — shared SVG component library.

Every graphic in the profile is produced by these code-generated primitives so
the three variants stay internally consistent and fully reproducible.
Functions return SVG fragment strings; svg_doc() wraps them into documents.
Styling is attribute-based (no <style>, no scripts) for maximum renderer
compatibility (GitHub camo, rsvg-convert, browsers).
"""
from __future__ import annotations
import math
import numpy as np
from theme import MONO, SANS, TYPE


# ----------------------------------------------------------------- helpers
def esc(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


def svg_doc(w: int, h: int, body: str, defs: str = "", bg: str | None = None,
            font: str = MONO) -> str:
    bgrect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" font-family=\'{font}\'>'
            f'<defs>{defs}</defs>{bgrect}{body}</svg>')


def txt(x, y, s, size, fill, anchor="start", weight="normal", ls=None,
        font=None, opacity=1.0, dy=None) -> str:
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    w = f' font-weight="{weight}"' if weight != "normal" else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    f = f' font-family=\'{font}\'' if font else ""
    o = f' opacity="{opacity}"' if opacity != 1.0 else ""
    d = f' dy="{dy}"' if dy else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{a}{w}{l}{f}{o}{d}>{esc(s)}</text>'


def _sub(x, y, base, sub, size, fill, anchor="start"):
    """Text with a subscript span (baseline-shift)."""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{a}>'
            f'{esc(base)}<tspan font-size="{size*0.72}" dy="{size*0.22:.1f}">{esc(sub)}</tspan></text>')


# ----------------------------------------------------------------- panels
def chamfer_path(x, y, w, h, ch=(10, 10, 10, 10)) -> str:
    tl, tr, br, bl = ch
    return (f"M {x+tl} {y} L {x+w-tr} {y} L {x+w} {y+tr} L {x+w} {y+h-br} "
            f"L {x+w-br} {y+h} L {x+bl} {y+h} L {x} {y+h-bl} L {x} {y+tl} Z")


def panel(x, y, w, h, t, fill=None, stroke=None, ch=(10, 10, 10, 10),
          sw=1.0, opacity=1.0) -> str:
    fill = fill or t["panel"]
    stroke = stroke or t["border"]
    return (f'<path d="{chamfer_path(x, y, w, h, ch)}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}"/>')


def panel_header(x, y, w, label, t, color=None, size=11, h=26) -> str:
    """Header strip on top of a panel: small caps label + accent tick."""
    color = color or t["cyan"]
    out = [f'<line x1="{x}" y1="{y+h}" x2="{x+w}" y2="{y+h}" stroke="{t["border"]}" stroke-width="1"/>',
           f'<rect x="{x+12}" y="{y+h/2-3}" width="6" height="6" fill="{color}" '
           f'transform="rotate(45 {x+15} {y+h/2})"/>',
           txt(x + 26, y + h/2 + 4, label, size, t["text2"], ls="1.6")]
    return "".join(out)


def grid_rect(x, y, w, h, cell, color, opacity=0.5, sw=0.6) -> str:
    lines = []
    gx = x + cell
    while gx < x + w:
        lines.append(f'<line x1="{gx:.1f}" y1="{y}" x2="{gx:.1f}" y2="{y+h}" '
                     f'stroke="{color}" stroke-width="{sw}" opacity="{opacity}"/>')
        gx += cell
    gy = y + cell
    while gy < y + h:
        lines.append(f'<line x1="{x}" y1="{gy:.1f}" x2="{x+w}" y2="{gy:.1f}" '
                     f'stroke="{color}" stroke-width="{sw}" opacity="{opacity}"/>')
        gy += cell
    return "".join(lines)


def glow_defs(*args) -> str:
    """args: (gid, color, opacity) tuples -> radialGradient defs."""
    out = []
    for gid, color, opacity in args:
        out.append(f'<radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
                   f'<stop offset="0%" stop-color="{color}" stop-opacity="{opacity}"/>'
                   f'<stop offset="100%" stop-color="{color}" stop-opacity="0"/></radialGradient>')
    return "".join(out)


def crosshair(x, y, r, color, opacity=0.8, sw=1.0) -> str:
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" opacity="{opacity}"/>'
            f'<line x1="{x-r-4:.1f}" y1="{y:.1f}" x2="{x-r+4:.1f}" y2="{y:.1f}" stroke="{color}" stroke-width="{sw}" opacity="{opacity}"/>'
            f'<line x1="{x+r-4:.1f}" y1="{y:.1f}" x2="{x+r+4:.1f}" y2="{y:.1f}" stroke="{color}" stroke-width="{sw}" opacity="{opacity}"/>'
            f'<line x1="{x:.1f}" y1="{y-r-4:.1f}" x2="{x:.1f}" y2="{y-r+4:.1f}" stroke="{color}" stroke-width="{sw}" opacity="{opacity}"/>'
            f'<line x1="{x:.1f}" y1="{y+r-4:.1f}" x2="{x:.1f}" y2="{y+r+4:.1f}" stroke="{color}" stroke-width="{sw}" opacity="{opacity}"/>')


def reg_marks(x, y, w, h, color, length=14, opacity=0.9, sw=1.2, inset=6) -> str:
    """Four corner registration marks (L brackets) inside the given box."""
    x0, y0, x1, y1 = x + inset, y + inset, x + w - inset, y + h - inset
    L = length
    return "".join([
        f'<path d="M {x0} {y0+L} L {x0} {y0} L {x0+L} {y0}" fill="none" stroke="{color}" stroke-width="{sw}" opacity="{opacity}"/>',
        f'<path d="M {x1-L} {y0} L {x1} {y0} L {x1} {y0+L}" fill="none" stroke="{color}" stroke-width="{sw}" opacity="{opacity}"/>',
        f'<path d="M {x1} {y1-L} L {x1} {y1} L {x1-L} {y1}" fill="none" stroke="{color}" stroke-width="{sw}" opacity="{opacity}"/>',
        f'<path d="M {x0+L} {y1} L {x0} {y1} L {x0} {y1-L}" fill="none" stroke="{color}" stroke-width="{sw}" opacity="{opacity}"/>',
    ])


def frame(x, y, w, h, t, sw=1.0) -> str:
    """Thin technical border rectangle."""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{t["border"]}" stroke-width="{sw}"/>'


# ----------------------------------------------------------------- headers
def section_header(w, num, title, sub, t, y=8, h=54) -> str:
    """Numbered technical section header: '01 //' + TITLE + rule + sub-label."""
    cy = y + h / 2
    accent = t["cyan"] if t.get("accent") == "cyan" else t.get("amber", t["cyan"])
    parts = [
        txt(0, cy + 7, num, TYPE["header_num"], accent, weight="bold", ls="1"),
        txt(44, cy + 7, "//", TYPE["header_num"], t["border"], weight="bold"),
        txt(76, cy + 7, title, TYPE["header_title"], t["text"], weight="bold", ls="2.2"),
    ]
    # rule from end of title to right edge with node
    est_title_w = 76 + len(title) * TYPE["header_title"] * 0.72 + 24
    rx0 = max(est_title_w, 320)
    parts.append(f'<line x1="{rx0:.0f}" y1="{cy}" x2="{w-8}" y2="{cy}" stroke="{t["border"]}" stroke-width="1"/>')
    parts.append(f'<circle cx="{w-8}" cy="{cy}" r="2.6" fill="{accent}"/>')
    if sub:
        parts.append(txt(w - 18, cy - 10, sub, TYPE["header_sub"], t["muted"], anchor="end", ls="1.4"))
    return "".join(parts)


def divider(w, t, y=0, node=True) -> str:
    mid = w / 2
    parts = [
        f'<line x1="0" y1="{y}" x2="{mid-14}" y2="{y}" stroke="{t["border"]}" stroke-width="1"/>',
        f'<line x1="{mid+14}" y1="{y}" x2="{w}" y2="{y}" stroke="{t["border"]}" stroke-width="1"/>',
    ]
    if node:
        accent = t["cyan"] if t.get("accent") == "cyan" else t.get("amber", t["cyan"])
        parts.append(f'<rect x="{mid-4}" y="{y-4}" width="8" height="8" fill="{t["bg"]}" '
                     f'stroke="{accent}" stroke-width="1.2" transform="rotate(45 {mid} {y})"/>')
    return "".join(parts)


# ---------------------------------------------------------- scientific gfx
def lorentz_sum(omega, eps_list, weights, eta):
    """A(w) = sum_i w_i * eta / (pi * ((w - eps_i)^2 + eta^2))"""
    a = np.zeros_like(omega)
    for e, wi in zip(eps_list, weights):
        a += wi * eta / (np.pi * ((omega - e) ** 2 + eta ** 2))
    return a


def spectral_strip(w, h, t, eps=(-2.4, -0.7, 0.8, 2.3), weights=(0.85, 0.55, 0.7, 0.45),
                   eta=0.28, wlim=4.0, label="A(\u03c9) ILLUSTRATIVE", show_formula=True,
                   color=None, grid_color=None, pad=30, scale=1.0,
                   label_size=10.5, formula_size=10.5):
    """Thin spectral-function visualization strip with axes + ticks."""
    color = color or t["cyan"]
    grid_color = grid_color or t["grid"]
    x0, x1 = pad, w - pad
    y0, y1 = 14, h - 22          # plot area; baseline at y1
    omega = np.linspace(-wlim, wlim, 720)
    A = lorentz_sum(omega, eps, weights, eta)
    A /= A.max()
    A *= scale
    pts = []
    for o, a in zip(omega, A):
        px = x0 + (o + wlim) / (2 * wlim) * (x1 - x0)
        py = y1 - a * (y1 - y0 - 6)
        pts.append(f"{px:.1f},{py:.1f}")
    path = "M " + " L ".join(pts)
    parts = [
        grid_rect(x0, y0, x1 - x0, y1 - y0, 40, grid_color, opacity=0.55, sw=0.5),
        f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{t["muted"]}" stroke-width="1" opacity="0.8"/>',
        f'<path d="{path}" fill="none" stroke="{color}" stroke-width="1.8" '
        f'stroke-linejoin="round"/>',
    ]
    # area fill under curve (very subtle)
    parts.append(f'<path d="{path} L {x1} {y1} L {x0} {y1} Z" fill="{color}" opacity="0.06"/>')
    # ticks
    for tv in range(-4, 5):
        px = x0 + (tv + wlim) / (2 * wlim) * (x1 - x0)
        parts.append(f'<line x1="{px:.1f}" y1="{y1}" x2="{px:.1f}" y2="{y1+4}" stroke="{t["muted"]}" stroke-width="1" opacity="0.7"/>')
    parts.append(txt(x1, y1 + 14, "\u03c9", TYPE["annotation"], t["muted"], anchor="end"))
    if label:
        parts.append(txt(x0, y0 - 3, label, label_size, t["muted"], ls="1.2"))
    if show_formula:
        parts.append(txt(x1 - 4, y0 - 3,
                         "A(\u03c9) = \u03a3\u1d62 w\u1d62\u03b7 / [\u03c0((\u03c9\u2212\u03b5\u1d62)\u00b2 + \u03b7\u00b2)]",
                         formula_size, t["muted"], anchor="end", opacity=0.9))
    return "".join(parts)


def iso_pos(cx, cy, rows, cols, r, c, dx, dy):
    """Isometric site position — same formula iso_lattice uses internally."""
    sx = cx + (c - r) * dx
    sy = cy + (c + r) * dy * 0.5 - (cols + rows - 2) * dy * 0.25
    return sx, sy


def iso_lattice(cx, cy, rows, cols, t, dx=44, dy=23, site_r=4.2,
                selected=(), bond_color=None, site_color=None, sel_color=None,
                bond_opacity=0.5, annotations=None, sw=1.0):
    """Isometric interacting spin lattice: sites, thin bonds, violet selected
    sites, optional annotation leader lines. Illustrative graphic."""
    bond_color = bond_color or t["cyan"]
    site_color = site_color or t["cyan"]
    sel_color = sel_color or t["violet"]
    pos = {}
    for r in range(rows):
        for c in range(cols):
            sx = cx + (c - r) * dx
            sy = cy + (c + r) * dy * 0.5 - (cols + rows - 2) * dy * 0.25
            pos[(r, c)] = (sx, sy)
    parts = []
    # bonds
    for r in range(rows):
        for c in range(cols):
            x, y = pos[(r, c)]
            if c + 1 < cols:
                x2, y2 = pos[(r, c + 1)]
                parts.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                             f'stroke="{bond_color}" stroke-width="{sw}" opacity="{bond_opacity}"/>')
            if r + 1 < rows:
                x2, y2 = pos[(r + 1, c)]
                parts.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                             f'stroke="{bond_color}" stroke-width="{sw}" opacity="{bond_opacity}"/>')
    # sites
    for (r, c), (x, y) in pos.items():
        sel = (r, c) in selected
        col = sel_color if sel else site_color
        if sel:
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{site_r+5:.1f}" fill="{sel_color}" opacity="0.14"/>')
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{site_r:.1f}" fill="{t["bg"]}" stroke="{col}" stroke-width="{sw+0.6}"/>')
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{site_r*0.42:.1f}" fill="{col}"/>')
        else:
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{site_r:.1f}" fill="{t["bg2"]}" stroke="{col}" stroke-width="{sw}" opacity="0.95"/>')
    # annotations: list of (r, c, text, side)
    if annotations:
        for (r, c, label, side) in annotations:
            x, y = pos[(r, c)]
            lx = x + (58 if side == "right" else -58)
            ly = y - 20
            parts.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{lx:.1f}" y2="{ly:.1f}" '
                         f'stroke="{t["muted"]}" stroke-width="0.8" opacity="0.9"/>')
            parts.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="1.6" fill="{t["muted"]}"/>')
            anchor = "start" if side == "right" else "end"
            tx = lx + (6 if side == "right" else -6)
            parts.append(txt(tx, ly - 4, label, TYPE["annotation"], t["muted"], anchor=anchor, ls="0.8"))
    return "".join(parts)


def circuit(w, h, t, wires=("q\u2080", "q\u2081", "q\u2082"), gates=None, measure=True,
            wire_color=None, label="SSVQE-STYLE ANSATZ \u00b7 ILLUSTRATIVE"):
    """PennyLane-style quantum circuit schematic (illustrative).
    gates: list of (wire_idx, col_frac, kind, param) kind in H, RX, RY, CNOT_ctrl,
    CNOT_tgt, barrier handled via ('barrier', col_frac)."""
    wire_color = wire_color or t["muted"]
    x0, x1 = 58, w - (56 if measure else 16)
    n = len(wires)
    ys = [h * 0.30 + i * (h * 0.46 / max(n - 1, 1)) for i in range(n)]
    parts = []
    for i, y in enumerate(ys):
        parts.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{wire_color}" stroke-width="1" opacity="0.75"/>')
        parts.append(txt(x0 - 10, y + 4, wires[i], TYPE["label"], t["text"], anchor="end"))
    gates = gates or [(0, 0.12, "H", None), (1, 0.12, "H", None), (2, 0.12, "H", None),
                      (0, 0.34, "RX", "\u03b8"), (1, 0.40, "RY", "\u03c6"),
                      (0, 0.60, "CNOT_ctrl", None), (2, 0.60, "CNOT_tgt", None),
                      (1, 0.72, "RX", "\u03b8\u2032")]
    for g in gates:
        wi, cf, kind, param = g[0], g[1], g[2], (g[3] if len(g) > 3 else None)
        x = x0 + cf * (x1 - x0)
        y = ys[wi]
        if kind in ("H", "RX", "RY"):
            bw, bh = 34, 24
            name = {"H": "H", "RX": "R" + "\u2093", "RY": "R" + "\u1d67"}[kind]
            parts.append(f'<rect x="{x-bw/2:.1f}" y="{y-bh/2:.1f}" width="{bw}" height="{bh}" rx="3" '
                         f'fill="{t["panel"]}" stroke="{t["cyan"]}" stroke-width="1.1"/>')
            parts.append(txt(x, y + 4, name, 11, t["cyan"], anchor="middle", weight="bold"))
            if param:
                parts.append(txt(x, y - bh/2 - 5, param, 9, t["muted"], anchor="middle"))
        elif kind == "CNOT_ctrl":
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{t["cyan"]}"/>')
        elif kind == "CNOT_tgt":
            # find ctrl on another wire at same x
            parts.append(f'<line x1="{x:.1f}" y1="{ys[0]:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{t["violet"]}" stroke-width="1.2"/>')
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="{t["panel"]}" stroke="{t["violet"]}" stroke-width="1.2"/>')
            parts.append(f'<line x1="{x-11:.1f}" y1="{y:.1f}" x2="{x+11:.1f}" y2="{y:.1f}" stroke="{t["violet"]}" stroke-width="1.1"/>')
            parts.append(f'<line x1="{x:.1f}" y1="{y-11:.1f}" x2="{x:.1f}" y2="{y+11:.1f}" stroke="{t["violet"]}" stroke-width="1.1"/>')
    if measure:
        for i, y in enumerate(ys):
            parts.append(f'<path d="M {x1:.1f} {y+11:.1f} A 11 11 0 0 1 {x1+22:.1f} {y:.1f}" fill="none" stroke="{t["muted"]}" stroke-width="1"/>')
            parts.append(f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x1+16:.1f}" y2="{y-10:.1f}" stroke="{t["muted"]}" stroke-width="1"/>')
            parts.append(f'<rect x="{x1+18:.1f}" y="{y-6:.1f}" width="8" height="12" fill="none" stroke="{t["cyan"]}" stroke-width="1"/>')
    parts.append(txt(x0, h - 8, label, TYPE["annotation"], t["muted"], ls="1.0"))
    return "".join(parts)


def spin_chain(w, h, t, n=6, color=None, sel_color=None, label="INTERACTING SPIN CHAIN \u00b7 ILLUSTRATIVE"):
    """Horizontal spin chain: sites with up/down arrows, J bonds, one violet pair."""
    color = color or t["cyan"]
    sel_color = sel_color or t["violet"]
    x0, x1 = 34, w - 34
    y = h * 0.46
    xs = [x0 + i * (x1 - x0) / (n - 1) for i in range(n)]
    spins = [1, -1, 1, -1, -1, 1][:n]
    parts = []
    for i in range(n - 1):
        parts.append(f'<line x1="{xs[i]:.1f}" y1="{y:.1f}" x2="{xs[i+1]:.1f}" y2="{y:.1f}" stroke="{t["muted"]}" stroke-width="1" opacity="0.7"/>')
    for i, (x, s) in enumerate(zip(xs, spins)):
        sel = i in (3, 4)
        col = sel_color if sel else color
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{t["bg2"]}" stroke="{col}" stroke-width="1.3"/>')
        if sel:
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="{sel_color}" opacity="0.13"/>')
        # spin arrow
        ay = 4.6 if s > 0 else -4.6
        parts.append(f'<line x1="{x:.1f}" y1="{y+ay*0.8:.1f}" x2="{x:.1f}" y2="{y-ay*0.8:.1f}" stroke="{col}" stroke-width="1.4"/>')
        parts.append(f'<path d="M {x-2.6:.1f} {y-ay*0.8 + (3.4 if s>0 else -3.4):.1f} L {x:.1f} {y-ay*0.8:.1f} L {x+2.6:.1f} {y-ay*0.8 + (3.4 if s>0 else -3.4):.1f}" fill="none" stroke="{col}" stroke-width="1.2"/>')
    parts.append(txt(x0, h - 10, "J", 10, t["muted"]))
    parts.append(txt((xs[2]+xs[3])/2, y - 16, "J > 0", 9, sel_color, anchor="middle"))
    parts.append(txt(x0, 14, label, TYPE["annotation"], t["muted"], ls="1.0"))
    return "".join(parts)


def lattice_patch(w, h, t, rows=3, cols=4, color=None, label="SQUARE LATTICE \u00b7 ILLUSTRATIVE"):
    """2D crystal lattice patch with highlighted unit cell."""
    color = color or t["cyan"]
    x0, y0 = 40, 34
    dx = (w - 2 * x0) / (cols - 1)
    dy = (h - y0 - 34) / (rows - 1)
    parts = []
    for r in range(rows):
        for c in range(cols):
            x, y = x0 + c * dx, y0 + r * dy
            if c + 1 < cols:
                parts.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x+dx:.1f}" y2="{y:.1f}" stroke="{t["muted"]}" stroke-width="0.9" opacity="0.65"/>')
            if r + 1 < rows:
                parts.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y+dy:.1f}" stroke="{t["muted"]}" stroke-width="0.9" opacity="0.65"/>')
    # unit cell highlight (first cell)
    uc = f'M {x0} {y0} L {x0+dx} {y0} L {x0+dx} {y0+dy} L {x0} {y0+dy} Z'
    parts.append(f'<path d="{uc}" fill="{t["violet"]}" opacity="0.10" stroke="{t["violet"]}" stroke-width="1.1" stroke-dasharray="4 3"/>')
    for r in range(rows):
        for c in range(cols):
            x, y = x0 + c * dx, y0 + r * dy
            corner = (r, c) in ((0, 0), (0, 1), (1, 0))
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{t["bg2"]}" stroke="{t["violet"] if corner else color}" stroke-width="1.2"/>')
    # a-vector annotation
    parts.append(f'<line x1="{x0:.1f}" y1="{y0-14:.1f}" x2="{x0+dx:.1f}" y2="{y0-14:.1f}" stroke="{t["muted"]}" stroke-width="0.9"/>')
    parts.append(txt(x0 + dx/2, y0 - 18, "a", 10, t["muted"], anchor="middle", font=SANS))
    parts.append(txt(x0, h - 10, label, TYPE["annotation"], t["muted"], ls="1.0"))
    return "".join(parts)


def mesh_vis(w, h, t, color=None, label="COMPUTATIONAL MESH \u00b7 ILLUSTRATIVE"):
    """Structured computational mesh with node dots."""
    color = color or t["cyan"]
    x0, y0, x1, y1 = 26, 26, w - 26, h - 34
    nx, ny = 7, 4
    xs = [x0 + i * (x1 - x0) / (nx - 1) for i in range(nx)]
    ys = [y0 + j * (y1 - y0) / (ny - 1) for j in range(ny)]
    # slight deterministic jitter for organic mesh feel
    jit = [(math.sin(i * 12.9898 + j * 78.233) * 4, math.cos(i * 39.425 + j * 11.135) * 3.4)
           for i in range(nx) for j in range(ny)]
    P = [[(xs[i] + jit[i*ny+j][0], ys[j] + jit[i*ny+j][1]) for j in range(ny)] for i in range(nx)]
    parts = []
    for i in range(nx):
        for j in range(ny):
            if i + 1 < nx:
                parts.append(f'<line x1="{P[i][j][0]:.1f}" y1="{P[i][j][1]:.1f}" x2="{P[i+1][j][0]:.1f}" y2="{P[i+1][j][1]:.1f}" stroke="{t["muted"]}" stroke-width="0.8" opacity="0.6"/>')
            if j + 1 < ny:
                parts.append(f'<line x1="{P[i][j][0]:.1f}" y1="{P[i][j][1]:.1f}" x2="{P[i][j+1][0]:.1f}" y2="{P[i][j+1][1]:.1f}" stroke="{t["muted"]}" stroke-width="0.8" opacity="0.6"/>')
    for i in range(nx):
        for j in range(ny):
            hot = (i, j) in ((2, 1), (4, 2))
            parts.append(f'<circle cx="{P[i][j][0]:.1f}" cy="{P[i][j][1]:.1f}" r="2.6" fill="{t["violet"] if hot else color}" opacity="0.95"/>')
    parts.append(txt(x0, h - 12, label, TYPE["annotation"], t["muted"], ls="1.0"))
    return "".join(parts)


def matrix_vis(w, h, t, n=9, color=None, label="SPARSE HAMILTONIAN \u00b7 STRUCTURE"):
    """Sparse-matrix structure visual (diagonal + hopping bands), illustrative."""
    color = color or t["cyan"]
    cell = min((w - 60) / n, (h - 60) / n)
    x0 = (w - cell * n) / 2
    y0 = (h - cell * n) / 2 - 6
    parts = []
    for i in range(n):
        for j in range(n):
            x, y = x0 + j * cell, y0 + i * cell
            d = i - j
            if d == 0:
                fill, op = color, 0.85
            elif abs(d) == 1:
                fill, op = color, 0.45
            elif abs(d) == 2:
                fill, op = t["violet"], 0.3
            else:
                fill, op = t["border"], 0.18
            parts.append(f'<rect x="{x+1:.1f}" y="{y+1:.1f}" width="{cell-2:.1f}" height="{cell-2:.1f}" fill="{fill}" opacity="{op}"/>')
    parts.append(txt(w / 2, y0 - 10, label, TYPE["annotation"], t["muted"], anchor="middle", ls="1.0"))
    return "".join(parts)


def timeline(w, h, t, entries, node_color=None):
    """Horizontal technical timeline. entries: [(year_label, org, role), ...]"""
    node_color = node_color or t["cyan"]
    y = h * 0.52
    x0, x1 = 60, w - 60
    parts = [f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{t["border"]}" stroke-width="1.4"/>']
    n = len(entries)
    for i, (year, org, role) in enumerate(entries):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{t["bg"]}" stroke="{node_color}" stroke-width="1.6"/>')
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{node_color}"/>')
        parts.append(txt(x, y - 16, year, 12, node_color, anchor="middle", weight="bold", ls="0.6"))
        parts.append(txt(x, y + 22, org, 12.5, t["text"], anchor="middle"))
        parts.append(txt(x, y + 38, role, 10.5, t["muted"], anchor="middle", ls="0.4"))
    return "".join(parts)


def terminal_block(w, h, t, prompt="pratik@quantum:~$", cmd="whoami",
                   lines=(), title="SESSION \u00b7 01", cursor=True,
                   prompt_color=None, text_color=None):
    """Terminal-inspired information panel (static by default)."""
    prompt_color = prompt_color or t["cyan"]
    text_color = text_color or t["text"]
    parts = [panel(0.5, 0.5, w - 1, h - 1, t, ch=(10, 10, 10, 10))]
    # title bar
    parts.append(f'<line x1="0.5" y1="30" x2="{w-0.5}" y2="30" stroke="{t["border"]}" stroke-width="1"/>')
    for i, c in enumerate((t["border2"], t["border2"], t["border2"])):
        parts.append(f'<circle cx="{18 + i*16}" cy="15" r="3.4" fill="none" stroke="{c}" stroke-width="1.1"/>')
    parts.append(txt(w - 14, 19, title, 9.5, t["muted"], anchor="end", ls="1.4"))
    # content
    ly = 54
    parts.append(f'<text x="18" y="{ly}" font-size="12.5" font-weight="bold" fill="{prompt_color}">'
                 f'{esc(prompt)}<tspan fill="{t["text"]}" font-weight="normal" dx="6">{esc(cmd)}</tspan></text>')
    ly += 24
    for line in lines:
        if line == "":
            ly += 16
            continue
        if isinstance(line, tuple):
            label, value = line
            parts.append(f'<text x="18" y="{ly}" font-size="12" fill="{t["muted"]}">{esc(label)}</text>')
            parts.append(f'<text x="128" y="{ly}" font-size="12" fill="{text_color}">{esc(value)}</text>')
        else:
            parts.append(txt(18, ly, line, 12.5, text_color))
        ly += 22
    if cursor:
        cw = 8.5
        parts.append(f'<rect x="18" y="{ly-11:.1f}" width="{cw}" height="14" fill="{prompt_color}" opacity="0.85"/>')
    return "".join(parts)


def scanlines(w, h, t, opacity=0.035, gap=4) -> str:
    if not t.get("scanlines"):
        return ""
    lines = []
    y = 0
    while y < h:
        lines.append(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="#000000" stroke-width="1" opacity="{opacity}"/>')
        y += gap
    return "".join(lines)


def dim_line(x0, x1, y, t, label, color=None, above=True) -> str:
    """Engineering dimension line with end ticks + label (variant C)."""
    color = color or t["muted"]
    ty = y - 6 if above else y + 14
    return (f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{color}" stroke-width="0.9"/>'
            f'<line x1="{x0}" y1="{y-5}" x2="{x0}" y2="{y+5}" stroke="{color}" stroke-width="0.9"/>'
            f'<line x1="{x1}" y1="{y-5}" x2="{x1}" y2="{y+5}" stroke="{color}" stroke-width="0.9"/>'
            f'<text x="{(x0+x1)/2}" y="{ty}" font-size="9.5" fill="{color}" text-anchor="middle" letter-spacing="0.8">{esc(label)}</text>')


def title_block(x, y, w, h, t, rows) -> str:
    """Engineering-drawing title block (variant C). rows: [(k, v), ...]"""
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>']
    rh = h / len(rows)
    for i, (k, v) in enumerate(rows):
        ry = y + i * rh
        parts.append(f'<line x1="{x}" y1="{ry:.1f}" x2="{x+w}" y2="{ry:.1f}" stroke="{t["border"]}" stroke-width="0.8"/>')
        parts.append(txt(x + 9, ry + rh / 2 + 3.5, k, 9, t["muted"], ls="1.0"))
        parts.append(txt(x + w - 10, ry + rh / 2 + 3.5, v, 10, t["text"], anchor="end", ls="0.4", weight="bold"))
    parts.append(f'<line x1="{x}" y1="{y}" x2="{x+w}" y2="{y}" stroke="{t["amber"]}" stroke-width="1.4"/>')
    return "".join(parts)
