# x-spread-editions-cold - RULE: B1918g (half the federal map's top tier changes between editions on land that did not burn) rebuilt from its docstring alone, blind to its script and output; NOT run by the registering chat

Dec 15 2026. Opus 5.5 (claude.ai app), registering chat for Liam's yes of 8:27 am ET (cold-check before a short note on the federal map).
Registration only; a cold chat runs it. Nothing is fetched. The words and bars are mine [C]. Md5s are of whole files.

**Why.** B1918g found that on California land with no perimeter 2010-2020, ed2 and ed3 rank burn probability with Spearman 0.73, and only
48% of ed2's top 10% stays in ed3's top 10% (n 36,754). It is "not checked cold", and it would be the note's third finding: the map's
"high" moves without fire.

## The rule for the cold chat
1. Read ONLY: src/editions.py lines 2-13 (its docstring; md5 d50fbc375bcc15c91b152e3d5304b31e) and this RULE. Do NOT read the rest of the
   script, src/editions_pyrome.py, out/EDITIONS.txt, out/EDITIONS_PYROME.txt, out/editions_points.csv, RESULTS.md, or any commit message
   touching them, until step 3.
2. Build what the docstring describes on: raw/ed2/CONUS_iBP.tif (md5 3c9efeb619a8d113763531310c03f828), raw/ed3/CONUS_BP.tif (md5
   99d587eaff4ba48760f98bbc33229428), raw/ca_state.geojson (md5 3f5bb80d697d9a712599ade3c3f815fd), raw/perims_ca_2010_2025.geojson (md5
   9e53670b6b860d1ade75480f557f581b). Points: 60,000 random in California, seed 0; each raster sampled in its own CRS. Print for all,
   unburned and scar points: n, Spearman, and the share of ed2's top 10% still in ed3's top 10%; with a bootstrap 95% interval on the
   unburned keep-share (2,000 resamples of points, seed 0).
   Where the docstring is silent, take the plain reading and write each call in READING.md before step 3. Commit the runner alone before it
   runs; run it.
3. Then open out/EDITIONS.txt and compare.

## The words
- **W-CHURN** (unburned keep-share): interval below 0.6: CHURNS; point 0.6-0.8: SOME; above 0.8: STABLE; otherwise UNCLEAR.
- **W-SCAR** (scar keep-share below the unburned keep-share by 0.2 or more): FIRE MOVES MORE; otherwise NOT APART.
- **W-NUMBER**: unburned Spearman within 0.03 of 0.73 and keep-share within 0.04 of 0.48: AGREES; within 0.06 and 0.08: CLOSE; otherwise
  APART (name which).
- NOT READ: all words, if C1 fails.

## Expected [C]
W-CHURN CHURNS, W-SCAR FIRE MOVES MORE, W-NUMBER AGREES or CLOSE - the random draw over California is fixed by seed but not by method.

## Guards
- **C1** - the md5s above at start and close; READING.md states that steps 1-2 were done before step 3 and lists every silent call; n for
  each group printed.
- **C2** - git status --porcelain outside every x-spread-*/ folder the same at start and close; nothing written outside the block's folder
  (scratch under /tmp); nothing fetched.

## Beside
- Unburned Spearman by latitude band (32.5-35, 35-38, 38-42.1).
- Each silent call against what the first run shows, and what each difference moves.

## Seen by the registering chat
RESULTS.md's B1918g section and out/EDITIONS.txt. Beyond the numbers above, none of it is in this RULE.

## Run
Python: ~/Projects/.venv-shared/bin/python -B. Outputs: x-spread-editions-cold/ coldrun.py (committed before it runs), COLD.txt, cold.json,
READING.md. Follow COLD-RUN.md. May run beside other cold runs.

Preflight (registering chat, before commit): md5s recorded above; raw/ is mounted. Nothing computed.
