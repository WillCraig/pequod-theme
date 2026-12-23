# Pequod Nautical Themes for T3 Code

> *"Call me Ishmael..."* — Herman Melville, *Moby-Dick*

Three Moby-Dick-inspired themes for [T3 Code](https://github.com/pingdotgg/t3code) — abyssal sea blues, storm greys, weathered brass and rope, bone and ivory scrimshaw, faded parchment charts, lantern amber — and a white whale watching over your code.

- **Pequod Night** — dark abyssal sea
- **Nantucket Parchment** — light sea-chart parchment
- **Ahab's Storm** — high-contrast storm dark

These are the T3 Code counterparts of the [JetBrains Pequod themes](https://github.com/WillCraig/pequod-theme) (see that repo for palette tables, contrast notes and the rendered preview). Every color is generated from the same canonical palettes as the JetBrains and Zed themes, so the ports cannot drift apart: every key UI text pair is WCAG ≥ 4.5:1 and the main editor text ≥ 7:1.

The three files in [`themes/`](themes/) carry one shared T3 Code **collection** (`pequod-nautical-themes`, *Pequod Nautical Themes*) and each maps the Pequod syntax palette onto T3 Code's code/diff token types.

## Install

### Full collection — colors, variants and code syntax

In T3 Code **web or desktop**, open **Settings → Appearance → Add theme**, then drag in (or **Choose files** for) all three files from `themes/`:

- `themes/pequod-night.json`
- `themes/nantucket-parchment.json`
- `themes/ahabs-storm.json`

Because they share a collection, T3 Code shows them as one **Pequod Nautical Themes** card with **Pequod Night**, **Nantucket Parchment** and **Ahab's Storm** variants. The card's variant circles pick a specific variant; selecting the card itself uses the first light and dark variants in the collection (import the files one at a time in the order above if you want Pequod Night to be the default dark — they still group by their shared collection id). Importing the files also carries the Pequod syntax colors into code blocks and diffs.

Importing them one at a time also works — they group by their shared collection id.

### Environment theme default

From the repo root, publish a variant to T3 Code's `themes/` directory and switch connected web/desktop clients to it:

```bash
t3 theme set t3/themes/pequod-night.json
t3 theme set t3/themes/nantucket-parchment.json
t3 theme set t3/themes/ahabs-storm.json
```

Published environment themes are single themes in current T3 Code: the theme file's `collection` grouping and `syntax` block are not served by the environment-theme API, so those two only take effect through **Add theme** above. Use any built-in or other published theme in **Settings → Appearance** to switch back.

## Notes

- `themes/*.json` are **generated — do not edit them here.** Palettes live in the canonical repo (`tools/generate_themes.py`); run `python3 tools/generate_t3.py` there to regenerate, and see [`tools/generate_t3.py`](https://github.com/WillCraig/pequod-theme/blob/main/tools/generate_t3.py) for the full role mapping. Please file issues and PRs in the canonical repo too.
- Full T3 Code color roles are set (window/chrome, toolbar, surfaces, sidebar rows, message bubbles, inputs, focus, accents, status surfaces, search matches, terminal, code backgrounds), plus the Pequod syntax palette (comments, keywords, strings, types, functions, parameters, tags, properties, diffs, Markdown).
- Two JetBrains details have no T3 Code theme equivalent: the whale editor watermark / empty-frame artwork (imported theme JSON carries no background image) and rainbow brackets (T3 Code has a single punctuation role; keyword coral is used for brackets, as in the Zed port).

## License

MIT — see [LICENSE](../LICENSE). *Moby-Dick* is in the public domain; all artwork in the canonical repo is original.

*“There she blows! …”*
