# Dark Themes for Google Antigravity

A UI theme plugin for Google Antigravity featuring three refined, low-fatigue dark themes — **Blue Terminal**, **Green Terminal**, and **Dark Dune** (inspired by COSMIC Desktop's *Dunes Dark*) — companion to [coluracetam/dark-themes](https://github.com/coluracetam/dark-themes) for Claude Code.

## Themes

| Label | File / ID | Feel |
| --- | --- | --- |
| Blue Terminal | `blue-terminal` | Deep midnight navy, breathable ice-blue prose, luminous electric blue accents, subtle ambient Home glow |
| Green Terminal | `green-terminal` | Deep CRT phosphor-slate green, velvety mint prose, emerald accents, subtle ambient Home glow |
| Dark Dune | `dark-dune` | Warm umber and slate surfaces matching COSMIC Desktop's *Dunes Dark*, desert-sandstone accent, subtle dune horizon Home wallpaper |

Both terminal themes and Dark Dune pair translucent layered surfaces (`sidebar`, `card`, `sidebarStrong`, `cardStrong`), whisper-thin tinted hairlines, full 18-token Prism syntax highlighting, and subtle SVG wallpapers on the Home screen while keeping Chat crisp and distraction-free.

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

## Rebuilding & Validating

```bash
python3 scripts/build_themes.py
python3 scripts/build_themes.py --install ~/.gemini/config/plugins/dark-themes
```

The script validates schema keys, hex formats, size limits (<= 64 KiB per theme, <= 512 KiB per SVG), SVG well-formedness, reserved built-in label collisions, Euclidean separation for warnings/errors, and WCAG AA contrast thresholds across composited surfaces and all 18 syntax tokens.

## License

[MIT](LICENSE)
