"""x-spread-editions-cold - cold rebuild of B1918g from src/editions.py lines 2-13 and RULE.md alone.
Run: ~/Projects/.venv-shared/bin/python -B x-spread-editions-cold/coldrun.py   (from the repo root)
Writes x-spread-editions-cold/COLD.txt and cold.json. Reads raw/ only. Silent calls are listed in READING.md and here [C]:
 - points: uniform by area in EPSG:5070 (equal-area), rejection-sampled from the state's bounding box with
   numpy default_rng(0) in batches of 200,000 until 60,000 fall inside raw/ca_state.geojson; the first 60,000 kept.
 - each raster sampled at the point's nearest cell in its own CRS (ed2 ESRI:102039, ed3 EPSG:5070), rasterio.sample.
 - burnable = both editions have data and BP > 0 (docstring: BP <= 0 dropped); n before and after printed.
 - scar = point inside any perimeter with FIRE_YEAR_INT 2010-2020 inclusive; unburned = the rest.
 - top 10% = BP >= that edition's 90th percentile (numpy linear quantile) over ALL sampled burnable points (statewide),
   the same thresholds used for every group; keep-share = share of a group's ed2-top-10% points also in ed3's top 10%.
 - Spearman = scipy.stats.spearmanr.
 - bootstrap: 2,000 resamples (with replacement) of the unburned points, default_rng(0), thresholds held fixed;
   2.5/97.5 percentiles. Resamples with no ed2-top points would be skipped (counted).
"""
import sys
sys.dont_write_bytecode = True
import json, os
import numpy as np
import geopandas as gpd
import rasterio
import shapely
from pyproj import Transformer
from scipy.stats import spearmanr

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCK = os.path.join(REPO, "x-spread-editions-cold")
R = lambda p: os.path.join(REPO, "raw", p)
N, SEED, NBOOT = 60000, 0, 2000

ca = gpd.read_file(R("ca_state.geojson")).to_crs("EPSG:5070")
ca_geom = shapely.make_valid(ca.geometry.union_all())
shapely.prepare(ca_geom)
minx, miny, maxx, maxy = ca_geom.bounds
rng = np.random.default_rng(SEED)
xs, ys = [], []
got = 0
while got < N:
    bx = rng.uniform(minx, maxx, 200000)
    by = rng.uniform(miny, maxy, 200000)
    inside = shapely.contains_xy(ca_geom, bx, by)
    xs.append(bx[inside]); ys.append(by[inside]); got += int(inside.sum())
x = np.concatenate(xs)[:N]; y = np.concatenate(ys)[:N]

def sample(path, crs_pts_x, crs_pts_y):
    with rasterio.open(path) as r:
        v = np.array([s[0] for s in r.sample(zip(crs_pts_x, crs_pts_y))], dtype="float64")
        nd = r.nodata
    if nd is not None:
        v[v == nd] = np.nan
    v[~np.isfinite(v)] = np.nan
    v[v < -1e30] = np.nan
    return v

with rasterio.open(R("ed2/CONUS_iBP.tif")) as r:
    crs2 = r.crs
t2 = Transformer.from_crs("EPSG:5070", crs2, always_xy=True)
x2, y2 = t2.transform(x, y)
bp2 = sample(R("ed2/CONUS_iBP.tif"), x2, y2)
bp3 = sample(R("ed3/CONUS_BP.tif"), x, y)

per = gpd.read_file(R("perims_ca_2010_2025.geojson"))
per = per[(per.FIRE_YEAR_INT >= 2010) & (per.FIRE_YEAR_INT <= 2020)].to_crs("EPSG:5070")
_g = shapely.get_parts(np.asarray(per.geometry.values, dtype=object))  # split multipolygons first: make_valid on
_g = shapely.get_parts(shapely.make_valid(_g))                          # whole ones raises mixed-dimension here [C]
_g = _g[shapely.get_type_id(_g) == 3]  # keep polygon parts (make_valid can leave lines/points) [C]
scar_geom = shapely.make_valid(shapely.union_all(_g))
shapely.prepare(scar_geom)
scar = shapely.contains_xy(scar_geom, x, y) | shapely.intersects_xy(scar_geom, x, y)

