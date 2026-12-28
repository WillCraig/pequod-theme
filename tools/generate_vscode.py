#!/usr/bin/env python3
"""Generate the VS Code extension from the canonical Pequod palettes.

Run:  python3 tools/generate_vscode.py
Outputs:
  vscode/themes/pequod-night-color-theme.json
  vscode/themes/nantucket-parchment-color-theme.json
  vscode/themes/ahabs-storm-color-theme.json
  vscode/package.json
  vscode/LICENSE, vscode/CHANGELOG.md, vscode/preview.png (synced copies)

The palettes themselves live in generate_themes.py (PEQUOD / PARCHMENT /
STORM) and are imported unchanged, so the JetBrains, Zed, T3 Code and VS Code
ports cannot drift apart. Every colour in a VS Code theme is an exact palette
hex, or a palette hue with an alpha channel (selection/search highlights) or a
short blend toward the editor background (button hover), matching how the Zed
and T3 ports derive their few non-solid colours.

VS Code themes map to TextMate scopes rather than JetBrains attributes, so
`build_token_colors` mirrors the JetBrains scheme categories onto the scopes
used by the JS/TS, Java, Kotlin, Python, Rust, Go, JSON, YAML, Markdown,
XML/HTML and SQL grammars, with matching semantic token colours. Rainbow
brackets are supported through `editorBracketHighlight.foreground1..3`:
curly = keyword coral, square = type cyan, round = function violet, exactly
the JetBrains BRACES/BRACKETS/PARENTHESIS mapping (VS Code cycles the colours
by nesting depth). JetBrains details with no VS Code theme equivalent: the
whale editor watermark / empty-frame artwork (themes carry no background
images).
"""
import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from generate_themes import THEMES, contrast, lerp  # noqa: E402

VSCODE = ROOT / "vscode"
THEMES_DIR = VSCODE / "themes"

PUBLISHER = "willcraig"
EXTENSION_NAME = "pequod-theme"


def hx(color):
    """Palette hex -> lowercase #rrggbb."""
    return "#" + color.lstrip("#").lower()


def alpha(color, aa):
    """Palette hex -> lowercase #rrggbbaa."""
    return hx(color) + aa.lower()


def theme_id(name):
    """Readable stable id: drop apostrophes, hyphenate the rest (ahabs-storm)."""
    clean = name.lower().replace("'", "").replace("\u2019", "")
    return re.sub(r"[^a-z0-9]+", "-", clean).strip("-")


def plugin_version():
    for line in (ROOT / "gradle.properties").read_text().splitlines():
        key, _, value = line.partition("=")
        if key.strip() == "pluginVersion":
            return value.strip()
    raise RuntimeError("pluginVersion not found in gradle.properties")


