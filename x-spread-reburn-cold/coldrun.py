"""x-spread-reburn-cold: cold rebuild of B1916a from src/reburn.py's docstring (lines 2-12) and src/memory.py's (lines 2-20) alone.
Cold chat session_0182Rjo4EPTjcowpDo3joc6d, Dec 15 2026, RULE 4de7943. Neither script's body nor any output was read before this ran.
Imports memory.py only for RAW and CELL_AC (its tif() is not used: its signature alone does not say what it returns).
Calls the docstrings leave open are marked [C] here and listed in READING.md.
Writes x-spread-reburn-cold/COLD.txt and cold.json. Run: ~/Projects/.venv-shared/bin/python -B x-spread-reburn-cold/coldrun.py
"""
import sys
sys.dont_write_bytecode = True
import hashlib, json, os, pathlib
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO / "src"))
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.features import rasterize
from rasterio.warp import reproject, Resampling
from rasterio.windows import from_bounds
import memory                       # importing does not run its main; RAW and CELL_AC only

RAW = pathlib.Path(memory.RAW)
CELL_AC = float(memory.CELL_AC)
MD5 = {
    "src/reburn.py": "f76ef745ee0c2c48dc8cf45ac7d99f31",
    "src/memory.py": "8ff4d86663065e80e801f638e9f8abfb",
    "raw/ed2/CONUS_iBP.tif": "3c9efeb619a8d113763531310c03f828",
    "raw/ed3/CONUS_BP.tif": "99d587eaff4ba48760f98bbc33229428",
    "raw/perims_ca_2010_2025.geojson": "9e53670b6b860d1ade75480f557f581b",
    "raw/perims_ca_wfigs_2020_2025.geojson": "a3ef66cedf52bf7b33a7b84239fbc408",
    "raw/ca_state.geojson": "3f5bb80d697d9a712599ade3c3f815fd",
}
LINES = []


def say(s=""):
    print(s, flush=True); LINES.append(s)


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def md5_check(tag):
    bad = {k: md5(REPO / k) for k in MD5 if md5(REPO / k) != MD5[k]}
    say(f"C1 md5 {tag}: " + ("all 7 match" if not bad else f"MISMATCH {bad}"))
    return not bad


