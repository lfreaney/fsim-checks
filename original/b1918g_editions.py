#!/usr/bin/env python3
"""B1918g (Nov 18 2026, Opus 5.5 for Liam). How much of the federal burn-probability map's change between editions is
not fire? California, ed2 (FSim on the 2014 landscape, RDS-2016-0034-2) vs ed3 (2020 landscape, RDS-2016-0034-3).

Land is split by whether any 2010-2020 perimeter in raw/perims_ca_2010_2025.geojson covers it ('scar') or not
('unburned'). On unburned land, what moves the rating is everything but fire: LANDFIRE's version change (B1918e),
FSim's own inputs and calibration, regrowth.
Method: 60,000 random points in California (seed 0), each raster sampled in its own CRS (ed2 is ESRI:102039, ed3
EPSG:5070). A first version reprojected ed3 onto ed2's grid and got a statewide Spearman of -0.15 - misaligned; point
sampling gives about 0.68, and is what this file does. [C] BP <= 0 dropped; top 10% = each edition's own top 10% of
the sampled burnable points.
Run: ~/Projects/.venv-shared/bin/python src/editions.py  -> out/EDITIONS.txt, out/editions_points.csv
"""
import json, pathlib
import numpy as np, pandas as pd, rasterio
from rasterio.warp import transform
from scipy.stats import spearmanr
from shapely.geometry import shape, Point
from shapely.strtree import STRtree
from shapely.prepared import prep
HERE = pathlib.Path(__file__).resolve().parents[1]; RAW = HERE / "raw"; OUT = HERE / "out"; L = []

def P(s): print(s, flush=True); L.append(s)

def sample(path, lat, lon):
    with rasterio.open(path) as r:
        xs, ys = transform("EPSG:4326", r.crs, list(lon), list(lat))
        v = np.array([x[0] for x in r.sample(zip(xs, ys))], float)
    v[~np.isfinite(v) | (v <= 0)] = np.nan
    return v

def main():
    ca = json.loads((RAW / "ca_state.geojson").read_text())
    g = prep(shape(ca["features"][0]["geometry"] if "features" in ca else ca["geometry"]))
    rng = np.random.default_rng(0); la = rng.uniform(32.5, 42.0, 140000); lo = rng.uniform(-124.4, -114.1, 140000)
    m = np.array([g.contains(Point(x, y)) for x, y in zip(lo, la)]); la, lo = la[m][:60000], lo[m][:60000]
    polys = [shape(f["geometry"]) for f in json.loads((RAW / "perims_ca_2010_2025.geojson").read_text())["features"]
             if f.get("geometry") and 2010 <= (f["properties"].get("FIRE_YEAR_INT") or 0) <= 2020]
    tree = STRtree(polys)
    scar = np.array([len(tree.query(Point(x, y), predicate="within")) > 0 for x, y in zip(lo, la)])
    d = pd.DataFrame({"lat": la, "lon": lo, "scar": scar, "bp2014": sample(RAW / "ed2" / "CONUS_iBP.tif", la, lo),
                      "bp2020": sample(RAW / "ed3" / "CONUS_BP.tif", la, lo)}).dropna().reset_index(drop=True)
    d.to_csv(OUT / "editions_points.csv", index=False)
    t2 = d.bp2014 >= d.bp2014.quantile(.9); t3 = d.bp2020 >= d.bp2020.quantile(.9)
    P("EDITIONS (B1918g): California, FSim burn probability ed2 (2014 landscape) vs ed3 (2020 landscape)")
    P(f"{len(d):,} burnable sample points in both; {d.scar.mean():.1%} inside a 2010-20 perimeter")
    for name, k in (("all", pd.Series(True, index=d.index)), ("unburned 2010-20", ~d.scar), ("scar 2010-20", d.scar)):
        x = d[k]
        P(f"  {name:<17} n {len(x):6,}: Spearman {spearmanr(x.bp2014, x.bp2020).statistic:.2f}; median BP "
          f"{x.bp2014.median():.4f} -> {x.bp2020.median():.4f}; of ed2's top 10%, {t3[k & t2].mean():.0%} still top 10% "
          f"in ed3; share in the top 10%: {t2[k].mean():.1%} -> {t3[k].mean():.1%}")
    for lo_, hi_ in ((32.5, 35), (35, 38), (38, 42.1)):
        x = d[(d.lat >= lo_) & (d.lat < hi_) & ~d.scar]
        P(f"  unburned, latitude {lo_}-{hi_}: n {len(x):6,}, Spearman {spearmanr(x.bp2014, x.bp2020).statistic:.2f}")
    (OUT / "EDITIONS.txt").write_text("\n".join(L) + "\n")

if __name__ == "__main__":
    main()
