# Solid Vision Engine

**Turn a number or an image into a 3D surface plot — on your own machine, in a browser tab.**

Solid Vision Engine is a small Python tool with a command line and a local web UI. Give it a
scalar "complexity" value or upload an image and it builds a 3D surface (X, Y, Z numpy
arrays) and renders it with matplotlib. It runs entirely offline: no account, no cloud, no
telemetry.

![Solid Vision Engine web UI — scalar mode, complexity 85](docs/preview.png)

*The local web UI after pressing **Generate surface** with the default parameters.*

## What it does

- **Scalar mode** — one number (0–100 suggested) plus wave frequency, reference frequency and
  amplitude controls a radial ripple surface.
- **Image mode** — upload a PNG, JPEG or BMP; the image is converted to grayscale, resized to
  the grid and rendered as a heightmap surface.
- **Output** — an interactive matplotlib window, a saved PNG, or the rendered surface shown
  directly in the web UI.
- **Runs offline** — `app.py` binds to `127.0.0.1` only; uploaded images are written to a
  temporary file and deleted right after rendering.

## Honest limits — read this first

- It is a **stylised surface visualiser**, not a physical simulation, a real hologram, or a
  measurement tool. The "wave frequency" and "reference frequency" fields only shape the
  ripple pattern — their ratio sets how many ripples fit across the surface. They carry no
  physical units or meaning.
- Rendering uses matplotlib `plot_surface`. A 400 × 400 grid (the UI maximum) takes several
  seconds; higher resolutions take longer and more memory.
- The web UI is single-user and unauthenticated. Keep it on `127.0.0.1`; do not expose it to
  a network.
- No animation, no 3D file export (OBJ/STL), no batch mode, no GPU rendering.
- Tested on Python 3.12 with numpy 2.5, matplotlib 3.11, Pillow 10+ and Flask 3.1 (any
  versions meeting `requirements.txt` should work).

## Quick start

```bash
git clone https://github.com/dydgkrrhf1234567890-alt/alchemy-3d-hologram-engine.git
cd alchemy-3d-hologram-engine
pip install -r requirements.txt
```

### Web UI

```bash
python app.py
```

Open <http://127.0.0.1:5000>, choose **Scalar mode** or **Image mode**, adjust the controls
and press **Generate surface**. Right-click the result to save it, or use the CLI below for a
direct PNG export.

### Command line

```bash
# Default surface (200 x 200 grid, complexity 85) saved as a PNG
python solid_vision.py --save surface.png --no-show

# Custom resolution and complexity
python solid_vision.py --resolution 300 --complexity 60 --save surface.png --no-show

# Change the ripple density (frequency ratio) and camera angle
python solid_vision.py --freq 720 --ref-freq 432 --elev 45 --azim -30 --save surface.png --no-show

# Use an image as a heightmap
python solid_vision.py --image my_image.png --resolution 256 --save image_surface.png --no-show
```

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--resolution` | int | 200 | Samples per axis (8–400 practical range) |
| `--complexity` | float | 85.0 | Scalar complexity, 0–100 suggested (clamped to 0–200 in the UI) |
| `--freq` | float | 528.0 | Wave frequency parameter (stylistic, not physical) |
| `--ref-freq` | float | 432.0 | Reference frequency parameter; ripple density follows `freq / ref-freq` |
| `--amplitude` | float | 2.0 | Height multiplier |
| `--image` | path | — | Use an image as a grayscale heightmap instead of a scalar |
| `--cmap` | str | `viridis` | Any matplotlib colormap name |
| `--elev`, `--azim` | float | 30, −60 | Camera elevation / azimuth in degrees |
| `--save` | path | — | Write the rendered PNG here |
| `--no-show` | flag | off | Do not open a window (use with `--save`) |

### Python API

```python
from solid_vision import SolidVisionEngine

engine = SolidVisionEngine(resolution=200)
X, Y, Z = engine.convert_2d_to_3d_hologram(
    image_complexity=85.0,
    resonance_freq=528.0,
    amplitude_scale=2.0,
    base_frequency_ref=432.0,
)
engine.display_hologram(X, Y, Z, save_path="surface.png", show=False)
```

`convert_2d_to_3d_hologram(...)` returns three `(resolution, resolution)` numpy arrays. Pass
`image_path="photo.png"` instead of `image_complexity` to build a surface from an image.
`display_hologram(...)` renders them; `show=False` closes the figure instead of opening a
window.

### Web routes

| Route | Method | Purpose |
|-------|--------|---------|
| `/` | GET | The control page |
| `/generate` | POST (JSON) | Render from scalar parameters; returns a base64 PNG |
| `/generate_from_image` | POST (multipart) | Render from an uploaded image |
| `/health` | GET | Returns `{"status": "healthy"}` |

## Project layout

```
solid_vision.py      core engine + command line
app.py               Flask web UI (localhost only)
templates/index.html the control page
docs/preview.png     screenshot of the running web UI
requirements.txt     numpy, matplotlib, Pillow, Flask
LICENSE              MIT
```

## License

MIT — see [LICENSE](./LICENSE). Copyright © M❤️R.

---

**M❤️R — Offline, reproducible developer & small-business tools. Zero accounts, zero cloud.**

| Store | Recommended first | Other tools |
|-------|-------------------|-------------|
| [Gumroad](https://flejtmvptuf.gumroad.com/) · [itch.io](https://flejtmvptuf.itch.io/) | [ContractorQuoteCore](https://flejtmvptuf.gumroad.com/l/contractorquotecore) — *Quote. Revise. Print.* | [FactorBacktestCore](https://flejtmvptuf.gumroad.com/l/factorbacktestcore) — *Offline. Reproducible. Honest.* · [PortfolioOptCore](https://flejtmvptuf.gumroad.com/l/portfoliooptcore) — *Don't split by gut. Split by evidence.* |
