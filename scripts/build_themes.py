#!/usr/bin/env python3
"""Generate and validate Google Antigravity dark-themes plugin JSON files.

Palettes and depth multipliers are adapted from coluracetam/dark-themes (MIT).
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

DEPTH_MULTIPLIERS: dict[str, tuple[float, float, float, float]] = {
    "black": (0.0, 0.55, 0.36, 0.46),
    "darker": (0.3, 1.0, 0.48, 0.56),
    "original": (1.0, 1.2, 1.0, 1.0),
}

SIDEBAR_STRONG_MULTIPLIERS: dict[str, float] = {
    "black": 0.70,
    "darker": 1.15,
    "original": 1.35,
}

# Exact palettes from coluracetam/dark-themes/hooks/themes.ts
# (Green Terminal's id is normalized from "terminal" to "green-terminal".)
THEMES: list[dict[str, Any]] = [
    {
        "id": "red-terminal",
        "label": "Red Terminal",
        "surfaces": ("#070303", "#0b0505", "#0f0707", "#130909"),
        "text": ("#ff4d4d", "#f53f3f", "#e63a3a"),
        "words": "#ff3d3d",
        "accent": "#ff1f1f",
        "danger": "#ff4fb0",
        "success": "#3fd6a0",
        "warning": "#ffb52e",
        "pro": "#ff8a5c",
        "git": {
            "added": "#3fd6a0",
            "removed": "#ff4fb0",
            "modified": "#ffb52e",
            "merged": "#ff8a5c",
            "closed": "#ff4fb0",
            "conflicting": "#ffb52e",
            "draft": "#e63a3a",
        },
        "glowAlpha": "1a",
    },
    {
        "id": "orange-terminal",
        "label": "Orange Terminal",
        "surfaces": ("#0a0602", "#0f0a05", "#140d07", "#18110a"),
        "text": ("#ff9f3e", "#e37b12", "#c76c10"),
        "words": "#ff8a14",
        "accent": "#ff7300",
        "danger": "#ff4d5e",
        "success": "#4fd68a",
        "warning": "#ffe03a",
        "pro": "#ff9f7a",
        "git": {
            "added": "#4fd68a",
            "removed": "#ff4d5e",
            "modified": "#ffe03a",
            "merged": "#ff9f7a",
            "closed": "#ff4d5e",
            "conflicting": "#ffe03a",
            "draft": "#c76c10",
        },
        "glowAlpha": "1a",
    },
    {
        "id": "yellow-terminal",
        "label": "Yellow Terminal",
        "surfaces": ("#090702", "#0d0b05", "#110e07", "#15120a"),
        "text": ("#ffd60a", "#ccab08", "#998006"),
        "words": "#ffd60a",
        "accent": "#ffc800",
        "danger": "#ff5a52",
        "success": "#5fdc7a",
        "warning": "#ff962e",
        "pro": "#ffb054",
        "git": {
            "added": "#5fdc7a",
            "removed": "#ff5a52",
            "modified": "#ff962e",
            "merged": "#ffb054",
            "closed": "#ff5a52",
            "conflicting": "#ff962e",
            "draft": "#998006",
        },
        "glowAlpha": "17",
    },
    {
        "id": "green-terminal",
        "label": "Green Terminal",
        "surfaces": ("#0a140c", "#0e1a11", "#122015", "#16261a"),
        "text": ("#74e08e", "#58bd72", "#48a05f"),
        "words": None,
        "accent": "#3fd873",
        "danger": "#e0705f",
        "success": "#7fd47f",
        "warning": "#d9b44a",
        "pro": "#5fc9b0",
        "git": {
            "added": "#5fcf7a",
            "removed": "#e0705f",
            "modified": "#d9b44a",
            "merged": "#5fc9b0",
            "closed": "#cf6a5b",
            "conflicting": "#d98f4a",
            "draft": "#48a05f",
        },
        "glowAlpha": "1a",
    },
    {
        "id": "cyan-terminal",
        "label": "Cyan Terminal",
        "surfaces": ("#071314", "#0a1819", "#0e1d1f", "#122325"),
        "text": ("#00e5ff", "#00c1d6", "#009cad"),
        "words": "#00e5ff",
        "accent": "#00c8f0",
        "danger": "#ff5f66",
        "success": "#3dff9e",
        "warning": "#ffc53d",
        "pro": "#5aa8ff",
        "git": {
            "added": "#3dff9e",
            "removed": "#ff5f66",
            "modified": "#ffc53d",
            "merged": "#5aa8ff",
            "closed": "#ff5f66",
            "conflicting": "#ffc53d",
            "draft": "#009cad",
        },
        "glowAlpha": "17",
    },
    {
        "id": "blue-terminal",
        "label": "Blue Terminal",
        "surfaces": ("#0a0f18", "#0c121d", "#0f1622", "#121a28"),
        "text": ("#5cd2ff", "#1fa8ff", "#1496f5"),
        "words": "#3bc4ff",
        "accent": "#1a90ff",
        "danger": "#ff5a5f",
        "success": "#00d4c0",
        "warning": "#ffc02e",
        "pro": "#7a7dff",
        "git": {
            "added": "#00d4c0",
            "removed": "#ff5a5f",
            "modified": "#ffc02e",
            "merged": "#7a7dff",
            "closed": "#f0525a",
            "conflicting": "#ff9340",
            "draft": "#1496f5",
        },
        "glowAlpha": "1f",
    },
    {
        "id": "purple-terminal",
        "label": "Purple Terminal",
        "surfaces": ("#070510", "#0c0915", "#110d1a", "#15111f"),
        "text": ("#cfa0ff", "#ae6df0", "#a366e0"),
        "words": "#b974ff",
        "accent": "#a040ff",
        "danger": "#ff5470",
        "success": "#2fd8b0",
        "warning": "#ffc042",
        "pro": "#ff6ad5",
        "git": {
            "added": "#2fd8b0",
            "removed": "#ff5470",
            "modified": "#ffc042",
            "merged": "#ff6ad5",
            "closed": "#ff5470",
            "conflicting": "#ffc042",
            "draft": "#a366e0",
        },
        "glowAlpha": "1f",
    },
    {
        "id": "pink-terminal",
        "label": "Pink Terminal",
        "surfaces": ("#070305", "#0b0508", "#0f070b", "#13090e"),
        "text": ("#ff4da6", "#f53f9a", "#e63a90"),
        "words": "#ff3d9e",
        "accent": "#ff1f8f",
        "danger": "#ff6a3c",
        "success": "#35d9a8",
        "warning": "#ffc23d",
        "pro": "#b884ff",
        "git": {
            "added": "#35d9a8",
            "removed": "#ff6a3c",
            "modified": "#ffc23d",
            "merged": "#b884ff",
            "closed": "#ff6a3c",
            "conflicting": "#ffc23d",
            "draft": "#e63a90",
        },
        "glowAlpha": "1a",
    },
    {
        "id": "white-terminal",
        "label": "White Terminal",
        "surfaces": ("#101112", "#141516", "#191a1b", "#1e1f20"),
        "text": ("#f2f4f5", "#bfc1c2", "#8c8e8e"),
        "words": "#f2f4f5",
        "accent": "#c9ced2",
        "danger": "#ff6b6b",
        "success": "#5fd38d",
        "warning": "#f2bd4b",
        "pro": "#a9b4c0",
        "git": {
            "added": "#5fd38d",
            "removed": "#ff6b6b",
            "modified": "#f2bd4b",
            "merged": "#a9b4c0",
            "closed": "#ff6b6b",
            "conflicting": "#f2bd4b",
            "draft": "#8c8e8e",
        },
        "glowAlpha": "12",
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


def dim_hex(color: str, factor: float) -> str:
    channels = [round(int(color[i : i + 2], 16) * factor) for i in (1, 3, 5)]
    return "#" + "".join(f"{min(255, max(0, c)):02x}" for c in channels)


def relative_luminance(color: str) -> float:
    channels = [int(color[i : i + 2], 16) / 255.0 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(a: str, b: str) -> float:
    low, high = sorted((relative_luminance(a), relative_luminance(b)))
    return (high + 0.05) / (low + 0.05)


def rgb_distance(a: str, b: str) -> float:
    return math.sqrt(sum((int(a[i : i + 2], 16) - int(b[i : i + 2], 16)) ** 2 for i in (1, 3, 5)))


def build_theme(spec: dict[str, Any], depth: str, multi_depth: bool) -> dict[str, Any]:
    if depth == "darker" and spec["id"] != "green-terminal":
        if spec["id"] in ("red-terminal", "pink-terminal", "purple-terminal"):
            kept = (1.40, 1.65, 1.25, 1.35)
            sb_strong_factor = 1.60
        else:
            kept = (0.90, 1.35, 0.95, 1.10)
            sb_strong_factor = 1.45
    else:
        kept = DEPTH_MULTIPLIERS[depth]
        sb_strong_factor = SIDEBAR_STRONG_MULTIPLIERS[depth]

    s0, s1, s2, s3 = (dim_hex(surf, factor) for surf, factor in zip(spec["surfaces"], kept))
    sidebar_strong = dim_hex(spec["surfaces"][2], sb_strong_factor)
    text_primary, text_secondary, text_muted = spec["text"]
    foreground = spec["words"] or text_primary
    primary = spec["accent"]

    # Prefer the tinted background ink on primary controls when it clears AA;
    # otherwise fall back to whichever of pure black or white has higher contrast.
    if contrast_ratio(s0, primary) >= 4.5:
        primary_foreground = s0
    else:
        primary_foreground = "#000000" if contrast_ratio("#000000", primary) >= contrast_ratio("#ffffff", primary) else "#ffffff"

    theme_id = f"{spec['id']}-{depth}" if multi_depth else spec["id"]
    label = f"{spec['label']} ({depth.title()})" if multi_depth else spec["label"]
    git = spec["git"]

    return {
        "id": theme_id,
        "label": label,
        "mode": "dark",
        "seeds": {
            "background": s0,
            "foreground": foreground,
            "primary": primary,
            "primaryForeground": primary_foreground,
            "codeForeground": text_primary,
            "sidebar": s1,
            "card": s2,
            "homeGlow": f"{primary}{spec['glowAlpha']}",
            "border": f"{text_secondary}3d",
            "cardBorder": f"{text_secondary}36",
            "link": spec["pro"],
            "success": spec["success"],
            "warning": spec["warning"],
            "error": spec["danger"],
            "sidebarStrong": sidebar_strong,
            "cardStrong": s3,
            "borderStrong": f"{text_primary}5c",
            "cardBorderStrong": f"{text_primary}66",
        },
        "syntax": {
            "comment": text_muted,
            "punctuation": text_muted,
            "property": text_secondary,
            "deleted": git["removed"],
            "inserted": git["added"],
            "tag": spec["danger"],
            "constant": spec["warning"],
            "number": spec["warning"],
            "string": git["added"],
            "attrName": text_secondary,
            "builtin": spec["pro"],
            "operator": text_secondary,
            "variable": foreground,
            "attrValue": git["added"],
            "keyword": spec["pro"],
            "function": text_primary,
            "className": spec["warning"],
            "regex": git["conflicting"],
        },
    }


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

    if set(theme.keys()) != {"id", "label", "mode", "seeds", "syntax"}:
        errors.append(f"{tid}: unexpected top-level keys {sorted(theme.keys())}")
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

    surfaces = {
        "background": seeds["background"],
        "sidebar": seeds["sidebar"],
        "card": seeds["card"],
        "sidebarStrong": seeds["sidebarStrong"],
        "cardStrong": seeds["cardStrong"],
    }

    # Body text & primary control text: WCAG AA >= 4.5:1
    for sname, scolor in surfaces.items():
        ratio = contrast_ratio(seeds["foreground"], scolor)
        if ratio < 4.5:
            errors.append(f"{tid}: foreground on {sname} is {ratio:.2f}:1 (< 4.5:1)")
    pr = contrast_ratio(seeds["primaryForeground"], seeds["primary"])
    if pr < 4.5:
        errors.append(f"{tid}: primaryForeground on primary is {pr:.2f}:1 (< 4.5:1)")

    # Accents, inline code, links, status tokens, and syntax tokens: >= 3.0:1 (and warn below 4.5:1)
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

    # Preserve original repo guarantee: error & warning distinct from foreground.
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
        logo_path = root / logo_rel
        if not logo_path.is_file():
            errors.append(f"logo missing: {logo_rel}")
        else:
            raw = logo_path.read_bytes()
            if len(raw) > 512 * 1024:
                errors.append(f"logo exceeds 512 KiB: {len(raw)} bytes")
            text = raw.decode("utf-8")
            if "<!DOCTYPE" in text or "<!ENTITY" in text:
                errors.append("logo SVG must not contain a DTD internal subset")
            root_el = ET.fromstring(text)
            if root_el.tag != "{http://www.w3.org/2000/svg}svg":
                errors.append(f"logo SVG unexpected root tag: {root_el.tag}")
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
        "--depth",
        choices=("darker", "black", "original", "all"),
        default="darker",
        help="Depth multiplier(s) to generate (default: darker)",
    )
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

    depths = list(DEPTH_MULTIPLIERS.keys()) if args.depth == "all" else [args.depth]
    multi_depth = len(depths) > 1
    themes_dir = REPO_ROOT / "themes"

    errors = validate_manifest_and_logo(REPO_ROOT)

    if not args.check_only:
        if themes_dir.exists():
            shutil.rmtree(themes_dir)
        themes_dir.mkdir(parents=True, exist_ok=True)
        for depth in depths:
            for spec in THEMES:
                theme = build_theme(spec, depth, multi_depth)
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
        fg_bg = contrast_ratio(seeds["foreground"], seeds["background"])
        fg_card = contrast_ratio(seeds["foreground"], seeds["card"])
        pri = contrast_ratio(seeds["primaryForeground"], seeds["primary"])
        com = contrast_ratio(theme["syntax"]["comment"], seeds["card"])
        print(
            f"  {path.name:28s}  bg={seeds['background']}  card={seeds['card']}  "
            f"fg={fg_bg:5.2f}/{fg_card:5.2f}:1  pri={pri:5.2f}:1  cmt={com:4.2f}:1  ({len(raw)} B)"
        )

    if errors:
        print("\nValidation failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"\nOK: {len(theme_files)} themes, plugin.json, and assets/logo.svg passed all checks.")

    if args.install is not None:
        install_bundle(REPO_ROOT, args.install.expanduser())
        print(f"Installed runtime bundle to {args.install.expanduser()}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