# ------------------------------------------------------------------- colours --
def build_colors(p):
    d = p["dark"]
    s = p["syntax"]
    clear = alpha(p["abyss"], "00")
    # Text/icon colour on solid accent fills (sea badge, semantic status bar
    # items, brass debug status). Dark themes use the abyss ink; parchment
    # uses whale ivory.
    on_accent = p["abyss"] if d else p["whale"]
    btn_hover = lerp(p["btnBg"], p["editor"], 0.12)
    secondary_hover = p["lineSoft"]

    colors = {
        # ---------------------------------------------------------- general --
        "foreground": p["ink"],
        "descriptionForeground": p["inkMuted"],
        "errorForeground": p["error"],
        "focusBorder": p["brass"],
        "contrastBorder": p["lineSoft"],
        "selection.background": alpha(p["selBg"], "59"),
        "widget.shadow": alpha(p["abyss"], "66"),
        "widget.border": p["lineSoft"],
        "sash.hoverBorder": p["sea"],
        "icon.foreground": p["inkSoft"],

        "textLink.foreground": s["property"],
        "textLink.activeForeground": p["sea"],
        "textBlockQuote.background": p["panelInset"],
        "textBlockQuote.border": p["line"],
        "textCodeBlock.background": p["panelInset"],
        "textPreformat.foreground": s["string"],
        "textPreformat.background": p["panelInset"],
        "textSeparator.foreground": p["lineSoft"],

        # ---------------------------------------------------------- buttons --
        "button.background": p["btnBg"],
        "button.foreground": p["btnFg"],
        "button.hoverBackground": hx(btn_hover),
        "button.secondaryBackground": p["panelRaised"],
        "button.secondaryForeground": p["ink"],
        "button.secondaryHoverBackground": secondary_hover,
        "button.border": p["lineSoft"],
        "button.separator": alpha(p["btnFg"], "66"),
        "badge.background": p["sea"],
        "badge.foreground": on_accent,
        "progressBar.background": p["sea"],

        # ----------------------------------------------------- inputs/menus --
        "input.background": p["panelInset"],
        "input.border": p["line"],
        "input.foreground": p["ink"],
        "input.placeholderForeground": p["inkSoft"],
        "inputOption.activeBackground": p["tabSelected"],
        "inputOption.activeBorder": p["brass"],
        "inputOption.activeForeground": p["ink"],
        "inputOption.hoverBackground": p["panelRaised"],
        "inputValidation.errorBackground": p["diffDel"],
        "inputValidation.errorBorder": p["error"],
        "inputValidation.errorForeground": p["error"],
        "inputValidation.warningBackground": p["panelInset"],
        "inputValidation.warningBorder": p["warn"],
        "inputValidation.warningForeground": p["warn"],
        "inputValidation.infoBackground": p["diffMod"],
        "inputValidation.infoBorder": p["info"],
        "inputValidation.infoForeground": p["info"],
        "inputValidation.successBackground": p["diffIns"],
        "inputValidation.successBorder": p["ok"],
        "inputValidation.successForeground": p["ok"],

        "dropdown.background": p["panelRaised"],
        "dropdown.border": p["line"],
        "dropdown.foreground": p["ink"],
        "dropdown.listBackground": p["panel"],

        "list.activeSelectionBackground": p["tabSelected"],
        "list.activeSelectionForeground": p["ink"],
        "list.activeSelectionIconForeground": p["sea"],
        "list.inactiveSelectionBackground": p["panelInset"],
        "list.inactiveSelectionForeground": p["inkSoft"],
        "list.hoverBackground": p["panelRaised"],
        "list.hoverForeground": p["ink"],
        "list.focusBackground": p["tabSelected"],
        "list.focusForeground": p["ink"],
        "list.focusOutline": p["brass"],
        "list.highlightForeground": p["sea"],
        "list.errorForeground": p["error"],
        "list.warningForeground": p["warn"],
        "listFilterWidget.background": p["panelRaised"],
        "listFilterWidget.outline": p["brass"],
        "listFilterWidget.noMatchesForeground": p["error"],
        "listFilterWidget.shadow": alpha(p["abyss"], "66"),
        "listFilterMatchHighlight.background": alpha(p["searchBg"], "44"),
        "listFilterMatchHighlightBorder": alpha(p["searchBg"], "88"),
        "tree.indentGuidesStroke": p["indent"],
        "tree.inactiveIndentGuidesStroke": p["lineSoft"],
        "tree.tableColumnsBorder": p["lineSoft"],
        "tree.tableStickyScroll.border": p["lineSoft"],
        "tree.tableStickyScroll.background": p["panel"],

        # ------------------------------------------------ activity/sidebar --
        "activityBar.background": p["panel"],
        "activityBar.foreground": p["ink"],
        "activityBar.inactiveForeground": p["inkMuted"],
        "activityBar.border": p["lineSoft"],
        "activityBar.activeBackground": p["panelRaised"],
        "activityBar.activeBorder": p["brass"],
        "activityBar.hoverBackground": p["panelRaised"],
        "activityBar.hoverForeground": p["ink"],
        "activityBar.dropBorder": p["sea"],
        "activityBarBadge.background": p["sea"],
        "activityBarBadge.foreground": on_accent,
        "activityBarTop.background": p["panel"],
        "activityBarTop.foreground": p["ink"],
        "activityBarTop.inactiveForeground": p["inkMuted"],
        "activityBarTop.activeBackground": p["panelRaised"],
        "activityBarTop.activeBorder": p["brass"],
        "activityBarTop.hoverBackground": p["panelRaised"],
        "activityBarTop.hoverForeground": p["ink"],
        "activityBarTop.badgeBackground": p["sea"],
        "activityBarTop.badgeForeground": on_accent,
        "activityBarTop.titleLabel.foreground": p["ink"],
        "sideBar.background": p["panel"],
        "sideBar.foreground": p["ink"],
        "sideBar.border": p["lineSoft"],
        "sideBarTitle.foreground": p["ink"],
        "sideBarSectionHeader.background": p["panelInset"],
        "sideBarSectionHeader.foreground": p["ink"],
        "sideBarSectionHeader.border": p["lineSoft"],
        "sideBar.dropBackground": alpha(p["selBg"], "33"),
        "sideBarStickyScroll.background": p["panel"],
        "sideBarStickyScroll.border": p["lineSoft"],
        "sideBarStickyScroll.shadow": alpha(p["abyss"], "66"),
        "sideBarActivityBarTop.border": p["lineSoft"],

        # -------------------------------------------------- tabs/groups -----
        "editorGroup.border": p["lineSoft"],
        "editorGroup.emptyBackground": p["panel"],
        "editorGroup.focusedEmptyBorder": p["line"],
        "editorGroup.dropBackground": alpha(p["selBg"], "33"),
        "editorGroup.dropIntoPromptForeground": p["ink"],
        "editorGroup.dropIntoPromptBackground": p["panel"],
        "editorGroup.dropIntoPromptBorder": p["lineSoft"],
        "sideBySideEditor.border": p["lineSoft"],
        "editorGroupHeader.tabsBackground": p["panelInset"],
        "editorGroupHeader.tabsBorder": p["lineSoft"],
        "editorGroupHeader.noTabsBackground": p["panel"],
        "editorGroupHeader.border": p["lineSoft"],
        "tab.activeBackground": p["tabSelected"],
        "tab.activeForeground": p["ink"],
        "tab.inactiveBackground": p["panelInset"],
        "tab.inactiveForeground": p["inkSoft"],
        "tab.hoverBackground": p["panelRaised"],
        "tab.hoverForeground": p["ink"],
        "tab.unfocusedActiveBackground": p["tabSelected"],
        "tab.unfocusedActiveForeground": p["inkSoft"],
        "tab.unfocusedInactiveForeground": p["inkMuted"],
        "tab.border": p["lineSoft"],
        "tab.activeBorder": p["tabSelected"],
        "tab.activeBorderTop": s["keyword"],
        "tab.unfocusedActiveBorder": p["tabSelected"],
        "tab.unfocusedActiveBorderTop": alpha(s["keyword"], "80"),
        "tab.selectedBackground": p["tabSelected"],
        "tab.selectedForeground": p["ink"],
        "tab.selectedBorderTop": s["keyword"],
        "tab.activeModifiedBorder": p["sea"],
        "tab.inactiveModifiedBorder": alpha(p["sea"], "80"),
        "tab.unfocusedActiveModifiedBorder": alpha(p["sea"], "80"),
        "tab.lastPinnedBorder": p["line"],

        "breadcrumb.background": p["editor"],
        "breadcrumb.foreground": p["inkMuted"],
        "breadcrumb.focusForeground": p["ink"],
        "breadcrumb.activeSelectionForeground": p["ink"],
        "breadcrumbPicker.background": p["panelRaised"],
        "toolbar.background": p["panel"],
        "toolbar.hoverBackground": p["panelRaised"],
        "toolbar.hoverOutline": p["line"],
        "toolbar.activeBackground": p["lineSoft"],
        "toolbar.border": p["lineSoft"],
        "editorTitle.background": p["panelInset"],
        "editorTitle.foreground": p["ink"],
        "editorTitle.activeForeground": p["ink"],
        "editorTitle.inactiveForeground": p["inkMuted"],
        "editorTitle.border": p["lineSoft"],
        "editorTitle.activeBorder": p["lineSoft"],
        "commandCenter.background": p["panelInset"],
        "commandCenter.foreground": p["ink"],
        "commandCenter.border": p["lineSoft"],
        "commandCenter.activeBackground": p["panelRaised"],
        "commandCenter.activeForeground": p["ink"],

        # --------------------------------------------------------- editor --
        "editor.background": p["editor"],
        "editor.foreground": s["text"],
        "editorPane.background": p["editor"],
        "editor.selectionBackground": p["selBg"],
        "editor.selectionForeground": p["selFg"],
        "editor.inactiveSelectionBackground": alpha(p["selBg"], "66"),
        "editor.selectionHighlightBackground": alpha(p["chart"], "33"),
        "editor.selectionHighlightBorder": alpha(p["chart"], "80"),
        "editor.wordHighlightBackground": alpha(p["chart"], "26"),
        "editor.wordHighlightBorder": alpha(p["chart"], "66"),
        "editor.wordHighlightStrongBackground": alpha(p["chart"], "44"),
        "editor.wordHighlightStrongBorder": alpha(p["chart"], "99"),
        "editor.hoverHighlightBackground": alpha(p["chart"], "1f"),
        "editor.findMatchBackground": alpha(p["searchBg"], "aa"),
        "editor.findMatchBorder": p["searchBg"],
        "editor.findMatchHighlightBackground": alpha(p["search2Bg"], "88"),
        "editor.findMatchHighlightBorder": p["search2Bg"],
        "editor.findRangeHighlightBackground": alpha(p["search2Bg"], "44"),
        "editor.findRangeHighlightBorder": clear,
        "editor.lineHighlightBackground": p["caretRow"],
        "editor.lineHighlightBorder": clear,
        "editor.rangeHighlightBackground": alpha(p["diffMod"], "88"),
        "editor.rangeHighlightBorder": clear,
        "editorWhitespace.foreground": p["whitespace"],
        "editorRuler.foreground": p["lineSoft"],
        "editorIndentGuide.background": p["indent"],
        "editorIndentGuide.activeBackground": p["line"],
        "editorIndentGuide.background1": p["indent"],
        "editorIndentGuide.activeBackground1": p["line"],
        "editorIndentGuide.background2": p["indent"],
        "editorIndentGuide.activeBackground2": p["line"],
        "editorIndentGuide.background3": p["indent"],
        "editorIndentGuide.activeBackground3": p["line"],
        "editorLineNumber.foreground": p["lineNum"],
        "editorLineNumber.activeForeground": p["inkSoft"],
        "editorLineNumber.dimmedForeground": p["lineNum"],
        "editorCursor.foreground": p["caret"],
        "editorCursor.background": p["editor"],
        "editorMultiCursor.primary.foreground": p["caret"],
        "editorMultiCursor.primary.background": p["editor"],
        "editorMultiCursor.secondary.foreground": p["sea"],
        "editorMultiCursor.secondary.background": p["editor"],
        "editorGutter.background": p["gutter"],
        "editorGutter.addedBackground": alpha(p["ok"], "66"),
        "editorGutter.modifiedBackground": alpha(p["chart"], "66"),
        "editorGutter.deletedBackground": alpha(p["error"], "66"),
        "editorGutter.foldingControlForeground": p["inkSoft"],
        "editorGutter.foldingControlActiveForeground": p["sea"],
        "editorBracketMatch.background": alpha(p["selBg"], "80"),
        "editorBracketMatch.border": p["brass"],
        "editorBracketHighlight.foreground1": s["keyword"],
        "editorBracketHighlight.foreground2": s["type"],
        "editorBracketHighlight.foreground3": s["func"],
        "editorBracketHighlight.foreground4": s["keyword"],
        "editorBracketHighlight.foreground5": s["type"],
        "editorBracketHighlight.foreground6": s["func"],
        "editorBracketHighlight.unexpectedBracket.foreground": p["error"],
        "editorBracketPairGuide.activeBackground1": alpha(s["keyword"], "66"),
        "editorBracketPairGuide.activeBackground2": alpha(s["type"], "66"),
        "editorBracketPairGuide.activeBackground3": alpha(s["func"], "66"),
        "editorBracketPairGuide.background1": alpha(p["line"], "66"),
        "editorBracketPairGuide.background2": alpha(p["line"], "66"),
        "editorBracketPairGuide.background3": alpha(p["line"], "66"),
        "editorCodeLens.foreground": p["inkMuted"],
        "editorInlayHint.foreground": p["inkMuted"],
        "editorInlayHint.background": p["panelInset"],
        "editorInlayHint.typeForeground": s["type"],
        "editorInlayHint.typeBackground": p["panelInset"],
        "editorInlayHint.parameterForeground": s["param"],
        "editorInlayHint.parameterBackground": p["panelInset"],
        "editorLightBulb.foreground": p["lantern"],
        "editorLightBulbAutoFix.foreground": p["sea"],
        "editorLightBulbAi.foreground": p["chart"],
        "editorLink.activeForeground": p["chart"],
        "editorGhostText.foreground": p["inkMuted"],
        "editorGhostText.background": clear,
        "editorUnnecessaryCode.border": alpha(p["inkMuted"], "80"),
        "editorError.foreground": p["error"],
        "editorError.border": clear,
        "editorWarning.foreground": p["warn"],
        "editorWarning.border": clear,
        "editorInfo.foreground": p["info"],
        "editorInfo.border": clear,
        "editorHint.foreground": p["inkMuted"],
        "editorHint.border": clear,

        "editorWidget.background": p["panelRaised"],
        "editorWidget.foreground": p["ink"],
        "editorWidget.border": p["line"],
        "editorWidget.resizeBorder": p["sea"],
        "editorWidget.shadow": alpha(p["abyss"], "66"),
        "editorSuggestWidget.background": p["panelRaised"],
        "editorSuggestWidget.border": p["line"],
        "editorSuggestWidget.foreground": p["ink"],
        "editorSuggestWidget.selectedBackground": p["tabSelected"],
        "editorSuggestWidget.selectedForeground": p["ink"],
        "editorSuggestWidget.selectedIconForeground": p["sea"],
        "editorSuggestWidget.highlightForeground": s["annotation"],
        "editorSuggestWidget.focusHighlightForeground": s["annotation"],
        "editorSuggestWidgetStatus.foreground": p["inkMuted"],
        "editorHoverWidget.background": p["panelRaised"],
        "editorHoverWidget.foreground": p["ink"],
        "editorHoverWidget.border": p["line"],
        "editorHoverWidget.statusBar.background": p["panelInset"],
        "editorStickyScroll.background": p["editor"],
        "editorStickyScrollHover.background": p["caretRow"],
        "editorStickyScroll.border": p["lineSoft"],
        "editorStickyScroll.shadow": alpha(p["abyss"], "66"),

        # ------------------------------------------ scrollbar / minimap ----
        "scrollbar.shadow": alpha(p["abyss"], "55"),
        "scrollbarSlider.background": alpha(p["sea"], "66"),
        "scrollbarSlider.hoverBackground": alpha(p["sea"], "99"),
        "scrollbarSlider.activeBackground": p["seaBright"],
        "minimap.background": p["editor"],
        "minimap.selectionHighlight": alpha(p["selBg"], "80"),
        "minimap.selectionOccurrenceHighlight": alpha(p["chart"], "55"),
        "minimap.findMatchHighlight": p["searchBg"],
        "minimap.errorHighlight": p["error"],
        "minimap.warningHighlight": p["warn"],
        "minimap.infoHighlight": p["info"],
        "minimapSlider.background": alpha(p["lineSoft"], "66"),
        "minimapSlider.hoverBackground": alpha(p["line"], "99"),
        "minimapSlider.activeBackground": alpha(p["line"], "cc"),
        "minimapGutter.addedBackground": p["ok"],
        "minimapGutter.modifiedBackground": p["chart"],
        "minimapGutter.deletedBackground": p["error"],

        "editorOverviewRuler.border": p["lineSoft"],
        "editorOverviewRuler.background": p["editor"],
        "editorOverviewRuler.findMatchForeground": p["searchBg"],
        "editorOverviewRuler.rangeHighlightForeground": alpha(p["chart"], "80"),
        "editorOverviewRuler.selectionHighlightForeground": p["selBg"],
        "editorOverviewRuler.wordHighlightForeground": p["chart"],
        "editorOverviewRuler.wordHighlightStrongForeground": p["sea"],
        "editorOverviewRuler.wordHighlightTextForeground": alpha(p["chart"], "80"),
        "editorOverviewRuler.modifiedForeground": p["chart"],
        "editorOverviewRuler.addedForeground": p["ok"],
        "editorOverviewRuler.deletedForeground": p["error"],
        "editorOverviewRuler.errorForeground": p["error"],
        "editorOverviewRuler.warningForeground": p["warn"],
        "editorOverviewRuler.infoForeground": p["info"],
        "editorOverviewRuler.bracketMatchForeground": p["brass"],
        "editorOverviewRuler.cursorForeground": p["caret"],

        # ---------------------------------------------------- diff / merge --
        "diffEditor.insertedTextBackground": alpha(p["ok"], "33"),
        "diffEditor.insertedTextBorder": alpha(p["ok"], "80"),
        "diffEditor.removedTextBackground": alpha(p["error"], "33"),
        "diffEditor.removedTextBorder": alpha(p["error"], "80"),
        "diffEditor.insertedLineBackground": p["diffIns"],
        "diffEditor.removedLineBackground": p["diffDel"],
        "diffEditor.border": p["lineSoft"],
        "diffEditor.diagonalFill": alpha(p["lineSoft"], "55"),
        "diffEditor.unchangedRegionBackground": p["panelInset"],
        "diffEditor.unchangedRegionForeground": p["inkMuted"],
        "diffEditor.unchangedRegionShadow": alpha(p["abyss"], "66"),
        "diffEditor.unchangedCodeBackground": p["panelInset"],
        "merge.currentHeaderBackground": alpha(p["sea"], "55"),
        "merge.currentContentBackground": alpha(p["sea"], "22"),
        "merge.incomingHeaderBackground": alpha(p["brass"], "55"),
        "merge.incomingContentBackground": alpha(p["brass"], "22"),
        "merge.commonHeaderBackground": alpha(p["inkMuted"], "44"),
        "merge.commonContentBackground": p["panelInset"],
        "merge.border": p["lineSoft"],

        # -------------------------------------------------------- terminal --
        "terminal.background": p["editor"],
        "terminal.foreground": s["text"],
        "terminal.border": p["lineSoft"],
        "terminal.selectionBackground": p["selBg"],
        "terminal.selectionForeground": p["selFg"],
        "terminal.inactiveSelectionBackground": alpha(p["selBg"], "66"),
        "terminalCursor.foreground": p["caret"],
        "terminalCursor.background": p["editor"],
        "terminal.tab.activeBorder": s["keyword"],
        "terminalCommandDecoration.defaultBackground": p["inkMuted"],
        "terminalCommandDecoration.successBackground": p["ok"],
        "terminalCommandDecoration.errorBackground": p["error"],
        "terminalStickyScroll.background": p["editor"],
        "terminalStickyScroll.border": p["lineSoft"],
        "terminalStickyScrollHover.background": p["caretRow"],
        "terminalOverviewRuler.cursorForeground": p["caret"],
        "terminalOverviewRuler.findMatchForeground": p["searchBg"],

        # --------------------------------------------------- status / menus --
        "statusBar.background": p["panel"],
        "statusBar.foreground": p["ink"],
        "statusBar.border": p["lineSoft"],
        "statusBar.noFolderBackground": p["panelInset"],
        "statusBar.noFolderForeground": p["inkSoft"],
        "statusBar.noFolderBorder": p["lineSoft"],
        "statusBar.debuggingBackground": p["brass"],
        "statusBar.debuggingForeground": on_accent,
        "statusBar.debuggingBorder": p["brassBright"],
        "statusBarItem.hoverBackground": p["panelRaised"],
        "statusBarItem.hoverForeground": p["ink"],
        "statusBarItem.activeBackground": p["lineSoft"],
        "statusBarItem.prominentBackground": p["btnBg"],
        "statusBarItem.prominentForeground": p["btnFg"],
        "statusBarItem.prominentHoverBackground": hx(btn_hover),
        "statusBarItem.errorBackground": p["error"],
        "statusBarItem.errorForeground": on_accent,
        "statusBarItem.warningBackground": p["warn"],
        "statusBarItem.warningForeground": on_accent,
        "statusBarItem.remoteBackground": p["panelRaised"],
        "statusBarItem.remoteForeground": p["sea"],
        "statusBarItem.offlineBackground": p["panelInset"],
        "statusBarItem.offlineForeground": p["inkMuted"],
        "statusBarItem.focusBorder": p["brass"],

        "titleBar.activeBackground": p["panel"],
        "titleBar.activeForeground": p["ink"],
        "titleBar.inactiveBackground": p["panelInset"],
        "titleBar.inactiveForeground": p["inkMuted"],
        "titleBar.border": p["lineSoft"],

        "menu.background": p["panelRaised"],
        "menu.foreground": p["ink"],
        "menu.selectionBackground": p["tabSelected"],
        "menu.selectionForeground": p["ink"],
        "menu.selectionBorder": p["brass"],
        "menu.border": p["line"],
        "menu.separatorBackground": p["lineSoft"],
        "menu.shadow": alpha(p["abyss"], "66"),
        "menubar.selectionBackground": p["panelRaised"],
        "menubar.selectionForeground": p["ink"],
        "menubar.selectionBorder": p["lineSoft"],

        "notifications.background": p["panelRaised"],
        "notifications.foreground": p["ink"],
        "notifications.border": p["line"],
        "notifications.buttonBackground": p["btnBg"],
        "notifications.buttonForeground": p["btnFg"],
        "notifications.buttonHoverBackground": hx(btn_hover),
        "notificationCenterHeader.background": p["panelInset"],
        "notificationCenterHeader.foreground": p["ink"],
        "notificationCenterHeader.border": p["lineSoft"],
        "notificationsErrorIcon.foreground": p["error"],
        "notificationsWarningIcon.foreground": p["warn"],
        "notificationsInfoIcon.foreground": p["info"],
        "notificationLink.foreground": p["chart"],

        "panel.background": p["panel"],
        "panel.border": p["lineSoft"],
        "panelTitle.activeBorder": s["keyword"],
        "panelTitle.activeForeground": p["ink"],
        "panelTitle.inactiveForeground": p["inkMuted"],
        "panelTitle.border": p["lineSoft"],
        "panelSection.border": p["lineSoft"],
        "panelSectionHeader.background": p["panelInset"],
        "panelSectionHeader.foreground": p["ink"],
        "panelSectionHeader.border": p["lineSoft"],
        "panelInput.border": p["lineSoft"],
        "panelStickyScroll.background": p["panel"],
        "panelStickyScroll.border": p["lineSoft"],
        "panelStickyScroll.shadow": alpha(p["abyss"], "66"),
        "outputView.background": p["panelInset"],
        "outputViewStickyScroll.background": p["panelInset"],
        "problemsPanel.background": p["panel"],
        "problemsPanel.border": p["lineSoft"],
        "problemsErrorIcon.foreground": p["error"],
        "problemsWarningIcon.foreground": p["warn"],
        "problemsInfoIcon.foreground": p["info"],
        "problemsPanel.deeplink.foreground": p["chart"],

        "peekView.border": p["brass"],
        "peekViewEditor.background": p["panelInset"],
        "peekViewEditor.matchHighlightBackground": alpha(p["searchBg"], "55"),
        "peekViewEditor.matchHighlightBorder": p["searchBg"],
        "peekViewEditorGutter.background": p["gutter"],
        "peekViewEditorStickyScroll.background": p["panelInset"],
        "peekViewResult.background": p["panel"],
        "peekViewResult.fileForeground": p["ink"],
        "peekViewResult.lineForeground": p["inkMuted"],
        "peekViewResult.matchHighlightBackground": alpha(p["searchBg"], "55"),
        "peekViewResult.selectionBackground": p["tabSelected"],
        "peekViewResult.selectionForeground": p["ink"],
        "peekViewTitle.background": p["panelRaised"],
        "peekViewTitleDescription.foreground": p["inkMuted"],
        "peekViewTitleLabel.foreground": p["ink"],

        "quickInput.background": p["panelRaised"],
        "quickInput.foreground": p["ink"],
        "quickInputList.focusBackground": p["tabSelected"],
        "quickInputList.focusForeground": p["ink"],
        "quickInputList.focusIconForeground": p["sea"],
        "quickInputList.focusDescriptionForeground": p["inkSoft"],
        "quickInputTitle.background": p["panelInset"],
        "pickerGroup.border": p["lineSoft"],
        "pickerGroup.foreground": p["sea"],

        # ------------------------------------------------------ vcs / debug --
        "gitDecoration.addedResourceForeground": p["ok"],
        "gitDecoration.modifiedResourceForeground": p["chart"],
        "gitDecoration.deletedResourceForeground": p["error"],
        "gitDecoration.renamedResourceForeground": p["sea"],
        "gitDecoration.stageModifiedResourceForeground": s["doc"],
        "gitDecoration.stageDeletedResourceForeground": p["error"],
        "gitDecoration.untrackedResourceForeground": p["ok"],
        "gitDecoration.ignoredResourceForeground": p["inkMuted"],
        "gitDecoration.conflictingResourceForeground": p["error"],
        "gitDecoration.submoduleResourceForeground": p["inkSoft"],
        "debugToolBar.background": p["panelRaised"],
        "debugToolBar.border": p["lineSoft"],
        "debugIcon.breakpointForeground": p["error"],
        "debugIcon.breakpointDisabledForeground": p["disabledFg"],
        "debugIcon.breakpointUnverifiedForeground": p["inkMuted"],
        "debugIcon.breakpointCurrentStackframeForeground": p["brass"],
        "debugIcon.breakpointStackframeForeground": p["chart"],
        "debugIcon.startForeground": p["ok"],
        "debugIcon.pauseForeground": p["warn"],
        "debugIcon.stopForeground": p["error"],
        "debugIcon.disconnectForeground": p["error"],
        "debugIcon.restartForeground": p["sea"],
        "debugIcon.stepOverForeground": p["chart"],
        "debugIcon.stepIntoForeground": p["chart"],
        "debugIcon.stepOutForeground": p["chart"],
        "debugIcon.stepBackForeground": p["chart"],
        "debugIcon.continueForeground": p["sea"],
        "debugConsoleInputIcon.foreground": p["sea"],
        "debugTokenExpression.name": s["field"],
        "debugTokenExpression.value": s["string"],
        "debugTokenExpression.string": s["string"],
        "debugTokenExpression.boolean": s["number"],
        "debugTokenExpression.number": s["number"],
        "debugTokenExpression.error": p["error"],
        "debugView.exceptionLabelForeground": on_accent,
        "debugView.exceptionLabelBackground": p["error"],
        "debugView.stateLabelForeground": p["inkSoft"],
        "debugView.stateLabelBackground": p["panelInset"],
        "testing.iconPassed": p["ok"],
        "testing.iconFailed": p["error"],
        "testing.iconErrored": p["error"],
        "testing.iconQueued": p["inkMuted"],
        "testing.iconUnset": p["inkMuted"],
        "testing.iconSkipped": p["inkMuted"],

        # ----------------------------------------------- settings/welcome ----
        "settings.headerForeground": p["ink"],
        "settings.modifiedItemIndicator": p["sea"],
        "settings.dropdownBackground": p["panelRaised"],
        "settings.dropdownForeground": p["ink"],
        "settings.dropdownBorder": p["line"],
        "settings.dropdownListBorder": p["line"],
        "settings.checkboxBackground": p["panelInset"],
        "settings.checkboxForeground": p["ink"],
        "settings.checkboxBorder": p["line"],
        "settings.textInputBackground": p["panelInset"],
        "settings.textInputForeground": p["ink"],
        "settings.textInputBorder": p["line"],
        "settings.textInputPlaceholderForeground": p["inkMuted"],
        "settings.numberInputBackground": p["panelInset"],
        "settings.numberInputForeground": p["ink"],
        "settings.numberInputBorder": p["line"],
        "settings.focusedRowBackground": p["panelRaised"],
        "settings.focusedRowBorder": p["brass"],
        "settings.rowHoverBackground": p["panelInset"],
        "settings.headerBorder": p["lineSoft"],
        "settings.sashBorder": p["lineSoft"],
        "welcomePage.background": p["editor"],
        "welcomePage.tileBackground": p["panelRaised"],
        "welcomePage.tileHoverBackground": p["lineSoft"],
        "welcomePage.tileBorder": p["lineSoft"],
        "welcomePage.progress.background": p["panelInset"],
        "welcomePage.progress.foreground": p["sea"],
        "welcomePage.buttonBackground": p["btnBg"],
        "welcomePage.buttonForeground": p["btnFg"],
        "welcomePage.buttonHoverBackground": hx(btn_hover),
        "walkThrough.embeddedEditorBackground": p["panelInset"],
        "extensionButton.prominentBackground": p["btnBg"],
        "extensionButton.prominentForeground": p["btnFg"],
        "extensionButton.prominentHoverBackground": hx(btn_hover),
        "extensionBadge.remoteBackground": p["sea"],
        "extensionBadge.remoteForeground": on_accent,
        "extensionIcon.starForeground": p["brass"],
        "extensionIcon.verifiedForeground": p["sea"],
        "extensionIcon.preReleaseForeground": p["chart"],
        "extensionIcon.sponsorForeground": p["buoy"],
    }

    # Terminal ANSI palette: identical to the Zed/JetBrains mapping.
    ansi = {
        "Black": "#3A4A57" if d else "#44515C",
        "Red": s["constant"],
        "Green": s["string"],
        "Yellow": s["annotation"],
        "Blue": s["property"],
        "Magenta": s["param"],
        "Cyan": s["type"],
        "White": s["text"],
    }
    bright = {
        "Black": p["inkMuted"],
        "Red": s["keyword"],
        "Green": s["doc"],
        "Yellow": s["enum"],
        "Blue": s["field"],
        "Magenta": s["func"],
        "Cyan": s["tag"],
        "White": p["whale"],
    }
    for name, color in ansi.items():
        colors[f"terminal.ansi{name}"] = color
    for name, color in bright.items():
        colors[f"terminal.ansiBright{name}"] = color

    return {key: "#" + value.lstrip("#").lower() for key, value in colors.items()}


