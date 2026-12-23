#!/usr/bin/env python3
"""Generate the Zed theme family from the canonical Pequod palettes.

Run:  python3 tools/generate_zed.py
Output: zed/themes/pequod.json  (all three variants, schema v0.2.0)

The palettes themselves live in generate_themes.py (PEQUOD / PARCHMENT /
STORM) and are imported unchanged, so JetBrains and Zed outputs are derived
from one source and cannot drift apart. Every colour below is an exact
palette hex (emitted as lowercase #rrggbbaa with opaque alpha), except the
few places where Zed's model requires translucency instead of a solid
colour -- scrollbar thumb, drop target, collaborator player selections and
version-control word diffs -- which reuse a palette hue with an alpha
channel (the same approach Zed's built-in One theme takes).

JetBrains-only features with no Zed equivalent: the editor watermark /
empty-frame artwork (Zed themes have no background images) and rainbow
brackets (Zed has a single punctuation.bracket capture; it uses the
keyword colour, which is JetBrains' brace colour).
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from generate_themes import THEMES, lerp  # noqa: E402

SCHEMA = "https://zed.dev/schema/themes/v0.2.0.json"


def hx(c):
    """Palette hex -> Zed #rrggbbaa lowercase hex with opaque alpha.

    Zed parses theme colours with gpui's Rgba parser, which requires the
    leading `#` (the published JSON schema does not enforce it, so a file
    without it still validates but the theme silently fails to load).
    """
    return "#" + c.lstrip("#").lower() + "ff"


def alpha(c, aa):
    """Palette hex -> Zed #rrggbbaa lowercase hex with the given alpha."""
    return "#" + c.lstrip("#").lower() + aa


def hl(color, bold=False, italic=False, bg=None):
    """One Zed syntax highlight style; bold/italic map JetBrains font types."""
    out = {"color": hx(color)}
    if bg is not None:
        out["background_color"] = hx(bg)
    if italic:
        out["font_style"] = "italic"
    if bold:
        out["font_weight"] = 700
    return out


def build_syntax(p):
    s, d = p["syntax"], p["dark"]
    text, kw, stg, num = s["text"], s["keyword"], s["string"], s["number"]
    com, doc, typ, iface = s["comment"], s["doc"], s["type"], s["iface"]
    fun, par, fld, sta = s["func"], s["param"], s["field"], s["static"]
    con, ann, enm = s["constant"], s["annotation"], s["enum"]
    op, pun, pro = s["operator"], s["punct"], s["property"]
    pre, tag, atn = s["preproc"], s["tag"], s["attrName"]
    loc = s.get("local", text)
    return {
        # Strings / numbers / characters (JetBrains CHAR is italic string)
        "string": hl(stg),
        "string.escape": hl(num, bold=True),          # VALID_STRING_ESCAPE
        "string.regex": hl(num),                       # REGEXP
        "string.special": hl(stg, italic=True),
        "string.special.symbol": hl(stg, italic=True),
        "text.literal": hl(stg, bg=p["panelInset"] if d else p["panel"]),
        "number": hl(num),
        "boolean": hl(num),
        # Comments (italic in JetBrains)
        "comment": hl(com, italic=True),
        "comment.doc": hl(doc, italic=True),
        # Keywords / control / preprocessor
        "keyword": hl(kw, bold=True),
        "preproc": hl(pre, bold=True),
        "operator": hl(op),
        # Types, classes, interfaces, enums, constructors
        "type": hl(typ, bold=True),
        "type.builtin": hl(typ),
        "type.class": hl(typ, bold=True),
        "type.interface": hl(iface, bold=True),
        "enum": hl(enm, bold=True),
        "variant": hl(enm, bold=True),
        "constructor": hl(fun),
        "namespace": hl(pun, italic=True),
        # Functions / methods / parameters
        "function": hl(fun),
        "function.method": hl(fun),
        "variable.parameter": hl(par, italic=True),
        # Variables: local, field, static, special (self)
        "variable": hl(loc),
        "variable.field": hl(fld),
        "variable.static": hl(sta, bold=True),
        "variable.special": hl(par, bold=True, italic=True),
        # Constants / annotations / attributes / labels
        "constant": hl(con, bold=True),
        "constant.builtin": hl(con),
        "annotation": hl(ann, italic=True),
        "attribute": hl(atn),
        "label": hl(num, italic=True),
        # Properties / tags / selectors
        "property": hl(pro),
        "tag": hl(tag, bold=True),
        "tag.doctype": hl(com, italic=True),
        "selector": hl(pro),
        "selector.pseudo": hl(pre),
        # Punctuation. Zed has one bracket capture (no rainbow brackets);
        # keyword is JetBrains' brace colour.
        "punctuation": hl(pun),
        "punctuation.bracket": hl(kw),
        "punctuation.delimiter": hl(pun),
        "punctuation.list_marker": hl(pun),
        "punctuation.markup": hl(pun),
        "punctuation.special": hl(pre),
        # Markdown emphasis mirrors JetBrains (plain text, styled)
        "emphasis": hl(text, italic=True),
        "emphasis.strong": hl(text, bold=True),
        "link_text": hl(pro),
        "link_uri": hl(pro),
        "title": hl(typ, bold=True),
        # Fallbacks / embedded / predictive
        "primary": hl(text),
        "embedded": hl(text),
        "hint": hl(p["inkMuted"], italic=True),
        "predictive": hl(p["inkMuted"], italic=True),
        # Diff (JetBrains INSERTED/DELETED text colours)
        "diff.plus": hl(p["ok"]),
        "diff.minus": hl(p["error"]),
    }


