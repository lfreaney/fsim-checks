#!/usr/bin/env python3
"""B1830: does the federal burn-probability map pick out where big fires start?
Map: USFS FSim national burn probability (BP), 270 m - the BP layer under Wildfire Risk to Communities.
  ed1 = RDS-2016-0034 (published 2016), tested on fires 2017-2020;  ed2 = RDS-2016-0034-2 (published Mar 2020), tested on fires Apr 2020-2025.
Fires: ICS-209-PLUS (St. Denis et al. 2023) 2017-2020, origin = largest FPA-FOD point else POO; NIFC WFIGS incident points 2020-2025.
Universe for percentiles [C]: every CONUS cell with data (BP 0 included), i.e. share of land area.
Run: ~/Projects/.venv-shared/bin/python src/analyze.py"""
import json, pathlib, zipfile, sys, glob
import numpy as np, pandas as pd, rasterio, geopandas as gpd
from rasterio.features import rasterize
from shapely.geometry import shape
HERE = pathlib.Path(__file__).resolve().parents[1]; RAW = HERE / "raw"; OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
WM = pathlib.Path.home() / "Projects/whale-mesh/data/raw/wildfire"
log = open(OUT / "RESULTS.txt", "w")
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); log.write(s + "\n"); log.flush()

def find(pattern):
    f = sorted(glob.glob(str(RAW / "**" / pattern), recursive=True)); return f[0] if f else None
def open_bp(ed):
    if ed == 2: return rasterio.open(find("CONUS_iBP.tif"))
    gdb = find("*.gdb")
    subs = [s for s in rasterio.open(gdb).subdatasets] if False else None
    import subprocess
    info = subprocess.run(["gdalinfo", gdb], capture_output=True, text=True).stdout if False else ""
    with rasterio.Env():
        try:
            src = rasterio.open(gdb)
            sds = src.subdatasets
        except Exception:
            sds = []
    P("ed1 subdatasets", sds)
    bp = [s for s in sds if s.split(":")[-1].lower() in ("bp", "burn_prob", "burnprob", "national_bp", "conus_bp") or s.lower().endswith("bp")]
    return rasterio.open(bp[0] if bp else sds[0])

def states_raster(src):
    c = gpd.read_file(f"zip://{WM}/census/cb_2023_us_county_500k.zip")
    st = c.dissolve("STATEFP").reset_index().to_crs(src.crs)
    codes = {int(r.STATEFP): r.STUSPS for r in c.drop_duplicates("STATEFP").itertuples()} if "STUSPS" in c else {int(r.STATEFP): r.STATE_NAME for r in c.drop_duplicates("STATEFP").itertuples()}
    R = rasterize(((g, int(f)) for g, f in zip(st.geometry, st.STATEFP)), out_shape=src.shape, transform=src.transform, fill=0, dtype="uint8")
    return R, codes

class Map:
    def __init__(self, ed):
        self.ed = ed; self.src = open_bp(ed); a = self.src.read(1, masked=True)
        self.nod = self.src.nodata; A = np.ma.filled(a.astype("float32"), np.nan); A[A < 0] = np.nan
        self.A = A; v = A[np.isfinite(A)]; self.sorted = np.sort(v); self.n = v.size
        self.ST, self.codes = states_raster(self.src)
        self.st_sorted = {}
        P(f"ed{ed}: grid {A.shape}, cells with data {self.n:,}, BP>0 share {float((v > 0).mean()):.3f}, crs {self.src.crs.to_string()[:40]}")
        for q in (50, 90, 95, 99): P(f"   national BP p{q} = {np.percentile(v, q):.5f}")
    def pct(self, x, srt=None):
        s = self.sorted if srt is None else srt
        return 100.0 * np.searchsorted(s, x, side="left") / s.size   # share of land strictly lower
    def st_pct(self, x, sf):
        if sf not in self.st_sorted:
            v = self.A[(self.ST == sf) & np.isfinite(self.A)]; self.st_sorted[sf] = np.sort(v)
        s = self.st_sorted[sf]; return 100.0 * np.searchsorted(s, x, side="left") / max(1, s.size)
    def sample(self, lon, lat):
        from pyproj import Transformer
        t = Transformer.from_crs("EPSG:4326", self.src.crs, always_xy=True); X, Y = t.transform(np.asarray(lon), np.asarray(lat))
        r, c = rasterio.transform.rowcol(self.src.transform, X, Y); r = np.asarray(r); c = np.asarray(c)
        ok = (r >= 0) & (r < self.A.shape[0]) & (c >= 0) & (c < self.A.shape[1])
        bp = np.full(len(r), np.nan, "float32"); sf = np.zeros(len(r), int)
        # take the max over the 3x3 block: origin points carry ~0.3-1 km of error [C]
        for i in np.where(ok)[0]:
            blk = self.A[max(0, r[i] - 1):r[i] + 2, max(0, c[i] - 1):c[i] + 2]; bp[i] = np.nanmax(blk) if np.isfinite(blk).any() else np.nan
            sf[i] = self.ST[r[i], c[i]]
        return bp, sf, r, c