# --------------------------------------------------------------- token styles --
def tok(name, scopes, color, bold=False, italic=False, underline=False, strikethrough=False):
    if isinstance(scopes, str):
        scopes = [scopes]
    parts = [word for word, on in (
        ("bold", bold), ("italic", italic), ("underline", underline), ("strikethrough", strikethrough)
    ) if on]
    settings = {"foreground": hx(color)}
    if parts:
        settings["fontStyle"] = " ".join(parts)
    return {"name": name, "scope": scopes, "settings": settings}


def build_token_colors(p):
    s = p["syntax"]
    text, kw, stg, num = s["text"], s["keyword"], s["string"], s["number"]
    com, doc, typ, iface = s["comment"], s["doc"], s["type"], s["iface"]
    fun, par, fld, sta = s["func"], s["param"], s["field"], s["static"]
    con, ann, enm = s["constant"], s["annotation"], s["enum"]
    op, pun, pro = s["operator"], s["punct"], s["property"]
    pre, tag, atn = s["preproc"], s["tag"], s["attrName"]
    loc = s.get("local", text)
    return [
        # Comments
        tok("Comments", ["comment", "punctuation.definition.comment"], com, italic=True),
        tok("Documentation comments and docstrings",
            ["comment.block.documentation", "comment.line.documentation",
             "comment.documentation", "string.quoted.docstring"], doc, italic=True),
        # Strings, chars, numbers, constants
        tok("Strings", ["string", "punctuation.definition.string",
                        "string.quoted", "string.template", "string.unquoted"], stg),
        tok("Character literals", ["constant.character"], stg, italic=True),
        tok("Regex and escape sequences",
            ["string.regexp", "constant.character.escape", "constant.other.placeholder"], num),
        tok("Numbers", ["constant.numeric", "keyword.other.unit"], num),
        tok("Constants", ["constant", "constant.language", "constant.other",
                          "support.constant", "variable.other.constant"], con, bold=True),
        # Keywords, preprocessor, operators
        tok("Keywords and storage", ["keyword", "storage"], kw, bold=True),
        tok("Preprocessor and macros",
            ["meta.preprocessor", "keyword.control.directive", "keyword.control.preprocessor",
             "punctuation.definition.preprocessor", "entity.name.function.preprocessor",
             "support.function.macro", "meta.macro", "entity.name.function.macro",
             "keyword.other.macro"], pre, bold=True),
        tok("Operators", ["keyword.operator", "punctuation.accessor"], op),
        # Types, interfaces, enums, namespaces
        tok("Types, classes and structs",
            ["entity.name.type", "entity.name.class", "entity.name.struct",
             "support.type", "support.class", "storage.type.primitive",
             "storage.type.built-in", "entity.other.inherited-class"], typ, bold=True),
        tok("Interfaces and traits",
            ["entity.name.type.interface", "entity.name.interface",
             "support.type.interface", "storage.type.interface"], iface, bold=True),
        tok("Enums, enum members and exceptions",
            ["entity.name.type.enum", "entity.name.enum", "support.type.enum",
             "variable.other.enummember", "constant.language.enum",
             "support.class.exception", "support.type.exception",
             "entity.name.type.exception"], enm, bold=True),
        tok("Type parameters", ["entity.name.type.parameter", "meta.type.parameters"], typ, italic=True),
        tok("Namespaces and packages",
            ["entity.name.namespace", "entity.name.package", "support.module"], pun, italic=True),
        tok("Modules", ["entity.name.module"], pun),
        # Functions, parameters, variables
        tok("Functions and methods",
            ["entity.name.function", "support.function", "variable.function",
             "meta.function-call entity.name.function"], fun),
        tok("Built-in functions",
            ["support.function.builtin", "support.function.magic"], fun, italic=True),
        tok("Parameters", ["variable.parameter", "meta.function.parameters variable"], par, italic=True),
        tok("Language variables (self/this)",
            ["variable.language", "variable.special"], par, bold=True, italic=True),
        tok("Variables",
            ["variable", "variable.other", "variable.other.readwrite",
             "variable.other.local", "variable.other.object", "support.variable"], loc),
        tok("Fields and members",
            ["variable.other.member", "variable.other.field",
             "entity.name.variable.field", "meta.field.declaration variable.other.member"], fld),
        tok("Static fields and globals",
            ["variable.other.static", "entity.name.variable.static",
             "variable.other.global"], sta, bold=True),
        tok("Properties and keys",
            ["support.type.property-name", "meta.object-literal.key",
             "variable.other.property", "variable.other.object.property",
             "entity.name.property"], pro),
        tok("YAML keys", ["entity.name.tag.yaml"], pro),
        tok("Decorators and annotations",
            ["meta.decorator", "entity.name.function.decorator", "punctuation.decorator",
             "storage.type.annotation", "meta.annotation", "keyword.other.annotation",
             "entity.name.function.annotation"], ann, italic=True),
        tok("Labels", ["entity.name.label", "keyword.other.label",
                       "punctuation.definition.label", "meta.goto-label"], num, italic=True),
        # Tags / attributes / CSS
        tok("Tags", ["entity.name.tag", "punctuation.definition.tag"], tag, bold=True),
        tok("Attributes", ["entity.other.attribute-name"], atn),
        tok("CSS class and id selectors",
            ["entity.other.attribute-name.class", "entity.other.attribute-name.id",
             "entity.other.attribute-name.parent-selector"], pro),
        tok("CSS pseudo selectors",
            ["entity.other.attribute-name.pseudo-class",
             "entity.other.attribute-name.pseudo-element"], pre),
        # Punctuation; brackets fall back to keyword coral when bracket-pair
        # colourisation is off (workbench colours supply the rainbow cycle).
        tok("Punctuation", ["punctuation", "meta.brace", "meta.bracket"], pun),
        tok("Brackets", ["punctuation.bracket", "punctuation.section.brackets",
                         "punctuation.section.parens", "punctuation.section.block",
                         "punctuation.section.class", "punctuation.section.function"], kw),
        # Markdown / links / diff markup
        tok("Markdown headings", ["markup.heading", "entity.name.section"], typ, bold=True),
        tok("Markdown bold", ["markup.bold"], text, bold=True),
        tok("Markdown italic", ["markup.italic"], text, italic=True),
        tok("Markdown bold italic",
            ["markup.bold markup.italic", "markup.italic markup.bold"], text, bold=True, italic=True),
        tok("Links", ["markup.underline.link", "string.other.link",
                      "string.other.link.title", "string.other.link.description"], pro),
        tok("Markdown raw and fenced code",
            ["markup.inline.raw", "markup.raw", "markup.fenced_code"], stg),
        tok("Markdown quotes", ["markup.quote"], com, italic=True),
        tok("Markdown lists", ["punctuation.definition.list"], pun),
        tok("Markdown strikethrough", ["markup.strikethrough"], p["inkMuted"], strikethrough=True),
        tok("Diff and markup insertions", ["markup.inserted", "meta.inserted"], p["ok"]),
        tok("Diff and markup deletions", ["markup.deleted", "meta.deleted"], p["error"]),
        tok("Diff and markup changes", ["markup.changed"], num),
        tok("Diff headers", ["meta.diff.header", "meta.diff.header.from-file",
                             "meta.diff.header.to-file"], com, italic=True),
        tok("Diff ranges", ["meta.diff.range", "meta.diff.index"], p["chart"]),
        # Invalid
        tok("Invalid", ["invalid"], p["error"]),
        tok("Deprecated", ["invalid.deprecated"], p["inkMuted"], strikethrough=True),
        tok("Broken or illegal", ["invalid.broken", "invalid.illegal"], p["error"]),
    ]


