#!/usr/bin/env python3
"""Import source artwork from incoming/ into assets/<theme>/<mode>-<surface>.webp.

Accepts either grouped paths (incoming/<theme>/<mode>-<surface>.<ext>) or flat
filenames (incoming/<theme>-<mode>-<surface>.<ext>) in PNG, JPEG, or WebP format.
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


def resolve_destination(src: Path) -> Path:
    rel = src.relative_to(INCOMING_DIR)
    if len(rel.parts) == 1 and src.stem.lower() == "logo":
        return ASSETS_DIR / "logo.webp"

    if len(rel.parts) == 2 and GROUPED_NAME_RE.match(src.stem):
        theme_slug = rel.parts[0]
        return ASSETS_DIR / theme_slug / f"{src.stem}.webp"

    if len(rel.parts) == 1:
        match = FLAT_NAME_RE.match(src.stem)
        if match:
            return ASSETS_DIR / match.group("theme") / f"{match.group('surface')}.webp"

    raise ValueError(
        f"Unrecognized incoming path '{rel}'. Expected 'logo.<ext>', "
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
            [cwebp, "-quiet", "-q", str(quality), "-m", "6", str(src), "-o", str(dst)],
            check=True,
        )
        return

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        subprocess.run(
            [ffmpeg, "-v", "error", "-y", "-i", str(src), "-quality", str(quality), str(dst)],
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

    raise RuntimeError(
        f"Cannot convert {src.name} to WebP: install cwebp, ffmpeg, or Pillow."
    )


def main() -> int:
    INCOMING_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(
        p for p in INCOMING_DIR.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS
    )
    if not files:
        print(f"No images found in {INCOMING_DIR}")
        return 0

    for src in files:
        dst = resolve_destination(src)
        convert_to_webp(src, dst)
        print(
            f"Imported {src.relative_to(INCOMING_DIR)} -> "
            f"{dst.relative_to(REPO_ROOT)} ({dst.stat().st_size / 1024:.1f} KiB)"
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
