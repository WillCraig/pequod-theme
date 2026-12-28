# Pequod Nautical Themes for VS Code

> *"Call me Ishmael..."* — Herman Melville, *Moby-Dick*

Three Moby-Dick-inspired themes for Visual Studio Code and VS Code-compatible editors — abyssal sea blues, storm greys, weathered brass and rope, bone and ivory scrimshaw, faded parchment charts, lantern amber — and a white whale watching over your editor.

- **Pequod Night** — dark abyssal sea
- **Nantucket Parchment** — light sea-chart parchment
- **Ahab's Storm** — high-contrast storm dark

These are the VS Code counterparts of the [JetBrains Pequod themes](https://github.com/WillCraig/pequod-theme) (see that repo for palette tables, contrast notes and the other ports). Every colour is generated from the same canonical palettes as the JetBrains, Zed and T3 Code themes, so the ports cannot drift apart: every syntax colour is WCAG ≥ 7:1 against its editor background, and the workbench text pairs meet 4.5:1.

## Preview

![Pequod Nautical Themes — palette and code preview](preview.png)

## Install

**From the VS Code Marketplace / Open VSX (once published):** open Extensions (`Ctrl+Shift+X`), search for **Pequod Nautical Themes**, install, then pick a variant with **Preferences: Color Theme** (`Ctrl+K Ctrl+T`).

**From a `.vsix` file:** download the release asset or build it from source (below), then either run:

```bash
code --install-extension pequod-theme-vscode.vsix
```

or open Extensions → `...` → **Install from VSIX...** and choose the file.

Then pick **Pequod Night**, **Nantucket Parchment** or **Ahab's Storm** in the color theme picker. `Ahab's Storm` is a dark theme with high-contrast colors rather than a separate VS Code high-contrast UI mode.

**From source (development):**

```bash
cd vscode
npx @vscode/vsce package --out ../pequod-theme-vscode.vsix
code --extensionDevelopmentPath="$PWD"
```

## Notes

- `themes/*.json` and `package.json` are **generated — do not edit them here.** Palettes live in the canonical repo (`tools/generate_themes.py`); run `python3 tools/generate_vscode.py` there to regenerate, and see `tools/generate_vscode.py` for the full role and TextMate-scope mapping.
- Full workbench coverage (activity bar, sidebar, tabs, panels, terminal ANSI, status bar, menus, notifications, diffs, merges, debug, tests, settings and welcome page) plus TextMate token colours and semantic token colours for Java, Kotlin, Python, JS/TS, Rust, Go, JSON, YAML, Markdown, XML/HTML and SQL.
- Rainbow brackets: curly = coral, square = cyan, round = violet through `editorBracketHighlight` (VS Code cycles these by nesting depth).
- The whale editor watermark / empty-frame artwork is JetBrains-only: VS Code themes cannot add editor background images. Everything else maps from the shared palettes.
- Please file issues and PRs in the [canonical repo](https://github.com/WillCraig/pequod-theme).

## License

MIT — see [LICENSE](LICENSE). *Moby-Dick* is in the public domain; all artwork in the canonical repo is original.

*“There she blows! …”*
