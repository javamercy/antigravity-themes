<p align="center">
  <img src="assets/logo.webp" alt="Cosmic Horizons" width="96" height="96" />
</p>

<h1 align="center">Cosmic Horizons</h1>

<p align="center">
  Paired Dark and Light cosmic UI themes for <strong>Google Antigravity</strong>, combining deep-space and matte daylight-sky Home artwork with calm atmospheric Chat backdrops.
</p>

## Included Themes

Each preset ships with matching **Dark** and **Light** variants under the same label, full Strong contrast tokens, and custom syntax highlighting.

| Theme | Dark | Light |
| --- | --- | --- |
| **Event Horizon**<br>Obsidian, amber gold & cobalt | ![Event Horizon Dark](assets/event-horizon/dark-home.webp) | ![Event Horizon Light](assets/event-horizon/light-home.webp) |
| **Singularity**<br>Indigo, electric cyan & violet | ![Singularity Dark](assets/singularity/dark-home.webp) | ![Singularity Light](assets/singularity/light-home.webp) |
| **Perihelion**<br>Plum, solar coral & orchid | ![Perihelion Dark](assets/perihelion/dark-home.webp) | ![Perihelion Light](assets/perihelion/light-home.webp) |
| **Celestial Void**<br>Midnight navy, sapphire & champagne gold | ![Celestial Void Dark](assets/celestial-void/dark-home.webp) | ![Celestial Void Light](assets/celestial-void/light-home.webp) |

## Installation

Clone the repository and run the installer script:

```bash
git clone https://github.com/javamercy/antigravity-themes.git cosmic-horizons
cd cosmic-horizons
python scripts/install.py
```

*(Use `python3` or `py` depending on your environment.)*

Alternatively, clone directly into Antigravity's plugins directory:

```bash
git clone https://github.com/javamercy/antigravity-themes.git ~/.gemini/config/plugins/cosmic-horizons
```

### Applying a Theme

1. Open **Plugins > Cosmic Horizons** in Antigravity and click **Apply** on any preset under **Themes**.
2. Switch presets or revert to `Default` anytime under **Settings > Appearance > Preset**.

## Structure & Scripts

```text
plugin.json          # Plugin manifest
themes/              # Theme presets (<slug>-dark.json, <slug>-light.json)
assets/              # Plugin logo and per-theme wallpapers (assets/<slug>/)
scripts/
  install.py         # Installs the plugin into ~/.gemini/config/plugins/cosmic-horizons
  validate_themes.py # Validates schema, asset limits, and WCAG 2.1 AA contrast
  import_images.py   # Converts PNG/JPEG/WebP artwork from incoming/ into assets/<slug>/
```

To replace any wallpaper, place a 16:9 image at `incoming/<theme>/<mode>-<surface>.<ext>` (for example `incoming/event-horizon/light-home.png`), then run:

```bash
python scripts/import_images.py
python scripts/validate_themes.py
python scripts/install.py
```

## License

[MIT](LICENSE)