def sem(color, bold=False, italic=False):
    out = {"foreground": hx(color)}
    if bold:
        out["bold"] = True
    if italic:
        out["italic"] = True
    return out


def build_semantic_tokens(p):
    s = p["syntax"]
    loc = s.get("local", s["text"])
    return {
        "namespace": sem(s["punct"], italic=True),
        "class": sem(s["type"], bold=True),
        "type": sem(s["type"], bold=True),
        "struct": sem(s["type"], bold=True),
        "interface": sem(s["iface"], bold=True),
        "enum": sem(s["enum"], bold=True),
        "typeParameter": sem(s["type"], italic=True),
        "parameter": sem(s["param"], italic=True),
        "variable": sem(loc),
        "variable.readonly": sem(s["constant"], bold=True),
        "variable.static": sem(s["static"], bold=True),
        "property": sem(s["property"]),
        "enumMember": sem(s["enum"], bold=True),
        "event": sem(s["constant"]),
        "function": sem(s["func"]),
        "method": sem(s["func"]),
        "macro": sem(s["preproc"], bold=True),
        "decorator": sem(s["annotation"], italic=True),
        "label": sem(s["number"], italic=True),
        "comment": sem(s["comment"], italic=True),
        "string": sem(s["string"]),
        "keyword": sem(s["keyword"], bold=True),
        "modifier": sem(s["keyword"], bold=True),
        "number": sem(s["number"]),
        "regexp": sem(s["number"]),
        "operator": sem(s["operator"]),
    }


