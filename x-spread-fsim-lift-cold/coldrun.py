"""x-spread-fsim-lift-cold: cold rebuild of B1830's two headline numbers from the docstrings of src/analyze.py (lines 2-7) and
src/baseline.py (lines 2-3) and RULE.md alone (RULE 3492107). Written by the cold chat before reading any output of B1830.
Run: ~/Projects/.venv-shared/bin/python -B x-spread-fsim-lift-cold/coldrun.py  (from the repo root)
Writes x-spread-fsim-lift-cold/COLD.txt and cold.json only. Reads the lake read-only; fetches nothing.

Calls taken where docstrings and RULE are silent [C] (also listed in READING.md):
 K1 WFIGS origin = the file's own lat/lon columns; start date = its 'start' column (>= 2020-04-01 00:00); box inclusive.
 K2 lon/lat taken as WGS84/NAD83 degrees, projected to the map's CRS (ESRI:102039) with pyproj, always_xy.
 K3 an origin off the raster or on a non-land cell (nodata or BP < 0) has no percentile: dropped and counted, not set to 0.
 K4 ICS-209-PLUS: 'discovered 2017-2020' = year of DISCOVERY_DATE (START_YEAR used where DISCOVERY_DATE does not parse);
    no filter on INCTYP_ABBREVIATION or COMPLEX, no de-duplication (the incidents file is taken as the incident list).
 K5 'largest FPA-FOD point' = LRGST_FOD_LATITUDE/LONGITUDE when both present and nonzero, else POO_LATITUDE/LONGITUDE.
 K6 structures destroyed = STR_DESTROYED_TOTAL; missing counts as neither group (not as 0).
 K7 percentile in percent (0-100) = 100 * share of land cells with BP strictly lower; median = numpy median.
 K8 P = Mann-Whitney share over all (cat, ord) pairs, ties half; bootstrap = numpy default_rng(0), 2,000 draws, each draw
    resamples both groups with replacement (cat first, then ord), 2.5/97.5 percentiles of the draws.
 Beside: 3x3 max = max of land cells in the 3x3 window (nodata/BP<0 ignored), its percentile on the same single-cell universe;
    chance rate = 200,000 uniformly drawn land cells (default_rng(1)) under each rule.
"""
import sys
sys.dont_write_bytecode = True
import json, os
import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MAP = os.path.join(ROOT, 'raw/ed2/CONUS_iBP.tif')
WFIGS = os.path.join(ROOT, 'raw/wfigs_2020_2025_1000ac.csv')
ZIP = os.path.expanduser('~/Projects/whale-mesh/data/raw/wildfire/ics209plus/ics209plus-wildfire.zip')
MEMBER = 'ics209plus-wildfire/ics209-plus-wf_incidents_1999to2020.csv'

out = []
def say(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); out.append(s)

ds = rasterio.open(MAP)
A = ds.read(1)
nod = ds.nodata
land = np.isfinite(A) & (A >= 0)
if nod is not None:
    land &= (A != nod)
S = np.sort(A[land].astype(np.float64))
N = S.size
say(f'map {os.path.relpath(MAP, ROOT)} shape {A.shape} land cells {N:,}')

def pct(v):
    v = np.asarray(v, dtype=np.float64)
    return 100.0 * np.searchsorted(S, v, side='left') / N

tr = Transformer.from_crs('EPSG:4326', ds.crs, always_xy=True)
inv = ~ds.transform
H, W = A.shape

def cells(lon, lat):
    x, y = tr.transform(np.asarray(lon, float), np.asarray(lat, float))
    c, r = inv * (x, y)
    return np.floor(r).astype(int), np.floor(c).astype(int)

def read_points(lon, lat):
    r, c = cells(lon, lat)
    inb = (r >= 0) & (r < H) & (c >= 0) & (c < W)
    single = np.full(r.size, np.nan); mx = np.full(r.size, np.nan)
    for i in np.where(inb)[0]:
        if land[r[i], c[i]]:
            single[i] = A[r[i], c[i]]
        r0, r1, c0, c1 = max(r[i]-1, 0), min(r[i]+2, H), max(c[i]-1, 0), min(c[i]+2, W)
        w = A[r0:r1, c0:c1][land[r0:r1, c0:c1]]
        if w.size:
            mx[i] = w.max()
    return single, mx, inb

def max3(r, c):
    best = np.full(r.size, -np.inf)
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            rr, cc = r + dr, c + dc
            ok = (rr >= 0) & (rr < H) & (cc >= 0) & (cc < W)
            v = np.full(r.size, -np.inf)
            v[ok] = np.where(land[rr[ok], cc[ok]], A[rr[ok], cc[ok]], -np.inf)
            best = np.maximum(best, v)
    return best

def shares(p):
    return {f'top{k}': float(np.mean(p >= 100 - k)) for k in (1, 5, 10, 25)}

res = {'rule': '3492107', 'land_cells': int(N)}

