# x-spread-reburn-cold - RULE: B1916a (burned land re-burns far less than the federal map says; the regraded edition gets half of it back) rebuilt from its docstring alone, blind to its script and output; NOT run by the registering chat

Dec 15 2026. Opus 5.5 (claude.ai app), registering chat for Liam's yes of 8:27 am ET (cold-check before a short note on the federal map).
Registration only; a cold chat runs it. Nothing is fetched. The words and bars are mine [C]. Md5s are of whole files.

**Why.** Liam, Nov 18: a score that still rates burned-out land high "is not true". B1916a found California's 2015-2020 scars re-burned
2021-2025 at 2.1% against 8.6% for matched unburned land; relative to matched land, ed2 implied 1.0x and the scars burned at 0.27x of it;
ed3 (the regrade) 0.59x. It is "not checked cold", and it would be the note's second finding.

## The rule for the cold chat
1. Read ONLY: src/reburn.py lines 2-12 (its docstring; md5 f76ef745ee0c2c48dc8cf45ac7d99f31), src/memory.py lines 2-20 (its docstring; md5
   8ff4d86663065e80e801f638e9f8abfb), and this RULE. Do NOT read the rest of either script, src/memory_alt.py, src/scarcorr.py,
   out/REBURN.txt, out/reburn.csv, out/MEMORY.txt, out/memory.csv, out/SCARCORR.txt, _dup_b1916_opus/, RESULTS.md, or any commit message
   touching them, until step 3.
2. Build what reburn.py's docstring describes. You may import memory.py (importing does not run its main) and use its tif(), RAW and
   CELL_AC - never edit it. Inputs: raw/ed2/CONUS_iBP.tif (md5 3c9efeb619a8d113763531310c03f828), raw/ed3/CONUS_BP.tif (md5
   99d587eaff4ba48760f98bbc33229428), raw/perims_ca_2010_2025.geojson (md5 9e53670b6b860d1ade75480f557f581b),
   raw/perims_ca_wfigs_2020_2025.geojson (md5 a3ef66cedf52bf7b33a7b84239fbc408), raw/ca_state.geojson (md5
   3f5bb80d697d9a712599ade3c3f815fd). Print, for all 2015-2020 scars and for the age groups 2019-20, 2017-18, 2015-16: acres, observed
   re-burn share, matched-control observed share, and 'rel' for each edition = (scar O/E) / (control O/E).
   Where the docstrings are silent, take the plain reading and write each call in READING.md before step 3. Commit the runner alone before
   it runs; run it.
3. Then open out/REBURN.txt and compare.

## The words
- **W-SCARS** (all scars, rel ed2): below 0.5: BURNS LESS; 0.5-0.8: SOMEWHAT LESS; 0.8 and above: AS THE MAP SAYS.
- **W-REGRADE** (all scars, rel ed3): above rel ed2 and below 0.8: SHORT; 0.8-1.2: CAUGHT UP; at or below rel ed2: NO REGRADE; above 1.2:
  OVERSHOT.
- **W-AGE**: rel ed2 rises from the 2019-20 group to the 2015-16 group: FADES; otherwise DOES NOT FADE.
- **W-NUMBER**: observed 2.1% / 8.6% within 0.5 points each and rel 0.27 / 0.59 within 0.05 / 0.08: AGREES; within 1.0 points and 0.10 /
  0.15: CLOSE; otherwise APART (name which).
- NOT READ: all words, if C1 fails.
No interval: cells are spatially correlated and no block bootstrap is fixed here [C]; say so in READING.md.

## Expected [C]
W-SCARS BURNS LESS, W-REGRADE SHORT, W-AGE FADES, W-NUMBER CLOSE - the control match ("matched on the same ed2 decile") can be done as
reweighting or as sampling, and the docstring does not say which.

## Guards
- **C1** - the md5s above at start and close; READING.md states that steps 1-2 were done before step 3 and lists every silent call.
- **C2** - git status --porcelain outside every x-spread-*/ folder the same at start and close; nothing written outside the block's folder
  (scratch under /tmp); nothing fetched.

## Beside
- The by-decile table (ed2 CA decile: scar and control observed, each edition's expected).
- Each silent call against what the first run shows, and what each difference moves.

## Seen by the registering chat
RESULTS.md's B1916a section and out/REBURN.txt's head. Beyond the numbers above, none of it is in this RULE.

## Run
Python: ~/Projects/.venv-shared/bin/python -B. Outputs: x-spread-reburn-cold/ coldrun.py (committed before it runs), COLD.txt, cold.json,
READING.md. Follow COLD-RUN.md. May run beside other cold runs.

Preflight (registering chat, before commit): md5s recorded above; raw/ is mounted. Nothing computed.
