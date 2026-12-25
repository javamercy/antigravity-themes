"""Unit tests for scripts/validate_themes.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import validate_themes as vt  # noqa: E402


def make_theme_data(
    tid: str = "sample-dark",
    label: str = "Sample",
    mode: str = "dark",
    slug: str = "sample",
) -> dict:
    if mode == "dark":
        seeds = {
            "background": "#07080d",
            "foreground": "#eeece6",
            "primary": "#f2ac45",
            "primaryForeground": "#0b0907",
            "codeForeground": "#ffd58a",
            "sidebar": "#0a0c14",
            "card": "#111420",
            "cardStrong": "#151928",
            "link": "#8ac8ff",
            "success": "#6ee7b7",
            "warning": "#fbbf24",
            "error": "#f87171",
        }
        comment = "#7d859c"
    else:
        seeds = {
            "background": "#f9f8f6",
            "foreground": "#111521",
            "primary": "#b45606",
            "primaryForeground": "#ffffff",
            "codeForeground": "#9e4704",
            "sidebar": "#f2f3f7",
            "card": "#ffffff",
            "cardStrong": "#ffffff",
            "link": "#1a5cc4",
            "success": "#0d7a5f",
            "warning": "#a85d04",
            "error": "#cf223e",
        }
        comment = "#606b80"

    return {
        "id": tid,
        "label": label,
        "mode": mode,
        "seeds": seeds,
        "syntax": {"comment": comment},
        "wallpapers": {
            "home": {"src": f"assets/{slug}/{mode}-home.webp", "rendering": "auto", "opacity": 1},
            "chat": {"src": f"assets/{slug}/{mode}-chat.webp", "rendering": "auto", "opacity": 1},
        },
    }


def write_valid_fixture(root: Path) -> None:
    (root / "themes").mkdir(parents=True, exist_ok=True)
    (root / "assets" / "sample").mkdir(parents=True, exist_ok=True)
    (root / "assets" / "logo.webp").write_bytes(b"RIFF\x00\x00\x00\x00WEBP")
    (root / "plugin.json").write_text(
        json.dumps({"name": "cosmic-horizons", "description": "Themes", "logo": "assets/logo.webp"}),
        encoding="utf-8",
    )
    for mode in ("dark", "light"):
        (root / "assets" / "sample" / f"{mode}-home.webp").write_bytes(b"RIFF\x00\x00\x00\x00WEBP")
        (root / "assets" / "sample" / f"{mode}-chat.webp").write_bytes(b"RIFF\x00\x00\x00\x00WEBP")
        data = make_theme_data(tid=f"sample-{mode}", label="Sample", mode=mode, slug="sample")
        (root / "themes" / f"sample-{mode}.json").write_text(json.dumps(data), encoding="utf-8")


class TestValidateThemes(unittest.TestCase):
    def test_contrast_black_on_white(self) -> None:
        self.assertAlmostEqual(vt.contrast("#000000", "#ffffff"), 21.0, places=2)
        self.assertAlmostEqual(vt.contrast("#fff", "#000"), 21.0, places=2)

    def test_real_repository_passes_cleanly(self) -> None:
        result = vt.check_repository(REPO_ROOT)
        self.assertEqual(result.errors, [])
        self.assertEqual(result.warnings, [])
        self.assertGreaterEqual(result.theme_count, 8)

    def test_valid_fixture_has_no_errors_or_warnings(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_valid_fixture(root)
            result = vt.check_repository(root)
            self.assertEqual(result.errors, [])
            self.assertEqual(result.warnings, [])

    def test_rejects_low_contrast_body_and_primary(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_valid_fixture(root)
            p = root / "themes" / "sample-dark.json"
            data = json.loads(p.read_text(encoding="utf-8"))
            data["seeds"]["foreground"] = "#222530"
            data["seeds"]["primaryForeground"] = "#d4983a"
            p.write_text(json.dumps(data), encoding="utf-8")

            result = vt.check_repository(root)
            self.assertTrue(any("foreground on background" in e for e in result.errors))
            self.assertTrue(any("primaryForeground on primary" in e for e in result.errors))

    def test_rejects_reserved_builtin_label(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_valid_fixture(root)
            p = root / "themes" / "sample-dark.json"
            data = json.loads(p.read_text(encoding="utf-8"))
            data["label"] = "Tokyo Night"
            p.write_text(json.dumps(data), encoding="utf-8")

            result = vt.check_repository(root)
            self.assertTrue(any("reserved built-in label" in e for e in result.errors))

    def test_rejects_alpha_in_core_seed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_valid_fixture(root)
            p = root / "themes" / "sample-dark.json"
            data = json.loads(p.read_text(encoding="utf-8"))
            data["seeds"]["primary"] = "#f2ac45cc"
            p.write_text(json.dumps(data), encoding="utf-8")

            result = vt.check_repository(root)
            self.assertTrue(any("core seed 'primary'" in e for e in result.errors))

    def test_rejects_unix_windows_and_traversal_wallpaper_paths(self) -> None:
        bad_paths = [
            "/etc/passwd",
            "C:\\Windows\\win.ini",
            "\\\\server\\share\\img.webp",
            "https://example.com/bg.webp",
            "../outside.webp",
        ]
        for bad in bad_paths:
            with self.subTest(src=bad), tempfile.TemporaryDirectory() as td:
                root = Path(td)
                write_valid_fixture(root)
                p = root / "themes" / "sample-dark.json"
                data = json.loads(p.read_text(encoding="utf-8"))
                data["wallpapers"]["home"]["src"] = bad
                p.write_text(json.dumps(data), encoding="utf-8")

                result = vt.check_repository(root)
                self.assertTrue(result.errors, f"Expected error for path: {bad}")

    def test_rejects_unsupported_gif_and_svg_dtd(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_valid_fixture(root)
            (root / "assets" / "sample" / "dark-home.gif").write_bytes(b"GIF89a")
            (root / "assets" / "sample" / "dark-chat.svg").write_text(
                '<!DOCTYPE svg [<!ENTITY x "1">]><svg xmlns="http://www.w3.org/2000/svg"/>',
                encoding="utf-8",
            )
            p = root / "themes" / "sample-dark.json"
            data = json.loads(p.read_text(encoding="utf-8"))
            data["wallpapers"]["home"]["src"] = "assets/sample/dark-home.gif"
            data["wallpapers"]["chat"]["src"] = "assets/sample/dark-chat.svg"
            p.write_text(json.dumps(data), encoding="utf-8")

            result = vt.check_repository(root)
            self.assertTrue(any("unsupported wallpaper format" in e for e in result.errors))
            self.assertTrue(any("DTD" in e for e in result.errors))

    def test_rejects_external_or_invalid_plugin_logo(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_valid_fixture(root)
            (root / "plugin.json").write_text(
                json.dumps({"name": "cosmic-horizons", "description": "Themes", "logo": "https://example.com/a.png"}),
                encoding="utf-8",
            )
            result = vt.check_repository(root)
            self.assertTrue(any("logo" in e.lower() for e in result.errors))

    def test_warns_on_unpaired_mode_and_unreferenced_asset(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_valid_fixture(root)
            (root / "themes" / "sample-light.json").unlink()
            (root / "assets" / "sample" / "unused.webp").write_bytes(b"RIFF")

            result = vt.check_repository(root)
            self.assertEqual(result.errors, [])
            self.assertTrue(any("missing paired mode" in w for w in result.warnings))
            self.assertTrue(any("Unreferenced asset" in w for w in result.warnings))


if __name__ == "__main__":
    unittest.main()