# ---- (a) WFIGS ed2
w = pd.read_csv(WFIGS)
n_raw = len(w)
w['start_t'] = pd.to_datetime(w['start'], errors='coerce')
w = w[w['start_t'] >= pd.Timestamp('2020-04-01')]
n_date = len(w)
w = w[(w.lat >= 24) & (w.lat <= 50) & (w.lon >= -125) & (w.lon <= -66)]
n_box = len(w)
single, mx, inb = read_points(w.lon.values, w.lat.values)
ok = ~np.isnan(single)
pa = pct(single[ok])
sa = shares(pa)
say('')
say('(a) WFIGS >= 1,000 ac, start >= 2020-04-01, lat 24-50, lon -125..-66; map ed2, single cell')
say(f'  rows in file {n_raw}; on/after 2020-04-01 {n_date}; inside box {n_box}; off raster {int((~inb).sum())}; '
    f'on non-land cell {int((inb & ~ok).sum())}')
say(f'  n = {int(ok.sum())}')
for k in (1, 5, 10, 25):
    say(f'  share in national top {k:>2}% of land: {100*sa[f"top{k}"]:.1f}%')
say(f'  median percentile: {np.median(pa):.1f}')
res['a'] = {'n_file': n_raw, 'n_date': n_date, 'n_box': n_box, 'n': int(ok.sum()),
            'off_raster': int((~inb).sum()), 'nonland': int((inb & ~ok).sum()),
            **{k: v for k, v in sa.items()}, 'median_pct': float(np.median(pa))}

# ---- (b) ICS-209-PLUS 2017-2020, West
import zipfile
with zipfile.ZipFile(ZIP) as z:
    with z.open(MEMBER) as f:
        ic = pd.read_csv(f, low_memory=False)
n_ic = len(ic)
yr = pd.to_datetime(ic['DISCOVERY_DATE'], errors='coerce').dt.year
yr = yr.fillna(pd.to_numeric(ic['START_YEAR'], errors='coerce'))
ic = ic[(yr >= 2017) & (yr <= 2020)]
n_yr = len(ic)
ic = ic[pd.to_numeric(ic['FINAL_ACRES'], errors='coerce') >= 1000]
n_ac = len(ic)
flat = pd.to_numeric(ic['LRGST_FOD_LATITUDE'], errors='coerce')
flon = pd.to_numeric(ic['LRGST_FOD_LONGITUDE'], errors='coerce')
use_fod = flat.notna() & flon.notna() & (flat != 0) & (flon != 0)
olat = np.where(use_fod, flat, pd.to_numeric(ic['POO_LATITUDE'], errors='coerce'))
olon = np.where(use_fod, flon, pd.to_numeric(ic['POO_LONGITUDE'], errors='coerce'))
ic = ic.assign(olat=olat, olon=olon, fod=use_fod.values)
n_nocoord = int(ic[['olat', 'olon']].isna().any(axis=1).sum())
ic = ic[ic.olon < -104]
n_west = len(ic)
d = pd.to_numeric(ic['STR_DESTROYED_TOTAL'], errors='coerce')
n_dna = int(d.isna().sum())
grp = {'catastrophe': ic[d >= 100], 'ordinary': ic[d == 0]}
say('')
say('(b) ICS-209-PLUS wildfire incidents, discovered 2017-2020, final acres >= 1,000, origin longitude < -104; map ed1? NO - see note')
say('    (map: ed2, the only map the RULE gives as input, though the docstring pairs 2017-2020 fires with ed1 - call K9)')
say(f'  rows in member {n_ic}; discovered 2017-2020 {n_yr}; >= 1,000 ac {n_ac}; no origin coords {n_nocoord}; '
    f'West {n_west} (FOD point {int(ic.fod.sum())}, POO {int((~ic.fod).sum())}); destroyed missing {n_dna}')
res['b'] = {'n_member': n_ic, 'n_years': n_yr, 'n_1000ac': n_ac, 'n_nocoord': n_nocoord, 'n_west': n_west,
            'destroyed_missing': n_dna}
P = {}
P3 = {}
for g, df in grp.items():
    s1, m3, inb_g = read_points(df.olon.values, df.olat.values)
    okg = ~np.isnan(s1)
    P[g] = pct(s1[okg])
    ok3 = ~np.isnan(m3)
    P3[g] = pct(m3[ok3])
    say(f'  {g}: rows {len(df)}; off raster {int((~inb_g).sum())}; non-land cell {int((inb_g & ~okg).sum())}; '
        f'n = {int(okg.sum())}; median percentile {np.median(P[g]):.1f}')
    res['b'][g] = {'rows': len(df), 'off_raster': int((~inb_g).sum()), 'nonland': int((inb_g & ~okg).sum()),
                   'n': int(okg.sum()), 'median_pct': float(np.median(P[g]))}

def pover(x, y):
    x = np.sort(x); y = np.asarray(y)
    lo = np.searchsorted(x, y, side='left'); hi = np.searchsorted(x, y, side='right')
    gt = (x.size - hi).sum(); eq = (hi - lo).sum()
    return (gt + 0.5 * eq) / (x.size * y.size)