def build_style(p):
    d, s = p["dark"], p["syntax"]
    P = lambda k: hx(p[k])

    style = {}
    # Borders (JetBrains focus colour is brass)
    style["border"] = P("line")
    style["border.variant"] = P("lineSoft")
    style["border.focused"] = P("brass")
    style["border.selected"] = P("sea")
    style["border.transparent"] = "#00000000"
    style["border.disabled"] = P("lineSoft")
    # Surfaces: window/tool windows are `panel`, raised popups `panelRaised`
    style["elevated_surface.background"] = P("panelRaised")
    style["surface.background"] = P("panel")
    style["background"] = P("panel")
    style["background.appearance"] = "opaque"
    # Interactive elements (JetBrains buttons / action buttons)
    style["element.background"] = P("panelRaised")
    style["element.hover"] = P("panelRaised")
    style["element.active"] = P("lineSoft")
    style["element.selected"] = P("panelRaised")
    style["element.disabled"] = P("disabledBg")
    style["ghost_element.background"] = "#00000000"
    style["ghost_element.hover"] = P("panelRaised")
    style["ghost_element.active"] = P("lineSoft")
    style["ghost_element.selected"] = P("panelRaised")
    style["ghost_element.disabled"] = "#00000000"
    style["drop_target.background"] = alpha(p["selBg"], "59")
    # Text and icons
    style["text"] = P("ink")
    style["text.muted"] = P("inkSoft")
    style["text.placeholder"] = P("inkMuted")
    style["text.disabled"] = P("disabledFg")
    style["text.accent"] = hx(s["type"])
    style["icon"] = P("ink")
    style["icon.muted"] = P("inkSoft")
    style["icon.placeholder"] = P("inkMuted")
    style["icon.disabled"] = P("disabledFg")
    style["icon.accent"] = hx(s["type"])
    # Chrome: tabs, toolbar, title/status bars (JetBrains EditorTabs/MainToolbar)
    style["status_bar.background"] = P("panel")
    style["title_bar.background"] = P("panel")
    style["title_bar.inactive_background"] = P("panelInset")
    style["toolbar.background"] = P("panel")
    style["tab_bar.background"] = P("panelInset")
    style["tab.inactive_background"] = P("panelInset")
    style["tab.active_background"] = P("tabSelected")
    # Search: current match is JetBrains SEARCH_RESULT, others TEXT_SEARCH
    style["search.match_background"] = P("search2Bg")
    style["search.active_match_background"] = P("searchBg")
    # Panels / panes
    style["panel.background"] = P("panel")
    style["panel.focused_border"] = P("line")
    style["pane.focused_border"] = P("line")
    style["pane_group.border"] = P("lineSoft")
    style["panel.indent_guide"] = P("indent")
    style["panel.indent_guide_active"] = P("line")
    style["panel.indent_guide_hover"] = P("line")
    # Scrollbar (JetBrains thumb colour is `sea`, drawn translucently)
    style["scrollbar.thumb.background"] = alpha(p["sea"], "80")
    style["scrollbar.thumb.hover_background"] = P("sea")
    style["scrollbar.thumb.border"] = P("lineSoft")
    style["scrollbar.track.background"] = P("panelInset")
    style["scrollbar.track.border"] = P("lineSoft")
    # Editor
    style["editor.foreground"] = hx(s["text"])
    style["editor.background"] = P("editor")
    style["editor.gutter.background"] = P("gutter")
    style["editor.subheader.background"] = P("panelRaised")
    style["editor.active_line.background"] = P("caretRow")
    style["editor.highlighted_line.background"] = P("diffMod")
    style["editor.line_number"] = P("lineNum")
    style["editor.active_line_number"] = P("inkSoft")
    style["editor.hover_line_number"] = P("inkSoft")
    style["editor.invisible"] = P("whitespace")
    style["editor.wrap_guide"] = P("indent")
    style["editor.active_wrap_guide"] = P("line")
    style["editor.indent_guide"] = P("indent")
    style["editor.indent_guide_active"] = P("line")
    style["editor.document_highlight.read_background"] = P("caretRow")
    style["editor.document_highlight.write_background"] = P("caretRow")
    style["editor.document_highlight.bracket_background"] = P("selBg")
    # Terminal: same console/ANSI palette as the JetBrains editor schemes.
    # JetBrains has no dim ANSI variants, so dim_* colours are derived by
    # blending each normal colour 45% toward the editor background --
    # same hues, no invented colours.
    ansi = {
        "black": "#3A4A57" if d else "#44515C", "red": s["constant"],
        "green": s["string"], "yellow": s["annotation"], "blue": s["property"],
        "magenta": s["param"], "cyan": s["type"], "white": s["text"],
    }
    bright = {
        "black": p["inkMuted"], "red": s["keyword"], "green": s["doc"],
        "yellow": s["enum"], "blue": s["field"], "magenta": s["func"],
        "cyan": s["tag"], "white": p["whale"],
    }
    style["terminal.background"] = P("editor")
    style["terminal.foreground"] = hx(s["text"])
    style["terminal.bright_foreground"] = P("whale")
    style["terminal.dim_foreground"] = P("inkMuted")
    style["terminal.ansi.background"] = P("editor")
    for name, color in ansi.items():
        style[f"terminal.ansi.{name}"] = hx(color)
    for name, color in bright.items():
        style[f"terminal.ansi.bright_{name}"] = hx(color)
    for name, color in ansi.items():
        style[f"terminal.ansi.dim_{name}"] = hx(lerp(color, p["editor"], 0.45))
    style["link_text.hover"] = hx(s["type"])
    # Version control (JetBrains VCS_ADDED/CHANGED/DELETED line colours)
    style["version_control.added"] = P("ok")
    style["version_control.modified"] = P("chart")
    style["version_control.word_added"] = alpha(p["ok"], "59")
    style["version_control.word_deleted"] = alpha(p["error"], "cc")
    style["version_control.deleted"] = P("error")
    style["version_control.conflict_marker.ours"] = P("diffIns")
    style["version_control.conflict_marker.theirs"] = P("diffMod")

    # Diagnostics / status triples: semantic colour on its JetBrains
    # notification background, bordered in the semantic colour.
    def triple(prefix, fg, bg, border):
        style[prefix] = hx(fg)
        style[f"{prefix}.background"] = hx(bg)
        style[f"{prefix}.border"] = hx(border)

    triple("error", p["error"], p["diffDel"], p["error"])
    triple("warning", p["warn"], p["panelInset"], p["warn"])
    triple("info", p["info"], p["diffMod"], p["info"])
    triple("success", p["ok"], p["diffIns"], p["ok"])
    triple("hint", p["inkMuted"], p["panelRaised"], p["inkMuted"])
    triple("conflict", p["error"], p["diffConf"], p["error"])
    triple("created", p["ok"], p["diffIns"], p["ok"])
    triple("modified", p["chart"], p["diffMod"], p["chart"])
    triple("deleted", p["error"], p["diffDel"], p["error"])
    triple("renamed", s["type"], p["panelRaised"], s["type"])
    triple("ignored", p["inkMuted"], p["panel"], p["inkMuted"])
    triple("hidden", p["inkMuted"], p["panel"], p["lineSoft"])
    triple("predictive", p["inkMuted"], p["panelRaised"], p["inkMuted"])
    triple("unreachable", p["inkMuted"], p["panel"], p["lineSoft"])

    style["syntax"] = build_syntax(p)

    # Collaborator players. The local player is Pequod selection/caret;
    # Zed draws selected text in the editor foreground, so the selection
    # hue is used at 40% alpha (as in Zed's One theme) to stay readable
    # on the light variant. Remote players cycle palette hues.
    style["players"] = [{
        "cursor": P("caret"), "background": P("caret"),
        "selection": alpha(p["selBg"], "66"),
    }] + [{
        "cursor": hx(c), "background": hx(c), "selection": alpha(c, "3d"),
    } for c in (p["sea"], p["brass"], s["func"], p["buoy"],
                s["keyword"], s["annotation"], s["string"])]

    style["accents"] = [P("sea"), P("brass"), P("chart"), P("buoy")]
    return style