def lift(M, df, label):
    bp, sf, *_ = M.sample(df.lon.values, df.lat.values); ok = np.isfinite(bp); p = M.pct(bp[ok])
    sp = np.array([M.st_pct(b, s) for b, s in zip(bp[ok], sf[ok])])
    row = dict(test=label, n=int(ok.sum()), top1=np.mean(p >= 99), top5=np.mean(p >= 95), top10=np.mean(p >= 90), top25=np.mean(p >= 75),
               median_pct=np.median(p), st_top10=np.mean(sp >= 90), st_median=np.median(sp))
    P(f"  {label}: n={row['n']} | in national top 1% {row['top1']:.0%}, top 5% {row['top5']:.0%}, top 10% {row['top10']:.0%}, top 25% {row['top25']:.0%} (chance 1/5/10/25) | median percentile {row['median_pct']:.0f} | in own state's top 10% {row['st_top10']:.0%}, state median pct {row['st_median']:.0f}")
    return row, p

def ics():
    z = zipfile.ZipFile(WM / "ics209plus/ics209plus-wildfire.zip")
    I = pd.read_csv(z.open("ics209plus-wildfire/ics209-plus-wf_incidents_1999to2020.csv"), low_memory=False)
    I["start"] = pd.to_datetime(I.DISCOVERY_DATE, errors="coerce", format="mixed")
    I["lat"] = I.LRGST_FOD_LATITUDE.fillna(I.POO_LATITUDE); I["lon"] = I.LRGST_FOD_LONGITUDE.fillna(I.POO_LONGITUDE)
    I = I[(I.FINAL_ACRES >= 1000) & I.lat.between(24, 50) & I.lon.between(-125, -66) & ~I.POO_STATE.isin(["AK", "HI", "PR"])]
    return I

rows = []
# ---------------- ed1 on 2017-2020
M = Map(2)
I = ics(); T1 = I[I.start.dt.year.between(2017, 2020)]
P("\nPART B1, the 2020 map (LANDFIRE 2014 landscape, so pre-fire) vs ICS-209-PLUS fires 2017-2020, >= 1,000 acres, CONUS")
r, _ = lift(M, T1, "all >=1,000 ac"); rows.append(dict(map="ed2 vs 2017-20", **r))
r, _ = lift(M, T1[T1.FINAL_ACRES >= 10000], ">=10,000 ac"); rows.append(dict(map="ed2 vs 2017-20", **r))
r, _ = lift(M, T1[T1.STR_DESTROYED_TOTAL >= 100], ">=100 structures destroyed"); rows.append(dict(map="ed2 vs 2017-20", **r))
r, _ = lift(M, T1[T1.STR_DESTROYED_TOTAL >= 1000], ">=1,000 structures destroyed"); rows.append(dict(map="ed2 vs 2017-20", **r))
west = T1[T1.lon < -104]
r, _ = lift(M, west[west.STR_DESTROYED_TOTAL >= 100], "West only, >=100 structures"); rows.append(dict(map="ed2 vs 2017-20", **r))
P("  catastrophic list (>=100 structures):")
cat = T1[T1.STR_DESTROYED_TOTAL >= 100].sort_values("STR_DESTROYED_TOTAL", ascending=False)
bp, sf, *_ = M.sample(cat.lon.values, cat.lat.values)
for (_, x), b, s in zip(cat.head(25).iterrows(), bp[:25], sf[:25]):
    P(f"    {x.INCIDENT_NAME[:22]:22s} {int(x.START_YEAR)} {x.POO_STATE} str {int(x.STR_DESTROYED_TOTAL):6d}  nat pct {M.pct(b):5.1f}  state pct {M.st_pct(b, s):5.1f}")
