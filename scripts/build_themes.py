#!/usr/bin/env python3
"""Generate and validate Google Antigravity dark-themes plugin JSON files.

Originally inspired by coluracetam/dark-themes (MIT), refined for long-session
readability with translucent layered surfaces and subtle Home ambient SVG glows.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent

THEMES: list[dict[str, Any]] = [
    {
        "id": "blue-terminal",
        "label": "Blue Terminal",
        "mode": "dark",
        "seeds": {
            "background": "#070b18",
            "foreground": "#b8dcff",
            "primary": "#59a2ff",
            "primaryForeground": "#050914",
            "codeForeground": "#78d2ff",
            "sidebar": "#0c1328e6",
            "card": "#101a34d9",
            "homeGlow": "#4d94ff1f",
            "border": "#7ab4ff24",
            "cardBorder": "#7ab4ff2e",
            "link": "#78b8ff",
            "success": "#6ce0a8",
            "warning": "#f2be6b",
            "error": "#ff7a96",
            "sidebarStrong": "#121d3af0",
            "cardStrong": "#162344f0",
            "borderStrong": "#8ec2ff47",
            "cardBorderStrong": "#8ec2ff59",
        },
        "syntax": {
            "comment": "#6b91bf",
            "punctuation": "#759bc7",
            "property": "#8cc4ff",
            "deleted": "#ff7a96",
            "inserted": "#7be0b8",
            "tag": "#ff7a96",
            "constant": "#f2be6b",
            "number": "#f2be6b",
            "string": "#7be0b8",
            "attrName": "#8cc4ff",
            "builtin": "#78d2ff",
            "operator": "#7cb2f5",
            "variable": "#c2e0ff",
            "attrValue": "#7be0b8",
            "keyword": "#b49cff",
            "function": "#5ec2ff",
            "className": "#ffd28a",
            "regex": "#f59e6c",
        },
        "wallpapers": {
            "home": {
                "src": "assets/blue-home.svg",
                "rendering": "auto",
                "opacity": 0.9,
            }
        },
    },
    {
        "id": "green-terminal",
        "label": "Green Terminal",
        "mode": "dark",
        "seeds": {
            "background": "#060c08",
            "foreground": "#b2e6bf",
            "primary": "#2ec272",
            "primaryForeground": "#040a06",
            "codeForeground": "#72e392",
            "sidebar": "#0a150ee6",
            "card": "#0f1e15d9",
            "homeGlow": "#2ec2721a",
            "border": "#74e08e1f",
            "cardBorder": "#74e08e29",
            "link": "#5ce09e",
            "success": "#7ee08e",
            "warning": "#e6c873",
            "error": "#eb8a7c",
            "sidebarStrong": "#112218f0",
            "cardStrong": "#15291df0",
            "borderStrong": "#8ae8a340",
            "cardBorderStrong": "#8ae8a352",
        },
        "syntax": {
            "comment": "#619972",
            "punctuation": "#6ba37c",
            "property": "#85d69b",
            "deleted": "#eb8a7c",
            "inserted": "#7ee08e",
            "tag": "#eb8a7c",
            "constant": "#e6c873",
            "number": "#e6c873",
            "string": "#9ee88e",
            "attrName": "#85d69b",
            "builtin": "#7ce0c8",
            "operator": "#74c48b",
            "variable": "#bce8c7",
            "attrValue": "#7ee08e",
            "keyword": "#5fd4b8",
            "function": "#5ee88b",
            "className": "#f0d68a",
            "regex": "#e8a86b",
        },
        "wallpapers": {
            "home": {
                "src": "assets/green-home.svg",
                "rendering": "auto",
                "opacity": 0.9,
            }
        },
    },
    {
        "id": "dark-dune",
        "label": "Dark Dune",
        "mode": "dark",
        "seeds": {
            "background": "#2a2826",
            "foreground": "#eee6dd",
            "primary": "#d2b297",
            "primaryForeground": "#1f1c19",
            "codeForeground": "#e8c49a",
            "sidebar": "#31363be6",
            "card": "#383532d9",
            "homeGlow": "#d2b29724",
            "border": "#d2b29724",
            "cardBorder": "#d2b29733",
            "link": "#a1c0eb",
            "success": "#92cf9c",
            "warning": "#f7e062",
            "error": "#fda1a0",
            "sidebarStrong": "#383e45f0",
            "cardStrong": "#403e3bf0",
            "borderStrong": "#d2b29747",
            "cardBorderStrong": "#d2b29759",
        },
        "syntax": {
            "comment": "#b6aba0",
            "punctuation": "#c2b6aa",
            "property": "#d2b297",
            "deleted": "#fda1a0",
            "inserted": "#92cf9c",
            "tag": "#ffa090",
            "constant": "#ffbd59",
            "number": "#ffbd59",
            "string": "#92cf9c",
            "attrName": "#e2c4a8",
            "builtin": "#63d0df",
            "operator": "#cabab4",
            "variable": "#f0e8df",
            "attrValue": "#a6d9a8",
            "keyword": "#e79cfe",
            "function": "#a1c0eb",
            "className": "#f7e062",
            "regex": "#ffa37d",
        },
        "wallpapers": {
            "home": {
                "src": "assets/dark-dune-home.svg",
                "rendering": "auto",
                "opacity": 0.9,
            }
        },
    },
]

RESERVED_DARK_LABELS = {
    "Default",
    "Catppuccin",
    "Everforest",
    "Gruvbox Material",
    "Default Dark",
    "Legacy Dark",
    "Dracula",
    "Monokai",
    "Nord",
    "One Dark Pro",
    "Solarized Dark",
    "Tokyo Night",
    "Vesper",
}

CORE_SEED_KEYS = {"background", "foreground", "primary", "primaryForeground", "codeForeground"}
EXTRA_SEED_KEYS = {
    "sidebar",
    "card",
    "homeGlow",
    "border",
    "cardBorder",
    "link",
    "success",
    "warning",
    "error",
    "sidebarStrong",
    "cardStrong",
    "borderStrong",
    "cardBorderStrong",
}
SYNTAX_KEYS = {
    "comment",
    "punctuation",
    "property",
    "deleted",
    "inserted",
    "tag",
    "constant",
    "number",
    "string",
    "attrName",
    "builtin",
    "operator",
    "variable",
    "attrValue",
    "keyword",
    "function",
    "className",
    "regex",
}

OPAQUE_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
ALPHA_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?$")
ALLOWED_PLUGIN_KEYS = {
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}


def composite_over(fg: str, bg: str) -> str:
    if len(fg) == 7:
        return fg
    alpha = int(fg[7:9], 16) / 255.0
    out = [round(int(fg[i : i + 2], 16) * alpha + int(bg[i : i + 2], 16) * (1.0 - alpha)) for i in (1, 3, 5)]
    return "#" + "".join(f"{min(255, max(0, c)):02x}" for c in out)


def relative_luminance(color: str) -> float:
    channels = [int(color[i : i + 2], 16) / 255.0 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(a: str, b: str) -> float:
    low, high = sorted((relative_luminance(a), relative_luminance(b)))
    return (high + 0.05) / (low + 0.05)


def rgb_distance(a: str, b: str) -> float:
    return math.sqrt(sum((int(a[i : i + 2], 16) - int(b[i : i + 2], 16)) ** 2 for i in (1, 3, 5)))


def validate_svg_file(svg_path: Path, label: str) -> list[str]:
    errors: list[str] = []
    if not svg_path.is_file():
        return [f"{label} missing: {svg_path}"]
    raw = svg_path.read_bytes()
    if len(raw) > 512 * 1024:
        errors.append(f"{label} exceeds 512 KiB: {len(raw)} bytes")
    text = raw.decode("utf-8")
    if "<!DOCTYPE" in text or "<!ENTITY" in text:
        errors.append(f"{label} must not contain a DTD internal subset")
    root_el = ET.fromstring(text)
    if root_el.tag != "{http://www.w3.org/2000/svg}svg":
        errors.append(f"{label} unexpected root tag: {root_el.tag}")
    return errors


def validate_theme(theme: dict[str, Any], raw_bytes: bytes, seen_ids: set[str], seen_labels: set[str]) -> list[str]:
    errors: list[str] = []
    tid = theme["id"]

    if len(raw_bytes) > 64 * 1024:
        errors.append(f"{tid}: exceeds 64 KiB ({len(raw_bytes)} bytes)")
    if tid in seen_ids:
        errors.append(f"{tid}: duplicate id")
    seen_ids.add(tid)

    label = theme["label"]
    if label in RESERVED_DARK_LABELS:
        errors.append(f"{tid}: reserved built-in label {label!r}")
    if label in seen_labels:
        errors.append(f"{tid}: duplicate label {label!r}")
    seen_labels.add(label)

    allowed_top = {"id", "label", "mode", "seeds", "syntax", "wallpapers"}
    unknown_top = set(theme.keys()) - allowed_top
    if unknown_top:
        errors.append(f"{tid}: unexpected top-level keys {sorted(unknown_top)}")
    if theme["mode"] != "dark":
        errors.append(f"{tid}: expected mode 'dark', got {theme['mode']!r}")

    seeds = theme["seeds"]
    expected_seeds = CORE_SEED_KEYS | EXTRA_SEED_KEYS
    if set(seeds.keys()) != expected_seeds:
        errors.append(f"{tid}: seed key mismatch {sorted(set(seeds.keys()) ^ expected_seeds)}")
    for key in CORE_SEED_KEYS:
        if not OPAQUE_HEX_RE.match(seeds[key]):
            errors.append(f"{tid}: core seed {key} must be opaque #rrggbb, got {seeds[key]!r}")
    for key in EXTRA_SEED_KEYS:
        if not ALPHA_HEX_RE.match(seeds[key]):
            errors.append(f"{tid}: extra seed {key} must be #rrggbb[aa], got {seeds[key]!r}")

    syntax = theme["syntax"]
    if set(syntax.keys()) != SYNTAX_KEYS:
        errors.append(f"{tid}: syntax key mismatch {sorted(set(syntax.keys()) ^ SYNTAX_KEYS)}")
    for key, val in syntax.items():
        if not OPAQUE_HEX_RE.match(val):
            errors.append(f"{tid}: syntax.{key} must be opaque #rrggbb, got {val!r}")

    for surface_key, wp in theme.get("wallpapers", {}).items():
        if surface_key not in {"home", "chat", "chatColumn"}:
            errors.append(f"{tid}: invalid wallpaper surface {surface_key!r}")
            continue
        src = wp.get("src", "")
        wp_path = (REPO_ROOT / src).resolve()
        if not str(wp_path).startswith(str(REPO_ROOT.resolve())):
            errors.append(f"{tid}: wallpaper {surface_key} escapes plugin root: {src!r}")
        else:
            errors.extend(validate_svg_file(wp_path, f"{tid} wallpaper.{surface_key}"))

    bg = seeds["background"]
    surfaces = {
        "background": bg,
        "sidebar": composite_over(seeds["sidebar"], bg),
        "card": composite_over(seeds["card"], bg),
        "sidebarStrong": composite_over(seeds["sidebarStrong"], bg),
        "cardStrong": composite_over(seeds["cardStrong"], bg),
    }

    for sname, scolor in surfaces.items():
        ratio = contrast_ratio(seeds["foreground"], scolor)
        if ratio < 4.5:
            errors.append(f"{tid}: foreground on {sname} is {ratio:.2f}:1 (< 4.5:1)")
    pr = contrast_ratio(seeds["primaryForeground"], seeds["primary"])
    if pr < 4.5:
        errors.append(f"{tid}: primaryForeground on primary is {pr:.2f}:1 (< 4.5:1)")

    for token_name in ("codeForeground", "link", "success", "warning", "error"):
        for sname in ("background", "card", "cardStrong"):
            ratio = contrast_ratio(seeds[token_name], surfaces[sname])
            if ratio < 4.5:
                errors.append(f"{tid}: {token_name} on {sname} is {ratio:.2f}:1 (< 4.5:1)")

    for key, val in syntax.items():
        for sname in ("background", "card", "cardStrong"):
            ratio = contrast_ratio(val, surfaces[sname])
            if ratio < 4.5:
                errors.append(f"{tid}: syntax.{key} on {sname} is {ratio:.2f}:1 (< 4.5:1)")

    for token_name in ("error", "warning"):
        dist = rgb_distance(seeds[token_name], seeds["foreground"])
        if dist <= 60:
            errors.append(f"{tid}: {token_name} too close to foreground (distance={dist:.1f})")

    return errors


def validate_manifest_and_logo(root: Path) -> list[str]:
    errors: list[str] = []
    manifest_path = root / "plugin.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    unknown = set(manifest.keys()) - ALLOWED_PLUGIN_KEYS
    if unknown:
        errors.append(f"plugin.json has unknown keys: {sorted(unknown)}")
    logo_rel = manifest.get("logo")
    if logo_rel:
        errors.extend(validate_svg_file(root / logo_rel, "logo SVG"))
    return errors


def install_bundle(src_root: Path, dst_root: Path) -> None:
    if dst_root.exists():
        shutil.rmtree(dst_root)
    dst_root.mkdir(parents=True, exist_ok=True)
    for rel in ("plugin.json", "README.md", "LICENSE"):
        shutil.copy2(src_root / rel, dst_root / rel)
    for subdir in ("assets", "themes"):
        shutil.copytree(src_root / subdir, dst_root / subdir)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--install",
        type=Path,
        default=None,
        help="Optional runtime plugin directory to sync (e.g. ~/.gemini/config/plugins/dark-themes)",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Validate existing theme files without rewriting",
    )
    args = parser.parse_args()

    themes_dir = REPO_ROOT / "themes"
    errors = validate_manifest_and_logo(REPO_ROOT)

    if not args.check_only:
        if themes_dir.exists():
            shutil.rmtree(themes_dir)
        themes_dir.mkdir(parents=True, exist_ok=True)
        for theme in THEMES:
            out_path = themes_dir / f"{theme['id']}.json"
            out_path.write_text(json.dumps(theme, indent=2) + "\n", encoding="utf-8")

    theme_files = sorted(themes_dir.glob("*.json"))
    if not theme_files:
        errors.append("no theme JSON files found in themes/")
    if len(theme_files) > 32:
        errors.append(f"plugin has {len(theme_files)} themes (limit is 32)")

    seen_ids: set[str] = set()
    seen_labels: set[str] = set()
    for path in theme_files:
        raw = path.read_bytes()
        theme = json.loads(raw.decode("utf-8"))
        if theme.get("id") != path.stem:
            errors.append(f"{path.name}: id {theme.get('id')!r} does not match filename stem {path.stem!r}")
        errors.extend(validate_theme(theme, raw, seen_ids, seen_labels))

        seeds = theme["seeds"]
        bg = seeds["background"]
        card_eff = composite_over(seeds["card"], bg)
        fg_bg = contrast_ratio(seeds["foreground"], bg)
        fg_card = contrast_ratio(seeds["foreground"], card_eff)
        pri = contrast_ratio(seeds["primaryForeground"], seeds["primary"])
        com = contrast_ratio(theme["syntax"]["comment"], card_eff)
        print(
            f"  {path.name:22s}  bg={bg}  card={seeds['card']}  "
            f"fg={fg_bg:5.2f}/{fg_card:5.2f}:1  pri={pri:5.2f}:1  cmt={com:4.2f}:1  ({len(raw)} B)"
        )

    if errors:
        print("\nValidation failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"\nOK: {len(theme_files)} themes, plugin.json, and SVG assets passed all checks.")

    if args.install is not None:
        install_bundle(REPO_ROOT, args.install.expanduser())
        print(f"Installed runtime bundle to {args.install.expanduser()}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
