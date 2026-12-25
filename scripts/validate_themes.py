#!/usr/bin/env python3
"""Validate theme manifests, wallpaper assets, and WCAG 2.1 AA contrast ratios."""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
THEMES_DIR = REPO_ROOT / "themes"

RESERVED_BOTH = {"Default", "Catppuccin", "Everforest", "Gruvbox Material"}
RESERVED_LIGHT = {"Default Light", "Legacy Light", "One Light", "Solarized Light"}
RESERVED_DARK = {
    "Default Dark", "Legacy Dark", "Dracula", "Monokai", "Nord",
    "One Dark Pro", "Solarized Dark", "Tokyo Night", "Vesper",
}

CORE_SEEDS = ("background", "foreground", "primary", "primaryForeground", "codeForeground")
HEX_OPAQUE_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
HEX_ANY_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")


def hex_to_rgb(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0
    return r, g, b


def rel_lum(h: str) -> float:
    def chan(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = hex_to_rgb(h)
    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)


def contrast(fg: str, bg: str) -> float:
    l1, l2 = rel_lum(fg), rel_lum(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def validate() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    plugin_json = REPO_ROOT / "plugin.json"
    if not plugin_json.exists():
        errors.append("Missing plugin.json")
    else:
        pj = json.loads(plugin_json.read_text(encoding="utf-8"))
        if "logo" in pj:
            logo_path = (REPO_ROOT / pj["logo"]).resolve()
            if not logo_path.exists() or REPO_ROOT.resolve() not in logo_path.parents:
                errors.append(f"Invalid logo path: {pj['logo']}")

    files = sorted(THEMES_DIR.glob("*.json"))
    if not files:
        errors.append("No theme files found in themes/")
    if len(files) > 32:
        errors.append(f"Too many themes ({len(files)} > 32 plugin limit)")

    seen_ids: set[str] = set()
    seen_mode_labels: set[tuple[str, str]] = set()
    total_asset_bytes = 0
    counted_assets: set[Path] = set()

    for tf in files:
        size = tf.stat().st_size
        if size > 64 * 1024:
            errors.append(f"{tf.name}: exceeds 64 KiB ({size} bytes)")

        data = json.loads(tf.read_text(encoding="utf-8"))
        tid = data.get("id", tf.stem)
        label = data.get("label", tid)
        mode = str(data.get("mode", "dark")).lower()

        if tid in seen_ids:
            errors.append(f"{tf.name}: duplicate id '{tid}'")
        seen_ids.add(tid)

        if mode not in ("dark", "light"):
            errors.append(f"{tf.name}: invalid mode '{mode}'")

        if (mode, label) in seen_mode_labels:
            errors.append(f"{tf.name}: duplicate (mode, label) = ({mode}, {label})")
        seen_mode_labels.add((mode, label))

        if (
            label in RESERVED_BOTH
            or (mode == "light" and label in RESERVED_LIGHT)
            or (mode == "dark" and label in RESERVED_DARK)
        ):
            errors.append(f"{tf.name}: reserved built-in label '{label}'")

        seeds = data.get("seeds", {})
        for k in CORE_SEEDS:
            v = seeds.get(k, "")
            if not HEX_OPAQUE_RE.match(v):
                errors.append(f"{tf.name}: core seed '{k}' must be opaque #rgb/#rrggbb, got '{v}'")

        for k, v in seeds.items():
            if not HEX_ANY_RE.match(v):
                errors.append(f"{tf.name}: seed '{k}' invalid hex '{v}'")

        bg_surfaces = [
            ("background", seeds["background"]),
            ("card", seeds.get("card", seeds["background"])),
            ("cardStrong", seeds.get("cardStrong", seeds.get("card", seeds["background"]))),
        ]
        for sname, scol in bg_surfaces:
            if len(scol.lstrip("#")) == 8:
                continue
            cr = contrast(seeds["foreground"], scol)
            if cr < 4.5:
                errors.append(f"{tf.name}: foreground on {sname} contrast {cr:.2f} < 4.5")
            for tok in ("codeForeground", "link", "success", "warning", "error"):
                if tok in seeds and len(seeds[tok].lstrip("#")) != 8:
                    cr_t = contrast(seeds[tok], scol)
                    if cr_t < 3.0:
                        errors.append(f"{tf.name}: {tok} on {sname} contrast {cr_t:.2f} < 3.0")
                    elif cr_t < 4.5:
                        warnings.append(f"{tf.name}: {tok} on {sname} contrast {cr_t:.2f} (<4.5)")
            cmt = data.get("syntax", {}).get("comment")
            if cmt:
                cr_c = contrast(cmt, scol)
                if cr_c < 3.0:
                    errors.append(f"{tf.name}: syntax.comment on {sname} contrast {cr_c:.2f} < 3.0")

        cr_pri = contrast(seeds["primaryForeground"], seeds["primary"])
        if cr_pri < 4.5:
            errors.append(f"{tf.name}: primaryForeground on primary contrast {cr_pri:.2f} < 4.5")

        wallpapers = data.get("wallpapers", {})
        for surf, cfg in wallpapers.items():
            if surf not in ("home", "chat", "chatColumn"):
                errors.append(f"{tf.name}: unknown wallpaper surface '{surf}'")
                continue
            src = cfg.get("src", "")
            if not src or src.startswith("/") or "://" in src:
                errors.append(f"{tf.name}: invalid wallpaper src '{src}'")
                continue
            asset = (REPO_ROOT / src).resolve()
            if not asset.is_file() or REPO_ROOT.resolve() not in asset.parents:
                errors.append(f"{tf.name}: wallpaper missing or outside plugin dir: {src}")
                continue
            asize = asset.stat().st_size
            if asset not in counted_assets:
                counted_assets.add(asset)
                total_asset_bytes += asize
            ext = asset.suffix.lower()
            if ext == ".svg":
                if asize > 512 * 1024:
                    errors.append(f"{tf.name}: SVG {src} exceeds 512 KiB ({asize} bytes)")
                raw = asset.read_text(encoding="utf-8")
                if "<!DOCTYPE" in raw or "<!ENTITY" in raw:
                    errors.append(f"{tf.name}: SVG {src} contains DTD subset")
                try:
                    root = ET.fromstring(raw)
                    if not root.tag.endswith("svg") or "http://www.w3.org/2000/svg" not in root.tag:
                        errors.append(f"{tf.name}: SVG {src} missing xmlns root")
                except ET.ParseError as exc:
                    errors.append(f"{tf.name}: SVG {src} XML parse error: {exc}")
                if "prefers-reduced-motion" not in raw:
                    warnings.append(f"{tf.name}: SVG {src} missing prefers-reduced-motion media query")
            elif ext in (".webp", ".png", ".jpg", ".jpeg"):
                if asize > 4 * 1024 * 1024:
                    errors.append(f"{tf.name}: raster {src} exceeds 4 MiB ({asize} bytes)")
            else:
                errors.append(f"{tf.name}: unsupported wallpaper format '{ext}'")

    print(f"Validated {len(files)} theme(s); referenced assets total {total_asset_bytes / (1024 * 1024):.2f} MiB.")
    for w in warnings:
        print(f"  WARN: {w}")
    for e in errors:
        print(f"  ERROR: {e}")

    if errors:
        print(f"FAILED with {len(errors)} error(s).")
        return 1
    print("PASSED all schema, size, SVG, and WCAG AA contrast checks.")
    return 0


if __name__ == "__main__":
    sys.exit(validate())