TEN1 = {"CAMP": 2018, "TUBBS": 2017, "THOMAS": 2017}
ten = []
for n, y in TEN1.items():
    x = I[(I.INCIDENT_NAME.str.upper().str.strip() == n) & (I.START_YEAR == y)].sort_values("FINAL_ACRES").iloc[-1]
    ten.append(dict(name=n.title(), year=y, lat=x.lat, lon=x.lon, coord="FPA-FOD point (largest record)" if pd.notna(x.LRGST_FOD_LATITUDE) else "ICS-209 POO", acres=x.FINAL_ACRES, structures=x.STR_DESTROYED_TOTAL, cause=x.CAUSE, map="ed2"))
# share of each western state the map calls high
def highshare(M, label):
    top = M.sorted[int(0.9 * M.n)]
    out = {}
    for sf, nm in sorted(M.codes.items(), key=lambda a: a[0]):
        m = (M.ST == sf) & np.isfinite(M.A)
        if m.sum() == 0: continue
        out[nm] = float((M.A[m] >= top).mean())
    P(f"  {label}: share of each state's land in the national top 10%: " + ", ".join(f"{k} {v:.0%}" for k, v in sorted(out.items(), key=lambda a: -a[1])[:14]))
    return out

def perim_stats(M, name, y):
    P_ = json.load(open(RAW / "ten_perimeters.geojson.json")).get(f"{name.upper()}|{y}", [])
    if not P_: return None
    g = gpd.GeoDataFrame(geometry=[shape(f["geometry"]) for f in P_ if f.get("geometry")], crs="EPSG:4326").to_crs(M.src.crs)
    g = g[g.area == g.area.max()]
    m = rasterize(g.geometry, out_shape=M.A.shape, transform=M.src.transform, fill=0, dtype="uint8").astype(bool) & np.isfinite(M.A)
    v = M.A[m]; 
    if v.size == 0: return None
    p = M.pct(v); return dict(perim_cells=int(v.size), perim_mean_pct=float(np.mean(p)), perim_top10=float(np.mean(p >= 90)), perim_max_pct=float(p.max()))
for t in ten:
    b, s, *_ = M.sample([t["lon"]], [t["lat"]]); t.update(bp=float(b[0]), nat_pct=float(M.pct(b[0])), state=M.codes.get(int(s[0])), state_pct=float(M.st_pct(b[0], int(s[0]))))
    ps = perim_stats(M, t["name"], t["year"]); t.update(ps or {})
