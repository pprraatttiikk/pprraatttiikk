"""QUANTUM INTERFACE — theme definitions.

Three visual variants x {dark, light}. All asset generators import palettes,
font stacks and type scales from here so every graphic stays consistent.
Colors only — no geometry. Geometry lives in components.py.
"""

MONO = ('"JetBrains Mono","IBM Plex Mono","Space Mono",ui-monospace,SFMono-Regular,'
        'Menlo,Consolas,"Liberation Mono","DejaVu Sans Mono",monospace')
SANS = '-apple-system,"Segoe UI","Helvetica Neue",Helvetica,Arial,sans-serif'

# Type ladder for 1200-wide assets (px). Smaller assets scale the ladder down.
TYPE = {
    "hero_name": 68,
    "hero_role": 15,
    "hero_meta": 11.5,
    "header_num": 22,
    "header_title": 21,
    "header_sub": 11,
    "panel_title": 15.5,
    "panel_sub": 11,
    "body": 12.5,
    "label": 10.5,
    "annotation": 9.5,
    "footer": 11.5,
}

THEMES = {
    # ------------------------------------------------------------------ A
    "quantum-cyberpunk": {
        "dark": {
            "bg": "#090D17", "bg2": "#101827", "panel": "#151E30", "panel2": "#111a2b",
            "border": "#293B52", "border2": "#1c2a3e",
            "cyan": "#63E6ED", "cyan_bright": "#69E7FF", "violet": "#BD98FF",
            "green": "#6CE6BC", "muted": "#8299BA", "text": "#E3EBF8", "text2": "#A2AFC4",
            "grid": "#243248", "glow": "#63E6ED", "glow2": "#BD98FF",
            "hero_label": "#63E6ED", "hero_name": "#F2F7FF", "hero_role": "#A2AFC4",
            "accent": "cyan", "scanlines": False, "dims": False,
        },
        "light": {
            "bg": "#F5F8FC", "bg2": "#EDF2F9", "panel": "#EAF0F7", "panel2": "#F5F8FC",
            "border": "#C6D3E1", "border2": "#D8E1EC",
            "cyan": "#087F9A", "cyan_bright": "#0A96B4", "violet": "#7454B5",
            "green": "#187D68", "muted": "#52657B", "text": "#162238", "text2": "#52657B",
            "grid": "#DCE5F0", "glow": "#087F9A", "glow2": "#7454B5",
            "hero_label": "#087F9A", "hero_name": "#101B2E", "hero_role": "#52657B",
            "accent": "cyan", "scanlines": False, "dims": False,
        },
    },
    # ------------------------------------------------------------------ B
    "retro-terminal": {
        "dark": {
            "bg": "#050805", "bg2": "#081008", "panel": "#0A120A", "panel2": "#071007",
            "border": "#1E3A22", "border2": "#14291a",
            "cyan": "#3FB950", "cyan_bright": "#5BD96C", "violet": "#3FB950",  # monochrome: violet unused
            "green": "#3FB950", "muted": "#2EA043", "text": "#C9E7D2", "text2": "#7FBF8E",
            "grid": "#122415", "glow": "#3FB950", "glow2": "#3FB950",
            "amber": "#5BD96C",
            "hero_label": "#3FB950", "hero_name": "#D9F2DF", "hero_role": "#7FBF8E",
            "accent": "phosphor", "scanlines": True, "dims": False,
        },
        "light": {
            "bg": "#F4F7F2", "bg2": "#EBF0E8", "panel": "#E4EBE0", "panel2": "#F4F7F2",
            "border": "#C3D4C0", "border2": "#D4E0D0",
            "cyan": "#1A7F37", "cyan_bright": "#1A7F37", "violet": "#1A7F37",
            "green": "#1A7F37", "muted": "#4C7A57", "text": "#12210F", "text2": "#41603F",
            "grid": "#DCE6D8", "glow": "#1A7F37", "glow2": "#1A7F37",
            "amber": "#2E7D32",
            "hero_label": "#1A7F37", "hero_name": "#0D1A0B", "hero_role": "#41603F",
            "accent": "phosphor", "scanlines": False, "dims": False,
        },
    },
    # ------------------------------------------------------------------ C
    "interstellar-lab": {
        "dark": {
            "bg": "#060B1A", "bg2": "#0A1226", "panel": "#0C1530", "panel2": "#091026",
            "border": "#2A3A66", "border2": "#1D2A4D",
            "cyan": "#9DB8E8", "cyan_bright": "#C3D4F5", "violet": "#9DB8E8",  # white/ice line work
            "green": "#9DB8E8", "muted": "#93A3C4", "text": "#E8EEF9", "text2": "#93A3C4",
            "grid": "#1B2748", "glow": "#9DB8E8", "glow2": "#F0B357",
            "amber": "#F0B357",
            "hero_label": "#F0B357", "hero_name": "#F2F6FD", "hero_role": "#93A3C4",
            "accent": "amber", "scanlines": False, "dims": True,   # engineering dimension lines
        },
        "light": {
            "bg": "#FBFCFE", "bg2": "#F3F6FC", "panel": "#F0F4FB", "panel2": "#FBFCFE",
            "border": "#C9D4E8", "border2": "#DDE5F2",
            "cyan": "#3D5A9E", "cyan_bright": "#2C4580", "violet": "#3D5A9E",
            "green": "#3D5A9E", "muted": "#5B6B8C", "text": "#101A33", "text2": "#5B6B8C",
            "grid": "#E2E9F5", "glow": "#3D5A9E", "glow2": "#B07414",
            "amber": "#B07414",
            "hero_label": "#B07414", "hero_name": "#0B1327", "hero_role": "#5B6B8C",
            "accent": "amber", "scanlines": False, "dims": True,
        },
    },
}


def theme(variant: str, mode: str = "dark") -> dict:
    return THEMES[variant][mode]


def variants():
    return list(THEMES.keys())