def build_theme(p):
    return {
        "$schema": "vscode://schemas/color-theme",
        "name": p["name"],
        "type": "dark" if p["dark"] else "light",
        "semanticHighlighting": True,
        "colors": build_colors(p),
        "tokenColors": build_token_colors(p),
        "semanticTokenColors": build_semantic_tokens(p),
    }


# --------------------------------------------------------------- package json --
def build_package():
    themes = []
    for p in THEMES:
        tid = theme_id(p["name"])
        themes.append({
            "id": tid,
            "label": p["name"],
            "uiTheme": "vs-dark" if p["dark"] else "vs",
            "path": f"./themes/{tid}-color-theme.json",
        })
    return {
        "name": EXTENSION_NAME,
        "displayName": "Pequod Nautical Themes",
        "description": (
            "Three Moby-Dick-inspired themes: Pequod Night (abyssal dark), "
            "Nantucket Parchment (light sea chart) and Ahab's Storm "
            "(high-contrast dark). Generated from the same canonical palettes "
            "as the JetBrains, Zed and T3 Code ports."
        ),
        "version": plugin_version(),
        "publisher": PUBLISHER,
        "license": "MIT",
        "engines": {"vscode": "^1.85.0"},
        "categories": ["Themes"],
        "keywords": ["theme", "color-theme", "dark", "light", "high-contrast",
                     "nautical", "moby-dick"],
        "repository": {
            "type": "git",
            "url": "https://github.com/WillCraig/pequod-theme",
        },
        "bugs": {"url": "https://github.com/WillCraig/pequod-theme/issues"},
        "homepage": "https://github.com/WillCraig/pequod-theme",
        "icon": "icon.png",
        "galleryBanner": {"color": "#0D1F2E", "theme": "dark"},
        "contributes": {"themes": themes},
    }


