#!/usr/bin/env python3
"""Generate the T3 Code theme collection from the canonical Pequod palettes.

Run:  python3 tools/generate_t3.py
Output: t3/themes/pequod-night.json, t3/themes/nantucket-parchment.json,
        t3/themes/ahabs-storm.json  (T3 Code theme files, version 1)

The palettes come from generate_themes.py (PEQUOD / PARCHMENT / STORM) and
are imported unchanged, so the JetBrains, Zed and T3 Code ports cannot drift
apart. Every colour is a palette hex, except the button hover shade, which is
the palette's button background blended 12% toward the editor background
(darkens in the dark themes, lightens on parchment) so hover feedback keeps
the button label readable.

All three files carry the same `collection`, so T3 Code's "Add theme" import
groups them into one Pequod Nautical Themes card with the three variants.
Each file also carries a `syntax` block: the Pequod syntax palette mapped to
T3 Code's Highlights token types, so code blocks and diffs use the theme's
colours. JetBrains details with no T3 Code theme equivalent: the whale
watermark / frame artwork and rainbow brackets (one punctuation colour;
keyword coral is used for brackets, as in the Zed port).
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from generate_themes import THEMES, contrast, lerp  # noqa: E402

# T3 Code's theme color roles, in the order its own exports write them
# (packages/shared/src/themePalettes.ts THEME_COLOR_ROLES).
ROLES = [
    "canvas", "chrome", "toolbar", "toolbarForeground", "toolbarBorder",
    "toolbarControl", "toolbarControlForeground", "toolbarControlHover",
    "surface", "surfaceRaised", "surfaceOverlay", "text", "textMuted",
    "border", "input", "focus", "accent", "accentForeground", "secondary",
    "secondaryForeground", "muted", "mutedForeground", "placeholder",
    "secondaryLabel", "iconMuted", "error", "errorForeground",
    "errorSurface", "warning", "warningForeground", "warningSurface",
    "update", "updateForeground", "updateSurface", "accentSurface",
    "accentSurfaceForeground", "messageSurface", "messageForeground",
    "messageAction", "messageActionForeground", "messageActionHover",
    "codeBackground", "codeForeground", "searchMatchBackground",
    "searchMatchForeground", "searchMatchActiveBackground",
    "searchMatchActiveForeground", "sidebar", "sidebarForeground",
    "sidebarMutedForeground", "sidebarControlSurface", "sidebarRowHover",
    "sidebarRowActive", "sidebarRowSelected", "sidebarBorder",
    "terminalBackground", "terminalForeground", "terminalCursor",
    "terminalSelection", "terminalScrollbar", "terminalScrollbarHover",
]

COLLECTION = {"id": "pequod-nautical-themes", "label": "Pequod Nautical Themes"}


def hx(color):
    """Palette hex -> lowercase #rrggbb (T3 Code's theme files use plain hex)."""
    return "#" + color.lstrip("#").lower()


def theme_id(name):
    """Readable stable id: drop apostrophes, hyphenate the rest (ahabs-storm)."""
    clean = name.lower().replace("'", "").replace("\u2019", "")
    return re.sub(r"[^a-z0-9]+", "-", clean).strip("-")


def brightest_on(bg, *tokens):
    """Pick the palette token with the most contrast on bg (for highlight text)."""
    return max(tokens, key=lambda token: contrast(token, bg))


