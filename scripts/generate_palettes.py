#!/usr/bin/env python3
"""Generate SVG color palette cards in docs/palettes/ from themes/*.json.

Usage:
  python scripts/generate_palettes.py
  python scripts/generate_palettes.py --themes magnetosphere event-horizon
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

REPO_ROOT = Path(__file__).resolve().parent.parent
THEMES_DIR = REPO_ROOT / "themes"
PALETTES_DIR = REPO_ROOT / "docs" / "palettes"

SANS_FONT = "-apple-system, BlinkMacSystemFont, Segoe UI, Inter, sans-serif"
MONO_FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


def _theme_slug(theme_id: str, mode: str) -> str:
    suffix = f"-{mode}"
    if theme_id.lower().endswith(suffix):
        return theme_id[: -len(suffix)].lower()
    return theme_id.lower()


def _esc(value: str) -> str:
    return escape(value, {'"': "&quot;"})


def render_palette_svg(theme: dict[str, Any], theme_id: str) -> str:
    """Render a 460x154 SVG color palette card for a single theme preset."""
    seeds = theme.get("seeds") or {}
    syntax = theme.get("syntax") or {}
    mode = str(theme.get("mode") or "dark").strip().lower()
    is_light = mode == "light"
    mode_title = "Light" if is_light else "Dark"
    label = str(theme.get("label") or theme_id)

    bg = str(seeds.get("background") or ("#f8fafc" if is_light else "#090b10"))
    fg = str(seeds.get("foreground") or ("#0f172a" if is_light else "#f1f5f9"))
    primary = str(seeds.get("primary") or ("#2563eb" if is_light else "#60a5fa"))
    primary_fg = str(seeds.get("primaryForeground") or ("#ffffff" if is_light else "#090b10"))
    sidebar = str(seeds.get("sidebar") or bg)
    card = str(seeds.get("card") or bg)
    link = str(seeds.get("link") or primary)
    code_fg = str(seeds.get("codeForeground") or fg)
    muted = str(syntax.get("comment") or ("#606b80" if is_light else "#7d859c"))

    if is_light:
        outer_stroke = "rgba(15,23,42,0.14)"
        swatch_stroke = "rgba(15,23,42,0.14)"
        strip_stroke = "rgba(15,23,42,0.08)"
        dot_stroke = "rgba(15,23,42,0.14)"
    else:
        outer_stroke = "rgba(255,255,255,0.14)"
        swatch_stroke = "rgba(255,255,255,0.18)"
        strip_stroke = "rgba(255,255,255,0.08)"
        dot_stroke = "rgba(255,255,255,0.18)"

    swatches = [
        ("BG", bg),
        ("Sidebar", sidebar),
        ("Card", card),
        ("Text", fg),
        ("Link", link),
        ("Code", code_fg),
    ]
    chips = [
        ("OK", str(seeds.get("success") or primary)),
        ("Warn", str(seeds.get("warning") or primary)),
        ("Err", str(seeds.get("error") or primary)),
        ("Kw", str(syntax.get("keyword") or primary)),
        ("Fn", str(syntax.get("function") or link)),
        ("Str", str(syntax.get("string") or code_fg)),
        ("Num", str(syntax.get("number") or primary)),
        ("Cmt", muted),
    ]

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="460" height="154" viewBox="0 0 460 154">',
        f'  <rect x="0.5" y="0.5" width="459" height="153" rx="12" fill="{_esc(bg)}" stroke="{outer_stroke}" stroke-width="1"/>',
        "",
        (
            f'  <text x="18" y="27" font-family="{SANS_FONT}">'
            f'<tspan fill="{_esc(fg)}" font-size="13" font-weight="600">{_esc(label)}</tspan>'
            f'<tspan fill="{_esc(muted)}" font-size="11" font-weight="500">  ·  {mode_title}</tspan>'
            "</text>"
        ),
        "",
        f'  <rect x="328" y="12" width="114" height="22" rx="6" fill="{_esc(primary)}"/>',
        (
            f'  <text x="385" y="26.5" text-anchor="middle" fill="{_esc(primary_fg)}" '
            f'font-size="10" font-weight="600" font-family="{MONO_FONT}">Primary {_esc(primary)}</text>'
        ),
        "",
    ]

    for idx, (name, color) in enumerate(swatches):
        x = 18 + idx * 72
        cx = x + 33
        lines.append(
            f'  <rect x="{x}" y="44" width="66" height="28" rx="6" fill="{_esc(color)}" stroke="{swatch_stroke}" stroke-width="1"/>'
        )
        lines.append(
            f'  <text x="{cx}" y="84" text-anchor="middle" fill="{_esc(muted)}" font-size="9" font-weight="600" font-family="{SANS_FONT}">{_esc(name)}</text>'
        )
        lines.append(
            f'  <text x="{cx}" y="97" text-anchor="middle" fill="{_esc(fg)}" font-size="9.5" font-family="{MONO_FONT}" opacity="0.92">{_esc(color)}</text>'
        )

    lines.append("")
    lines.append(
        f'  <rect x="18" y="110" width="424" height="30" rx="8" fill="{_esc(card)}" stroke="{strip_stroke}" stroke-width="1"/>'
    )

    for idx, (name, color) in enumerate(chips):
        x = 26.0 + idx * 52.0
        tx = x + 16.0
        lines.append(
            f'  <rect x="{x:.1f}" y="119" width="12" height="12" rx="3.5" fill="{_esc(color)}" stroke="{dot_stroke}" stroke-width="0.75"/>'
        )
        lines.append(
            f'  <text x="{tx:.1f}" y="128.5" fill="{_esc(fg)}" font-size="9.5" font-weight="500" font-family="{SANS_FONT}" opacity="0.88">{_esc(name)}</text>'
        )

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def generate_all(
    themes_dir: Path = THEMES_DIR,
    output_dir: Path = PALETTES_DIR,
    theme_filters: list[str] | None = None,
) -> list[Path]:
    """Generate palette SVG files for all (or selected) theme presets."""
    theme_files = sorted(themes_dir.glob("*.json"))
    normalized_filters = {f.strip().lower() for f in (theme_filters or []) if f.strip()}
    matched_filters: set[str] = set()

    selected: list[tuple[str, dict[str, Any]]] = []
    for path in theme_files:
        theme = json.loads(path.read_text(encoding="utf-8"))
        theme_id = str(theme.get("id") or path.stem)
        mode = str(theme.get("mode") or "dark").strip().lower()
        slug = _theme_slug(theme_id, mode)
        label_key = str(theme.get("label") or theme_id).strip().lower()

        if normalized_filters:
            candidates = {theme_id.lower(), path.stem.lower(), slug, label_key}
            hits = normalized_filters & candidates
            if not hits:
                continue
            matched_filters.update(hits)

        selected.append((theme_id, theme))

    unknown = sorted(normalized_filters - matched_filters)
    if unknown:
        raise ValueError(f"Unknown theme filter(s): {', '.join(unknown)}")

    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for theme_id, theme in selected:
        svg = render_palette_svg(theme, theme_id)
        out_path = output_dir / f"{theme_id}.svg"
        with out_path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(svg)
        written.append(out_path)
    return written


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate SVG color palette cards from theme JSON files."
    )
    parser.add_argument(
        "--themes",
        nargs="+",
        metavar="THEME",
        help="Optional theme slug(s), preset ID(s), or label(s) to generate.",
    )
    parser.add_argument(
        "--themes-dir",
        type=Path,
        default=THEMES_DIR,
        help="Directory containing theme JSON files (default: themes/).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PALETTES_DIR,
        help="Output directory for SVG palette cards (default: docs/palettes/).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        written = generate_all(
            themes_dir=args.themes_dir,
            output_dir=args.output_dir,
            theme_filters=args.themes,
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if not written:
        print(f"No theme JSON files found in {args.themes_dir}")
        return 0

    for path in written:
        try:
            display = path.relative_to(REPO_ROOT).as_posix()
        except ValueError:
            display = str(path)
        print(f"Generated {display} ({path.stat().st_size / 1024:.1f} KiB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
