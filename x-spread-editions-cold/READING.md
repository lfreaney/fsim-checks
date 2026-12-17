# x-spread-editions-cold - READING (cold run, RULE 333a7fb)

Cold chat: Opus 5.5, scheduled task, session_0182Rjo4Bw8aK2UmLjETfbcW, Dec 15 2026. Claim x-spread-editions-cold taken 13:56:21Z
(token held). BENCH.txt's first two lines (x-spread-fsim-lift-cold, x-spread-reburn-cold) were claimed by two other live sessions
seconds earlier; this RULE says it may run beside other cold runs, so this chat took the first free block [C].

## Order (C1)
Steps 1-2 were done before step 3: read only src/editions.py lines 2-13 and RULE.md, wrote coldrun.py, committed it, ran it, and
wrote this section, all before opening out/EDITIONS.txt. Nothing else under src/ or out/, no RESULTS.md and no commit message
touching editions was read. Runner commits: fd9141c (first), c070ebb and 8b75a38 (two fixes; the first two runs crashed at the
perimeter union with GEOS "mixed-dimension" before computing or writing anything; the third run, at 8b75a38, md5
bcc57a48707921d7e21fa6bb15487098, is the run read here). The fault was found in /tmp on the perimeter geometry alone (types,
validity, union area); no BP was sampled outside the committed runner.

## Silent calls [C] (plain readings, all in coldrun.py's docstring)
1. Random points: uniform by area in EPSG:5070, rejection-sampled from the state's bounding box (numpy default_rng(0), batches of
   200,000), first 60,000 inside raw/ca_state.geojson kept. "60,000 random in California, seed 0" fixes neither the generator nor
   the CRS of the draw.
2. Sampling: nearest cell, rasterio .sample, ed2 in ESRI:102039 (points transformed from 5070 with pyproj), ed3 in EPSG:5070.
3. Burnable: both editions have data and BP > 0 (the docstring's [C] "BP <= 0 dropped" read as either edition); 19,421 of 60,000
   dropped, 40,579 kept.
4. Scar: inside or touching any perimeter with FIRE_YEAR_INT 2010-2020 (all 995 features in the file fall in those years).
   Geometries split into parts, make_valid, polygon parts only, unioned.
5. Top 10%: BP >= the edition's 90th percentile (numpy linear) over ALL sampled burnable points statewide, the same thresholds for
   every group ("each edition's own top 10% of the sampled burnable points"). Keep-share = share of a group's ed2-top points
   also in ed3's top.
6. Spearman: scipy.stats.spearmanr. "All" = all burnable points.
7. Bootstrap: 2,000 resamples of the unburned points with replacement, default_rng(0), thresholds held fixed; 2.5/97.5 percentiles.

## Numbers (COLD.txt, cold.json)
| group | n | Spearman | ed2-top n | keep-share |
|---|---|---|---|---|
| all | 40,579 | 0.693 | 4,059 | 0.434 |
| unburned | 36,816 | 0.741 | 3,468 | 0.498 (95% 0.481-0.515) |
| scar | 3,763 | 0.085 | 591 | 0.056 |

Beside: unburned Spearman by latitude 32.5-35 0.852 (n 6,640); 35-38 0.805 (n 14,003); 38-42.1 0.595 (n 16,173).

## Words
- **W-CHURN: CHURNS** - unburned keep-share 0.498, interval 0.481-0.515, below 0.6.
- **W-SCAR: FIRE MOVES MORE** - scar 0.056 vs unburned 0.498, 0.44 lower (bar 0.2).
- **W-NUMBER: AGREES** - unburned Spearman 0.741 vs 0.73 (0.011, bar 0.03); keep-share 0.498 vs 0.48 (0.018, bar 0.04).

Expected [C] met: W-CHURN CHURNS, W-SCAR FIRE MOVES MORE, W-NUMBER AGREES or CLOSE.

## Step 3 - against out/EDITIONS.txt (opened only after everything above was written)
| | first run | cold | diff |
|---|---|---|---|
| burnable n | 40,356 | 40,579 | +223 |
| all: Spearman / keep | 0.68 / 43% | 0.693 / 0.434 | +0.01 / 0 |
| unburned: n / Spearman / keep | 36,754 / 0.73 / 48% | 36,816 / 0.741 / 0.498 | +62 / +0.01 / +0.02 |
| scar: n / Spearman / keep | 3,602 / 0.07 / 6% | 3,763 / 0.085 / 0.056 | +161 / +0.02 / 0 |
| unburned rho 32.5-35 / 35-38 / 38-42.1 | 0.85 / 0.79 / 0.58 | 0.852 / 0.805 / 0.595 | 0 / +0.02 / +0.02 |
| band n | 6,312 / 13,732 / 16,710 | 6,640 / 14,003 / 16,173 | |

Each silent call against what the first run shows:
- Draw (call 1): the band counts differ in both directions (more south, fewer north in the cold draw), so the first run did not draw
  the same points; likely uniform in lon/lat or another CRS, which over-weights the north relative to an equal-area draw. It moves
  every number by sampling noise only: all within 0.02.
- Scar (call 4): 9.3% of burnable points scar here vs 8.9% - "touching" counted, or a different union/validity repair. Scar
  keep-share 6% either way; W-SCAR unmoved.
- Thresholds (call 5): the first run shows "share in the top 10%: 10.0% -> 10.0%" for all, i.e. statewide thresholds - the same
  call as here.
- Nothing differs enough to move a word.

## Guards
- **C1 PASS** - all five md5s (src/editions.py, ed2, ed3, ca_state, perims) equal the RULE's at start and close; steps 1-2 before
  step 3 (above); every silent call listed; n printed for all, unburned and scar.
- **C2 PASS** - git status --porcelain outside every x-spread-*/ folder identical at start and close (9 lines, diffed); written only
  in x-spread-editions-cold/ plus scratch /tmp/editions_* (removed at close); nothing fetched.
