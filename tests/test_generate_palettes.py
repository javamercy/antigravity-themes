"""Unit tests for scripts/generate_palettes.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import generate_palettes as gp  # noqa: E402


def _sample_theme(theme_id: str, label: str, mode: str) -> dict:
    is_light = mode == "light"
    return {
        "id": theme_id,
        "label": label,
        "mode": mode,
        "seeds": {
            "background": "#f5faf8" if is_light else "#050d0b",
            "foreground": "#0d1f1a" if is_light else "#e6f5f0",
            "primary": "#047857" if is_light else "#34d399",
            "primaryForeground": "#ffffff" if is_light else "#031711",
            "codeForeground": "#065f46" if is_light else "#6ee7b7",
            "sidebar": "#ebf4f1" if is_light else "#081411",
            "card": "#ffffff" if is_light else "#0e201b",
            "link": "#0369a1" if is_light else "#7dd3fc",
            "success": "#047857" if is_light else "#4ade80",
            "warning": "#a16207" if is_light else "#fcd34d",
            "error": "#be123c" if is_light else "#fb7185",
        },
        "syntax": {
            "keyword": "#6d28d9" if is_light else "#c4b5fd",
            "function": "#0369a1" if is_light else "#38bdf8",
            "string": "#065f46" if is_light else "#86efac",
            "number": "#b45309" if is_light else "#fcd34d",
            "comment": "#52726a" if is_light else "#70998d",
        },
    }


class TestGeneratePalettes(unittest.TestCase):
    def test_render_dark_and_light_produce_valid_svg_with_expected_tokens(self) -> None:
        dark_svg = gp.render_palette_svg(_sample_theme("nebula-dark", "Nebula & Dust", "dark"), "nebula-dark")
        light_svg = gp.render_palette_svg(_sample_theme("nebula-light", "Nebula & Dust", "light"), "nebula-light")

        dark_root = ET.fromstring(dark_svg)
        light_root = ET.fromstring(light_svg)

        self.assertEqual(dark_root.tag, "{http://www.w3.org/2000/svg}svg")
        self.assertEqual(light_root.tag, "{http://www.w3.org/2000/svg}svg")
        self.assertIn("Nebula &amp; Dust", dark_svg)
        self.assertIn("·  Dark", dark_svg)
        self.assertIn("·  Light", light_svg)
        self.assertIn("Primary #34d399", dark_svg)
        self.assertIn("Primary #047857", light_svg)
        self.assertIn("rgba(255,255,255,0.14)", dark_svg)
        self.assertIn("rgba(15,23,42,0.14)", light_svg)

    def test_generate_all_writes_matching_svg_files_and_supports_filtering(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            themes_dir = root / "themes"
            out_dir = root / "docs" / "palettes"
            themes_dir.mkdir(parents=True)

            fixtures = [
                ("alpha-dark", "Alpha", "dark"),
                ("alpha-light", "Alpha", "light"),
                ("beta-dark", "Beta", "dark"),
            ]
            for tid, label, mode in fixtures:
                (themes_dir / f"{tid}.json").write_text(
                    json.dumps(_sample_theme(tid, label, mode)), encoding="utf-8"
                )

            written_subset = gp.generate_all(themes_dir=themes_dir, output_dir=out_dir, theme_filters=["alpha"])
            self.assertEqual([p.name for p in written_subset], ["alpha-dark.svg", "alpha-light.svg"])
            self.assertFalse((out_dir / "beta-dark.svg").exists())

            written_all = gp.generate_all(themes_dir=themes_dir, output_dir=out_dir)
            self.assertEqual([p.name for p in written_all], ["alpha-dark.svg", "alpha-light.svg", "beta-dark.svg"])
            for svg_path in written_all:
                ET.fromstring(svg_path.read_text(encoding="utf-8"))

    def test_generate_all_rejects_unknown_theme_filter(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            themes_dir = root / "themes"
            out_dir = root / "out"
            themes_dir.mkdir(parents=True)
            (themes_dir / "alpha-dark.json").write_text(
                json.dumps(_sample_theme("alpha-dark", "Alpha", "dark")), encoding="utf-8"
            )

            with self.assertRaises(ValueError):
                gp.generate_all(themes_dir=themes_dir, output_dir=out_dir, theme_filters=["nonexistent"])

    def test_generate_against_repository_themes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_dir = Path(td)
            written = gp.generate_all(themes_dir=REPO_ROOT / "themes", output_dir=out_dir)
            expected = sorted(p.stem + ".svg" for p in (REPO_ROOT / "themes").glob("*.json"))
            self.assertEqual([p.name for p in written], expected)
            for svg_path in written:
                ET.fromstring(svg_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