def build_colors(p):
    d = p["dark"]

    colors = {
        # Window / chrome. The conversation canvas is the editor background,
        # the sidebar and cards sit on the panel, raised controls on panelRaised.
        "canvas": p["editor"],
        "chrome": p["panel"],
        "toolbar": p["panel"],
        "toolbarForeground": p["ink"],
        "toolbarBorder": p["lineSoft"],
        "toolbarControl": p["panelRaised"],
        "toolbarControlForeground": p["ink"],
        "toolbarControlHover": p["line"],
        "surface": p["panel"],
        "surfaceRaised": p["panelRaised"],
        "surfaceOverlay": p["panelRaised"],
        "text": p["ink"],
        "textMuted": p["inkMuted"],
        "border": p["lineSoft"],
        "input": p["line"],
        # Focus ring and default-button action are weathered brass; the sea
        # highlight is the accent on every surface.
        "focus": p["brass"],
        "accent": p["seaBright"],
        "accentForeground": p["abyss"] if d else p["whale"],
        "secondary": p["panelInset"],
        "secondaryForeground": p["ink"],
        "muted": p["panel"],
        "mutedForeground": p["inkMuted"],
        "placeholder": p["inkMuted"],
        "secondaryLabel": p["inkMuted"],
        "iconMuted": p["inkMuted"],
        # Status triples: semantic hue on a JetBrains tinted surface.
        "error": p["error"],
        "errorForeground": p["error"],
        "errorSurface": p["diffDel"],
        "warning": p["warn"],
        "warningForeground": p["warn"],
        "warningSurface": p["panelInset"] if d else p["panelRaised"],
        "update": p["chart"],
        "updateForeground": p["info"],
        "updateSurface": p["diffMod"],
        # Menu / list highlight and chat chrome.
        "accentSurface": p["tabSelected"],
        "accentSurfaceForeground": p["ink"],
        "messageSurface": p["panelRaised"],
        "messageForeground": p["ink"],
        "messageAction": p["btnBg"],
        "messageActionForeground": p["btnFg"],
        "messageActionHover": lerp(p["btnBg"], p["editor"], 0.12),
        "codeBackground": p["panelInset"],
        "codeForeground": p["ink"],
        # Search highlight: other hits on the teal TEXT_SEARCH_RESULT tint,
        # the current hit on the amber SEARCH_RESULT tint.
        "searchMatchBackground": p["search2Bg"],
        "searchMatchForeground": brightest_on(
            p["search2Bg"], p["whale"], p["selFg"], p["btnFg"], p["bone"]
        ),
        "searchMatchActiveBackground": p["searchBg"],
        "searchMatchActiveForeground": p["searchFg"],
        # Sidebar is JetBrains' tool-window panel. T3 Code's selected-row and
        # terminal-selection roles have no paired foreground, so they use
        # tabSelected (lavender selection that reads with ink), not selBg
        # (the vivid violet that needs selFg).
        "sidebar": p["panel"],
        "sidebarForeground": p["ink"],
        "sidebarMutedForeground": p["inkMuted"],
        "sidebarControlSurface": p["panelInset"],
        "sidebarRowHover": p["panelRaised"] if d else p["panelInset"],
        "sidebarRowActive": p["line"],
        "sidebarRowSelected": p["tabSelected"],
        "sidebarBorder": p["lineSoft"],
        "terminalBackground": p["editor"],
        "terminalForeground": p["ink"],
        "terminalCursor": p["caret"],
        "terminalSelection": p["tabSelected"],
        "terminalScrollbar": p["lineSoft"],
        "terminalScrollbarHover": p["line"],
    }
    assert list(colors) == ROLES, (
        "T3 Code roles changed: missing="
        + ", ".join(sorted(set(ROLES) - set(colors)))
        + " extra="
        + ", ".join(sorted(set(colors) - set(ROLES)))
    )
    return colors


def style(color, bold=False, italic=False):
    """One T3 Code syntax token style. T3 Code accepts 400/700 and italic."""
    out = {"color": hx(color)}
    if bold:
        out["font_weight"] = 700
    if italic:
        out["font_style"] = "italic"
    return out


def build_syntax(p):
    """Map the Pequod syntax palette onto T3 Code's Highlights token types."""
    s = p["syntax"]
    text, kw, stg, num = s["text"], s["keyword"], s["string"], s["number"]
    com, typ = s["comment"], s["type"]
    fun, par, loc = s["func"], s["param"], s.get("local", s["text"])
    con, op, pun, pro = s["constant"], s["operator"], s["punct"], s["property"]
    tag, atn = s["tag"], s["attrName"]
    return {
        # Unscoped code text.
        "foreground": style(text),
        # Strings / numbers / escapes.
        "string": style(stg),
        "string.escape": style(num, bold=True),
        "string.regex": style(num),
        "number": style(num),
        "boolean": style(num),
        # Comments (italic in JetBrains).
        "comment": style(com, italic=True),
        # Keywords / preprocessor / operators.
        "keyword": style(kw, bold=True),
        "keyword.declaration": style(kw, bold=True),
        "keyword.import": style(kw, bold=True),
        "operator": style(op),
        # Types / names / declarations.
        "type": style(typ, bold=True),
        "function": style(fun),
        "constant": style(con, bold=True),
        "tag": style(tag, bold=True),
        "attribute": style(atn),
        "namespace": style(pun, italic=True),
        "property": style(pro),
        "punctuation": style(pun),
        # Variables / parameters.
        "variable": style(loc),
        "variable.parameter": style(par, italic=True),
        "variable.special": style(par, bold=True, italic=True),
        # Markdown / links.
        "title": style(typ, bold=True),
        "emphasis": style(text, italic=True),
        "emphasis.strong": style(text, bold=True),
        "link_uri": style(pro),
        "text.literal": style(stg),
        # Diff token text.
        "diff.plus": style(p["ok"]),
        "diff.minus": style(p["error"]),
    }


