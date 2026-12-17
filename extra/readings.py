"""extra/readings.py - the note's numbers that no other script in this repository prints.

Run from the repository root:  python extra/readings.py   (writes extra/READINGS.txt)

Prints:
 1. The single-cell lift table at the WFIGS initial-report coordinates for >= 1,000, >= 10,000 and >= 100,000 acres
    (the same rule as x-spread-fsim-lift-cold, part a), and the >= 1,000-acre row at the WFIGS point geometry (gx, gy).
 2. How far the two WFIGS coordinates sit apart, where both are recorded.
 3. The share of land cells the 2nd edition maps as non-burnable (BP = 0), and the top-5% lift against burnable land
    nationally and within the West (origin longitude < -104), each on its own universe of cells.
 4. Single-fire readings for East Troublesome, Central LNU / Atlas, Marshall and Almeda Drive: single cell and the
    highest of the nine cells around the point, at each origin record available.
 5. The share of 2021-2025 California perimeter area (WFIGS perimeters, union by year) that burned in 2021.
Percentile = 100 x share of land cells (national unless stated) with BP strictly lower, as in the rebuilds.
"""
import os, zipfile
import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer, Geod

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = os.path.join(ROOT, 'raw/ed2/CONUS_iBP.tif')
WFIGS = os.path.join(ROOT, 'raw/wfigs_2020_2025_1000ac.csv')
PERIMS = os.path.join(ROOT, 'raw/perims_ca_wfigs_2020_2025.geojson')
ZIP = os.environ.get('ICS209_ZIP', os.path.expanduser('~/Projects/whale-mesh/data/raw/wildfire/ics209plus/ics209plus-wildfire.zip'))
MEMBER = 'ics209plus-wildfire/ics209-plus-wf_incidents_1999to2020.csv'

out = []
def say(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); out.append(s)

ds = rasterio.open(MAP); A = ds.read(1); nod = ds.nodata
land = np.isfinite(A) & (A >= 0)
if nod is not None:
    land &= (A != nod)
S = np.sort(A[land].astype(np.float64)); N = S.size
tr = Transformer.from_crs('EPSG:4326', ds.crs, always_xy=True); inv = ~ds.transform; H, W = A.shape

def pct(v, srt=S):
    return 100.0 * np.searchsorted(srt, np.asarray(v, float), side='left') / srt.size

def read(lon, lat):
    x, y = tr.transform(np.asarray(lon, float), np.asarray(lat, float)); c, r = inv * (x, y)
    r = np.floor(r).astype(int); c = np.floor(c).astype(int)
    one = np.full(r.size, np.nan); mx = np.full(r.size, np.nan)
    for i in range(r.size):
        if 0 <= r[i] < H and 0 <= c[i] < W:
            if land[r[i], c[i]]:
                one[i] = A[r[i], c[i]]
            sl = (slice(max(r[i]-1, 0), r[i]+2), slice(max(c[i]-1, 0), c[i]+2))
            wv = A[sl][land[sl]]
            if wv.size:
                mx[i] = wv.max()
    return one, mx

def row(label, p):
    say(f'  {label:<28} n {p.size:>5}  top1 {100*np.mean(p >= 99):4.0f}%  top5 {100*np.mean(p >= 95):4.0f}%  '
        f'top10 {100*np.mean(p >= 90):4.0f}%  top25 {100*np.mean(p >= 75):4.0f}%  median {np.median(p):5.1f}')

w = pd.read_csv(WFIGS)
w = w[pd.to_datetime(w['start'], errors='coerce') >= pd.Timestamp('2020-04-01')]
w = w[(w.lat >= 24) & (w.lat <= 50) & (w.lon >= -125) & (w.lon <= -66)]
one, _ = read(w.lon.values, w.lat.values); w = w.assign(bp=one)

say('1. Lift at the single cell, 2nd edition (WFIGS fires discovered Apr 2020-2025)')
say('   initial-report coordinates (file lat/lon):')
for lab, mn in (('>= 1,000 acres', 1000), ('>= 10,000 acres', 10000), ('>= 100,000 acres', 100000)):
    v = w[(w.IncidentSize >= mn) & w.bp.notna()].bp.values
    row(lab, pct(v))
g = w[w.gx.notna() & w.gy.notna()]
one_g, _ = read(g.gx.values, g.gy.values)
say('   point geometry (gx, gy):')
row('>= 1,000 acres', pct(one_g[~np.isnan(one_g)]))

say(''); say('2. The two WFIGS coordinates')
b = w[w.gx.notna() & w.gy.notna() & w.InitialLatitude.notna() & w.InitialLongitude.notna()]
_, _, d = Geod(ellps='WGS84').inv(b.InitialLongitude.values, b.InitialLatitude.values, b.gx.values, b.gy.values)
d = d / 1000.0
say(f'  fires with both recorded: {len(b)}; median separation {np.median(d):.2f} km; over 5 km {100*np.mean(d > 5):.0f}%')

