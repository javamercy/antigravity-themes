#!/usr/bin/env python3
"""Import source artwork from incoming/ into assets/<theme>/<mode>-<surface>.webp.

Accepts either grouped paths (incoming/<theme>/<mode>-<surface>.<ext>), flat
filenames (incoming/<theme>-<mode>-<surface>.<ext>), or incoming/logo.<ext> in
PNG, JPEG, or WebP format.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
INCOMING_DIR = REPO_ROOT / "incoming"
ASSETS_DIR = REPO_ROOT / "assets"
SUPPORTED_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
FLAT_NAME_RE = re.compile(r"^(?P<theme>.+)-(?P<surface>(?:dark|light)-(?:home|chat|chat-column))$")
GROUPED_NAME_RE = re.compile(r"^(?:dark|light)-(?:home|chat|chat-column)$")


def resolve_destination(
    src: Path,
    incoming_dir: Path = INCOMING_DIR,
    assets_dir: Path = ASSETS_DIR,
) -> Path:
    rel = src.relative_to(incoming_dir)
    stem = src.stem.lower()

    if len(rel.parts) == 1 and stem == "logo":
        return assets_dir / "logo.webp"

    if len(rel.parts) == 2 and GROUPED_NAME_RE.match(stem):
        theme_slug = rel.parts[0].lower()
        return assets_dir / theme_slug / f"{stem}.webp"

    if len(rel.parts) == 1:
        match = FLAT_NAME_RE.match(stem)
        if match:
            return assets_dir / match.group("theme") / f"{match.group('surface')}.webp"

    raise ValueError(
        f"Unrecognized incoming path '{rel.as_posix()}'. Expected 'logo.<ext>', "
        "'<theme>/<mode>-<surface>.<ext>', or '<theme>-<mode>-<surface>.<ext>'."
    )


def convert_to_webp(src: Path, dst: Path, quality: int = 94) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() == ".webp":
        shutil.copy2(src, dst)
        return

    cwebp = shutil.which("cwebp")
    if cwebp:
        subprocess.run(
            [cwebp, "-quiet", "-q", str(quality), "-alpha_q", "100", "-m", "6", str(src), "-o", str(dst)],
            check=True,
        )
        return

    try:
        from PIL import Image  # type: ignore

        with Image.open(src) as img:
            img.save(dst, "WEBP", quality=quality, method=6)
        return
    except ImportError:
        pass

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        subprocess.run(
            [ffmpeg, "-v", "error", "-y", "-i", str(src), "-c:v", "libwebp", "-quality", str(quality), str(dst)],
            check=True,
        )
        return

    raise RuntimeError(
        f"Cannot convert {src.name} to WebP: install cwebp, Pillow, or ffmpeg."
    )


def import_all(
    incoming_dir: Path = INCOMING_DIR,
    assets_dir: Path = ASSETS_DIR,
    quality: int = 94,
) -> list[tuple[Path, Path]]:
    incoming_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(
        p for p in incoming_dir.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS
    )
    imported: list[tuple[Path, Path]] = []
    for src in files:
        dst = resolve_destination(src, incoming_dir=incoming_dir, assets_dir=assets_dir)
        convert_to_webp(src, dst, quality=quality)
        imported.append((src, dst))
    return imported


def main() -> int:
    imported = import_all()
    if not imported:
        print(f"No images found in {INCOMING_DIR}")
        return 0

    for src, dst in imported:
        print(
            f"Imported {src.relative_to(INCOMING_DIR).as_posix()} -> "
            f"{dst.relative_to(REPO_ROOT).as_posix()} ({dst.stat().st_size / 1024:.1f} KiB)"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
