"""Unit tests for scripts/import_images.py."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import import_images as imp  # noqa: E402


class TestImportImages(unittest.TestCase):
    def test_resolve_destination_grouped_flat_and_logo(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            incoming = root / "incoming"
            assets = root / "assets"

            self.assertEqual(
                imp.resolve_destination(incoming / "Logo.PNG", incoming_dir=incoming, assets_dir=assets),
                assets / "logo.webp",
            )
            self.assertEqual(
                imp.resolve_destination(
                    incoming / "event-horizon" / "dark-home.png",
                    incoming_dir=incoming,
                    assets_dir=assets,
                ),
                assets / "event-horizon" / "dark-home.webp",
            )
            self.assertEqual(
                imp.resolve_destination(
                    incoming / "celestial-void-light-chat.jpeg",
                    incoming_dir=incoming,
                    assets_dir=assets,
                ),
                assets / "celestial-void" / "light-chat.webp",
            )
            self.assertEqual(
                imp.resolve_destination(
                    incoming / "Singularity" / "Dark-Chat-Column.WEBP",
                    incoming_dir=incoming,
                    assets_dir=assets,
                ),
                assets / "singularity" / "dark-chat-column.webp",
            )

    def test_resolve_destination_rejects_unknown_layout(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            incoming = root / "incoming"
            assets = root / "assets"

            for bad in (
                incoming / "random.png",
                incoming / "a" / "b" / "dark-home.png",
                incoming / "event-horizon" / "banner.png",
            ):
                with self.subTest(path=bad):
                    with self.assertRaises(ValueError):
                        imp.resolve_destination(bad, incoming_dir=incoming, assets_dir=assets)

    def test_import_webp_copies_without_external_tools(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            incoming = root / "incoming"
            assets = root / "assets"
            (incoming / "magnetosphere").mkdir(parents=True)
            src = incoming / "magnetosphere" / "dark-home.webp"
            src.write_bytes(b"RIFF\x00\x00\x00\x00WEBP")

            with mock.patch("shutil.which", return_value=None):
                imported = imp.import_all(incoming_dir=incoming, assets_dir=assets)

            self.assertEqual(len(imported), 1)
            dst = assets / "magnetosphere" / "dark-home.webp"
            self.assertTrue(dst.is_file())
            self.assertEqual(dst.read_bytes(), b"RIFF\x00\x00\x00\x00WEBP")

    def test_convert_uses_cwebp_with_alpha_quality(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            src = root / "logo.png"
            dst = root / "assets" / "logo.webp"
            src.write_bytes(b"PNG")

            with mock.patch("shutil.which", side_effect=lambda name: "/usr/bin/cwebp" if name == "cwebp" else None):
                with mock.patch("subprocess.run") as run_mock:
                    imp.convert_to_webp(src, dst, quality=94)

            run_mock.assert_called_once()
            cmd = run_mock.call_args[0][0]
            self.assertEqual(cmd[0], "/usr/bin/cwebp")
            self.assertIn("-alpha_q", cmd)
            self.assertIn("100", cmd)

    def test_convert_raises_clear_error_when_no_backend_exists(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            src = root / "sample.png"
            dst = root / "assets" / "sample.webp"
            src.write_bytes(b"PNG")

            with mock.patch("shutil.which", return_value=None):
                with mock.patch.dict(sys.modules, {"PIL": None, "PIL.Image": None}):
                    with self.assertRaises(RuntimeError):
                        imp.convert_to_webp(src, dst)


if __name__ == "__main__":
    unittest.main()