say(''); say('3. Non-burnable cells and the lift against burnable land (top-5% share / 5%)')
say(f'  land cells mapped BP = 0: {100*np.mean(S == 0):.1f}% of {N:,}')
Sb = S[S > 0]
v = w[(w.IncidentSize >= 1000) & (w.bp > 0)].bp.values
p = pct(v, Sb); say(f'  national, burnable cells only: top-5% share {100*np.mean(p >= 95):.1f}% -> {np.mean(p >= 95)/0.05:.1f}x chance (n {v.size})')
ys, xs = np.nonzero(land)
X, Y = rasterio.transform.xy(ds.transform, ys, xs)
lon_cells, _ = Transformer.from_crs(ds.crs, 'EPSG:4326', always_xy=True).transform(np.asarray(X), np.asarray(Y))
west = np.asarray(lon_cells) < -104
Sw = np.sort(A[ys[west], xs[west]].astype(float)); Swb = Sw[Sw > 0]
vw = w[(w.IncidentSize >= 1000) & w.bp.notna() & (w.lon < -104)].bp.values
for lab, srt, vv in (('West, all land cells', Sw, vw), ('West, burnable cells', Swb, vw[vw > 0])):
    p = pct(vv, srt); say(f'  {lab}: top-5% share {100*np.mean(p >= 95):.1f}% -> {np.mean(p >= 95)/0.05:.1f}x chance (n {vv.size})')

say(''); say('4. Single fires (national percentile; single cell / highest of the nine around the point)')
def show(lab, lon, lat):
    o, m = read([lon], [lat]); say(f'  {lab:<60} {pct(o)[0]:5.1f} / {pct(m)[0]:5.1f}')
for key in ('EAST TROUBLESOME', 'MARSHALL', 'ALMEDA'):
    for _, r in w[w.IncidentName.astype(str).str.upper().str.contains(key)].iterrows():
        show(f'{r.IncidentName} {str(r.start)[:10]} WFIGS initial', r.lon, r.lat)
        if pd.notna(r.gx):
            show(f'{r.IncidentName} {str(r.start)[:10]} WFIGS point geometry', r.gx, r.gy)
if os.path.exists(ZIP):
    with zipfile.ZipFile(ZIP) as z, z.open(MEMBER) as f:
        ic = pd.read_csv(f, low_memory=False)
    yrs = pd.to_numeric(ic.START_YEAR, errors='coerce')
    for key in ('EAST TROUBLESOME', 'ALMEDA', 'CENTRAL LNU', 'ATLAS'):
        sel = ic[ic.INCIDENT_NAME.astype(str).str.upper().str.contains(key) & yrs.isin([2017, 2020])]
        for _, r in sel.iterrows():
            yr = int(pd.to_numeric(r.START_YEAR, errors='coerce'))
            if pd.notna(r.LRGST_FOD_LATITUDE) and r.LRGST_FOD_LATITUDE != 0:
                show(f'{r.INCIDENT_NAME} {yr} ICS-209 largest FPA-FOD point', r.LRGST_FOD_LONGITUDE, r.LRGST_FOD_LATITUDE)
            if pd.notna(r.POO_LATITUDE):
                show(f'{r.INCIDENT_NAME} {yr} ICS-209 point of origin', r.POO_LONGITUDE, r.POO_LATITUDE)
else:
    say(f'  (ICS-209-PLUS not found at {ZIP}; set ICS209_ZIP)')

say(''); say('5. Share of 2021-2025 California perimeter area burned in 2021')
import geopandas as gpd
pg = gpd.read_file(PERIMS).to_crs('EPSG:5070')
col = next(c for c in ('attr_FireDiscoveryDateTime', 'poly_DateCurrent', 'FIRE_YEAR') if c in pg.columns)
s = pg[col]
yr = pd.to_datetime(s, unit='ms', errors='coerce').dt.year if s.dtype.kind in 'if' else pd.to_datetime(s, errors='coerce').dt.year
pg = pg.assign(yr=yr.values)
pg = pg[pg.yr.between(2021, 2025)]
pg = pg.assign(geometry=pg.geometry.buffer(0))
tot = pg.union_all().area; a21 = pg[pg.yr == 2021].union_all().area
say(f'  year from {col}; union area 2021-2025 {tot/4046.86:,.0f} acres; 2021 {a21/4046.86:,.0f} acres; share {100*a21/tot:.0f}%')

open(os.path.join(ROOT, 'extra/READINGS.txt'), 'w').write('\n'.join(out) + '\n')