def build_theme(p):
    appearance = "dark" if p["dark"] else "light"
    return {
        "version": 1,
        "id": theme_id(p["name"]),
        "name": p["name"],
        "appearance": appearance,
        "colors": {role: hx(color) for role, color in build_colors(p).items()},
        "collection": dict(COLLECTION),
        "syntax": {appearance: build_syntax(p)},
    }


# Text pairs T3 Code paints against each other, with the WCAG floor this repo
# holds all-day UI text to (4.5:1; main editor text at 7:1).
CONTRAST_PAIRS = [
    ("text", "canvas", 7.0),
    ("textMuted", "canvas", 4.5),
    ("toolbarForeground", "toolbar", 4.5),
    ("toolbarControlForeground", "toolbarControl", 4.5),
    ("toolbarControlForeground", "toolbarControlHover", 4.5),
    ("accent", "canvas", 4.5),
    ("accent", "surface", 4.5),
    ("accent", "surfaceRaised", 4.5),
    ("accentForeground", "accent", 4.5),
    ("secondaryForeground", "secondary", 4.5),
    ("mutedForeground", "muted", 4.5),
    ("placeholder", "canvas", 4.5),
    ("placeholder", "surfaceRaised", 4.5),
    ("errorForeground", "errorSurface", 4.5),
    ("warningForeground", "warningSurface", 4.5),
    ("updateForeground", "updateSurface", 4.5),
    ("update", "updateSurface", 4.5),
    ("accentSurfaceForeground", "accentSurface", 4.5),
    ("messageForeground", "messageSurface", 4.5),
    ("messageActionForeground", "messageAction", 4.5),
    ("messageActionForeground", "messageActionHover", 4.5),
    ("codeForeground", "codeBackground", 4.5),
    ("searchMatchForeground", "searchMatchBackground", 4.5),
    ("searchMatchActiveForeground", "searchMatchActiveBackground", 4.5),
    ("sidebarForeground", "sidebar", 4.5),
    ("sidebarMutedForeground", "sidebar", 4.5),
    ("sidebarForeground", "sidebarRowHover", 4.5),
    ("sidebarForeground", "sidebarRowActive", 4.5),
    ("sidebarForeground", "sidebarRowSelected", 4.5),
    ("terminalForeground", "terminalBackground", 4.5),
]


def check(theme):
    hex6 = re.compile(r"^#[0-9a-f]{6}$")
    assert theme["version"] == 1
    assert re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,47})", theme["id"]), theme["id"]
    assert 0 < len(theme["name"]) <= 48
    assert theme["appearance"] in ("light", "dark")
    assert theme["collection"] == COLLECTION
    assert list(theme["colors"]) == ROLES
    for role, value in theme["colors"].items():
        assert hex6.match(value), f"{theme['name']}: {role} = {value}"
    assert set(theme["syntax"]) == {theme["appearance"]}
    tokens = theme["syntax"][theme["appearance"]]
    assert "foreground" in tokens
    for token, st in tokens.items():
        assert set(st) <= {"color", "font_style", "font_weight"}, token
        if "color" in st:
            assert hex6.match(st["color"]), f"{theme['name']}: syntax {token} = {st['color']}"
        if "font_style" in st:
            assert st["font_style"] in ("italic", "normal"), token
        if "font_weight" in st:
            assert st["font_weight"] in (400, 700), token
    for fg, bg, minimum in CONTRAST_PAIRS:
        ratio = contrast(theme["colors"][fg], theme["colors"][bg])
        assert ratio >= minimum, (
            f"{theme['name']}: {fg} on {bg} is {ratio:.2f}:1 (needs {minimum}:1)"
        )


def main():
    out_dir = ROOT / "t3" / "themes"
    out_dir.mkdir(parents=True, exist_ok=True)
    themes = [build_theme(p) for p in THEMES]
    for theme in themes:
        check(theme)
    for stale in sorted(out_dir.glob("*.json")):
        if stale.stem not in {theme["id"] for theme in themes}:
            stale.unlink()
            print("removed stale", stale.relative_to(ROOT))
    for theme in themes:
        path = out_dir / f"{theme['id']}.json"
        path.write_text(json.dumps(theme, indent=2) + "\n")
        ratios = [contrast(theme["colors"][fg], theme["colors"][bg]) for fg, bg, _ in CONTRAST_PAIRS]
        print(
            f"wrote {path.relative_to(ROOT)}  {theme['name']:22s} {theme['appearance']:5s} "
            f"roles={len(theme['colors'])} syntax={len(theme['syntax'][theme['appearance']])} "
            f"min-contrast={min(ratios):.2f}:1"
        )


if __name__ == "__main__":
    main()
