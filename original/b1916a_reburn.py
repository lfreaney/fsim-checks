#!/usr/bin/env python3
"""B1916a (Nov 18 2026): does burned land re-burn at the rate the map says? Liam's 'posterior' question.
Land that burned 2015-2020 in California (after ed2's LF2014 landscape; before ed3's end-2020 one), and what of it
burned again 2021-2025, against what each edition's annual burn probability (BP) predicts for 5 years, and against
land with no perimeter 2010-2020 matched on the same ed2 CA decile.
Reuses memory.py's grid, CA mask, editions and perimeters (same files, same rules; imported, not copied).
Observed re-burn = share of cells inside a >= 1,000-acre perimeter in any of 2021-2025. FSim BP counts every fire, so
'observed / expected' is low everywhere (small fires are missing from the observed side) - the result is the ratio of
the scar group's O/E to the matched never-burned group's O/E, where that bias cancels [C].
Expected over 5 years = mean of 1 - (1 - BP)^5 per cell.
Writes out/REBURN.txt, out/reburn.csv. Run: ~/Projects/.venv-shared/bin/python src/reburn.py
"""
import pathlib, sys
import numpy as np, pandas as pd, rasterio, geopandas as gpd
from rasterio.features import rasterize
from rasterio.windows import from_bounds
from rasterio.warp import reproject, Resampling
HERE = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(HERE / "src"))
import memory as MEM                                   # tif(), RAW, WM, CELL_AC (importing does not run main)
RAW, OUT, WM, CELL_AC = MEM.RAW, HERE / "out", MEM.WM, MEM.CELL_AC
log = open(OUT / "REBURN.txt", "w")
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); log.write(s + "\n"); log.flush()

co = gpd.read_file(f"zip://{WM}/census/cb_2023_us_county_500k.zip"); ca = co[co.STATEFP == "06"].dissolve()
src2 = rasterio.open(MEM.tif(2)); crs = src2.crs; cag = ca.to_crs(crs); xmin, ymin, xmax, ymax = cag.total_bounds
W = from_bounds(xmin, ymin, xmax, ymax, src2.transform).round_offsets().round_lengths()
T = src2.window_transform(W); shape = (int(W.height), int(W.width))
CA = rasterize(((g, 1) for g in cag.geometry), out_shape=shape, transform=T, fill=0, dtype="uint8").astype(bool)
BP = {2: src2.read(1, window=W).astype("float32")}
s3 = rasterio.open(MEM.tif(3)); a = np.full(shape, np.nan, "float32")
reproject(rasterio.band(s3, 1), a, src_nodata=s3.nodata, dst_transform=T, dst_crs=crs, dst_nodata=np.nan, resampling=Resampling.nearest); BP[3] = a
for e in BP: BP[e][(BP[e] < 0) | (BP[e] > 1)] = np.nan
F = []
for fn in ("perims_ca_2010_2025.geojson", "perims_ca_wfigs_2020_2025.geojson"):
    g = gpd.read_file(RAW / fn)[["FIRE_YEAR_INT", "geometry"]]; g["src"] = fn; F.append(g)
F = pd.concat(F); F = F[F.geometry.notna() & F.FIRE_YEAR_INT.notna()]
F = F[~((F.src == "perims_ca_2010_2025.geojson") & (F.FIRE_YEAR_INT >= 2020))]; F = F.to_crs(crs); F["FIRE_YEAR_INT"] = F.FIRE_YEAR_INT.astype(int)
YR = {y: rasterize(((geom, 1) for geom in g.geometry if geom is not None and not geom.is_empty), out_shape=shape, transform=T, fill=0, dtype="uint8").astype(bool) & CA
      for y, g in F.groupby("FIRE_YEAR_INT")}
def any_of(yrs):
    m = np.zeros(shape, bool)
    for y in yrs: m |= YR.get(y, False)
    return m
ok = CA & np.isfinite(BP[2]) & np.isfinite(BP[3])
v2 = np.sort(BP[2][ok]); R2 = 100.0 * np.searchsorted(v2, BP[2], side="left") / v2.size; dec = np.floor(R2 / 10).clip(0, 9)
reburn = any_of(range(2021, 2026))
# the last burn year 2015-2020 for each scar cell (years since fire at Jan 2021)
last = np.zeros(shape, int)
for y in range(2015, 2021): last[YR.get(y, np.zeros(shape, bool))] = y
GROUPS = {'scar 2015-2020 (all)': ok & (last > 0), 'scar 2019-2020 (1-2 yr old)': ok & (last >= 2019),
          'scar 2017-2018 (3-4 yr old)': ok & (last >= 2017) & (last <= 2018), 'scar 2015-2016 (5-6 yr old)': ok & (last >= 2015) & (last <= 2016)}
