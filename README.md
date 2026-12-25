# Dark Themes for Google Antigravity

A UI theme plugin for Google Antigravity featuring nine neon, terminal-style dark themes — red, orange, yellow, green, cyan, blue, purple, pink, and white — companion to [coluracetam/dark-themes](https://github.com/coluracetam/dark-themes) for Claude Code.

## Themes

| Label | File / ID | Feel |
| --- | --- | --- |
| Blue Terminal | `blue-terminal` | Vibrant electric blue phosphor |
| Cyan Terminal | `cyan-terminal` | Neon cyan phosphor |
| Green Terminal | `green-terminal` | Classic phosphor green (`terminal` in the Claude Code mod) |
| Orange Terminal | `orange-terminal` | Glowing amber-orange |
| Pink Terminal | `pink-terminal` | Neon rose pink |
| Purple Terminal | `purple-terminal` | Electric purple |
| Red Terminal | `red-terminal` | Pure neon red |
| White Terminal | `white-terminal` | Clean monochrome white |
| Yellow Terminal | `yellow-terminal` | Bright yellow phosphor |

All nine themes use solid, tinted dark terminal surfaces with clearly separated sidebars, translucent neon-tinted hairlines, full 18-token Prism syntax highlighting, and Strong contrast overrides (`sidebarStrong`, `cardStrong`, `borderStrong`, `cardBorderStrong`).

## Install

Clone this repository and install the runtime plugin bundle into `~/.gemini/config/plugins/dark-themes/`:

```bash
git clone https://github.com/coluracetam/antigravity-dark-themes.git
cd antigravity-dark-themes
python3 scripts/build_themes.py --check-only --install ~/.gemini/config/plugins/dark-themes
```

Or manually copy `plugin.json`, `themes/`, `assets/`, `README.md`, and `LICENSE` into:
- **macOS / Linux:** `~/.gemini/config/plugins/dark-themes/`
- **Windows:** `%USERPROFILE%\.gemini\config\plugins\dark-themes\`

Then open **Customizations > Plugins > Dark Themes** and click **Apply** on any theme card under **Themes**, or switch anytime under **Settings > Appearance > Preset** (revert to `Default` there whenever you like).

## Differences from the Claude Code mod

Google Antigravity UI theme plugins are declarative JSON bundles (`seeds`, `syntax`, and optional `wallpapers`) without a runtime JavaScript hook, so there is no `/dark-theme` slash command, live picker pane, or chat-prose monospace `fontFamily` override.

## Regenerating or switching depths

Run the generator and contrast validator script to rebuild `themes/` (supports `darker`, `black`, `original`, or `all`):

```bash
python3 scripts/build_themes.py --depth darker
```

To rebuild and sync directly into your local Antigravity plugin folder:

```bash
python3 scripts/build_themes.py --depth darker --install ~/.gemini/config/plugins/dark-themes
```

The script validates schema keys, hex formats, size limits (<= 64 KiB per file, <= 32 themes), reserved built-in label collisions, Euclidean color separation for warnings/errors, and WCAG AA contrast thresholds across every theme and surface.

## License

[MIT](LICENSE)
