"""Create the example results shown in Lesson 1 from public inputs.

Inputs are the two course model packages (read only) and one USGS peak-flow record.
Usage: python demos.py <data folder> <three.module.min.js> <output folder>
"""

from __future__ import annotations

import base64
import io
import json
import sys
import urllib.request
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
import rasterio
from PIL import Image
from scipy import stats

DAVIS = Path("Example_Projects_7_0/Pipes/Davis")
BEAVER = Path("Example_Projects_7_0/Applications Guide/Example 2 - Beaver Creek")
SITE = "07375500"  # Tangipahoa River at Robert, LA
PEAKS_URL = f"https://nwis.waterdata.usgs.gov/nwis/peak?site_no={SITE}&agency_cd=USGS&format=rdb"
RETURN_YEARS = (2, 5, 10, 25, 50, 100, 500)


def table(dataset: h5py.Dataset) -> pd.DataFrame:
    data = dataset[()]
    columns = {}
    for name in data.dtype.names:
        if data[name].ndim == 1:
            columns[name] = [v.decode().strip() if isinstance(v, bytes) else v for v in data[name]]
    return pd.DataFrame(columns)


def davis_scene(data: Path) -> dict:
    """Read pipes, nodes, pump, and terrain. Horizontal and vertical units are feet."""
    with h5py.File(data / DAVIS / "DavisStormSystem.g02.hdf", "r") as hdf:
        geometry = hdf["Geometry"]
        pipes = table(geometry["Pipe Conduits/Attributes"])
        nodes = table(geometry["Pipe Nodes/Attributes"])
        node_xy = geometry["Pipe Nodes/Points"][()]
        parts = geometry["Pipe Conduits/Polyline Info"][()]
        points = geometry["Pipe Conduits/Polyline Points"][()]
        pump = geometry["Pump Stations/Points"][()][0]
    margin_ft = 900
    x0, y0 = node_xy.min(axis=0) - margin_ft
    x1, y1 = node_xy.max(axis=0) + margin_ft
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    with rasterio.open(data / DAVIS / "Terrain/Terrain (1).Davis_terrain2.tif") as raster:
        ground = raster.read(1, masked=True).filled(np.nan)
        left, top, cell = raster.bounds.left, raster.bounds.top, raster.res[0]
    c0, c1 = max(0, int((x0 - left) / cell)), min(ground.shape[1], int((x1 - left) / cell))
    r0, r1 = max(0, int((top - y1) / cell)), min(ground.shape[0], int((top - y0) / cell))
    ground = ground[r0:r1, c0:c1]
    if np.isnan(ground).any():
        raise ValueError("The terrain has missing cells inside the pipe network area.")
    pipe_rows = []
    for (_, row), (start, count, *_rest) in zip(pipes.iterrows(), parts, strict=True):
        xy = points[start : start + count]
        along = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
        up, down = float(row["US Elevation"]), float(row["DS Elevation"])
        z = up + (down - up) * along / along[-1]
        pipe_rows.append(
            {
                "name": row["Name"],
                "us": row["US Node"],
                "ds": row["DS Node"],
                "d": float(row["Rise"]),
                "len": round(float(row["Conduit Length"]), 1),
                "uz": round(up, 2),
                "dz": round(down, 2),
                "slope": float(row["Slope"]),
                "pts": np.c_[xy - [cx, cy], z].round(2).tolist(),
            }
        )
    node_rows = [
        {
            "name": row["Name"],
            "x": round(float(x - cx), 1),
            "y": round(float(y - cy), 1),
            "inv": round(float(row["Invert Elevation"]), 2),
            "top": round(float(row["Terrain Elevation"]), 2),
        }
        for (_, row), (x, y) in zip(nodes.iterrows(), node_xy, strict=True)
    ]
    grid = {"w": ground.shape[1], "h": ground.shape[0], "res": cell}
    grid |= {"x0": left + c0 * cell - cx, "y0": top - r0 * cell - cy}
    grid["z"] = ground.ravel().astype(float).round(2).tolist()
    return {
        "pipes": pipe_rows,
        "nodes": node_rows,
        "pump": [float(pump[0] - cx), float(pump[1] - cy)],
        "grid": grid,
    }


def log_pearson3(flow_cfs: pd.Series) -> dict[int, int]:
    """Fit by the method of moments with station skew. This is not a Bulletin 17C analysis."""
    logs = np.log10(flow_cfs)
    skew = stats.skew(logs, bias=False)
    factors = {t: stats.pearson3.ppf(1 - 1 / t, skew) for t in RETURN_YEARS}
    return {t: round(float(10 ** (logs.mean() + logs.std() * k))) for t, k in factors.items()}


def flood_record(text: str) -> dict:
    lines = [line for line in text.splitlines(keepends=True) if not line.startswith("#")]
    peaks = pd.read_csv(io.StringIO("".join([lines[0], *lines[2:]])), sep="\t")
    peaks = peaks.dropna(subset=["peak_va"])
    dates = pd.to_datetime(peaks["peak_dt"])
    water_year = dates.dt.year + (dates.dt.month >= 10)
    flow = peaks["peak_va"].astype(float)
    return {
        "source": PEAKS_URL,
        "series": [[int(y), v] for y, v in zip(water_year, flow, strict=True)],
        "with_2016": log_pearson3(flow),
        "without_2016": log_pearson3(flow[water_year != 2016]),
    }


def bridge_section(data: Path, station: str = "5.41") -> dict:
    with h5py.File(data / BEAVER / "BEAVCREK.g01.hdf", "r") as hdf:
        group = hdf["Geometry/Cross Sections"]
        rows = group["Attributes"][()]
        i = [v.decode().strip() for v in rows["RS"]].index(station)
        start, count = group["Station Elevation Info"][i]
        points = group["Station Elevation Values"][start : start + count]
    return {
        "rs": station,
        "pts": points.astype(float).round(2).tolist(),
        "lb": float(rows["Left Bank"][i]),
        "rb": float(rows["Right Bank"][i]),
    }


def main() -> None:
    data, three, out = (Path(a) for a in sys.argv[1:4])
    out.mkdir(parents=True, exist_ok=True)
    scene = davis_scene(data)
    code = base64.b64encode(three.read_bytes()).decode()
    page = Path(__file__).with_name("davis_viewer_template.html").read_text(encoding="utf-8")
    page = page.replace("__THREE__", f"data:text/javascript;base64,{code}")
    page = page.replace("__DATA__", json.dumps(scene))
    (out / "davis_storm_system_3d.html").write_text(page, encoding="utf-8")
    with urllib.request.urlopen(PEAKS_URL, timeout=60) as reply:
        flood = flood_record(reply.read().decode())
    (out / "flood.json").write_text(json.dumps(flood))
    (out / "xs541.json").write_text(json.dumps(bridge_section(data)))
    Image.open(data / BEAVER / "BCREEK.BMP").convert("RGB").save(out / "bridge.jpg", quality=95)
    uphill = [p for p in scene["pipes"] if p["dz"] > p["uz"]]
    miles = sum(p["len"] for p in scene["pipes"]) / 5280
    print(f"Davis: {len(scene['pipes'])} pipes, {len(scene['nodes'])} nodes, {miles:.1f} miles")
    for p in sorted(uphill, key=lambda p: p["uz"] - p["dz"]):
        print(f"  Pipe {p['name']}: rises {p['dz'] - p['uz']:.2f} ft over {p['len']} ft")
    print("Flood record:", len(flood["series"]), "years")
    print("  With 2016:", flood["with_2016"])
    print("  Without 2016:", flood["without_2016"])


if __name__ == "__main__":
    main()
