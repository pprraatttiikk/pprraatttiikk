#!/usr/bin/env python3
"""Render the candidate README into GitHub-style preview pages.

Reads  previews/candidates/README.md
Writes previews/pages/preview-<variant>-<mode>.html  (6 files)

Asset URLs are rewritten to relative paths (../../variants/<variant>/assets/...)
so the pages render over file:// with no server. The page chrome approximates
github-markdown-css (documented approximation, not a pixel-exact clone).
"""
import re
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[3]
README = ROOT / "previews" / "candidates" / "README.md"
OUT = ROOT / "previews" / "pages"
VARIANTS = ["quantum-cyberpunk", "retro-terminal", "interstellar-lab"]

CSS = """
:root { color-scheme: light dark; }
html[data-theme="dark"]  { color-scheme: dark; }
html[data-theme="light"] { color-scheme: light; }
* { box-sizing: border-box; }
body {
  margin: 0; padding: 24px 16px 48px;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans",
               Helvetica, Arial, sans-serif;
  font-size: 16px; line-height: 1.5;
  background: var(--page-bg); color: var(--page-fg);
}
html { --page-bg:#ffffff; --page-fg:#1f2328; --link:#0969da;
       --quote-fg:#59636e; --quote-border:#d1d9e0; --rule:#d1d9e0; }
html[data-theme="dark"] { --page-bg:#0d1117; --page-fg:#e6edf3; --link:#4493f8;
       --quote-fg:#8d96a0; --quote-border:#3d444d; --rule:#3d444d; }
@media (prefers-color-scheme: dark) {
  html:not([data-theme="light"]) { --page-bg:#0d1117; --page-fg:#e6edf3;
    --link:#4493f8; --quote-fg:#8d96a0; --quote-border:#3d444d; --rule:#3d444d; }
}
.markdown-body { max-width: 1012px; margin: 0 auto; }
.markdown-body p { margin: 16px 0; }
.markdown-body img { max-width: 100%; height: auto; }
.markdown-body picture { display: block; margin: 8px 0; }
.markdown-body picture img { display: block; margin: 0; }
.markdown-body a { color: var(--link); text-decoration: none; }
.markdown-body a:hover { text-decoration: underline; }
.markdown-body blockquote {
  margin: 16px 0; padding: 0 16px; color: var(--quote-fg);
  border-left: 4px solid var(--quote-border);
}
.markdown-body ul { padding-left: 2em; }
.markdown-body li { margin: 4px 0; }
.markdown-body hr { border: 0; border-top: 1px solid var(--rule); }
"""


def build_page(variant: str, mode: str, body_html: str) -> str:
    # rewrite asset paths: assets/... -> ../../variants/<variant>/assets/...
    body_html = body_html.replace('src="assets/', f'src="../../variants/{variant}/assets/')
    body_html = body_html.replace('srcset="assets/', f'srcset="../../variants/{variant}/assets/')
    # Deterministic preview: strip the non-matching scheme source and force the
    # img to this page's mode (the shipped README keeps both <source> lines).
    other = "light" if mode == "dark" else "dark"
    body_html = re.sub(rf'\s*<source media="\(prefers-color-scheme: {other}\)"\s+srcset="[^"]+">', '', body_html)
    if mode == "light":
        body_html = re.sub(r'(<img src="[^"]+)-dark\.svg"', r'\1-light.svg"', body_html)
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="{mode}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Profile preview — {variant} ({mode})</title>
<style>{CSS}</style>
</head>
<body>
<article class="markdown-body">
{body_html}
</article>
</body>
</html>
"""


def main() -> int:
    text = README.read_text()
    md = markdown.Markdown(extensions=["tables"])
    body = md.convert(text)

    OUT.mkdir(parents=True, exist_ok=True)
    n_pics = text.count("<picture>")
    n_imgs = text.count("<img ")
    n_alt = len(re.findall(r'<img [^>]*alt="[^"]+"', text))
    print(f"README: {len(text)} bytes, {n_pics} picture blocks, "
          f"{n_imgs} imgs, {n_alt} with alt text")
    assert n_imgs == n_alt == n_pics, "every img needs alt text and a picture wrapper"

    for v in VARIANTS:
        for mode in ("dark", "light"):
            page = build_page(v, mode, body)
            p = OUT / f"preview-{v}-{mode}.html"
            p.write_text(page)
            print(f"wrote {p.relative_to(ROOT)}  ({len(page)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())