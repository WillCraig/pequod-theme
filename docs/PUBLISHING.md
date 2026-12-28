# Publishing Pequod Nautical Themes 1.1.0

The GitHub release is the source of truth for release artifacts:
<https://github.com/WillCraig/pequod-theme/releases/tag/v1.1.0>

| Target | Artifact | Status on 2026-12-27 |
| --- | --- | --- |
| JetBrains Marketplace | `pequod-theme-1.1.0.zip` | Blocked: needs a JetBrains account / vendor profile / permanent token (or manual upload) |
| Zed extension store | `WillCraig/pequod-theme-zed` @ `b3e16b2` | Mirror synced; PR to `zed-industries/extensions` must be opened by a human (see below) |
| VS Code Marketplace / Open VSX | `vscode/` → `pequod-theme-vscode.vsix` | Scaffold ready; CI builds the `.vsix` artifact; publishing needs publisher namespaces and tokens (human, see below) |
| T3 Code | `pequod-theme-t3-1.1.0.zip` | Published as a release asset; T3 Code has no public theme registry, so install via **Settings → Appearance → Add theme** |

## JetBrains Marketplace

1. Sign in at <https://plugins.jetbrains.com/author/me> and accept the
   JetBrains Marketplace Developer Agreement / create the vendor profile if
   prompted.
2. Either upload manually via **Upload plugin** using
   `pequod-theme-1.1.0.zip`, or create a permanent token at
   <https://plugins.jetbrains.com/author/me/tokens> (Marketplace API scope)
   and let the agent/API upload the plugin and future versions.

Listing details:

- **Plugin:** `com.willcraig.pequod.themes` — Pequod Nautical Themes 1.1.0
- **License:** MIT — <https://opensource.org/licenses/MIT>
- **Source code:** <https://github.com/WillCraig/pequod-theme>
- **Tags:** Theme, Editor Color Schemes, User Interface
- **Media:** `docs/preview.png` (2880×2196 palette/code preview); real IDE
  screenshots are recommended by the Marketplace listing guidelines.
- **Change notes:** already embedded in the plugin zip from the 1.1.0 release.

New-plugin upload API (official endpoint used by
`JetBrains/plugin-repository-rest-client`; requires a permanent token and an
existing Marketplace vendor profile):

```bash
export PUBLISH_TOKEN=...   # never commit this
curl -sS -X POST https://plugins.jetbrains.com/api/plugins/intellij/upload \
  -H "Authorization: Bearer $PUBLISH_TOKEN" \
  -F "file=@pequod-theme-1.1.0.zip" \
  -F "licenseUrl=https://opensource.org/licenses/MIT" \
  -F "channel=" \
  -F "isHidden=false" \
  -F "tags=Theme" \
  -F "tags=Editor Color Schemes" \
  -F "tags=User Interface"
```

Once the plugin exists, later versions can be uploaded with
`./gradlew publishPlugin` (with `PUBLISH_TOKEN` in the environment) or the
`/api/updates/upload` endpoint.

## Zed extension store

The Zed contribution policy (`zed-industries/extensions` `AI_POLICY.md`) does
not allow autonomous agents to contribute to that repository, and PR comments
must be written by the human author. The mirror repo is public, licensed MIT
and ready; a human should open the PR:

```bash
gh repo fork zed-industries/extensions --clone
cd extensions
git checkout -b add-pequod-theme
git submodule add https://github.com/WillCraig/pequod-theme-zed extensions/pequod-theme

# Add these lines to extensions.toml in alphabetical order
# (after [penumbra-plus], before [peppermint-theme]):
[pequod-theme]
submodule = "extensions/pequod-theme"
version = "1.1.0"

# Sort extensions.toml and .gitmodules the way CI expects
corepack pnpm install
corepack pnpm sort-extensions

git add extensions.toml .gitmodules extensions/pequod-theme
git commit -m "Add Pequod Nautical Themes"
git push -u origin add-pequod-theme
gh pr create --repo zed-industries/extensions
```

Checklist before opening the PR:

- Submodule commit is `b3e16b2` on `WillCraig/pequod-theme-zed` `main`
  (HTTPS URL, not SSH).
- `extensions.toml` version `1.1.0` matches `extension.toml` in the mirror.
- Extension id is `pequod-theme` (suffix `-theme`, as required for theme
  extensions).
- Dev-extension test in Zed 1.33 was performed with the theme loaded; see
  `zed/screenshots/`.
- Write the PR description and any replies yourself, in your own words.

## VS Code Marketplace / Open VSX

The VS Code extension lives in `vscode/` and is generated from the canonical
palettes (`python3 tools/generate_vscode.py`). Unlike Zed, no separate mirror
repo is required: both registries consume the same `.vsix`, which CI also
builds as the `pequod-theme-vscode` workflow artifact.

1. Create a publisher namespace matching `"publisher": "willcraig"` in
   `vscode/package.json` on the
   [VS Code Marketplace](https://marketplace.visualstudio.com/manage) and
   [Open VSX](https://open-vsx.org/user-settings/namespaces) (or update the
   `PUBLISHER` constant in `tools/generate_vscode.py` and rerun it).
2. Build the package locally if needed:

   ```bash
   cd vscode
   npx @vscode/vsce package --out ../pequod-theme-vscode.vsix
   ```

3. Publish (tokens are never committed):

   ```bash
   # VS Code Marketplace — Azure DevOps PAT with Marketplace > Manage scope
   npx @vscode/vsce publish --packagePath ../pequod-theme-vscode.vsix -p "$VSCE_PAT"
   # Open VSX — token from https://open-vsx.org/user-settings/tokens
   npx ovsx publish ../pequod-theme-vscode.vsix -p "$OVSX_TOKEN"
   ```

4. Attach `pequod-theme-vscode.vsix` to the matching GitHub release so it is
   installable without an account.

## T3 Code

`pequod-theme-t3-1.1.0.zip` contains the three generated theme JSON files plus
`t3/README.md`. Import all three via **Settings → Appearance → Add theme** to
get the grouped **Pequod Nautical Themes** collection and Pequod syntax
colours. T3 Code's built-in theme search reads Open VSX, so listing the VS Code
format package on Open VSX (see the previous section) covers both T3 Code
theme search and VS Code-compatible editors; it needs the Open VSX token and
publisher namespace.
