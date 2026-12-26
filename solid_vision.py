#!/usr/bin/env python3
"""
solid_vision.py — Solid Vision Engine core.

Turns a single number (a "complexity" value) or a 2D image into a 3D surface
(X, Y, Z numpy arrays) for visualisation. Rendering to a matplotlib figure is
done by ``SolidVisionEngine.display_hologram``; a small CLI is included at the
bottom of this file.

The engine is a purely stylistic visualiser: the "frequency" parameters shape
the ripple pattern of the surface and carry no physical meaning.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Tuple

import numpy as np


class SolidVisionEngine:
    """Generate 3D surfaces from a scalar value or a grayscale heightmap."""

    DEFAULT_FREQ = 528.0
    DEFAULT_REF_FREQ = 432.0

    def __init__(self, resolution: int = 200):
        resolution = int(resolution)
        if resolution < 8:
            raise ValueError("resolution must be at least 8")
        self.resolution = resolution

    # ------------------------------------------------------------------ #
    # Surface generation
    # ------------------------------------------------------------------ #
    def convert_2d_to_3d_hologram(
        self,
        image_complexity: Optional[float] = None,
        resonance_freq: float = DEFAULT_FREQ,
        image_path: Optional[str] = None,
        amplitude_scale: float = 2.0,
        base_frequency_ref: float = DEFAULT_REF_FREQ,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Build a 3D surface.

        Parameters
        ----------
        image_complexity:
            Scalar "complexity" (0-100 is the suggested range). Higher values
            add sharper, more detailed ripples. Ignored when ``image_path`` is set.
        resonance_freq, base_frequency_ref:
            Stylistic wave parameters. Their ratio sets how many ripples fit
            across the surface; they are not physical units.
        image_path:
            Optional path to a 2D image. The image is converted to grayscale
            and resized to the engine grid, then used as a heightmap.
        amplitude_scale:
            Multiplier applied to the final height (Z).

        Returns
        -------
        (X, Y, Z) — three 2D numpy arrays of shape (resolution, resolution).
        """
        n = self.resolution
        axis = np.linspace(-1.0, 1.0, n)
        X, Y = np.meshgrid(axis, axis)
        r = np.sqrt(X ** 2 + Y ** 2)
        theta = np.arctan2(Y, X)

        ref = float(base_frequency_ref) if base_frequency_ref else self.DEFAULT_REF_FREQ
        if ref == 0:
            ref = self.DEFAULT_REF_FREQ
        ratio = float(resonance_freq) / ref
        ratio = float(np.clip(ratio, 0.05, 50.0))
        wave_number = 8.0 * np.pi * ratio  # ripples across the unit radius

        if image_path is not None:
            height = self._load_heightmap(image_path, n)
            envelope = np.exp(-0.8 * r ** 2)
            Z = (height - 0.5) * 2.0 * envelope + 0.25 * height * np.sin(wave_number * r)
        else:
            complexity = 85.0 if image_complexity is None else float(image_complexity)
            level = float(np.clip(complexity / 100.0, 0.0, 2.0))
            envelope = np.exp(-1.6 * r ** 2)
            ripple = np.sin(wave_number * r)
            detail = 0.35 * level * np.cos(3.0 * theta) * np.sin(0.5 * wave_number * r)
            Z = envelope * (0.55 + 0.45 * level) * (ripple + detail)

        Z = np.asarray(Z, dtype=float) * float(amplitude_scale)
        return X, Y, Z

    def _load_heightmap(self, image_path: str, n: int) -> np.ndarray:
        from PIL import Image

        path = Path(image_path)
        if not path.is_file():
            raise FileNotFoundError(f"image not found: {image_path}")
        with Image.open(path) as img:
            gray = img.convert("L").resize((n, n), Image.LANCZOS)
            arr = np.asarray(gray, dtype=float) / 255.0
        return arr

    # ------------------------------------------------------------------ #
    # Rendering
    # ------------------------------------------------------------------ #
    def display_hologram(
        self,
        X: np.ndarray,
        Y: np.ndarray,
        Z: np.ndarray,
        title: str = "Solid Vision 3D Surface",
        cmap: str = "viridis",
        view_elev: float = 30.0,
        view_azim: float = -60.0,
        save_path: Optional[str] = None,
        show: bool = True,
    ) -> None:
        """Render (X, Y, Z) as a 3D surface plot; optionally save a PNG."""
        import matplotlib.pyplot as plt

        fig = plt.figure(figsize=(10, 7))
        ax = fig.add_subplot(111, projection="3d")
        surf = ax.plot_surface(X, Y, Z, cmap=cmap, linewidth=0, antialiased=False)
        ax.set_title(title)
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_zlabel("Z (height)")
        ax.view_init(elev=view_elev, azim=view_azim)
        fig.colorbar(surf, ax=ax, shrink=0.5, aspect=5)

        if save_path:
            out = Path(save_path)
            if out.parent and str(out.parent) != ".":
                out.parent.mkdir(parents=True, exist_ok=True)
            fig.savefig(out, dpi=120, bbox_inches="tight")
        if show:
            plt.show()
        else:
            plt.close(fig)


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Render a 3D surface from a complexity value or an image."
    )
    parser.add_argument("--resolution", type=int, default=200,
                        help="samples per axis (default: 200)")
    parser.add_argument("--complexity", type=float, default=85.0,
                        help="complexity value, 0-100 suggested (default: 85)")
    parser.add_argument("--freq", type=float, default=SolidVisionEngine.DEFAULT_FREQ,
                        help="wave frequency parameter (default: 528)")
    parser.add_argument("--ref-freq", type=float, default=SolidVisionEngine.DEFAULT_REF_FREQ,
                        help="reference frequency parameter (default: 432)")
    parser.add_argument("--amplitude", type=float, default=2.0,
                        help="height multiplier (default: 2.0)")
    parser.add_argument("--image", type=str, default=None,
                        help="path to an image to use as a heightmap")
    parser.add_argument("--cmap", type=str, default="viridis",
                        help="matplotlib colormap name (default: viridis)")
    parser.add_argument("--elev", type=float, default=30.0,
                        help="camera elevation in degrees (default: 30)")
    parser.add_argument("--azim", type=float, default=-60.0,
                        help="camera azimuth in degrees (default: -60)")
    parser.add_argument("--save", type=str, default=None,
                        help="write the rendered PNG to this path")
    parser.add_argument("--no-show", action="store_true",
                        help="do not open an interactive window (use with --save)")
    return parser


def main(argv: Optional[list] = None) -> int:
    args = _build_arg_parser().parse_args(argv)
    engine = SolidVisionEngine(resolution=args.resolution)
    if args.image:
        X, Y, Z = engine.convert_2d_to_3d_hologram(
            image_path=args.image,
            resonance_freq=args.freq,
            amplitude_scale=args.amplitude,
            base_frequency_ref=args.ref_freq,
        )
        title = "Image-Based 3D Surface"
    else:
        X, Y, Z = engine.convert_2d_to_3d_hologram(
            image_complexity=args.complexity,
            resonance_freq=args.freq,
            amplitude_scale=args.amplitude,
            base_frequency_ref=args.ref_freq,
        )
        title = "Solid Vision 3D Surface"
    engine.display_hologram(
        X, Y, Z,
        title=title,
        cmap=args.cmap,
        view_elev=args.elev,
        view_azim=args.azim,
        save_path=args.save,
        show=not args.no_show,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
