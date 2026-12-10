#!/usr/bin/env python3
"""Generate the original nautical SVG artwork shipped with the plugin.

All artwork is drawn here from scratch (simple paths): a sperm-whale outline,
waves and a compass rose. Nothing is traced or copied from any existing image.
Outputs go to src/main/resources/icons/ (used as editor/frame backgrounds)
and src/main/resources/META-INF/pluginIcon.svg.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ICONS = ROOT / "src/main/resources/icons"
META = ROOT / "src/main/resources/META-INF"

# Sperm-whale profile facing left, drawn in a 256x160 box.
WHALE = (
    "M16 86 C14 64 30 44 58 34 C84 24 118 26 146 38 C166 46 184 58 196 68 "
    "L214 44 C226 30 240 36 236 52 C233 63 226 70 218 74 "
    "C226 82 230 94 222 102 C214 110 204 108 196 100 "
    "C184 114 162 124 134 126 C100 129 62 124 40 110 C24 102 17 96 16 86 Z"
)
WHALE_FLIPPER = "M84 104 C94 118 108 124 122 122 C112 111 98 103 84 104 Z"
WHALE_MOUTH = "M26 94 C40 102 58 105 78 104"
WHALE_HATCH = (
    "M36 62 C70 40 118 38 156 54 M40 76 C76 54 124 52 164 68 "
    "M52 108 C84 118 122 118 156 106"
)

def waves(y, x0=0, x1=640, amp=10, step=42, **attrs):
    parts = [f"M{x0} {y}"]
    x = x0
    up = True
    while x < x1:
        nx = min(x + step, x1)
        mid = (x + nx) / 2
        dy = -amp if up else amp
        parts.append(f"Q{mid:.0f} {y + dy * 2} {nx} {y}")
        x = nx
        up = not up
    return f'<path d="{" ".join(parts)}" ' + " ".join(f'{k}="{v}"' for k, v in attrs.items()) + " fill=\"none\"/>"

def compass(cx, cy, r, stroke, fill="none", opacity=1):
    pts = []
    for i in range(16):
        ang = i * 22.5
        import math
        rad = math.radians(ang)
        rr = r if i % 2 == 0 else r * 0.28
        pts.append(f"{cx + rr * math.cos(rad):.1f},{cy + rr * math.sin(rad):.1f}")
    return (f'<g opacity="{opacity}"><polygon points="{" ".join(pts)}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 0.16:.1f}" fill="none" stroke="{stroke}" stroke-width="2"/></g>')

def whale_group(tx, ty, scale, stroke=None, fill="none", width=3, opacity=1, eye=None):
    parts = [f'<g transform="translate({tx} {ty}) scale({scale})" opacity="{opacity}">']
    if fill != "none":
        parts.append(f'<path d="{WHALE}" fill="{fill}"/>')
        parts.append(f'<path d="{WHALE_FLIPPER}" fill="{stroke}" opacity="0.55"/>' if stroke else "")
    else:
        parts.append(f'<path d="{WHALE}" fill="none" stroke="{stroke}" stroke-width="{width}"/>')
        parts.append(f'<path d="{WHALE_HATCH}" fill="none" stroke="{stroke}" stroke-width="{width * 0.7}" opacity="0.6"/>')
    parts.append(f'<path d="{WHALE_MOUTH}" fill="none" stroke="{eye or stroke}" stroke-width="{width * 0.8}"/>')
    if eye:
        parts.append(f'<circle cx="52" cy="74" r="5" fill="{eye}"/>')
    parts.append("</g>")
    return "".join(p for p in parts if p)

def editor_svg(stroke, accent, fname):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 480" width="640" height="480">
  <title>White whale watermark - Pequod Nautical Themes</title>
  {whale_group(120, 130, 1.55, stroke=stroke, width=3.2, opacity=0.85)}
  {waves(392, 0, 640, 9, 46, stroke=stroke, **{'stroke-width': 3, 'opacity': '0.7'})}
  {waves(424, 0, 640, 8, 38, stroke=accent, **{'stroke-width': 2.5, 'opacity': '0.55'})}
  {compass(556, 76, 34, accent, opacity=0.7)}
  {compass(74, 78, 24, stroke, opacity=0.55)}
  <circle cx="96" cy="92" r="3" fill="{accent}"/><circle cx="540" cy="330" r="3" fill="{stroke}"/>
  <path d="M470 120 l0 22 M459 131 l22 0" stroke="{accent}" stroke-width="3" opacity="0.6"/>
</svg>
'''
    (ICONS / fname).write_text(svg)
    print("wrote", fname)

def frame_svg(stroke, accent, whale_fill, fname, chart=False, eye=None):
    chart_parts = ""
    if chart:
        lines = []
        for i, x in enumerate(range(80, 1140, 90)):
            lines.append(f'<path d="M{x} 30 L{x - 60} 770" stroke="{stroke}" stroke-width="1.5" opacity="0.35"/>')
        for y in range(60, 780, 90):
            lines.append(f'<path d="M30 {y} L1170 {y - 40}" stroke="{stroke}" stroke-width="1.5" opacity="0.3"/>')
        chart_parts = "".join(lines)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800" width="1200" height="800">
  <title>The White Whale - Pequod Nautical Themes</title>
  {chart_parts}
  {compass(1030, 130, 74, accent, opacity=0.85)}
  {compass(140, 140, 52, stroke, opacity=0.6)}
  {whale_group(240, 210, 2.8, stroke=accent, fill=whale_fill, width=3, eye=eye or accent)}
  {waves(600, 60, 1140, 16, 64, stroke=stroke, **{'stroke-width': 4})}
  {waves(656, 110, 1090, 13, 52, stroke=stroke, **{'stroke-width': 3, 'opacity': '0.65'})}
  {waves(706, 160, 1040, 11, 44, stroke=accent, **{'stroke-width': 2.5, 'opacity': '0.7'})}
  <g stroke="{accent}" stroke-width="3" opacity="0.8">
    <path d="M980 300 l0 34 M963 317 l34 0" fill="none"/>
    <path d="M190 250 l0 26 M177 263 l26 0" fill="none"/>
  </g>
  <circle cx="1040" cy="430" r="4" fill="{accent}"/><circle cx="150" cy="330" r="4" fill="{stroke}"/>
</svg>
'''
    (ICONS / fname).write_text(svg)
    print("wrote", fname)

def plugin_icon():
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128">
  <title>Pequod Nautical Themes</title>
  <rect x="2" y="2" width="124" height="124" rx="22" fill="#102636"/>
  <rect x="2" y="2" width="124" height="124" rx="22" fill="none" stroke="#D9A441" stroke-width="3"/>
  {whale_group(10, 26, 0.42, stroke="#D9A441", fill="#EDE3C8", eye="#102636")}
  <g fill="none" stroke="#5FB8A6" stroke-width="4" stroke-linecap="round">
    <path d="M14 104 q8 -9 16 0 t16 0 t16 0 t16 0 t16 0 t16 0"/>
    <path d="M24 116 q8 -9 16 0 t16 0 t16 0 t16 0" opacity="0.7"/>
  </g>
  <path d="M104 14 l0 12 M98 20 l12 0" stroke="#EFC25E" stroke-width="3" stroke-linecap="round"/>
</svg>
'''
    (META / "pluginIcon.svg").write_text(svg)
    print("wrote META-INF/pluginIcon.svg")

def main():
    ICONS.mkdir(parents=True, exist_ok=True)
    editor_svg("#2E556E", "#8C6D2B", "whale-abyss.svg")
    editor_svg("#C9B68F", "#B7791F", "whale-parchment.svg")
    frame_svg("#2E556E", "#D9A441", "#EDE3C8", "frame-whale-abyss.svg", eye="#102636")
    frame_svg("#BFA87E", "#8A5A12", "#FFF8E6", "frame-chart-parchment.svg", chart=True, eye="#22333E")
    plugin_icon()

if __name__ == "__main__":
    main()
