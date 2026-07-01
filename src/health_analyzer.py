"""
health_analyzer.py
-------------------
Aggregates a pixel-level NDVI grid into farmer/agronomist-friendly zones,
and builds a multi-flight time series so trends (improving vs. worsening)
are visible across missions -- not just a single snapshot.

Author: Kamal Nayan Mishra
"""

from __future__ import annotations
import numpy as np
from field_simulator import FieldConfig, generate_field, compute_ndvi, classify_health

HEALTH_LABELS = {0: "Bare/Non-veg", 1: "Stressed", 2: "Moderate", 3: "Healthy"}
HEALTH_COLORS = {0: "#8a8a8a", 1: "#d64545", 2: "#e0b03c", 3: "#4caf50"}


def grid_to_zones(ndvi: np.ndarray, zone_rows=4, zone_cols=6) -> list[dict]:
    """
    Splits the field grid into a zone_rows x zone_cols scouting grid
    (matches how agronomists divide a field for ground-truth checks)
    and summarizes each zone.
    """
    rows, cols = ndvi.shape
    r_step = rows // zone_rows
    c_step = cols // zone_cols
    zones = []
    zone_id = 1
    for zr in range(zone_rows):
        for zc in range(zone_cols):
            r0, r1 = zr * r_step, (zr + 1) * r_step if zr < zone_rows - 1 else rows
            c0, c1 = zc * c_step, (zc + 1) * c_step if zc < zone_cols - 1 else cols
            patch = ndvi[r0:r1, c0:c1]
            mean_ndvi = float(patch.mean())
            classes = classify_health(patch)
            # Status reflects the zone's *mean* NDVI (matches what's displayed),
            # not the pixel-majority class, which can look contradictory when
            # a few extreme outlier pixels skew the mean.
            dominant_class = int(classify_health(np.array([mean_ndvi]))[0])
            zones.append({
                "zone_id": f"Z{zone_id:02d}",
                "row": zr,
                "col": zc,
                "mean_ndvi": round(mean_ndvi, 3),
                "min_ndvi": round(float(patch.min()), 3),
                "max_ndvi": round(float(patch.max()), 3),
                "status": HEALTH_LABELS[dominant_class],
                "status_code": dominant_class,
                "color": HEALTH_COLORS[dominant_class],
                "area_pct_stressed": round(float((classes <= 1).mean() * 100), 1),
            })
            zone_id += 1
    return zones


def field_summary(ndvi: np.ndarray, zones: list[dict]) -> dict:
    classes = classify_health(ndvi)
    total = classes.size
    return {
        "mean_ndvi": round(float(ndvi.mean()), 3),
        "healthy_pct": round(float((classes == 3).mean() * 100), 1),
        "moderate_pct": round(float((classes == 2).mean() * 100), 1),
        "stressed_pct": round(float((classes == 1).mean() * 100), 1),
        "bare_pct": round(float((classes == 0).mean() * 100), 1),
        "worst_zones": sorted(zones, key=lambda z: z["mean_ndvi"])[:3],
        "best_zones": sorted(zones, key=lambda z: -z["mean_ndvi"])[:3],
        "total_zones": len(zones),
        "zones_needing_scouting": sum(1 for z in zones if z["status_code"] <= 1),
    }


def simulate_flight_history(n_flights=6, seed=42) -> list[dict]:
    """
    Simulates N sequential drone missions over the same field with a
    gradual recovery trend after an early stress event -- gives the
    dashboard a believable time series without needing real historic data.
    """
    rng = np.random.default_rng(seed)
    history = []
    stress_severity = 0.75
    for i in range(n_flights):
        cfg = FieldConfig(seed=seed + i, stress_zones=max(1, int(4 * stress_severity)))
        data = generate_field(cfg)
        ndvi = compute_ndvi(data["red"], data["nir"])
        history.append({
            "flight_no": i + 1,
            "date_offset_days": i * 7,
            "mean_ndvi": round(float(ndvi.mean()), 3),
            "healthy_pct": round(float((classify_health(ndvi) == 3).mean() * 100), 1),
        })
        # Recovery trend: stress eases each week (simulated remediation)
        stress_severity = max(0.1, stress_severity - rng.uniform(0.08, 0.16))
    return history


if __name__ == "__main__":
    data = generate_field()
    ndvi = compute_ndvi(data["red"], data["nir"])
    zones = grid_to_zones(ndvi)
    summary = field_summary(ndvi, zones)
    print("Zones:", len(zones))
    print("Summary:", summary["mean_ndvi"], summary["healthy_pct"], "% healthy")
    print("Worst zone:", summary["worst_zones"][0]["zone_id"], summary["worst_zones"][0]["mean_ndvi"])
