# 🌾 Crop Health Dashboard — NDVI Analysis from Drone Imagery

A Python pipeline that turns drone-captured Red/NIR reflectance data into a
field-level crop health report: NDVI computation, zone-based stress
detection, and a self-contained interactive dashboard — built to mirror the
precision-agriculture workflows used at companies like **BharatRohan**,
**Skylark Drones**, and **IdeaForge**.

![NDVI Heatmap](assets/ndvi_heatmap.png)

## What it does

1. **Simulates a drone capture** — a Red/NIR reflectance grid matching what
   a MicaSense/DJI P4 Multispectral sensor exports per flight (see note on
   real data below).
2. **Computes NDVI** — the standard `(NIR - Red) / (NIR + Red)` vegetation
   index used across precision agriculture.
3. **Classifies health** — buckets every pixel into Healthy / Moderate /
   Stressed / Bare using agronomic NDVI thresholds.
4. **Aggregates into scouting zones** — splits the field into a 6×4 grid
   matching how field teams divide a plot for ground-truth checks, and
   ranks zones by severity.
5. **Tracks flight history** — simulates a multi-week mission series so
   recovery/decline trends are visible, not just a single snapshot.
6. **Renders a dashboard** — one self-contained HTML file with KPI cards,
   the NDVI heatmap, a zone health grid, distribution histogram, a
   flight-history trend chart, and a "zones needing attention" table.

## Why simulated data (and how to go real)

Consumer drone RGB cameras don't capture the Near-Infrared band NDVI
needs, so this pipeline simulates a realistic 2-band Red/NIR grid rather
than faking NDVI from RGB alone (which is a common but agronomically
unreliable shortcut). The simulation still runs on the *exact* same NDVI
math a real capture would use.

To run this on a real flight:

```python
# in field_simulator.py — swap generate_field() for:
load_real_capture("red_band.tif", "nir_band.tif")
```

That function is stubbed to accept georeferenced Red/NIR GeoTIFF bands
exported from **Pix4Dfields** or **MicaSense Atlas**. It needs `rasterio`
(`pip install rasterio --break-system-packages`), which isn't bundled here
to keep the base install dependency-free.

## Project structure

```
crop-health-dashboard/
├── src/
│   ├── field_simulator.py       # generates Red/NIR grid, computes NDVI
│   ├── health_analyzer.py       # zone aggregation + flight history
│   ├── build_report.py          # runs pipeline, exports JSON + PNGs
│   └── build_dashboard_html.py  # assembles the final HTML dashboard
├── data/
│   └── dashboard_data.json      # generated data payload
├── assets/
│   ├── ndvi_heatmap.png
│   └── ndvi_histogram.png
├── crop_health_dashboard.html   # ← open this in a browser
└── requirements.txt
```

## Run it

```bash
pip install -r requirements.txt

cd src
python3 build_report.py          # generates data/ and assets/
python3 build_dashboard_html.py  # generates crop_health_dashboard.html

open ../crop_health_dashboard.html   # macOS
```

No server, no external calls after generation — the dashboard embeds all
data and images as a single portable HTML file.

## Sample output

| Metric | Value |
|---|---|
| Mean NDVI | 0.648 |
| Healthy area | 77.5% |
| Moderate area | 11.3% |
| Stressed area | 6.5% |
| Scouting zones flagged | tracked per flight |

*(Exact numbers vary per run — the field is procedurally generated with a
fixed seed for reproducibility; remove the seed in `FieldConfig` for fresh
fields each run.)*

## Tech stack

- **Python** — NumPy for the reflectance grid + NDVI math, Matplotlib for
  the heatmap/histogram renders
- **Chart.js** — trend chart in the dashboard (CDN, no build step)
- **Zero external services** — runs fully offline, no API keys, no cloud
  dependency

## Roadmap

- [ ] Swap in a real MicaSense/Pix4Dfields GeoTIFF capture from an actual
      flight
- [ ] Add GSD (Ground Sample Distance) calculator as a companion tool
- [ ] Multi-field comparison view
- [ ] Export a PDF scouting report per flight

## Author

**Kamal Nayan Mishra**
BCA · Drone Technology Diploma · DGCA Remote Pilot License
[github.com/kamalnayanmishra14](https://github.com/kamalnayanmishra14)
