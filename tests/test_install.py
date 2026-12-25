"""Unit tests for scripts/install.py."""

from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import install as inst  # noqa: E402


def write_multi_theme_repo(root: Path) -> None:
    (root / "themes").mkdir(parents=True, exist_ok=True)
    (root / "assets").mkdir(parents=True, exist_ok=True)
    (root / "assets" / "logo.webp").write_bytes(b"LOGO")
    (root / "plugin.json").write_text(
        json.dumps({"name": "cosmic-horizons", "description": "Themes", "logo": "assets/logo.webp"}),
        encoding="utf-8",
    )
    for slug, label in (("alpha-sky", "Alpha Sky"), ("beta-void", "Beta Void")):
        (root / "assets" / slug).mkdir(parents=True, exist_ok=True)
        for mode in ("dark", "light"):
            (root / "assets" / slug / f"{mode}-home.webp").write_bytes(f"{slug}-{mode}-home".encode())
            (root / "assets" / slug / f"{mode}-chat.webp").write_bytes(f"{slug}-{mode}-chat".encode())
            preset = {
                "id": f"{slug}-{mode}",
                "label": label,
                "mode": mode,
                "seeds": {"background": "#000000", "foreground": "#ffffff"},
                "wallpapers": {
                    "home": {"src": f"assets/{slug}/{mode}-home.webp"},
                    "chat": {"src": f"assets/{slug}/{mode}-chat.webp"},
                },
            }
            (root / "themes" / f"{slug}-{mode}.json").write_text(json.dumps(preset), encoding="utf-8")


class TestInstall(unittest.TestCase):
    def test_discover_themes_finds_all_presets(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            write_multi_theme_repo(root)
            presets = inst.discover_themes(root)
            self.assertEqual([p.id for p in presets], [
                "alpha-sky-dark",
                "alpha-sky-light",
                "beta-void-dark",
                "beta-void-light",
            ])

    def test_install_all_copies_all_themes_and_assets(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td) / "repo"
            target = Path(td) / "target"
            write_multi_theme_repo(repo)
            presets = inst.discover_themes(repo)
            with contextlib.redirect_stdout(io.StringIO()):
                inst.install(target, presets, repo_root=repo)

            self.assertTrue((target / "plugin.json").is_file())
            self.assertTrue((target / "assets" / "logo.webp").is_file())
            self.assertEqual(len(list((target / "themes").glob("*.json"))), 4)
            self.assertEqual(len([p for p in (target / "assets").rglob("*") if p.is_file()]), 9)

    def test_install_selective_theme_and_mode_isolates_assets(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td) / "repo"
            target = Path(td) / "target"
            write_multi_theme_repo(repo)
            presets = inst.discover_themes(repo)

            # First install everything, then narrow to alpha-sky dark only
            with contextlib.redirect_stdout(io.StringIO()):
                inst.install(target, presets, repo_root=repo)
            selected = inst.filter_presets(presets, themes=["Alpha-Sky"], mode="dark")
            with contextlib.redirect_stdout(io.StringIO()):
                inst.install(target, selected, repo_root=repo)

            installed_themes = sorted(p.name for p in (target / "themes").glob("*.json"))
            installed_assets = sorted(
                p.relative_to(target).as_posix()
                for p in (target / "assets").rglob("*")
                if p.is_file()
            )
            self.assertEqual(installed_themes, ["alpha-sky-dark.json"])
            self.assertEqual(installed_assets, [
                "assets/alpha-sky/dark-chat.webp",
                "assets/alpha-sky/dark-home.webp",
                "assets/logo.webp",
            ])

    def test_filter_accepts_exact_preset_id_and_rejects_unknown(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            write_multi_theme_repo(repo)
            presets = inst.discover_themes(repo)

            exact = inst.filter_presets(presets, themes=["beta-void-light"], mode=None)
            self.assertEqual([p.id for p in exact], ["beta-void-light"])

            with self.assertRaises(ValueError):
                inst.filter_presets(presets, themes=["nonexistent"], mode=None)

    def test_refuses_to_install_over_repo_root(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            write_multi_theme_repo(repo)
            presets = inst.discover_themes(repo)

            with self.assertRaises(ValueError):
                inst.install(repo, presets, repo_root=repo)
            # Ensure original repo themes remain intact
            self.assertEqual(len(list((repo / "themes").glob("*.json"))), 4)

    def test_prompt_selection_parses_numbers_slugs_and_all(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            write_multi_theme_repo(repo)
            presets = inst.discover_themes(repo)

            with contextlib.redirect_stdout(io.StringIO()):
                with mock.patch("builtins.input", return_value="1, beta-void"):
                    self.assertEqual(inst.prompt_selection(presets), ["alpha-sky", "beta-void"])

                with mock.patch("builtins.input", return_value="all"):
                    self.assertEqual(inst.prompt_selection(presets), ["alpha-sky", "beta-void"])

                with mock.patch("builtins.input", return_value="99"):
                    with self.assertRaises(ValueError):
                        inst.prompt_selection(presets)

    def test_cli_list_and_selective_install_subprocess(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            target = Path(td) / "installed"
            res_list = subprocess.run(
                [sys.executable, str(REPO_ROOT / "scripts" / "install.py"), "--list"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("event-horizon", res_list.stdout)

            res_inst = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts" / "install.py"),
                    "--themes",
                    "event-horizon",
                    "--mode",
                    "dark",
                    "--target",
                    str(target),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Themes (1)", res_inst.stdout)
            self.assertTrue((target / "themes" / "event-horizon-dark.json").is_file())
            self.assertFalse((target / "themes" / "event-horizon-light.json").exists())


if __name__ == "__main__":
    unittest.main()