ctrl = ok & ~any_of(range(2010, 2021))
def exp5(bp): return float(np.mean(1 - (1 - bp) ** 5))
rows = []
P("B1916a - DOES BURNED LAND RE-BURN AT THE RATE THE MAP SAYS? (wildfire-maptest; Nov 18 2026; Opus 5.5). Not checked cold.")
P("Observed: share burned again 2021-2025 (>= 1,000-acre perimeters). Expected: 5-year chance from each edition's annual BP.")
P("Control: land with no perimeter 2010-2020, reweighted to the scar group's ed2 decile mix. Ratio-of-ratios cancels the small-fire undercount [C].\n")
P(f"{'group':30s} {'acres':>11} {'obs':>7} {'exp ed2':>8} {'exp ed3':>8} {'O/E ed2':>8} {'O/E ed3':>8} | {'ctrl obs':>8} {'ctrl O/E2':>9} {'ctrl O/E3':>9} | {'rel ed2':>7} {'rel ed3':>7}")
for name, G in GROUPS.items():
    n = G.sum(); obs = float(reburn[G].mean()); e2 = exp5(BP[2][G]); e3 = exp5(BP[3][G])
    # control matched on the group's ed2 decile mix
    w = np.array([(G & (dec == d)).sum() for d in range(10)], float); w /= w.sum()
    co_, c2, c3 = 0.0, 0.0, 0.0
    for d in range(10):
        c = ctrl & (dec == d)
        if not c.any() or w[d] == 0: continue
        co_ += w[d] * reburn[c].mean(); c2 += w[d] * exp5(BP[2][c]); c3 += w[d] * exp5(BP[3][c])
    r = dict(group=name, acres=n * CELL_AC, obs=obs, exp_ed2=e2, exp_ed3=e3, oe_ed2=obs / e2, oe_ed3=obs / e3,
             ctrl_obs=co_, ctrl_oe_ed2=co_ / c2, ctrl_oe_ed3=co_ / c3)
    r['rel_ed2'] = r['oe_ed2'] / r['ctrl_oe_ed2']; r['rel_ed3'] = r['oe_ed3'] / r['ctrl_oe_ed3']; rows.append(r)
    P(f"{name:30s} {r['acres']:>11,.0f} {obs:>7.3f} {e2:>8.3f} {e3:>8.3f} {r['oe_ed2']:>8.2f} {r['oe_ed3']:>8.2f} | {co_:>8.3f} {r['ctrl_oe_ed2']:>9.2f} {r['ctrl_oe_ed3']:>9.2f} | {r['rel_ed2']:>7.2f} {r['rel_ed3']:>7.2f}")
# by decile, all scars
P("\nBy ed2 CA decile (all 2015-2020 scars vs never-burned in the same decile): observed re-burn, and each edition's expected")
P(f"{'dec':>3} {'scar ac':>10} {'scar obs':>8} {'scar e2':>8} {'scar e3':>8} {'ctrl obs':>8} {'ctrl e2':>8} {'ctrl e3':>8}")
G = GROUPS['scar 2015-2020 (all)']
for d in range(10):
    s = G & (dec == d); c = ctrl & (dec == d)
    if s.sum() < 200: continue
    rr = dict(group='by decile', decile=d, acres=s.sum() * CELL_AC, obs=float(reburn[s].mean()), exp_ed2=exp5(BP[2][s]), exp_ed3=exp5(BP[3][s]),
              ctrl_obs=float(reburn[c].mean()), ctrl_exp_ed2=exp5(BP[2][c]), ctrl_exp_ed3=exp5(BP[3][c])); rows.append(rr)
    P(f"{d:>3} {rr['acres']:>10,.0f} {rr['obs']:>8.3f} {rr['exp_ed2']:>8.3f} {rr['exp_ed3']:>8.3f} {rr['ctrl_obs']:>8.3f} {rr['ctrl_exp_ed2']:>8.3f} {rr['ctrl_exp_ed3']:>8.3f}")
pd.DataFrame(rows).to_csv(OUT / "reburn.csv", index=False)
P("\nRead 'rel': 1.0 = the scar land re-burned exactly as much more or less than matched land as that edition said it would;"
  " < 1 = it re-burned less than the edition predicts relative to unburned land (the map rates it too high); > 1 = more.")
P("Calls [C]: the >= 1,000-acre perimeter record as 'observed' (FSim counts all fires); a perimeter is its outer edge (islands count burned);"
  " 'last burn year' groups; decile-mix reweighting as the match; 5-year chance as 1-(1-BP)^5.")
P("wrote out/REBURN.txt, out/reburn.csv")
