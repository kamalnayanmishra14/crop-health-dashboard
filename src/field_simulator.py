"""
field_simulator.py
-------------------
Generates a realistic synthetic drone orthomosaic reflectance grid for a
farm field, standing in for real DJI P4 Multispectral / MicaSense capture
data until real flight imagery is available.

Why simulated data:
    A true crop-health pipeline needs Red + Near-Infrared (NIR) reflectance
    bands to compute NDVI. Consumer RGB drone cameras don't capture NIR, so
    this module simulates a 2-band (Red, NIR) reflectance grid the same
    shape a MicaSense/Sentinel-2 clip would produce. Swap `generate_field()`
    for a real raster loader (see `load_real_capture()` stub below) once
    multispectral tiles are available.

Author: Kamal Nayan Mishra
"""

from __future__ import annotations
import numpy as np
from dataclasses import dataclass


@dataclass
class FieldConfig:
    rows: int = 40           # grid rows  (north-south)
    cols: int = 60           # grid cols  (east-west)
    seed: int = 42
    stress_zones: int = 7    # number of induced stress patches
    field_name: str = "Field A - Renukoot Test Plot"


def generate_field(config: FieldConfig = FieldConfig()) -> dict:
    """
    Produce a synthetic Red / NIR reflectance grid plus metadata.

    Returns dict with:
        red   : (rows, cols) float32 array, reflectance 0-1
        nir   : (rows, cols) float32 array, reflectance 0-1
        config: the FieldConfig used
    """
    rng = np.random.default_rng(config.seed)
    rows, cols = config.rows, config.cols

    # Healthy crop baseline reflectance (typical green vegetation signature)
    base_red = 0.08 + rng.normal(0, 0.01, size=(rows, cols))
    base_nir = 0.55 + rng.normal(0, 0.03, size=(rows, cols))

    # Smooth baseline with a simple moving-average blur so neighboring
    # cells behave like a continuous canopy rather than pure noise
    def blur(arr, k=3):
        pad = k // 2
        padded = np.pad(arr, pad, mode="edge")
        out = np.zeros_like(arr)
        for i in range(arr.shape[0]):
            for j in range(arr.shape[1]):
                out[i, j] = padded[i:i + k, j:j + k].mean()
        return out

    base_red = blur(base_red)
    base_nir = blur(base_nir)

    # Inject stress zones: irrigation gaps, pest patches, nutrient deficiency
    # -> raises red reflectance, lowers NIR reflectance (classic stress signature)
    for _ in range(config.stress_zones):
        cy, cx = rng.integers(0, rows), rng.integers(0, cols)
        radius = rng.integers(4, 9)
        severity = rng.uniform(0.4, 1.0)  # 0=mild, 1=severe
        yy, xx = np.ogrid[:rows, :cols]
        dist = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
        mask = np.clip(1 - dist / radius, 0, 1)  # falls off from center
        base_red += mask * severity * 0.22
        base_nir -= mask * severity * 0.42

    red = np.clip(base_red, 0.01, 0.5).astype(np.float32)
    nir = np.clip(base_nir, 0.05, 0.9).astype(np.float32)

    return {"red": red, "nir": nir, "config": config}


def compute_ndvi(red: np.ndarray, nir: np.ndarray) -> np.ndarray:
    """Standard NDVI = (NIR - Red) / (NIR + Red), range -1..1."""
    denom = nir + red
    denom[denom == 0] = 1e-6
    return (nir - red) / denom


def classify_health(ndvi: np.ndarray) -> np.ndarray:
    """
    Bucket NDVI values into 4 agronomic health classes.
    Thresholds follow common precision-ag conventions.
        0 = Bare/Water/Non-veg  (ndvi < 0.2)
        1 = Stressed             (0.2 <= ndvi < 0.4)
        2 = Moderate              (0.4 <= ndvi < 0.6)
        3 = Healthy               (ndvi >= 0.6)
    """
    classes = np.zeros_like(ndvi, dtype=np.int8)
    classes[(ndvi >= 0.2) & (ndvi < 0.4)] = 1
    classes[(ndvi >= 0.4) & (ndvi < 0.6)] = 2
    classes[ndvi >= 0.6] = 3
    return classes


def load_real_capture(red_band_path: str, nir_band_path: str) -> dict:
    """
    Stub for swapping in a real multispectral capture.
    Point this at georeferenced Red/NIR GeoTIFF bands exported from
    Pix4Dfields / MicaSense Atlas and it slots into the same pipeline.

    NOTE: requires rasterio (not installed in this environment).
        pip install rasterio --break-system-packages
    """
    raise NotImplementedError(
        "Install rasterio and implement GeoTIFF band loading here "
        "to switch from simulated to real drone captures."
    )


if __name__ == "__main__":
    data = generate_field()
    ndvi = compute_ndvi(data["red"], data["nir"])
    print(f"Field: {data['config'].field_name}")
    print(f"Grid shape: {ndvi.shape}")
    print(f"NDVI range: {ndvi.min():.3f} to {ndvi.max():.3f}")
    print(f"Mean NDVI: {ndvi.mean():.3f}")
