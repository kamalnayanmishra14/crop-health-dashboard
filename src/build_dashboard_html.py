"""
build_dashboard_html.py
------------------------
Assembles the self-contained crop_health_dashboard.html file:
embeds dashboard_data.json + base64-encodes the heatmap/histogram PNGs
so the whole dashboard is one file that opens in any browser, no server.

Run after build_report.py.

Author: Kamal Nayan Mishra
"""

import os
import json
import base64

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
OUT_PATH = os.path.join(BASE_DIR, "crop_health_dashboard.html")

with open(os.path.join(DATA_DIR, "dashboard_data.json")) as f:
    DATA = json.load(f)

with open(os.path.join(ASSETS_DIR, "ndvi_heatmap.png"), "rb") as f:
    HEATMAP_B64 = base64.b64encode(f.read()).decode()

with open(os.path.join(ASSETS_DIR, "ndvi_histogram.png"), "rb") as f:
    HISTOGRAM_B64 = base64.b64encode(f.read()).decode()

DATA_JSON = json.dumps(DATA)

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Crop Health Dashboard — __FIELD_NAME__</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.5.1" integrity="sha384-jb8JQMbMoBUzgWatfe6COACi2ljcDdZQ2OxczGA3bGNeWe+6DChMTBJemed7ZnvJ" crossorigin="anonymous"></script>
<style>
  :root{
    --mustard:#F5A623;
    --mustard-dim:#c9861a;
    --black:#0d0d0d;
    --card:#161616;
    --card-2:#1c1c1c;
    --border:#2b2b2b;
    --text:#e8e8e8;
    --text-dim:#9a9a9a;
    --healthy:#4caf50;
    --moderate:#e0b03c;
    --stressed:#d64545;
    --bare:#8a8a8a;
    --radius:10px;
  }
  *{box-sizing:border-box;}
  body{
    margin:0; background:var(--black); color:var(--text);
    font-family:"Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    -webkit-font-smoothing:antialiased;
  }
  .wrap{max-width:1280px; margin:0 auto; padding:28px 24px 60px;}

  header{
    display:flex; justify-content:space-between; align-items:flex-end;
    flex-wrap:wrap; gap:16px;
    border-bottom:2px solid var(--mustard);
    padding-bottom:18px; margin-bottom:26px;
  }
  .brand-eyebrow{
    color:var(--mustard); font-size:12px; letter-spacing:2.5px;
    text-transform:uppercase; font-weight:700; margin-bottom:6px;
  }
  h1{margin:0; font-size:26px; font-weight:700; letter-spacing:0.3px;}
  .field-meta{color:var(--text-dim); font-size:13px; margin-top:6px;}
  .pilot-tag{
    text-align:right; font-size:12px; color:var(--text-dim); line-height:1.6;
  }
  .pilot-tag strong{color:var(--mustard);}

  .banner{
    background:linear-gradient(90deg, rgba(245,166,35,0.12), rgba(245,166,35,0));
    border:1px solid var(--border); border-left:3px solid var(--mustard);
    border-radius:var(--radius); padding:12px 16px; font-size:12.5px;
    color:var(--text-dim); margin-bottom:24px;
  }
  .banner b{color:var(--mustard);}

  .kpi-row{
    display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr));
    gap:16px; margin-bottom:24px;
  }
  .kpi{
    background:var(--card); border:1px solid var(--border); border-radius:var(--radius);
    padding:18px 20px;
  }
  .kpi-label{font-size:11.5px; letter-spacing:1px; text-transform:uppercase; color:var(--text-dim); margin-bottom:8px;}
  .kpi-value{font-size:30px; font-weight:700;}
  .kpi-sub{font-size:12px; color:var(--text-dim); margin-top:4px;}
  .kpi.accent .kpi-value{color:var(--mustard);}
  .kpi.good .kpi-value{color:var(--healthy);}
  .kpi.warn .kpi-value{color:var(--moderate);}
  .kpi.bad .kpi-value{color:var(--stressed);}

  .grid-2{display:grid; grid-template-columns:1.3fr 1fr; gap:18px; margin-bottom:18px;}
  .grid-3{display:grid; grid-template-columns:repeat(3,1fr); gap:18px; margin-bottom:24px;}
  @media (max-width:900px){ .grid-2, .grid-3{grid-template-columns:1fr;} }

  .card{
    background:var(--card); border:1px solid var(--border); border-radius:var(--radius);
    padding:18px 20px;
  }
  .card h3{
    margin:0 0 4px; font-size:14px; font-weight:600; color:var(--text);
  }
  .card .card-sub{font-size:12px; color:var(--text-dim); margin-bottom:14px;}
  .card img{width:100%; border-radius:6px; display:block;}

  .zone-grid{
    display:grid; grid-template-columns:repeat(6, 1fr); gap:5px; margin-top:6px;
  }
  .zone-cell{
    aspect-ratio:1.4; border-radius:5px; display:flex; align-items:center; justify-content:center;
    font-size:10.5px; font-weight:700; color:#0d0d0d; cursor:default;
    transition:transform 0.12s ease;
  }
  .zone-cell:hover{transform:scale(1.08); outline:2px solid var(--mustard);}

  .legend{display:flex; gap:14px; flex-wrap:wrap; margin-top:12px; font-size:11.5px; color:var(--text-dim);}
  .legend span{display:inline-flex; align-items:center; gap:6px;}
  .dot{width:10px; height:10px; border-radius:50%; display:inline-block;}

  table{width:100%; border-collapse:collapse; font-size:12.5px;}
  thead th{
    text-align:left; padding:8px 10px; color:var(--text-dim); text-transform:uppercase;
    font-size:10.5px; letter-spacing:0.5px; border-bottom:1px solid var(--border);
  }
  tbody td{padding:8px 10px; border-bottom:1px solid #232323;}
  tbody tr:hover{background:#1f1f1f;}
  .status-pill{
    display:inline-block; padding:2px 9px; border-radius:20px; font-size:11px; font-weight:600;
  }

  .flight-select{
    background:var(--card-2); color:var(--text); border:1px solid var(--border);
    border-radius:6px; padding:6px 10px; font-size:12.5px;
  }

  footer{
    margin-top:30px; padding-top:16px; border-top:1px solid var(--border);
    font-size:11.5px; color:var(--text-dim); display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px;
  }
  footer a{color:var(--mustard); text-decoration:none;}
</style>
</head>
<body>
<div class="wrap">

  <header>
    <div>
      <div class="brand-eyebrow">Precision Agriculture · NDVI Analysis</div>
      <h1>Crop Health Dashboard</h1>
      <div class="field-meta" id="field-meta"></div>
    </div>
    <div class="pilot-tag">
      Built by <strong>Kamal Nayan Mishra</strong><br>
      DGCA Remote Pilot · BCA · Drone Tech Diploma<br>
      github.com/kamalnayanmishra14
    </div>
  </header>

  <div class="banner" id="data-banner"></div>

  <section class="kpi-row" id="kpi-row"></section>

  <section class="grid-2">
    <div class="card">
      <h3>NDVI Vegetation Health Map</h3>
      <div class="card-sub">Computed from simulated Red/NIR reflectance grid — swap in real MicaSense/Pix4Dfields bands to run on live flights</div>
      <img src="data:image/png;base64,__HEATMAP_B64__" alt="NDVI heatmap">
    </div>
    <div class="card">
      <h3>Scouting Grid — Zone Health</h3>
      <div class="card-sub">24-zone grid matching typical ground-truth scouting layout</div>
      <div class="zone-grid" id="zone-grid"></div>
      <div class="legend">
        <span><span class="dot" style="background:#4caf50"></span>Healthy (NDVI ≥ 0.6)</span>
        <span><span class="dot" style="background:#e0b03c"></span>Moderate (0.4–0.6)</span>
        <span><span class="dot" style="background:#d64545"></span>Stressed (0.2–0.4)</span>
        <span><span class="dot" style="background:#8a8a8a"></span>Bare/Non-veg (&lt;0.2)</span>
      </div>
    </div>
  </section>

  <section class="grid-2">
    <div class="card">
      <h3>NDVI Distribution</h3>
      <div class="card-sub">Histogram of per-pixel NDVI values across the field</div>
      <img src="data:image/png;base64,__HISTOGRAM_B64__" alt="NDVI histogram">
    </div>
    <div class="card">
      <h3>Flight History Trend</h3>
      <div class="card-sub">Mean NDVI &amp; healthy-area % across sequential missions</div>
      <canvas id="trend-chart" height="220"></canvas>
    </div>
  </section>

  <section class="grid-3">
    <div class="card" style="grid-column: span 3;">
      <h3>Zones Requiring Attention</h3>
      <div class="card-sub">Lowest mean-NDVI zones — prioritize for ground scouting</div>
      <table>
        <thead><tr><th>Zone</th><th>Status</th><th>Mean NDVI</th><th>NDVI Range</th><th>% Area Stressed</th></tr></thead>
        <tbody id="worst-zones-body"></tbody>
      </table>
    </div>
  </section>

  <footer>
    <span id="data-date"></span>
    <span>Pipeline: field_simulator.py → health_analyzer.py → build_report.py → build_dashboard_html.py</span>
  </footer>
</div>

<script>
const DATA = __DATA_JSON__;
const STATUS_COLORS = {"Healthy":"#4caf50","Moderate":"#e0b03c","Stressed":"#d64545","Bare/Non-veg":"#8a8a8a"};

function fmtPct(v){ return v.toFixed(1) + "%"; }

document.getElementById("field-meta").textContent =
  DATA.field_name + " · " + DATA.grid_shape[0] + "×" + DATA.grid_shape[1] + " pixel grid · " + DATA.summary.total_zones + " scouting zones";

document.getElementById("data-banner").innerHTML =
  "<b>Sample data notice:</b> " + DATA.generated_note;

document.getElementById("data-date").textContent =
  "Report generated · Flight " + DATA.flight_history[DATA.flight_history.length-1].flight_no + " of series";

// KPI cards
const s = DATA.summary;
const kpis = [
  {label:"Mean NDVI", value:s.mean_ndvi.toFixed(3), cls:"accent", sub:"Field-wide average"},
  {label:"Healthy Area", value:fmtPct(s.healthy_pct), cls:"good", sub:"NDVI ≥ 0.6"},
  {label:"Moderate Area", value:fmtPct(s.moderate_pct), cls:"warn", sub:"0.4 ≤ NDVI < 0.6"},
  {label:"Stressed Area", value:fmtPct(s.stressed_pct), cls:"bad", sub:"0.2 ≤ NDVI < 0.4"},
  {label:"Zones Flagged", value:s.zones_needing_scouting, cls:"bad", sub:"of " + s.total_zones + " total zones"},
];
document.getElementById("kpi-row").innerHTML = kpis.map(k =>
  `<div class="kpi ${k.cls}"><div class="kpi-label">${k.label}</div><div class="kpi-value">${k.value}</div><div class="kpi-sub">${k.sub}</div></div>`
).join("");

// Zone grid (6 cols x 4 rows matching grid_to_zones layout)
const zoneGrid = document.getElementById("zone-grid");
const sortedZones = [...DATA.zones].sort((a,b) => (a.row - b.row) || (a.col - b.col));
zoneGrid.innerHTML = sortedZones.map(z =>
  `<div class="zone-cell" style="background:${z.color}" title="${z.zone_id} — ${z.status} — NDVI ${z.mean_ndvi}">${z.zone_id}</div>`
).join("");

// Worst zones table
document.getElementById("worst-zones-body").innerHTML = s.worst_zones.map(z => `
  <tr>
    <td>${z.zone_id}</td>
    <td><span class="status-pill" style="background:${STATUS_COLORS[z.status]}22; color:${STATUS_COLORS[z.status]}">${z.status}</span></td>
    <td>${z.mean_ndvi.toFixed(3)}</td>
    <td>${z.min_ndvi.toFixed(3)} – ${z.max_ndvi.toFixed(3)}</td>
    <td>${z.area_pct_stressed.toFixed(1)}%</td>
  </tr>
`).join("");

// Trend chart
const trendCtx = document.getElementById("trend-chart").getContext("2d");
new Chart(trendCtx, {
  type: "line",
  data: {
    labels: DATA.flight_history.map(f => "Flight " + f.flight_no + " (D" + f.date_offset_days + ")"),
    datasets: [
      {
        label: "Mean NDVI",
        data: DATA.flight_history.map(f => f.mean_ndvi),
        borderColor: "#F5A623",
        backgroundColor: "#F5A62330",
        borderWidth: 2, tension: 0.3, pointRadius: 3, yAxisID: "y",
      },
      {
        label: "Healthy Area %",
        data: DATA.flight_history.map(f => f.healthy_pct),
        borderColor: "#4caf50",
        backgroundColor: "#4caf5030",
        borderWidth: 2, tension: 0.3, pointRadius: 3, yAxisID: "y1",
      }
    ]
  },
  options: {
    responsive: true,
    interaction: {mode:"index", intersect:false},
    plugins: {
      legend: {labels:{color:"#cccccc"}},
    },
    scales: {
      x: {ticks:{color:"#9a9a9a"}, grid:{color:"#232323"}},
      y: {position:"left", ticks:{color:"#9a9a9a"}, grid:{color:"#232323"}, title:{display:true, text:"NDVI", color:"#9a9a9a"}},
      y1: {position:"right", ticks:{color:"#9a9a9a"}, grid:{display:false}, title:{display:true, text:"Healthy %", color:"#9a9a9a"}},
    }
  }
});
</script>
</body>
</html>
"""

html = (HTML_TEMPLATE
    .replace("__FIELD_NAME__", DATA["field_name"])
    .replace("__HEATMAP_B64__", HEATMAP_B64)
    .replace("__HISTOGRAM_B64__", HISTOGRAM_B64)
    .replace("__DATA_JSON__", DATA_JSON)
)

with open(OUT_PATH, "w") as f:
    f.write(html)

print(f"Wrote {OUT_PATH}  ({len(html)/1024:.0f} KB)")
