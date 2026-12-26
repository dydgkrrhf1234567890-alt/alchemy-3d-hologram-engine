#!/usr/bin/env python3
"""
app.py — Flask web interface for the Solid Vision Engine.

Runs locally on http://127.0.0.1:5000. Nothing is sent to any external
service; uploaded images are written to a temporary file and deleted after
rendering.
"""

from __future__ import annotations

import base64
import io
import os
import uuid

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from flask import Flask, jsonify, render_template, request

from solid_vision import SolidVisionEngine

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB upload cap
app.config["UPLOAD_FOLDER"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")

# Colormaps the UI offers; anything else falls back to viridis.
ALLOWED_CMAPS = {
    "viridis", "plasma", "inferno", "magma", "twilight",
    "cool", "hot", "spring", "summer", "autumn", "winter",
}

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _cmap_or_default(name: str | None) -> str:
    return name if name in ALLOWED_CMAPS else "viridis"


def _render_base64(X, Y, Z, title, cmap, view_elev, view_azim) -> str:
    """Render a surface plot and return it as base64-encoded PNG."""
    fig = plt.figure(figsize=(10, 7))
    ax = fig.add_subplot(111, projection="3d")
    surf = ax.plot_surface(X, Y, Z, cmap=cmap, linewidth=0, antialiased=False)
    ax.set_title(title)
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z (height)")
    ax.view_init(elev=view_elev, azim=view_azim)
    fig.colorbar(surf, ax=ax, shrink=0.5, aspect=5)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=100, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.getvalue()).decode("ascii")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    """Render a surface from a scalar complexity value and wave parameters."""
    try:
        data = request.get_json(silent=True) or {}
        resolution = int(_clamp(float(data.get("resolution", 200)), 50, 400))
        complexity = _clamp(float(data.get("complexity", 85.0)), 0.0, 200.0)
        resonance_freq = float(data.get("resonance_freq", 528.0))
        amplitude_scale = _clamp(float(data.get("amplitude_scale", 2.0)), 0.0, 5.0)
        base_frequency_ref = float(data.get("base_frequency_ref", 432.0))
        view_elev = _clamp(float(data.get("view_elev", 30.0)), -90.0, 90.0)
        view_azim = float(data.get("view_azim", -60.0))
        cmap = _cmap_or_default(data.get("cmap"))

        engine = SolidVisionEngine(resolution=resolution)
        X, Y, Z = engine.convert_2d_to_3d_hologram(
            image_complexity=complexity,
            resonance_freq=resonance_freq,
            amplitude_scale=amplitude_scale,
            base_frequency_ref=base_frequency_ref,
        )
        image = _render_base64(
            X, Y, Z,
            title="Solid Vision 3D Surface",
            cmap=cmap,
            view_elev=view_elev,
            view_azim=view_azim,
        )
        return jsonify({
            "status": "success",
            "image": image,
            "message": f"Rendered a {resolution} x {resolution} surface (complexity {complexity:g}).",
        })
    except Exception as exc:  # noqa: BLE001 - report the error to the page
        return jsonify({"status": "error", "message": f"Error generating surface: {exc}"}), 400


@app.route("/generate_from_image", methods=["POST"])
def generate_from_image():
    """Render a surface from an uploaded image used as a grayscale heightmap."""
    temp_path = None
    try:
        if "image" not in request.files:
            return jsonify({"status": "error", "message": "No image provided."}), 400
        file = request.files["image"]
        if not file or file.filename == "":
            return jsonify({"status": "error", "message": "No file selected."}), 400

        resolution = int(_clamp(float(request.form.get("resolution", 256)), 50, 400))
        amplitude_scale = _clamp(float(request.form.get("amplitude_scale", 2.0)), 0.0, 5.0)
        base_frequency_ref = float(request.form.get("base_frequency_ref", 432.0))
        resonance_freq = float(request.form.get("resonance_freq", 528.0))
        view_elev = _clamp(float(request.form.get("view_elev", 30.0)), -90.0, 90.0)
        view_azim = float(request.form.get("view_azim", -60.0))
        cmap = _cmap_or_default(request.form.get("cmap"))

        temp_path = os.path.join(app.config["UPLOAD_FOLDER"], f"upload_{uuid.uuid4().hex}")
        file.save(temp_path)

        engine = SolidVisionEngine(resolution=resolution)
        X, Y, Z = engine.convert_2d_to_3d_hologram(
            image_path=temp_path,
            resonance_freq=resonance_freq,
            amplitude_scale=amplitude_scale,
            base_frequency_ref=base_frequency_ref,
        )
        image = _render_base64(
            X, Y, Z,
            title="Image-Based 3D Surface",
            cmap=cmap,
            view_elev=view_elev,
            view_azim=view_azim,
        )
        return jsonify({
            "status": "success",
            "image": image,
            "message": f"Rendered the uploaded image as a {resolution} x {resolution} heightmap surface.",
        })
    except Exception as exc:  # noqa: BLE001 - report the error to the page
        return jsonify({"status": "error", "message": f"Error generating surface from image: {exc}"}), 400
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"})


if __name__ == "__main__":
    debug = os.environ.get("SOLID_VISION_DEBUG", "0") == "1"
    app.run(debug=debug, host="127.0.0.1", port=5000)
