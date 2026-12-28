# Changelog

## 1.1.0 — 2026-12-27

Dracula-Colorful-inspired syntax rework (Will's favorite palette direction), plus Zed and T3 Code ports from the same canonical palettes:

- **Three nautical themes** — **Pequod Night** (dark abyssal sea), **Nantucket Parchment** (light sea-chart parchment) and **Ahab's Storm** (high-contrast storm dark), each with full UI coverage and a matching editor colour scheme.
- **Every syntax category has its own vivid, saturated hue** — coral keywords, kelp-green strings, lantern-orange numbers, bioluminescent-cyan types, aqua interfaces, squid-violet functions, orchid parameters, chart-blue fields, harpoon-red constants, lantern-yellow annotations, lime enums, magenta preprocessor — translated into sea-flavored versions of the Dracula palette (no copied hex values).
- **Contrast raised** — all main syntax colors are ≥7:1 against their editor background (Pequod Night min 7.27:1, Parchment min 7.30:1, Storm min 9.40:1).
- **More colourful UI accents** — squid-violet selection, coral tab underlines, vivid file colors, coral-to-cyan progress bars, rainbow brackets (coral `{}` / cyan `[]` / violet `()`), cyan links and scrollbar thumbs; console ANSI colors remapped to the new hues.
- **Full JetBrains coverage** — themes for tool windows, editor tabs, trees, lists, tables, popups/menus, completion, parameter info, status bar + breadcrumbs, main toolbar, buttons, inputs, combo boxes, scrollbars, sliders, notifications, tooltips, welcome screen, recent projects, run/debugger panels, VCS log graph, diff/merge and profiler; ~180 editor attributes covering Java, Kotlin, Python, JS/TS, Rust, Go, JSON, YAML, Markdown, XML/HTML and SQL; original generated SVG whale/chart artwork.
- **Zed port** — the same three variants for the Zed editor (`zed/themes/pequod.json`, schema v0.2.0), generated from the canonical palettes so JetBrains and Zed colors cannot drift. Full UI surface coverage (tabs, panels, toolbar, title/status bars, scrollbars), syntax captures mapped from the JetBrains schemes (bold/italic preserved), the same console/ANSI palette (dim variants derived toward the editor background), diagnostics, diff and search colors; distributed via the auto-synced `WillCraig/pequod-theme-zed` repo for the Zed extension store. The JetBrains whale watermark artwork and rainbow brackets have no Zed equivalent (no background images; a single bracket capture).
- **Fix Zed theme colour format** — style and syntax colours now carry the leading `#` (`#rrggbbaa`). Zed's RGBA parser requires it; without it, Zed 1.33 silently rejected the theme family and fell back to its default theme. `tools/generate_zed.py` now asserts every colour is `#rrggbbaa` (the published schema alone does not catch bare hex).
- **Real Zed screenshots** — full-window captures of all three variants in Zed 1.33 (`zed/screenshots/`), showing a Rust sample with the project panel, tabs, git gutter, runnable indicator and terminal ANSI palette; embedded in both READMEs and captured with the corrected theme loaded.
- **T3 Code themeset** — the same three variants for [T3 Code](https://github.com/pingdotgg/t3code) as a generated collection (`t3/themes/`, theme file v1): one **Pequod Nautical Themes** card with all three variants, every T3 Code color role mapped from the canonical palettes (window/chrome, toolbar, surfaces, sidebar rows, messages, inputs, focus, accents, status surfaces, search highlights, terminal, code), and the Pequod syntax palette mapped onto T3 Code's Highlights token types so code blocks and diffs use the theme's colors. Every key UI text pair is WCAG ≥ 4.5:1. The JetBrains whale artwork and rainbow brackets have no T3 Code theme equivalent. CI fails if the generated T3 files drift from the palettes.
- **Compatibility** — JetBrains plugin requires IntelliJ Platform 2024.2 or newer (builds 242–263.*). CI runs `buildPlugin` + `verifyPlugin` and checks Zed/T3 generated files for drift.

## 1.0.0

First release — three complete nautical themes with matching editor schemes.

- **Pequod Night** — dark abyssal-sea theme (`#0D1F2E` editor, brass `#D9A441`, ink contrast 13.3:1) with a faint white-whale engraving watermark and chart-whale empty-frame background.
- **Nantucket Parchment** — light sea-chart theme (`#F8F1DD` editor, ink contrast 11.6:1) with a faint sepia whale watermark.
- **Ahab's Storm** — high-contrast storm dark (`#04070C` editor, `#FFFFFF` ink at 20.2:1), intentionally without background imagery.
- Full New UI surface coverage: tool windows, tabs, trees, lists, popups, completion, status bar, main toolbar, buttons, inputs, scrollbars, progress bars, notifications, debugger and VCS colors, and nautical icon tints.
- Editor schemes with ~180 attributes covering Java, Kotlin, Python, JS/TS, Rust, Go, JSON, YAML, Markdown, XML/HTML and SQL, plus console/ANSI, diff/merge, debugger, search-highlight and diagnostic styles.
- Original generated SVG artwork (whale watermark, chart frame art, plugin icon) and a rendered palette/code preview in `docs/`.
- Requires IntelliJ Platform 2024.2+ (builds 242–252.*).
