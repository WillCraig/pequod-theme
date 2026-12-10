#!/usr/bin/env python3
"""Render docs/preview.svg (+ .html) showing each variant's palette and a
syntax-highlighted code sample in that variant's editor colours."""
import html
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("gt", ROOT / "tools/generate_themes.py")
gt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gt)

W = 1440
ROW_H = 330
HEAD_H = 92

CODE = [
    [("fun ", "keyword"), ("huntWhale", "func"), ("(sea: Sea): Whale {", "text")],
    [("    // ", "comment"), ("\"Call me Ishmael\" — the chase begins at dawn", "comment")],
    [("    val ", "keyword"), ("chart = SeaChart(", "text"), ("42.0, -70.0", "number"), (")", "text")],
    [("    val ", "keyword"), ("pequod = Pequod(", "text"), ("\"Nantucket\"", "string"), (")", "text")],
    [("    return ", "keyword"), ("pequod.sail(chart)", "func"), (".harpoon(", "text"), ("MOBY_DICK", "constant"), (")", "text")],
    [("}", "text"), ("  ", "text"), ("@Deprecated", "annotation"), (" // thy white-eyeball'd chase ends here", "comment")],
]

SWATCHES = ["editor", "panel", "panelRaised", "ink", "inkSoft", "brass", "sea",
            "chart", "error", "warn", "ok", "buoy", "bone", "selBg"]

def esc(s):
    return html.escape(s, quote=True)

def tspan(text, color, bold=False, italic=False):
    st = f'fill="{color}"'
    if bold:
        st += ' font-weight="bold"'
    if italic:
        st += ' font-style="italic"'
    return f'<tspan {st}>{esc(text)}</tspan>'

def row(p, y):
    s = p["syntax"]
    out = [f'<rect x="0" y="{y}" width="{W}" height="{ROW_H}" fill="{p["panel"]}"/>']
    out.append(f'<rect x="0" y="{y}" width="{W}" height="46" fill="{p["editor"]}"/>')
    out.append(f'<text x="28" y="{y + 31}" font-family="DejaVu Sans, sans-serif" font-size="24" '
               f'font-weight="bold" fill="{p["ink"]}">{esc(p["name"])}</text>')
    tag = "abyssal dark" if p["name"] == "Pequod Night" else ("light sea chart" if not p["dark"] else "high-contrast dark")
    out.append(f'<text x="{W - 28}" y="{y + 30}" text-anchor="end" font-family="DejaVu Sans, sans-serif" '
               f'font-size="17" fill="{p["inkMuted"]}">{tag} · editor {p["editor"]}</text>')
    # palette swatches (left column)
    x0, y0 = 28, y + 66
    for i, key in enumerate(SWATCHES):
        cx = x0 + (i % 2) * 158
        cy = y0 + (i // 2) * 30
        val = p[key]
        out.append(f'<rect x="{cx}" y="{cy}" width="26" height="22" rx="4" fill="{val}" stroke="{p["line"]}" stroke-width="1"/>')
        out.append(f'<text x="{cx + 33}" y="{cy + 16}" font-family="DejaVu Sans Mono, monospace" font-size="13" '
                   f'fill="{p["inkSoft"]}">{val.upper()}</text>')
    # code block (right)
    bx, by = 380, y + 60
    out.append(f'<rect x="{bx - 14}" y="{by - 8}" width="{W - bx - 14}" height="238" rx="8" fill="{p["editor"]}" stroke="{p["line"]}"/>')
    for ln, segments in enumerate(CODE):
        ly = by + 26 + ln * 34
        out.append(f'<text x="{bx + 8}" y="{ly}" font-family="DejaVu Sans Mono, monospace" font-size="14" fill="{p["lineNum"]}">{ln + 1}</text>')
        parts = []
        for text, kind in segments:
            color = s[kind] if kind in s else p["ink"]
            bold = kind in ("keyword", "constant")
            italic = kind in ("comment", "annotation")
            parts.append(tspan(text, color, bold, italic))
        out.append(f'<text x="{bx + 44}" y="{ly}" font-family="DejaVu Sans Mono, monospace" font-size="17">{"".join(parts)}</text>')
    # diagnostics strip
    dy = by + 218
    dx = bx + 44
    out.append(f'<text x="{dx}" y="{dy}" font-family="DejaVu Sans Mono, monospace" font-size="15">'
               + tspan("~~~ error", p["error"]) + tspan("    ", p["inkMuted"])
               + tspan("··· warning", p["warn"]) + tspan("    ", p["inkMuted"]) + '</text>')
    sx = dx + 232
    out.append(f'<rect x="{sx}" y="{dy - 15}" width="92" height="20" rx="3" fill="{p["searchBg"]}"/>')
    out.append(f'<text x="{sx + 8}" y="{dy}" font-family="DejaVu Sans Mono, monospace" font-size="14" fill="{p["searchFg"]}">search hit</text>')
    out.append(f'<rect x="{sx + 102}" y="{dy - 15}" width="118" height="20" rx="3" fill="{p["selBg"]}"/>')
    out.append(f'<text x="{sx + 110}" y="{dy}" font-family="DejaVu Sans Mono, monospace" font-size="14" fill="{p["selFg"]}">selected text</text>')
    # progress bar sample
    px, py = 28, y + ROW_H - 40
    out.append(f'<rect x="{px}" y="{py}" width="320" height="10" rx="5" fill="{p["lineSoft"]}"/>')
    e=p["syntax"]
    out.append(f'<rect x="{px}" y="{py}" width="210" height="10" rx="5" fill="{e["keyword"]}"/>')
    out.append(f'<rect x="{px+150}" y="{py}" width="60" height="10" fill="{e["type"]}"/>')
    out.append(f'<text x="{px + 332}" y="{py + 10}" font-family="DejaVu Sans, sans-serif" font-size="14" fill="{p["inkSoft"]}">'
               f'coral-to-cyan progress · default-button brass · contrast ink/editor {gt.contrast(p["ink"], p["editor"]):.1f}:1</text>')
    return "".join(out)

def main():
    total = HEAD_H + len(gt.THEMES) * ROW_H + 16
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {total}" width="{W}" height="{total}">']
    parts.append(f'<rect x="0" y="0" width="{W}" height="{total}" fill="#08131D"/>')
    parts.append(f'<text x="28" y="42" font-family="DejaVu Sans, sans-serif" font-size="30" font-weight="bold" fill="#F6F0DD">Pequod Nautical Themes</text>')
    parts.append(f'<text x="28" y="72" font-family="DejaVu Sans, sans-serif" font-size="17" fill="#819EAB">'
                 f'Moby Dick-inspired IntelliJ themes · rendered from the shipped palettes · “Call me Ishmael.”</text>')
    y = HEAD_H
    for p in gt.THEMES:
        parts.append(row(p, y))
        y += ROW_H
    parts.append('</svg>')
    svg = "\n".join(parts)
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs/preview.svg").write_text(svg)
    body = f"<!doctype html><meta charset=utf-8><title>Pequod Nautical Themes — preview</title>" \
           f"<body style='background:#08131D;margin:0'>{svg}</body>"
    (ROOT / "docs/preview.html").write_text(body)
    print("wrote docs/preview.svg and docs/preview.html")

if __name__ == "__main__":
    main()
