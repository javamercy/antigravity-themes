#!/usr/bin/env python3
"""Install Cosmic Horizons into Antigravity's global plugins directory."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TARGET = Path.home() / ".gemini" / "config" / "plugins" / "cosmic-horizons"


def sync_dir(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def install(target: Path) -> None:
    plugin_json = REPO_ROOT / "plugin.json"
    themes_dir = REPO_ROOT / "themes"
    assets_dir = REPO_ROOT / "assets"

    if not plugin_json.is_file() or not themes_dir.is_dir() or not assets_dir.is_dir():
        raise FileNotFoundError("Expected plugin.json, themes/, and assets/ at repository root.")

    target.mkdir(parents=True, exist_ok=True)
    shutil.copy2(plugin_json, target / "plugin.json")
    sync_dir(themes_dir, target / "themes")
    sync_dir(assets_dir, target / "assets")

    theme_count = len(list((target / "themes").glob("*.json")))
    asset_files = [p for p in (target / "assets").rglob("*") if p.is_file()]
    total_bytes = sum(p.stat().st_size for p in asset_files)
    print(
        f"Installed Cosmic Horizons to {target}\n"
        f"  Themes: {theme_count} presets\n"
        f"  Assets: {len(asset_files)} files ({total_bytes / (1024 * 1024):.2f} MiB)"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Install Cosmic Horizons into Antigravity.")
    parser.add_argument(
        "--target",
        type=Path,
        default=DEFAULT_TARGET,
        help=f"Destination plugin directory (default: {DEFAULT_TARGET})",
    )
    args = parser.parse_args()
    install(args.target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
