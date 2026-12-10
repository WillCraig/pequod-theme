# Pequod Nautical Themes

> *“Call me Ishmael. Some years ago — never mind how long precisely — having little or no money in my purse, and nothing particular to interest me on shore, I thought I would sail about a little and see the watery part of the world.”*
> — Herman Melville, *Moby-Dick*

Three Moby-Dick-inspired themes for IntelliJ IDEA and other JetBrains IDEs: abyssal sea blues, storm greys, weathered brass and rope, bone and ivory scrimshaw, faded parchment charts, lantern amber — and a white whale watching over your editor.

Built as a proper IntelliJ Platform theme plugin (UI theme `.theme.json` + matching editor color schemes). Reduced-code, full contrast: every primary text/syntax pair is WCAG ≥ 4.5:1, tuned for real all-day coding.

## Preview

![Pequod Nautical Themes — palette and code preview](docs/preview.png)

*Rendered preview of all three variants: core palette, a Java sample in each theme's syntax colors, search/selection/error/warning chips, and the brass progress bar. Regenerate with `python3 tools/generate_preview.py` (see [Development](#development)).*

## Variants

| Variant | Style | UI parent | Editor parent | Background art |
|---|---|---|---|---|
| **Pequod Night** | Dark abyssal sea | Darcula | Darcula | Faint whale engraving in editor + chart-whale frame |
| **Nantucket Parchment** | Light sea-chart parchment | IntelliJ (Light) | Default | Faint sepia whale on parchment |
| **Ahab's Storm** | High-contrast storm dark | Darcula | Darcula | None — deliberately plain/calm |

### Pequod Night (dark)

| Token | Hex | Token | Hex |
|---|---|---|---|
| Editor background | `#0D1F2E` | Ink (text) | `#DCE8E4` (13.3:1) |
| Gutter | `#0A1A28` | Ink soft | `#ACC3C6` |
| Panel | `#102636` | Brass (buttons/progress) | `#D9A441` / bright `#EFC25E` |
| Panel raised | `#17344B` | Sea-teal accent | `#5FB8A6` |
| Line / border | `#22455F` | Chart blue | `#7FB3D9` |
| Bone / ivory | `#EDE3C8` / `#F6F0DD` | Buoy red-orange | `#E07A5F` |
| Error / warning / ok | `#F0716B` / `#E8B34B` / `#8FBE6F` | Selection | `#1F4E68` on `#F6F0DD` |
| Caret / caret row | `#EFC25E` / `#132E44` | Line numbers | `#7593A3` |

Syntax: keywords `#EFA83C` bold · strings `#A9C08B` · numbers `#ED9C6B` · comments `#82A5B1` italic · types `#6FC7B8` · functions `#EDE3C8` · fields `#A9CCE3` · parameters `#C0AFDF` · annotations `#E8B34B` · constants `#F6F0DD` bold.

### Nantucket Parchment (light)

| Token | Hex | Token | Hex |
|---|---|---|---|
| Editor background | `#F8F1DD` | Ink (text) | `#22333E` (11.6:1) |
| Gutter | `#F0E5C6` | Panel / raised | `#F1E7CB` / `#FBF5E4` |
| Line / border | `#BFA87E` | Brass | `#8A5A12` (buttons `#7A4E0E`) |
| Sea-teal | `#12656A` | Chart blue | `#2F6690` |
| Buoy | `#B4502E` | Error / ok | `#B3372E` / `#4A7C3A` |
| Selection | `#A9BFA5` on `#142A33` | Line numbers | `#6E5C3C` |

Syntax: keywords `#8A5A12` · strings `#4C6B2F` · numbers `#A44E1F` · comments `#556E62` · types `#12656A` · functions `#5E4B8B` · fields `#2F5D7C` · parameters `#6B5B7E` · constants `#8A3324`.

### Ahab's Storm (high contrast)

