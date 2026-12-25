<p align="center">
  <img src="assets/logo.webp" width="96" height="96" alt="Cosmic Horizons" />
</p>

<h1 align="center">Cosmic Horizons</h1>

<p align="center">
  Paired Dark and Light cosmic UI themes for <strong>Google Antigravity</strong>.
</p>

## Themes

Four paired **Dark** and **Light** presets sharing a common label across modes, each shipping with custom Home and Chat backdrops, Strong contrast tokens, and syntax highlighting. Expand any theme below to preview its wallpapers and color palettes.

<details>
<summary><strong>Event Horizon</strong></summary>

<br />

| Mode | Home | Chat |
| :---: | :---: | :---: |
| **Dark** | ![Event Horizon Dark Home](assets/event-horizon/dark-home.webp) | ![Event Horizon Dark Chat](assets/event-horizon/dark-chat.webp) |
| **Light** | ![Event Horizon Light Home](assets/event-horizon/light-home.webp) | ![Event Horizon Light Chat](assets/event-horizon/light-chat.webp) |

<p align="center">
  <img src="docs/palettes/event-horizon-dark.svg" alt="Event Horizon Dark Palette" width="48%" />
  &nbsp;
  <img src="docs/palettes/event-horizon-light.svg" alt="Event Horizon Light Palette" width="48%" />
</p>

</details>

<details>
<summary><strong>Singularity</strong></summary>

<br />

| Mode | Home | Chat |
| :---: | :---: | :---: |
| **Dark** | ![Singularity Dark Home](assets/singularity/dark-home.webp) | ![Singularity Dark Chat](assets/singularity/dark-chat.webp) |
| **Light** | ![Singularity Light Home](assets/singularity/light-home.webp) | ![Singularity Light Chat](assets/singularity/light-chat.webp) |

<p align="center">
  <img src="docs/palettes/singularity-dark.svg" alt="Singularity Dark Palette" width="48%" />
  &nbsp;
  <img src="docs/palettes/singularity-light.svg" alt="Singularity Light Palette" width="48%" />
</p>

</details>

<details>
<summary><strong>Perihelion</strong></summary>

<br />

| Mode | Home | Chat |
| :---: | :---: | :---: |
| **Dark** | ![Perihelion Dark Home](assets/perihelion/dark-home.webp) | ![Perihelion Dark Chat](assets/perihelion/dark-chat.webp) |
| **Light** | ![Perihelion Light Home](assets/perihelion/light-home.webp) | ![Perihelion Light Chat](assets/perihelion/light-chat.webp) |

<p align="center">
  <img src="docs/palettes/perihelion-dark.svg" alt="Perihelion Dark Palette" width="48%" />
  &nbsp;
  <img src="docs/palettes/perihelion-light.svg" alt="Perihelion Light Palette" width="48%" />
</p>

</details>

<details>
<summary><strong>Celestial Void</strong></summary>

<br />

| Mode | Home | Chat |
| :---: | :---: | :---: |
| **Dark** | ![Celestial Void Dark Home](assets/celestial-void/dark-home.webp) | ![Celestial Void Dark Chat](assets/celestial-void/dark-chat.webp) |
| **Light** | ![Celestial Void Light Home](assets/celestial-void/light-home.webp) | ![Celestial Void Light Chat](assets/celestial-void/light-chat.webp) |

<p align="center">
  <img src="docs/palettes/celestial-void-dark.svg" alt="Celestial Void Dark Palette" width="48%" />
  &nbsp;
  <img src="docs/palettes/celestial-void-light.svg" alt="Celestial Void Light Palette" width="48%" />
</p>

</details>

## Installation

### Option 1 — Clone directly into Antigravity's plugins folder

```bash
git clone https://github.com/javamercy/antigravity-themes.git ~/.gemini/config/plugins/cosmic-horizons
```

### Option 2 — Clone anywhere and run the installer

```bash
git clone https://github.com/javamercy/antigravity-themes.git cosmic-horizons
cd cosmic-horizons

# Install all themes
python scripts/install.py

# Or install only specific themes / modes
python scripts/install.py --list
python scripts/install.py --themes event-horizon singularity
python scripts/install.py --themes event-horizon --mode dark
python scripts/install.py --select
```

*(Use `python3` or `py` depending on your environment.)*

### Applying a Theme

1. Open **Plugins > Cosmic Horizons** in Antigravity and click **Apply** on any preset under **Themes**.
2. Switch presets or revert to `Default` anytime under **Settings > Appearance > Preset**.

## Structure & Scripts

```text
plugin.json          # Plugin manifest
themes/              # Theme presets (<slug>-dark.json, <slug>-light.json)
assets/              # Plugin logo and per-theme wallpapers (assets/<slug>/)
docs/palettes/       # Rendered SVG color palette cards for the README showcase
scripts/
  install.py         # Installs the plugin into ~/.gemini/config/plugins/cosmic-horizons
  validate_themes.py # Validates schema, asset limits, pair balance, and WCAG 2.1 AA contrast
  import_images.py   # Converts PNG/JPEG/WebP artwork from incoming/ into assets/<slug>/
tests/               # Unit tests (python -m unittest discover -s tests)
```

To replace a wallpaper or add a new theme pair, place 16:9 artwork in `incoming/<slug>/<mode>-<surface>.<ext>` and run:

```bash
python scripts/import_images.py
python scripts/validate_themes.py
python scripts/install.py
```

## License

[MIT](LICENSE)
