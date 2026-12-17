# x-spread-reburn-cold - READING (cold run, RULE 4de7943; runner coldrun.py at 01322b5)

Cold chat: session_0182Rjo4EPTjcowpDo3joc6d (scheduled task), Dec 15 2026, Mac clock 13:56-14:00 UTC. Claim taken 13:56:02Z.

**Which block.** The task said: take BENCH.txt's first block with no READING.md. That is x-spread-fsim-lift-cold, but another cold chat
(session_0182Rjo6EZwNyRLXQiHKcvUk) took its claim at 13:55:34Z, 30 s before this chat looked. Plain reading [C]: a block whose claim
another cold run already holds is being run; this chat took the next line, x-spread-reburn-cold, whose RULE says it may run beside other
cold runs. The RULEs of all three bench blocks were read (RULEs are allowed reading); nothing else of fsim-lift or editions was opened.

## Steps 1-2 were done before step 3
Read before the run: src/reburn.py lines 2-12, src/memory.py lines 2-20, this block's RULE (and COLD-RUN.md, BENCH.txt). memory.py was
imported once to read RAW, CELL_AC and tif's signature (`tif(ed)`, no docstring); tif() is not used. The input files' own columns and
year counts were looked at (they are inputs, not outputs). Nothing in the RULE's do-not-read list was opened before the run finished and
this section was written. Step 3 (out/REBURN.txt) is below, after it.

## Silent calls [C]
1. Grid: ed2's native 270 m grid (memory.py: "the reference grid"), read in a window over California's bounds; ed3 warped onto it,
   nearest (memory.py). CA mask = ca_state rasterized at cell centres.
2. Cells used: CA cells where both editions have data (BP >= 0, not nodata); 0 CA cells lacked ed3, so this call moved nothing.
3. Percentile = share of CA cells with ed2 data (BP 0 included) with lower ed2 BP; decile = floor(10 x percentile). BP 0 ties put
   every zero cell in D1, so D2 is empty.
4. Perimeters: perims_ca_2010_2025 for 2010-2019 (NIFC history), perims_ca_wfigs_2020_2025 for 2020-2025 (memory.py: "history to
   2019 + WFIGS 2020 on"); the history file's two 2020 rows and WFIGS's 2026 rows are left out. >= 1,000 GIS_ACRES. No point-of-origin
   state filter: every perimeter is rasterized and clipped to the CA mask (fires that started in Nevada count where they burned in CA).
   Unioned per year, cell centres (not all-touched); a perimeter is its outer edge.
5. Scars = burned in any of 2015-2020. A scar's age group is its LATEST burn year in 2015-2020 (a cell burned 2015 and 2020 is 2019-20).
6. Control = CA cells with no perimeter 2010-2020 (reburn.py's words; memory.py's T1 uses 2010-2026 for never-burned - reburn.py's
   own words were taken). Control cells may burn 2021-2025 (that is the observed side).
7. Matching = reweighting: per ed2 decile, control observed share and mean expected, weighted by the group's scar cells per decile
   (not sampling). Each age group is matched to its own decile mix. No scar decile lacked control cells.
8. Expected = mean over cells of 1 - (1 - BP)^5, BP clipped to [0, 1]; observed = any 2021-2025 perimeter covers the cell centre.
9. Acres = cells x memory.CELL_AC (18.014).
10. No interval: cells are spatially correlated and no block bootstrap is fixed (RULE).

## What the run printed (COLD.txt)
| group | acres | scar obs | ctrl obs | rel ed2 | rel ed3 |
|---|---|---|---|---|---|
| all 2015-2020 | 7,185,345 | 2.12% | 8.63% | 0.268 | 0.593 |
| 2019-20 | 3,079,148 | 1.50% | 8.45% | 0.196 | 0.528 |
| 2017-18 | 2,847,092 | 1.79% | 9.03% | 0.217 | 0.519 |
| 2015-16 | 1,259,105 | 4.36% | 8.18% | 0.557 | 0.766 |

## Guards
- **C1 PASS** - all 7 md5s match at start and close (in the runner, and by hand before the claim); this file states steps 1-2 came
  before step 3 and lists the calls.
- **C2** - see the close section.

## Words
- **W-SCARS BURNS LESS** (rel ed2 0.268, below 0.5)
- **W-REGRADE SHORT** (rel ed3 0.593: above rel ed2, below 0.8)
- **W-AGE FADES** (rel ed2 0.196 -> 0.217 -> 0.557 from 2019-20 to 2015-16)
- **W-NUMBER AGREES** (2.12% / 8.63% vs 2.1 / 8.6; rel 0.268 / 0.593 vs 0.27 / 0.59)
No intervals (RULE).

## Step 3 - against out/REBURN.txt (opened only after everything above was written)
| | first run | cold | diff |
|---|---|---|---|
| all scars acres | 7,187,615 | 7,185,345 | -2,270 (~126 cells) |
| scar obs / ctrl obs | 0.021 / 0.086 | 2.12% / 8.63% | at print precision |
| rel ed2 / ed3 (all) | 0.27 / 0.59 | 0.268 / 0.593 | 0.00 / 0.00 |
| rel ed2 / ed3 2019-20 | 0.20 / 0.53 | 0.196 / 0.528 | 0.00 |
| rel ed2 / ed3 2017-18 | 0.22 / 0.52 | 0.217 / 0.519 | 0.00 |
| rel ed2 / ed3 2015-16 | 0.56 / 0.77 | 0.557 / 0.766 | 0.00 |

Each silent call against the first run (from REBURN.txt's own "Calls" line and table only):
- Matching: the first run also reweights to the scar group's ed2 decile mix (call 7 agrees).
- Age: the first run also groups by last burn year (call 5 agrees).
- Control: "land with no perimeter 2010-2020" - same (call 6).
- Expected 1-(1-BP)^5, outer-edge perimeters, >= 1,000 ac record as observed - same (calls 4, 8).
- Deciles: the first run's table numbers deciles 0-9 and shows no decile 1 (empty, like the cold run's D2: BP-0 ties); its decile 0
  holds 244,666 scar acres against the cold run's 13,598 cells (~245,000 ac). Same structure.
- Acres differ by ~126 cells (0.03%): a rasterization or perimeter-source detail (cell-centre vs other burn rule, or the
  POO-state / 2020 overlap of call 4). It moves no printed share or rel at two decimals.
The by-decile observed and expected columns agree to the first run's three decimals in every decile checked (e.g. D10/dec 9: scar obs
0.019, e2 0.103, e3 0.038; ctrl 0.116 / 0.123 / 0.136 - cold 1.92% / 10.36% / 3.80%; 11.56% / 12.33% / 13.62%).

## Close
- **C1 PASS** - 7 of 7 md5s match at close (runner and by hand).
- **C2 PASS** - git status --porcelain outside every x-spread-*/ folder identical at start and close (9 lines, unchanged); the run wrote
  only COLD.txt and cold.json in this folder, its log under /tmp (removed at close); no __pycache__ written (python -B,
  dont_write_bytecode); nothing fetched.
- Expectations met: W-SCARS BURNS LESS, W-REGRADE SHORT, W-AGE FADES as expected; W-NUMBER AGREES (expected CLOSE - the reweighting
  call the RULE thought open is the one the first run made).
- Attribution: commit trailers carry this chat's own session (COLD-RUN.md step 5: "your own"), not tools/ATTRIBUTION.txt's session id.