# ---------------- same map on 2020-2025 (fully out of sample: published Mar 2020)
W = pd.read_csv(RAW / "wfigs_2020_2025_1000ac.csv"); W["start"] = pd.to_datetime(W.start)
W = W[(W.start >= "2020-04-01") & W.lat.between(24, 50) & W.lon.between(-125, -66)]
P("\nPART B2, the same map vs WFIGS fires Apr 2020-2025 (after publication), >= 1,000 acres, CONUS")
r, _ = lift(M, W, "all >=1,000 ac"); rows.append(dict(map="ed2", **r))
r, _ = lift(M, W[W.IncidentSize >= 10000], ">=10,000 ac"); rows.append(dict(map="ed2", **r))
r, _ = lift(M, W[W.IncidentSize >= 100000], ">=100,000 ac"); rows.append(dict(map="ed2", **r))
r, _ = lift(M, W[W.lon < -104], "West only >=1,000 ac"); rows.append(dict(map="ed2", **r))
T2c = I[(I.start >= "2020-04-01") & (I.STR_DESTROYED_TOTAL >= 100)]
r, _ = lift(M, T2c, "ICS 2020 (Apr-Dec), >=100 structures"); rows.append(dict(map="ed2", **r))
P(""); hs2 = highshare(M, "ed2")
WF = {"DIXIE": 2021, "CALDOR": 2021, "MARSHALL": 2021, "HERMITS PEAK": 2022, "CALF CANYON": 2022, "TAMARACK": 2021, "EATON": 2025, "PALISADES": 2025}
Wall = pd.read_csv(RAW / "wfigs_2020_2025_1000ac.csv"); Wall["start"] = pd.to_datetime(Wall.start)
for n, y in WF.items():
    x = Wall[(Wall.IncidentName.str.upper().str.strip() == n) & (Wall.start.dt.year == y)].sort_values("IncidentSize")
    if not len(x): P("  not in WFIGS >=1000 ac:", n, y); continue
    x = x.iloc[-1]
    ten.append(dict(name=n.title(), year=y, lat=x.lat, lon=x.lon, coord="WFIGS initial point", acres=x.IncidentSize, structures=np.nan, cause=x.FireCauseGeneral if "FireCauseGeneral" in x else x.FireCause, map="ed2"))
for t in ten:
    if t["map"] != "ed2": continue
    b, s, *_ = M.sample([t["lon"]], [t["lat"]]); t.update(bp=float(b[0]), nat_pct=float(M.pct(b[0])), state=M.codes.get(int(s[0])), state_pct=float(M.st_pct(b[0], int(s[0]))))
    ps = perim_stats(M, t["name"], t["year"]); t.update(ps or {})
# conditional flame length at the ten (ed2 only) [C: FIL midpoints 1, 3, 5, 7, 10, 15 ft]
fl = [find(f"CONUS_iFLP{i}.tif") for i in range(1, 7)]
if all(fl):
    from pyproj import Transformer
    for t in ten:
        if t["map"] != "ed2": continue
        X, Y = Transformer.from_crs("EPSG:4326", M.src.crs, always_xy=True).transform(t["lon"], t["lat"])
        v = [list(rasterio.open(f).sample([(X, Y)]))[0][0] for f in fl]
        t["cfl_ft"] = float(np.dot(v, [1, 3, 5, 7, 10, 15])) if sum(v) > 0 else np.nan
# Lahaina: Hawaii layer
hi = find("HI_iBP.tif")
if hi:
    S = rasterio.open(hi); a = S.read(1).astype("float32"); a[a < 0] = np.nan; v = np.sort(a[np.isfinite(a)])
    from pyproj import Transformer
    X, Y = Transformer.from_crs("EPSG:4326", S.crs, always_xy=True).transform(-156.66, 20.88)   # approx Lahaina Intermediate School / Lahainaluna Rd area [C]
    r_, c_ = S.index(X, Y); b = np.nanmax(a[r_ - 1:r_ + 2, c_ - 1:c_ + 2])
    ten.append(dict(name="Lahaina", year=2023, lat=20.88, lon=-156.66, coord="approximate, near Lahainaluna Rd [C]", acres=2170, structures=np.nan, cause="utility (per investigation)", map="ed2 Hawaii",
                    bp=float(b), nat_pct=float(100 * np.searchsorted(v, b) / v.size), state="HI", state_pct=float(100 * np.searchsorted(v, b) / v.size)))
T = pd.DataFrame(ten); T.to_csv(OUT / "ten_fires.csv", index=False)
P("\nPART A, the named fires (percentile = share of land with lower BP; 3x3-cell max at the point [C])")
P(T[[c for c in ["name", "year", "map", "state", "coord", "acres", "structures", "bp", "nat_pct", "state_pct", "cfl_ft", "perim_mean_pct", "perim_top10"] if c in T]].round(3).to_string(index=False))
pd.DataFrame(rows).round(3).to_csv(OUT / "lift.csv", index=False)
json.dump(dict(ed2=hs2), open(OUT / "state_high_share.json", "w"), indent=1)
P("DONE")