# ------------------------------------------------------------------ checks --
CONTRAST_PAIRS = [
    ("foreground", "editor.background", 7.0),
    ("descriptionForeground", "editor.background", 4.5),
    ("descriptionForeground", "panel.background", 4.5),
    ("editorLineNumber.foreground", "editor.background", 4.5),
    ("breadcrumb.foreground", "breadcrumb.background", 4.5),
    ("tab.activeForeground", "tab.activeBackground", 4.5),
    ("tab.inactiveForeground", "tab.inactiveBackground", 4.5),
    ("tab.hoverForeground", "tab.hoverBackground", 4.5),
    ("tab.unfocusedActiveForeground", "tab.unfocusedActiveBackground", 4.5),
    ("list.activeSelectionForeground", "list.activeSelectionBackground", 4.5),
    ("list.inactiveSelectionForeground", "list.inactiveSelectionBackground", 4.5),
    ("list.hoverForeground", "list.hoverBackground", 4.5),
    ("button.foreground", "button.background", 4.5),
    ("button.foreground", "button.hoverBackground", 4.5),
    ("button.secondaryForeground", "button.secondaryBackground", 4.5),
    ("badge.foreground", "badge.background", 4.5),
    ("input.foreground", "input.background", 7.0),
    ("input.placeholderForeground", "input.background", 4.5),
    ("dropdown.foreground", "dropdown.background", 4.5),
    ("statusBar.foreground", "statusBar.background", 4.5),
    ("statusBar.debuggingForeground", "statusBar.debuggingBackground", 4.5),
    ("statusBarItem.prominentForeground", "statusBarItem.prominentBackground", 4.5),
    ("statusBarItem.errorForeground", "statusBarItem.errorBackground", 4.5),
    ("statusBarItem.warningForeground", "statusBarItem.warningBackground", 4.5),
    ("terminal.foreground", "terminal.background", 7.0),
    ("editorWidget.foreground", "editorWidget.background", 4.5),
    ("editorSuggestWidget.foreground", "editorSuggestWidget.background", 4.5),
    ("editorSuggestWidget.selectedForeground", "editorSuggestWidget.selectedBackground", 4.5),
    ("notifications.foreground", "notifications.background", 4.5),
    ("notifications.buttonForeground", "notifications.buttonBackground", 4.5),
    ("notifications.buttonForeground", "notifications.buttonHoverBackground", 4.5),
    ("peekViewTitleLabel.foreground", "peekViewTitle.background", 4.5),
    ("peekViewResult.selectionForeground", "peekViewResult.selectionBackground", 4.5),
    ("quickInput.foreground", "quickInput.background", 4.5),
    ("quickInputList.focusForeground", "quickInputList.focusBackground", 4.5),
    ("menu.foreground", "menu.background", 4.5),
    ("menu.selectionForeground", "menu.selectionBackground", 4.5),
    ("extensionButton.prominentForeground", "extensionButton.prominentBackground", 4.5),
    ("extensionButton.prominentForeground", "extensionButton.prominentHoverBackground", 4.5),
    ("debugView.exceptionLabelForeground", "debugView.exceptionLabelBackground", 4.5),
]