lon, lat = Transformer.from_crs("EPSG:5070", "EPSG:4326", always_xy=True).transform(x, y)

ok = np.isfinite(bp2) & np.isfinite(bp3) & (bp2 > 0) & (bp3 > 0)
q2 = float(np.quantile(bp2[ok], 0.9)); q3 = float(np.quantile(bp3[ok], 0.9))
top2 = bp2 >= q2; top3 = bp3 >= q3

def stats(mask):
    m = ok & mask
    rho = float(spearmanr(bp2[m], bp3[m]).statistic)
    t = m & top2
    keep = float((t & top3).sum() / t.sum()) if t.sum() else float("nan")
    return {"n": int(m.sum()), "spearman": rho, "n_ed2_top": int(t.sum()), "keep_share": keep}

out = {"n_points": N, "n_nodata_or_le0_dropped": int((~ok).sum()), "n_burnable": int(ok.sum()),
       "n_perims_2010_2020": int(len(per)), "q90_ed2": q2, "q90_ed3": q3,
       "all": stats(np.ones(N, bool)), "unburned": stats(~scar), "scar": stats(scar)}

u = np.where(ok & ~scar)[0]
brng = np.random.default_rng(SEED)
bs, skipped = [], 0
for _ in range(NBOOT):
    i = brng.choice(u, size=u.size, replace=True)
    t = top2[i]
    if t.sum() == 0:
        skipped += 1; continue
    bs.append((t & top3[i]).sum() / t.sum())
out["unburned"]["keep_share_ci95"] = [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]
out["unburned"]["boot_skipped"] = skipped

bands = {}
for lo, hi in [(32.5, 35), (35, 38), (38, 42.1)]:
    s = stats(~scar & (lat >= lo) & (lat < hi))
    bands[f"{lo}-{hi}"] = {"n": s["n"], "spearman": s["spearman"]}
out["beside_unburned_spearman_by_lat"] = bands

ci = out["unburned"]["keep_share_ci95"]; p = out["unburned"]["keep_share"]
if ci[1] < 0.6: wc = "CHURNS"
elif 0.6 <= p <= 0.8: wc = "SOME"
elif p > 0.8: wc = "STABLE"
else: wc = "UNCLEAR"
ws = "FIRE MOVES MORE" if (p - out["scar"]["keep_share"]) >= 0.2 else "NOT APART"
out["words"] = {"W-CHURN": wc, "W-SCAR": ws}

lines = ["x-spread-editions-cold - cold rebuild of B1918g (coldrun.py)",
         f"points {N} (seed {SEED}); dropped (nodata or BP<=0 in either edition) {out['n_nodata_or_le0_dropped']}; burnable {out['n_burnable']}",
         f"perimeters 2010-2020: {out['n_perims_2010_2020']}; statewide q90 ed2 {q2:.6g} ed3 {q3:.6g}"]
for g in ["all", "unburned", "scar"]:
    s = out[g]
    lines.append(f"{g:9s} n {s['n']:6d}  Spearman {s['spearman']:.3f}  ed2-top n {s['n_ed2_top']:5d}  keep-share {s['keep_share']:.3f}")
lines.append(f"unburned keep-share 95% bootstrap ({NBOOT}, seed {SEED}): {ci[0]:.3f} - {ci[1]:.3f}  (skipped {skipped})")
lines.append("beside: unburned Spearman by latitude: " + "; ".join(f"{k} n {v['n']} rho {v['spearman']:.3f}" for k, v in bands.items()))
lines.append(f"W-CHURN {wc}   W-SCAR {ws}   (W-NUMBER is set in READING.md against out/EDITIONS.txt)")
txt = "\n".join(lines) + "\n"
open(os.path.join(BLOCK, "COLD.txt"), "w").write(txt)
json.dump(out, open(os.path.join(BLOCK, "cold.json"), "w"), indent=1)
print(txt)