def main():
    ok0 = md5_check("start")
    # grid: ed2 native (the reference grid), windowed to California's bounds [C: window only, cells unchanged]
    ca = gpd.read_file(RAW / "ca_state.geojson")
    with rasterio.open(RAW / "ed2/CONUS_iBP.tif") as s2:
        ca2 = ca.to_crs(s2.crs)
        win = from_bounds(*ca2.total_bounds, transform=s2.transform).round_offsets().round_lengths()
        ed2 = s2.read(1, window=win).astype("float64"); tr = s2.window_transform(win); crs = s2.crs; nd2 = s2.nodata
    shape = ed2.shape
    camask = rasterize([(g, 1) for g in ca2.geometry], out_shape=shape, transform=tr, fill=0, dtype="uint8").astype(bool)
    ed3 = np.full(shape, np.nan, dtype="float32")
    with rasterio.open(RAW / "ed3/CONUS_BP.tif") as s3:          # ed3 warped onto ed2's grid, nearest (memory.py)
        reproject(rasterio.band(s3, 1), ed3, src_nodata=s3.nodata, dst_nodata=np.nan, dst_transform=tr, dst_crs=crs,
                  resampling=Resampling.nearest)
    ed3 = ed3.astype("float64")

    def valid(a, nd):
        return np.isfinite(a) & (a >= 0) & ((a != nd) if nd is not None else True) & (a < 1e30)
    v2 = camask & valid(ed2, nd2); v3 = camask & valid(ed3, None)
    # ed2 CA percentile = share of CA cells with data (BP 0 included) with lower BP; decile = floor(10 * pct) [C]
    base = np.sort(ed2[v2])
    pct = np.full(shape, np.nan); pct[v2] = np.searchsorted(base, ed2[v2], side="left") / base.size
    dec = np.full(shape, -1, dtype="int8"); dec[v2] = np.minimum((pct[v2] * 10).astype(int), 9)
    use = v2 & v3                                                         # [C] both editions have data
    say(f"grid: ed2 native 270 m, window {shape}; CA cells with ed2 data {int(v2.sum()):,}; with both editions {int(use.sum()):,} "
        f"({int((v2 & ~v3).sum()):,} CA cells lack ed3 data, dropped)")

    # perimeters: NIFC history 2010-2019 + WFIGS 2020-2025, >= 1,000 GIS acres, unioned per year on the grid (cell centres) [C]
    a = gpd.read_file(RAW / "perims_ca_2010_2025.geojson"); b = gpd.read_file(RAW / "perims_ca_wfigs_2020_2025.geojson")
    a = a[(a.FIRE_YEAR_INT <= 2019) & (a.GIS_ACRES >= 1000)]
    b = b[(b.FIRE_YEAR_INT >= 2020) & (b.FIRE_YEAR_INT <= 2025) & (b.GIS_ACRES >= 1000)]
    per = gpd.GeoDataFrame(
        {"year": list(a.FIRE_YEAR_INT) + list(b.FIRE_YEAR_INT)},
        geometry=list(a.to_crs(crs).geometry) + list(b.to_crs(crs).geometry), crs=crs)
    burn = {}
    for y in range(2010, 2026):
        gs = [g for g in per[per.year == y].geometry if g is not None and not g.is_empty]
        burn[y] = (rasterize([(g, 1) for g in gs], out_shape=shape, transform=tr, fill=0, dtype="uint8").astype(bool)
                   if gs else np.zeros(shape, bool)) & camask
    say("perimeters per year (polygons, CA cells burned): " + "; ".join(
        f"{y} {int((per.year == y).sum())} {int(burn[y].sum()):,}" for y in range(2010, 2026)))

    scar_year = np.zeros(shape, dtype="int16")
    for y in range(2015, 2021):
        scar_year[burn[y]] = y                                            # [C] latest burn year 2015-2020 sets the age
    scar = use & (scar_year > 0)
    early = np.zeros(shape, bool)
    for y in range(2010, 2021):
        early |= burn[y]
    ctrl = use & ~early                                                   # no perimeter 2010-2020 (reburn.py)
    obs = np.zeros(shape, bool)
    for y in range(2021, 2026):
        obs |= burn[y]
    exp = {"ed2": 1 - (1 - np.clip(ed2, 0, 1)) ** 5, "ed3": 1 - (1 - np.clip(ed3, 0, 1)) ** 5}

    # control per decile
    cd = {}
    for d in range(10):
        m = ctrl & (dec == d)
        cd[d] = dict(n=int(m.sum()), obs=float(obs[m].mean()) if m.any() else np.nan,
                     **{e: float(exp[e][m].mean()) if m.any() else np.nan for e in exp})

    def group(mask, name):
        n = int(mask.sum())
        so = float(obs[mask].mean()); se = {e: float(exp[e][mask].mean()) for e in exp}
        w = np.array([(mask & (dec == d)).sum() for d in range(10)], float)
        miss = [d for d in range(10) if w[d] > 0 and cd[d]["n"] == 0]
        w[miss] = 0; w = w / w.sum()                                      # [C] matching = reweight control to the scar decile mix
        co = float(sum(w[d] * cd[d]["obs"] for d in range(10) if w[d] > 0))
        ce = {e: float(sum(w[d] * cd[d][e] for d in range(10) if w[d] > 0)) for e in exp}
        rel = {e: (so / se[e]) / (co / ce[e]) for e in exp}
        return dict(group=name, cells=n, acres=n * CELL_AC, scar_obs=so, scar_exp=se, ctrl_obs=co, ctrl_exp=ce, rel=rel,
                    deciles_without_control=miss)

    groups = [group(scar, "all 2015-2020"),
              group(scar & np.isin(scar_year, [2019, 2020]), "2019-20"),
              group(scar & np.isin(scar_year, [2017, 2018]), "2017-18"),
              group(scar & np.isin(scar_year, [2015, 2016]), "2015-16")]
    say(f"control (no perimeter 2010-2020, CA, both editions): {int(ctrl.sum()):,} cells, {ctrl.sum() * CELL_AC:,.0f} acres")
    say()
    say(f"{'group':<14}{'acres':>12}{'scar obs':>10}{'ctrl obs':>10}{'scar E2':>9}{'ctrl E2':>9}{'scar E3':>9}{'ctrl E3':>9}{'rel ed2':>9}{'rel ed3':>9}")
    for g in groups:
        say(f"{g['group']:<14}{g['acres']:>12,.0f}{100 * g['scar_obs']:>9.2f}%{100 * g['ctrl_obs']:>9.2f}%"
            f"{100 * g['scar_exp']['ed2']:>8.2f}%{100 * g['ctrl_exp']['ed2']:>8.2f}%{100 * g['scar_exp']['ed3']:>8.2f}%"
            f"{100 * g['ctrl_exp']['ed3']:>8.2f}%{g['rel']['ed2']:>9.3f}{g['rel']['ed3']:>9.3f}")
    say("(obs = share of cells inside a >= 1,000-ac perimeter in any of 2021-2025; E = mean 1-(1-BP)^5; ctrl = matched on ed2 CA decile,"
        " reweighted to each group's decile mix; rel = (scar O/E) / (ctrl O/E). No interval: cells are spatially correlated.)")
    say()
    say("Beside - by ed2 CA decile (all scars): scar cells, scar obs, ctrl cells, ctrl obs, scar/ctrl E ed2, scar/ctrl E ed3")
    bydec = []
    for d in range(10):
        m = scar & (dec == d)
        r = dict(decile=d + 1, scar_cells=int(m.sum()), scar_obs=float(obs[m].mean()) if m.any() else None,
                 ctrl_cells=cd[d]["n"], ctrl_obs=cd[d]["obs"],
                 scar_e2=float(exp["ed2"][m].mean()) if m.any() else None, ctrl_e2=cd[d]["ed2"],
                 scar_e3=float(exp["ed3"][m].mean()) if m.any() else None, ctrl_e3=cd[d]["ed3"])
        bydec.append(r)
        f = lambda x: "   -  " if x is None or (isinstance(x, float) and np.isnan(x)) else f"{100 * x:6.2f}%"
        say(f"  D{d + 1:<3}{r['scar_cells']:>9,} {f(r['scar_obs'])} {r['ctrl_cells']:>10,} {f(r['ctrl_obs'])}   "
            f"{f(r['scar_e2'])} / {f(r['ctrl_e2'])}   {f(r['scar_e3'])} / {f(r['ctrl_e3'])}")

    g0, gs = groups[0], {g["group"]: g for g in groups}
    r2, r3 = g0["rel"]["ed2"], g0["rel"]["ed3"]
    w_scars = "BURNS LESS" if r2 < 0.5 else "SOMEWHAT LESS" if r2 < 0.8 else "AS THE MAP SAYS"
    w_reg = ("NO REGRADE" if r3 <= r2 else "OVERSHOT" if r3 > 1.2 else "CAUGHT UP" if r3 >= 0.8 else "SHORT")
    w_age = "FADES" if gs["2015-16"]["rel"]["ed2"] > gs["2019-20"]["rel"]["ed2"] else "DOES NOT FADE"
    so, co = 100 * g0["scar_obs"], 100 * g0["ctrl_obs"]
    d = dict(scar_obs=abs(so - 2.1), ctrl_obs=abs(co - 8.6), rel2=abs(r2 - 0.27), rel3=abs(r3 - 0.59))
    if d["scar_obs"] <= 0.5 and d["ctrl_obs"] <= 0.5 and d["rel2"] <= 0.05 and d["rel3"] <= 0.08:
        w_num = "AGREES"
    elif d["scar_obs"] <= 1.0 and d["ctrl_obs"] <= 1.0 and d["rel2"] <= 0.10 and d["rel3"] <= 0.15:
        w_num = "CLOSE"
    else:
        lim = dict(scar_obs=1.0, ctrl_obs=1.0, rel2=0.10, rel3=0.15)
        w_num = "APART (" + ", ".join(k for k in d if d[k] > lim[k]) + ")"
    ok1 = md5_check("close")
    say()
    if not (ok0 and ok1):
        say("C1 FAILED (md5) - all words NOT READ")
        words = dict(W_SCARS="NOT READ", W_REGRADE="NOT READ", W_AGE="NOT READ", W_NUMBER="NOT READ")
    else:
        words = dict(W_SCARS=w_scars, W_REGRADE=w_reg, W_AGE=w_age, W_NUMBER=w_num)
    say(f"W-SCARS {words['W_SCARS']} (rel ed2 {r2:.3f}); W-REGRADE {words['W_REGRADE']} (rel ed3 {r3:.3f}); "
        f"W-AGE {words['W_AGE']} (rel ed2 2019-20 {gs['2019-20']['rel']['ed2']:.3f}, 2017-18 {gs['2017-18']['rel']['ed2']:.3f}, "
        f"2015-16 {gs['2015-16']['rel']['ed2']:.3f}); W-NUMBER {words['W_NUMBER']} (obs {so:.2f}% / {co:.2f}% vs 2.1 / 8.6; "
        f"rel {r2:.3f} / {r3:.3f} vs 0.27 / 0.59)")
    (HERE / "COLD.txt").write_text("\n".join(LINES) + "\n")
    json.dump(dict(rule="4de7943", groups=groups, by_decile=bydec, words=words, md5_ok=bool(ok0 and ok1),
                   ca_cells_ed2=int(v2.sum()), ca_cells_both=int(use.sum()), control_cells=int(ctrl.sum())),
              open(HERE / "cold.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
