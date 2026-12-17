# x-spread-fsim-lift-cold - READING (cold run, RULE 3492107; runner coldrun.py at 220e099)

Cold chat: Opus 5.5, scheduled task, session_0182Rjo6EZwNyRLXQiHKcvUk, Dec 15 2026 (claim taken 13:55:34Z, token 15f416).

## Steps 1-2, done before step 3
Read only: src/analyze.py lines 2-7, src/baseline.py lines 2-3, RULE.md, COLD-RUN.md, BENCH.txt, the WFIGS csv header and the
ICS-209-PLUS member's header (column names, to write the runner). Not opened before step 3: the rest of either script,
out/RESULTS.txt, out/BASELINE.txt, out/lift.csv, out/state_high_share.json, RESULTS.md, any commit message touching them.
coldrun.py was written from these alone, committed alone (220e099) and then run; COLD.txt and cold.json are its output.
This section and the calls below were written after the run and before out/BASELINE.txt was opened.

## Silent calls [C] (the plain reading each time)
- K1 WFIGS origin = the file's own `lat`/`lon` columns (not InitialLatitude/Longitude or gx/gy); start = its `start` column,
  kept if >= 2020-04-01 00:00; the lat/lon box inclusive.
- K2 lon/lat taken as geographic degrees (EPSG:4326) and projected to the map's CRS (ESRI:102039) with pyproj.
- K3 an origin off the raster or on a non-land cell has no percentile: dropped and counted (not set to 0). (a): 3 on non-land,
  0 off raster. (b): catastrophe 1 off raster, ordinary 169 off raster (origin longitude < -104 includes Alaska/Hawaii; the
  CONUS map has no cell there - the plain reading of "West" did not exclude them, the map does).
- K4 ICS-209-PLUS "discovered 2017-2020" = year of DISCOVERY_DATE; no filter on incident type or COMPLEX; no de-duplication.
- K5 origin = LRGST_FOD_LATITUDE/LONGITUDE when both present and nonzero, else POO_LATITUDE/LONGITUDE (West: 1,532 FOD, 15 POO).
- K6 structures destroyed = STR_DESTROYED_TOTAL (none missing in the West >= 1,000 ac set).
- K7 percentile in percent = 100 x share of land cells (BP >= 0, not nodata; 110,848,775 cells) with strictly lower BP.
- K8 P = all-pairs share, ties half; bootstrap numpy default_rng(0), 2,000 draws, catastrophe resampled then ordinary each draw;
  2.5/97.5 percentiles.
- K9 (b) is read on ed2, the only map RULE step 2 gives ("on these inputs only"), although the analyze.py docstring pairs
  2017-2020 fires with ed1. If the first run used ed1 for (b), the agreement below says the two editions rank these origins
  alike at the medians; it is not a re-read of ed1.

## Numbers (COLD.txt)
- (a) n 2,531 (2,879 rows; 2,854 from 2020-04-01; 2,534 in the box; 3 non-land). Top 1 / 5 / 10 / 25%: 6.6 / 22.0 / 36.2 / 65.8%.
  Median percentile 84.0.
- (b) West 2017-20 >= 1,000 ac: catastrophe n 46, median 88.4; ordinary n 1,044, median 89.1.
  P(catastrophe > ordinary) 0.478, bootstrap 95% [0.385, 0.578].

## Words
- **W-LIFT CONCENTRATES** - top-5% share 22.0% (bar 15%; chance 5.0%, 4.4x).
- **W-COIN COIN FLIP** - P 0.478 in [0.40, 0.60], interval [0.385, 0.578] inside [0.35, 0.65].
- **W-NUMBER AGREES** - (a) 22.0 vs 22 (0.0 pt); P 0.478 vs 0.47 (0.008); medians 88.4 / 89.1 vs 88 / 89 (0.4 / 0.1).
  Every n matches the RULE's (2,531; 46; 1,044).

## Beside (not words)
- (a) at the 3x3 max: top 1/5/10/25 7.3 / 26.3 / 42.1 / 75.1%, median 87.4 (n 2,532). Chance under the 3x3 max: 1.1 / 6.0 /
  11.8 / 29.7%, median 58.3; under the single cell 1.0 / 5.0 / 10.0 / 24.9%, median 49.7 (200,000 land cells, seed 1).
  Lift at top 5%: 4.43x single, 4.40x 3x3 - the max lifts fires and chance alike.
- (b) at the 3x3 max: medians 90.2 / 90.9, P 0.476.

## Step 3 - out/BASELINE.txt lines 9 and 13 (opened only now)
- line 9: `FIRES single cell, 2020-25 all >=1,000 ac: n=2531 top1 7% top5 22% top10 36% top25 66% median 84`
  - cold: n 2,531, 6.6 / 22.0 / 36.2 / 65.8%, median 84.0 - the same at the first run's rounding, every figure.
- line 13: `WEST 2017-20: >=100-structure fires median pct 88 (n=46) vs no-structure large fires median 89 (n=1044); P(catastrophe origin > ordinary origin) = 0.47`
  - cold: 88.4 (46) vs 89.1 (1,044), P 0.478 - same n, medians within 0.4, P within 0.008 (0.478 shows as 0.48 at two
    places; the first run's 0.47 is either a lower point or a truncation - these two lines do not say which).
- Silent calls against the first run: these two lines do not show its calls (columns, origin rule, ties, map edition for (b)),
  and the RULE opens nothing else, so the calls are not compared one by one. Identical n in all three groups says K1, K3-K6
  select the same fires; the medians and P agreeing says K9 (ed2 for (b)) moves nothing at this precision, whichever edition
  the first run read. Expected [C] met: CONCENTRATES, COIN FLIP, AGREES - better than the "(b) CLOSE at worst" allowed.
- No bootstrap interval in these lines to compare.

## Guards
- **C1 PASS** - md5s at start and close (src/analyze.py 36868160..., src/baseline.py e3b9c8b1..., CONUS_iBP.tif 3c9efeb6...,
  wfigs csv b1f3eb67..., ics209plus zip 564b028f...) all equal the RULE's; steps 1-2 done before step 3 (above); every silent
  call listed (K1-K9); n printed for (a) (2,531) and both groups of (b) (46; 1,044).
- **C2** - see the close line below.
- **C2 PASS** - git status --porcelain outside every x-spread-*/ folder: 9 lines at start, the same 9 at close (diff empty);
  written only x-spread-fsim-lift-cold/{coldrun.py, COLD.txt, cold.json, READING.md}, scratch in /tmp/fsimcold (removed at
  close); no __pycache__; nothing fetched (the ICS-209-PLUS zip read in place, read only).

## Note on how this run started
The scheduled session's folders were not mounted at start; it asked for ~/Projects/wildfire-maptest and ~/Projects/plan
(granted) and ran on the Mac through Desktop Commander as COLD-RUN.md says. The claim's board JSON was not written to the
board (no board tool in this session); the release carries the result. Commit attribution lines are tools/ATTRIBUTION.txt's,
as the task says; this run's own session is the one named at the top.