def check_theme(theme, p):
    hex_re = re.compile(r"^#[0-9a-f]{6}([0-9a-f]{2})?$")
    assert theme["name"] == p["name"]
    assert theme["type"] == ("dark" if p["dark"] else "light")
    assert theme["semanticHighlighting"] is True
    assert "editor.background" in theme["colors"]
    for key, value in theme["colors"].items():
        assert hex_re.match(value), f"{theme['name']}: colors.{key} = {value}"
    assert len(theme["colors"]) > 150, f"{theme['name']}: only {len(theme['colors'])} colours"
    for rule in theme["tokenColors"]:
        assert rule["name"] and rule["scope"] and rule["settings"]
        assert hex_re.match(rule["settings"]["foreground"]), (
            f"{theme['name']}: tokenColors {rule['name']} = {rule['settings']}"
        )
        if "fontStyle" in rule["settings"]:
            allowed = {"bold", "italic", "underline", "strikethrough"}
            assert set(rule["settings"]["fontStyle"].split()) <= allowed, rule["name"]
    for token, style in theme["semanticTokenColors"].items():
        assert hex_re.match(style["foreground"]), f"{theme['name']}: semantic {token} = {style}"
    for fg, bg, minimum in CONTRAST_PAIRS:
        ratio = contrast(theme["colors"][fg], theme["colors"][bg])
        assert ratio >= minimum, (
            f"{theme['name']}: {fg} on {bg} is {ratio:.2f}:1 (needs {minimum}:1)"
        )
    # Every syntax colour stays >= 7:1 on the editor and readable on the
    # current-line tint (JetBrains holds the same floor on the editor).
    for token, color in p["syntax"].items():
        on_editor = contrast(color, p["editor"])
        assert on_editor >= 7.0, (
            f"{theme['name']}: syntax.{token} on editor is {on_editor:.2f}:1 (needs 7:1)"
        )
        on_line = contrast(color, p["caretRow"])
        assert on_line >= 4.5, (
            f"{theme['name']}: syntax.{token} on line highlight is {on_line:.2f}:1 (needs 4.5:1)"
        )