| Token | Hex | Token | Hex |
|---|---|---|---|
| Editor background | `#04070C` | Ink (text) | `#FFFFFF` (20.2:1) |
| Panel / raised | `#0A121E` / `#12202F` | Brass / caret / selection | `#FFC94D` (fg `#000000`) |
| Line / border | `#4A7191` | Sea-teal | `#3FE0BE` |
| Chart blue | `#7EC8FF` | Error / ok | `#FF7A6B` / `#7CE38B` |

Syntax: keywords `#FFC94D` · strings `#AEE28F` · numbers `#FF9E6B` · comments `#AAC4D4` · types `#3FE0BE` · functions `#FFF6DE` · parameters `#D8BEFF` · fields `#7EC8FF`. Worst text/background pair in this variant is 9.75:1.

## What's inside

- **Full New UI coverage** — tool windows, editor tabs, trees, lists, tables, popups/menus, completion, parameter info, status bar + breadcrumbs, main toolbar, buttons (brass default buttons), inputs, combo boxes, scrollbars, sliders, tabs with brass underline, notifications, tooltips, welcome screen, recent projects, run/debugger panels, VCS log graph, diff/merge, the profiler, and more.
- **Thorough editor schemes** (~180 attributes each) for Java, Kotlin, Python, JavaScript/TypeScript, Rust, Go, JSON, YAML, Markdown, XML/HTML, SQL and generic languages — plus console/ANSI colors (16-color palette + bright variants), diff & merge colors, debugger breakpoint/current-line colors, search highlights, matched-brace, inlay hints, hyperlinks, live templates, and error (wave), warning (wave), weak-warning/info (dotted underline) and deprecated (strikethrough) styles.
- **Original artwork** — the white-whale editor watermark, empty-frame chart art, and plugin icon are generated SVGs (`tools/generate_assets.py`), faint enough to code over. Ahab's Storm ships without background images if you prefer it perfectly plain.
- **Themed details** — brass progress bars, nautical icon tints (`ColorPalette`), themed selection colors for icons, brass search-match highlighting, and a lantern-amber TODO chip.

## Install

Requires a JetBrains IDE based on IntelliJ Platform **2024.2 or newer** (builds `242`–`252.*`).

**From a built plugin zip:**

1. Build it (or use a release artifact):
   ```bash
   ./gradlew buildPlugin
   ```
2. In the IDE: **Settings → Plugins → ⚙ (gear) → Install Plugin from Disk…** and select `build/distributions/pequod-theme-1.0.0.zip`.
3. Restart if prompted, then **Settings → Appearance & Behavior → Appearance → Theme** → pick **Pequod Night**, **Nantucket Parchment**, or **Ahab's Storm**. The matching editor color scheme is selected automatically ("… Theme default" entries in the Editor color scheme dropdown).

**For development:**

```bash
./gradlew runIde     # launches a sandbox IDE with the themes installed
./gradlew buildPlugin verifyPlugin
```

## Development

The theme JSON files, editor schemes, artwork and preview are all generated from Python sources — edit the generators, re-run them, rebuild:

```bash
python3 tools/generate_themes.py    # themes/*.theme.json + colors/*.xml (+ contrast report)
python3 tools/generate_assets.py    # SVG artwork under src/main/resources/icons/
python3 tools/generate_preview.py   # docs/preview.svg (+ .html; PNG via cairosvg)
./gradlew buildPlugin verifyPlugin
```

Notes for contributors:

- Editor scheme resources are named `*.xml` (not `.icls`): the platform's bundled-scheme loader appends `.xml` to extension paths that don't already end with it.
- Scheme parents must be `Darcula` or `Default` — other builtin scheme names (e.g. "High contrast") don't resolve through `DefaultColorSchemesManager` and break bundled-scheme loading.
- CI (`.github/workflows/build.yml`) runs `buildPlugin` + `verifyPlugin` on every push and pull request.

## License

MIT — see [LICENSE](LICENSE). *Moby-Dick* is in the public domain; all artwork in this repo is original.

*“There she blows! …”*
