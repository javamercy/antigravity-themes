<p align="center">
  <img src="assets/logo.webp" width="96" height="96" alt="Cosmic Horizons" />
</p>

<h1 align="center">Cosmic Horizons</h1>

<p align="center">
  Paired Dark and Light cosmic UI themes for <strong>Google Antigravity</strong>.
</p>

## Themes

Ten paired **Dark** and **Light** presets sharing a common label across modes, each shipping with custom Home and Chat backdrops, Strong contrast tokens, and syntax highlighting. Expand any theme below to preview its in-app appearance.

<details>
<summary><strong>Event Horizon</strong></summary>

<br />

| Mode | New Conversation | Conversation |
| :---: | :---: | :---: |
| **Dark** | ![Event Horizon Dark New Conversation](docs/previews/event-horizon/dark-home.webp) | ![Event Horizon Dark Conversation](docs/previews/event-horizon/dark-chat.webp) |
| **Light** | ![Event Horizon Light New Conversation](docs/previews/event-horizon/light-home.webp) | ![Event Horizon Light Conversation](docs/previews/event-horizon/light-chat.webp) |

</details>

<details>
<summary><strong>Singularity</strong></summary>

<br />

| Mode | New Conversation | Conversation |
| :---: | :---: | :---: |
| **Dark** | ![Singularity Dark New Conversation](docs/previews/singularity/dark-home.webp) | ![Singularity Dark Conversation](docs/previews/singularity/dark-chat.webp) |
| **Light** | ![Singularity Light New Conversation](docs/previews/singularity/light-home.webp) | ![Singularity Light Conversation](docs/previews/singularity/light-chat.webp) |

</details>

<details>
<summary><strong>Perihelion</strong></summary>

<br />

| Mode | New Conversation | Conversation |
| :---: | :---: | :---: |
| **Dark** | ![Perihelion Dark New Conversation](docs/previews/perihelion/dark-home.webp) | ![Perihelion Dark Conversation](docs/previews/perihelion/dark-chat.webp) |
| **Light** | ![Perihelion Light New Conversation](docs/previews/perihelion/light-home.webp) | ![Perihelion Light Conversation](docs/previews/perihelion/light-chat.webp) |

</details>

<details>
<summary><strong>Celestial Void</strong></summary>

<br />

| Mode | New Conversation | Conversation |
| :---: | :---: | :---: |
| **Dark** | ![Celestial Void Dark New Conversation](docs/previews/celestial-void/dark-home.webp) | ![Celestial Void Dark Conversation](docs/previews/celestial-void/dark-chat.webp) |
| **Light** | ![Celestial Void Light New Conversation](docs/previews/celestial-void/light-home.webp) | ![Celestial Void Light Conversation](docs/previews/celestial-void/light-chat.webp) |

</details>

<details>
<summary><strong>Magnetosphere</strong></summary>

<br />

| Mode | New Conversation | Conversation |
| :---: | :---: | :---: |
| **Dark** | ![Magnetosphere Dark New Conversation](docs/previews/magnetosphere/dark-home.webp) | ![Magnetosphere Dark Conversation](docs/previews/magnetosphere/dark-chat.webp) |
| **Light** | ![Magnetosphere Light New Conversation](docs/previews/magnetosphere/light-home.webp) | ![Magnetosphere Light Conversation](docs/previews/magnetosphere/light-chat.webp) |

</details>

<details>
<summary><strong>Red Giant</strong></summary>

<br />

| Mode | New Conversation | Conversation |
| :---: | :---: | :---: |
| **Dark** | ![Red Giant Dark New Conversation](docs/previews/red-giant/dark-home.webp) | ![Red Giant Dark Conversation](docs/previews/red-giant/dark-chat.webp) |
| **Light** | ![Red Giant Light New Conversation](docs/previews/red-giant/light-home.webp) | ![Red Giant Light Conversation](docs/previews/red-giant/light-chat.webp) |

</details>

<details>
<summary><strong>Solar Corona</strong></summary>

<br />

| Mode | New Conversation | Conversation |
| :---: | :---: | :---: |
| **Dark** | ![Solar Corona Dark New Conversation](docs/previews/solar-corona/dark-home.webp) | ![Solar Corona Dark Conversation](docs/previews/solar-corona/dark-chat.webp) |
| **Light** | ![Solar Corona Light New Conversation](docs/previews/solar-corona/light-home.webp) | ![Solar Corona Light Conversation](docs/previews/solar-corona/light-chat.webp) |

</details>

<details>
<summary><strong>Selenite</strong></summary>

<br />

| Mode | New Conversation | Conversation |
| :---: | :---: | :---: |
| **Dark** | ![Selenite Dark New Conversation](docs/previews/selenite/dark-home.webp) | ![Selenite Dark Conversation](docs/previews/selenite/dark-chat.webp) |
| **Light** | ![Selenite Light New Conversation](docs/previews/selenite/light-home.webp) | ![Selenite Light Conversation](docs/previews/selenite/light-chat.webp) |

</details>

<details>
<summary><strong>Quasar</strong></summary>

<br />

| Mode | New Conversation | Conversation |
| :---: | :---: | :---: |
| **Dark** | ![Quasar Dark New Conversation](docs/previews/quasar/dark-home.webp) | ![Quasar Dark Conversation](docs/previews/quasar/dark-chat.webp) |
| **Light** | ![Quasar Light New Conversation](docs/previews/quasar/light-home.webp) | ![Quasar Light Conversation](docs/previews/quasar/light-chat.webp) |

</details>

<details>
<summary><strong>Cryosphere</strong></summary>

<br />

| Mode | New Conversation | Conversation |
| :---: | :---: | :---: |
| **Dark** | ![Cryosphere Dark New Conversation](docs/previews/cryosphere/dark-home.webp) | ![Cryosphere Dark Conversation](docs/previews/cryosphere/dark-chat.webp) |
| **Light** | ![Cryosphere Light New Conversation](docs/previews/cryosphere/light-home.webp) | ![Cryosphere Light Conversation](docs/previews/cryosphere/light-chat.webp) |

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
plugin.json            # Plugin manifest
themes/                # Theme presets (<slug>-dark.json, <slug>-light.json)
assets/                # Plugin logo and per-theme wallpapers (assets/<slug>/)
docs/                  # README preview screenshots (previews/) and SVG palette cards (palettes/)
scripts/
  install.py           # Installs the plugin into ~/.gemini/config/plugins/cosmic-horizons
  validate_themes.py   # Validates schema, asset limits, pair balance, and WCAG 2.1 AA contrast
  import_images.py     # Converts PNG/JPEG/WebP artwork from incoming/ into assets/<slug>/
  generate_palettes.py # Generates SVG color palette cards in docs/palettes/ from themes/*.json
tests/                 # Unit tests (python -m unittest discover -s tests)
```

To replace a wallpaper or add a new theme pair, place 16:9 artwork in `incoming/<slug>/<mode>-<surface>.<ext>` and run:

```bash
python scripts/import_images.py
python scripts/generate_palettes.py
python scripts/validate_themes.py
python scripts/install.py
```

## License

[MIT](LICENSE)