def main():
    VSCODE.mkdir(parents=True, exist_ok=True)
    THEMES_DIR.mkdir(parents=True, exist_ok=True)

    themes = []
    for p in THEMES:
        theme = build_theme(p)
        check_theme(theme, p)
        themes.append((theme_id(p["name"]), theme))

    package = build_package()
    package_ids = {t["id"] for t in package["contributes"]["themes"]}
    assert package_ids == {tid for tid, _ in themes}
    for t in package["contributes"]["themes"]:
        assert t["uiTheme"] in ("vs", "vs-dark", "hc-black")
        assert t["path"] == f"./themes/{t['id']}-color-theme.json"
    assert package["version"] == plugin_version()

    stale = {path.stem for path in THEMES_DIR.glob("*-color-theme.json")}
    keep = {f"{tid}-color-theme" for tid, _ in themes}
    for stem in sorted(stale - keep):
        path = THEMES_DIR / f"{stem}.json"
        path.unlink()
        print("removed stale", path.relative_to(ROOT))

    for tid, theme in themes:
        path = THEMES_DIR / f"{tid}-color-theme.json"
        path.write_text(json.dumps(theme, indent=2) + "\n")
        ratios = [contrast(theme["colors"][fg], theme["colors"][bg])
                  for fg, bg, _ in CONTRAST_PAIRS]
        syntax_min = min(contrast(c, p["editor"])
                         for p in THEMES if theme_id(p["name"]) == tid
                         for c in p["syntax"].values())
        print(f"wrote {path.relative_to(ROOT)}  {theme['name']:22s} {theme['type']:5s} "
              f"colors={len(theme['colors'])} token-rules={len(theme['tokenColors'])} "
              f"semantic={len(theme['semanticTokenColors'])} "
              f"ui-min-contrast={min(ratios):.2f}:1 syntax-min={syntax_min:.2f}:1")

    package_path = VSCODE / "package.json"
    package_path.write_text(json.dumps(package, indent=2) + "\n")
    print("wrote", package_path.relative_to(ROOT))

    # Files the marketplace package needs inside the extension root. Keep
    # them synced from the canonical copies instead of hand-maintaining.
    for src, dst in (
        ("LICENSE", "LICENSE"),
        ("CHANGELOG.md", "CHANGELOG.md"),
        ("docs/preview.png", "preview.png"),
    ):
        shutil.copyfile(ROOT / src, VSCODE / dst)
        print("synced", (VSCODE / dst).relative_to(ROOT))
    assert (VSCODE / "icon.png").is_file(), "vscode/icon.png is missing"


if __name__ == "__main__":
    main()
