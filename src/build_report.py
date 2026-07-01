"""
build_report.py
----------------
Runs the full pipeline: simulate field -> compute NDVI -> classify health ->
generate the NDVI heatmap image -> export JSON payload for the HTML dashboard.

Run:
    python3 build_report.py

Outputs (into ../data and ../assets):
    dashboard_data.json   - all data the dashboard needs, pre-aggregated
    ndvi_heatmap.png      - field-level NDVI heatmap
    ndvi_histogram.png    - distribution of NDVI values across the field

Author: Kamal Nayan Mishra
"""

import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from field_simulator import FieldConfig, generate_field, compute_ndvi
from health_analyzer import grid_to_zones, field_summary, simulate_flight_history

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# Mustard-black brand-aligned NDVI colormap: bare/stressed -> mustard/red,
# healthy -> deep green, so it reads as agronomy data, not a generic heatmap.
NDVI_CMAP = LinearSegmentedColormap.from_list(
    "ndvi_mustard",
    ["#8a0f0f", "#d64545", "#F5A623", "#c7d94a", "#4caf50", "#1b5e20"],
    N=256,
)


def make_heatmap(ndvi: np.ndarray, out_path: str):
    fig, ax = plt.subplots(figsize=(9, 6), facecolor="#0d0d0d")
    im = ax.imshow(ndvi, cmap=NDVI_CMAP, vmin=-0.2, vmax=0.85)
    ax.set_title("NDVI Vegetation Health Map — Field A (Renukoot Test Plot)",
                 color="#F5A623", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("East-West grid cell", color="#cccccc")
    ax.set_ylabel("North-South grid cell", color="#cccccc")
    ax.tick_params(colors="#cccccc")
    for spine in ax.spines.values():
        spine.set_color("#333333")
    cbar = fig.colorbar(im, ax=ax, label="NDVI")
    cbar.ax.yaxis.label.set_color("#cccccc")
    cbar.ax.tick_params(colors="#cccccc")
    fig.patch.set_facecolor("#0d0d0d")
    ax.set_facecolor("#0d0d0d")
    plt.tight_layout()
    plt.savefig(out_path, dpi=150, facecolor="#0d0d0d")
    plt.close(fig)


def make_histogram(ndvi: np.ndarray, out_path: str):
    fig, ax = plt.subplots(figsize=(9, 4), facecolor="#0d0d0d")
    ax.hist(ndvi.flatten(), bins=30, color="#F5A623", edgecolor="#0d0d0d")
    ax.axvline(0.2, color="#d64545", linestyle="--", linewidth=1, label="Stress threshold")
    ax.axvline(0.6, color="#4caf50", linestyle="--", linewidth=1, label="Healthy threshold")
    ax.set_title("NDVI Distribution Across Field", color="#F5A623", fontsize=12, fontweight="bold")
    ax.set_xlabel("NDVI", color="#cccccc")
    ax.set_ylabel("Grid cell count", color="#cccccc")
    ax.tick_params(colors="#cccccc")
    ax.set_facecolor("#0d0d0d")
    fig.patch.set_facecolor("#0d0d0d")
    for spine in ax.spines.values():
        spine.set_color("#333333")
    legend = ax.legend(facecolor="#1a1a1a", edgecolor="#333333")
    for text in legend.get_texts():
        text.set_color("#cccccc")
    plt.tight_layout()
    plt.savefig(out_path, dpi=150, facecolor="#0d0d0d")
    plt.close(fig)


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(ASSETS_DIR, exist_ok=True)

    cfg = FieldConfig()
    raw = generate_field(cfg)
    ndvi = compute_ndvi(raw["red"], raw["nir"])

    zones = grid_to_zones(ndvi)
    summary = field_summary(ndvi, zones)
    history = simulate_flight_history()

    make_heatmap(ndvi, os.path.join(ASSETS_DIR, "ndvi_heatmap.png"))
    make_histogram(ndvi, os.path.join(ASSETS_DIR, "ndvi_histogram.png"))

    payload = {
        "field_name": cfg.field_name,
        "grid_shape": list(ndvi.shape),
        "summary": summary,
        "zones": zones,
        "flight_history": history,
        "generated_note": (
            "Sample/simulated data. Pipeline computes real NDVI from Red+NIR "
            "reflectance bands -- swap field_simulator.load_real_capture() "
            "for a georeferenced MicaSense/Pix4Dfields GeoTIFF export to run "
            "on real flight data."
        ),
    }

    out_json = os.path.join(DATA_DIR, "dashboard_data.json")
    with open(out_json, "w") as f:
        json.dump(payload, f, indent=2)

    print(f"Wrote {out_json}")
    print(f"Wrote {os.path.join(ASSETS_DIR, 'ndvi_heatmap.png')}")
    print(f"Wrote {os.path.join(ASSETS_DIR, 'ndvi_histogram.png')}")
    print(f"Mean NDVI: {summary['mean_ndvi']}  Healthy%: {summary['healthy_pct']}  Zones flagged: {summary['zones_needing_scouting']}")


if __name__ == "__main__":
    main()