def build_family():
    return {
        "$schema": SCHEMA,
        "name": "Pequod Nautical Themes",
        "author": "Will Craig",
        "themes": [{
            "name": p["name"],
            "appearance": "dark" if p["dark"] else "light",
            "style": build_style(p),
        } for p in THEMES],
    }


def check(family):
    hex8 = re.compile(r"^#[0-9a-f]{8}$")
    # Catch bare hex too: the published schema accepts any string, but Zed
    # requires the leading `#` or the whole theme fails to load.
    colour_like = re.compile(r"^#?[0-9a-fA-F]{3,8}$")
    bad = []

    def walk(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
        elif isinstance(node, str) and colour_like.match(node):
            if not hex8.match(node):
                bad.append(f"{path} = {node}")

    walk(family, "")
    assert not bad, "non-#rrggbbaa colour(s): " + ", ".join(bad)
    for t in family["themes"]:
        assert t["appearance"] in ("dark", "light")
        for name, st in t["style"]["syntax"].items():
            assert st.get("font_weight") in (None, 100, 200, 300, 400, 500, 600, 700, 800, 900), name
            assert st.get("font_style") in (None, "normal", "italic", "oblique"), name


def main():
    family = build_family()
    check(family)
    out = ROOT / "zed" / "themes" / "pequod.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(family, indent=2) + "\n")
    print("wrote", out.relative_to(ROOT))
    for t in family["themes"]:
        st = t["style"]
        print(f"  {t['name']:22s} {t['appearance']:5s} "
              f"editor={st['editor.background']} syntax={len(st['syntax'])} keys")


if __name__ == "__main__":
    main()