pt = pover(P['catastrophe'], P['ordinary'])
rng = np.random.default_rng(0)
bs = np.empty(2000)
for i in range(2000):
    cb = rng.choice(P['catastrophe'], P['catastrophe'].size, replace=True)
    ob = rng.choice(P['ordinary'], P['ordinary'].size, replace=True)
    bs[i] = pover(cb, ob)
lo, hi = np.percentile(bs, [2.5, 97.5])
say(f'  P(catastrophe origin percentile > ordinary), ties half: {pt:.3f}  bootstrap 95% [{lo:.3f}, {hi:.3f}] (2,000, seed 0)')
res['b'].update({'P': float(pt), 'P_lo': float(lo), 'P_hi': float(hi)})

# ---- words
t5 = 100 * sa['top5']
w_lift = 'CONCENTRATES' if t5 >= 15 else ('WEAK' if t5 >= 7.5 else 'NONE')
if lo >= 0.35 and hi <= 0.65 and 0.40 <= pt <= 0.60:
    w_coin = 'COIN FLIP'
elif pt > 0.60:
    w_coin = 'SEPARATES'
elif pt < 0.40:
    w_coin = 'REVERSED'
else:
    w_coin = 'UNCLEAR'
mc, mo = np.median(P['catastrophe']), np.median(P['ordinary'])
da, dp, dc, do = abs(t5 - 22), abs(pt - 0.47), abs(mc - 88), abs(mo - 89)
def band(x, a, b):
    return 'AGREES' if x <= a else ('CLOSE' if x <= b else 'APART')
parts = {'(a) top-5%': band(da, 2, 5), '(b) P': band(dp, 0.03, 0.06), '(b) cat median': band(dc, 2, 4),
         '(b) ord median': band(do, 2, 4)}
order = ['AGREES', 'CLOSE', 'APART']
w_num = max(parts.values(), key=order.index)
say('')
say('WORDS')
say(f'  W-LIFT  {w_lift}  ((a) top-5% share {t5:.1f}%; bars 15 / 7.5)')
say(f'  W-COIN  {w_coin}  (P {pt:.3f} [{lo:.3f}, {hi:.3f}])')
say(f'  W-NUMBER {w_num}' + ('' if w_num == 'AGREES' else ' (' + ', '.join(f'{k} {v}' for k, v in parts.items() if v != 'AGREES') + ')'))
say(f'    (a) {t5:.1f} vs 22 (|d| {da:.1f}); P {pt:.3f} vs 0.47 (|d| {dp:.3f}); medians {mc:.1f} / {mo:.1f} vs 88 / 89 (|d| {dc:.1f} / {do:.1f})')
res['words'] = {'W-LIFT': w_lift, 'W-COIN': w_coin, 'W-NUMBER': w_num, 'W-NUMBER_parts': parts}

# ---- beside: 3x3 max and chance rates
say('')
say('BESIDE (not words)')
ok3 = ~np.isnan(mx)
pa3 = pct(mx[ok3]); sa3 = shares(pa3)
say(f'  (a) at the 3x3 max: n {int(ok3.sum())}; top 1/5/10/25 {", ".join(f"{100*sa3[k]:.1f}%" for k in sa3)}; median {np.median(pa3):.1f}')
for g in P3:
    say(f'  (b) {g} at 3x3 max: n {P3[g].size}; median {np.median(P3[g]):.1f}')
say(f'  (b) P at 3x3 max: {pover(P3["catastrophe"], P3["ordinary"]):.3f}')
lr, lc = np.nonzero(land)
rg = np.random.default_rng(1)
k = rg.choice(lr.size, 200000, replace=False)
sr, sc = lr[k], lc[k]
del lr, lc
cs = pct(A[sr, sc]); cm = pct(max3(sr, sc))
ch1, ch3 = shares(cs), shares(cm)
say(f'  chance, single cell (200,000 land cells, seed 1): top 1/5/10/25 {", ".join(f"{100*ch1[k]:.1f}%" for k in ch1)}; median {np.median(cs):.1f}')
say(f'  chance, 3x3 max: top 1/5/10/25 {", ".join(f"{100*ch3[k]:.1f}%" for k in ch3)}; median {np.median(cm):.1f}')
say(f'  lift over chance, top 5%: single {sa["top5"]/ch1["top5"]:.2f}x; 3x3 max {sa3["top5"]/ch3["top5"]:.2f}x')
res['beside'] = {'a_3x3': {'n': int(ok3.sum()), **sa3, 'median_pct': float(np.median(pa3))},
                 'b_3x3_P': float(pover(P3['catastrophe'], P3['ordinary'])),
                 'b_3x3_median': {g: float(np.median(P3[g])) for g in P3},
                 'chance_single': ch1, 'chance_3x3': ch3}

with open(os.path.join(HERE, 'COLD.txt'), 'w') as f:
    f.write('x-spread-fsim-lift-cold - cold run (RULE 3492107), coldrun.py\n\n' + '\n'.join(out) + '\n')
with open(os.path.join(HERE, 'cold.json'), 'w') as f:
    json.dump(res, f, indent=1)
