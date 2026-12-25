#!/usr/bin/env python3
"""Install Cosmic Horizons themes into Antigravity's global plugins directory."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TARGET = Path.home() / ".gemini" / "config" / "plugins" / "cosmic-horizons"
MODE_SUFFIX_RE = re.compile(r"-(dark|light)$")
WIN_DRIVE_RE = re.compile(r"^[a-zA-Z]:")


@dataclass(frozen=True)
class ThemePreset:
    path: Path
    id: str
    slug: str
    label: str
    mode: str
    assets: tuple[str, ...]


def discover_themes(repo_root: Path = REPO_ROOT) -> list[ThemePreset]:
    themes_dir = repo_root / "themes"
    if not themes_dir.is_dir():
        raise FileNotFoundError("Expected themes/ directory at repository root.")

    presets: list[ThemePreset] = []
    for tf in sorted(themes_dir.glob("*.json")):
        data = json.loads(tf.read_text(encoding="utf-8"))
        tid = str(data.get("id", tf.stem))
        slug = MODE_SUFFIX_RE.sub("", tid)
        label = str(data.get("label", tid))
        mode = str(data.get("mode", "dark")).lower()
        wallpapers = data.get("wallpapers", {})
        assets = tuple(
            cfg["src"]
            for cfg in wallpapers.values()
            if isinstance(cfg, dict) and isinstance(cfg.get("src"), str) and cfg["src"]
        )
        presets.append(ThemePreset(path=tf, id=tid, slug=slug, label=label, mode=mode, assets=assets))
    return presets


def group_by_slug(presets: list[ThemePreset]) -> list[tuple[str, str, list[str]]]:
    grouped: dict[str, tuple[str, list[str]]] = {}
    for p in presets:
        if p.slug not in grouped:
            grouped[p.slug] = (p.label, [p.mode])
        elif p.mode not in grouped[p.slug][1]:
            grouped[p.slug][1].append(p.mode)
    return [(slug, info[0], sorted(info[1])) for slug, info in grouped.items()]


def print_theme_list(presets: list[ThemePreset]) -> None:
    print("Available themes:")
    for idx, (slug, label, modes) in enumerate(group_by_slug(presets), start=1):
        print(f"  {idx}. {label} ({slug}) [{', '.join(modes)}]")


def prompt_selection(presets: list[ThemePreset]) -> list[str]:
    groups = group_by_slug(presets)
    print_theme_list(presets)
    raw = input("\nSelect themes by number or slug (comma/space separated, or 'all'): ").strip()
    if not raw or raw.lower() == "all":
        return [slug for slug, _, _ in groups]

    tokens = [tok for tok in re.split(r"[\s,]+", raw) if tok]
    selected: list[str] = []
    valid_slugs = {slug for slug, _, _ in groups}

    for tok in tokens:
        if tok.isdigit():
            idx = int(tok)
            if 1 <= idx <= len(groups):
                slug = groups[idx - 1][0]
                if slug not in selected:
                    selected.append(slug)
            else:
                raise ValueError(f"Selection out of range: {tok}")
        elif tok.lower() in valid_slugs:
            slug = tok.lower()
            if slug not in selected:
                selected.append(slug)
        else:
            raise ValueError(f"Unknown theme: {tok}")

    return selected


def filter_presets(
    presets: list[ThemePreset],
    themes: list[str] | None,
    mode: str | None,
) -> list[ThemePreset]:
    selected = presets

    if themes:
        wanted = {t.lower() for t in themes}
        valid = {p.slug.lower() for p in presets} | {p.id.lower() for p in presets}
        unknown = sorted(wanted - valid)
        if unknown:
            available = ", ".join(slug for slug, _, _ in group_by_slug(presets))
            raise ValueError(f"Unknown theme(s): {', '.join(unknown)}. Available: {available}")
        selected = [p for p in selected if p.slug.lower() in wanted or p.id.lower() in wanted]

    if mode:
        selected = [p for p in selected if p.mode == mode]

    if not selected:
        raise ValueError("No themes matched the requested filters.")

    return selected


def copy_relative(rel_path: str, target: Path, repo_root: Path = REPO_ROOT) -> None:
    if not rel_path or "://" in rel_path or rel_path.startswith(("/", "\\")) or WIN_DRIVE_RE.match(rel_path):
        raise ValueError(f"Invalid relative asset path: {rel_path}")
    root_resolved = repo_root.resolve()
    src = (repo_root / rel_path).resolve()
    if not src.is_file() or root_resolved not in src.parents:
        raise FileNotFoundError(f"Referenced asset not found inside repository: {rel_path}")
    dst = target / Path(rel_path.replace("\\", "/"))
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def install(target: Path, selected: list[ThemePreset], repo_root: Path = REPO_ROOT) -> None:
    if target.resolve() == repo_root.resolve():
        raise ValueError("Target directory must not be the repository root.")

    plugin_json = repo_root / "plugin.json"
    if not plugin_json.is_file():
        raise FileNotFoundError("Expected plugin.json at repository root.")

    manifest = json.loads(plugin_json.read_text(encoding="utf-8"))
    target.mkdir(parents=True, exist_ok=True)
    shutil.copy2(plugin_json, target / "plugin.json")

    for subdir in ("themes", "assets"):
        dst_dir = target / subdir
        if dst_dir.exists():
            shutil.rmtree(dst_dir)
        dst_dir.mkdir(parents=True, exist_ok=True)

    logo = manifest.get("logo")
    if isinstance(logo, str) and logo:
        copy_relative(logo, target, repo_root=repo_root)

    copied_assets: set[str] = set()
    for preset in selected:
        shutil.copy2(preset.path, target / "themes" / preset.path.name)
        for rel_asset in preset.assets:
            if rel_asset not in copied_assets:
                copy_relative(rel_asset, target, repo_root=repo_root)
                copied_assets.add(rel_asset)

    asset_files = [p for p in (target / "assets").rglob("*") if p.is_file()]
    total_bytes = sum(p.stat().st_size for p in asset_files)
    installed_names = ", ".join(f"{p.label} ({p.mode})" for p in selected)
    print(
        f"Installed Cosmic Horizons to {target}\n"
        f"  Themes ({len(selected)}): {installed_names}\n"
        f"  Assets: {len(asset_files)} files ({total_bytes / (1024 * 1024):.2f} MiB)"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Install Cosmic Horizons themes into Antigravity.")
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available themes and exit",
    )
    parser.add_argument(
        "--themes",
        nargs="+",
        metavar="THEME",
        help="Install only specific theme slugs or preset IDs (e.g. event-horizon singularity)",
    )
    parser.add_argument(
        "--mode",
        choices=["dark", "light"],
        help="Install only Dark or Light presets",
    )
    parser.add_argument(
        "-i",
        "--select",
        action="store_true",
        help="Interactively choose which themes to install",
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=DEFAULT_TARGET,
        help=f"Destination plugin directory (default: {DEFAULT_TARGET})",
    )
    args = parser.parse_args()

    try:
        presets = discover_themes()
        if args.list:
            print_theme_list(presets)
            return 0

        chosen_themes = args.themes
        if args.select:
            chosen_themes = prompt_selection(presets)

        selected = filter_presets(presets, chosen_themes, args.mode)
        install(args.target, selected)
        return 0
    except (ValueError, FileNotFoundError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nCancelled.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
