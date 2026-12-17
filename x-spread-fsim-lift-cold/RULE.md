# x-spread-fsim-lift-cold - RULE: B1830's two headline numbers (the federal map concentrates large-fire starts; it does not separate the fires that took towns) rebuilt from the docstrings alone, blind to the scripts and outputs; NOT run by the registering chat

Dec 15 2026. Opus 5.5 (claude.ai app), registering chat for Liam's yes of 8:27 am ET ("yes" to cold-checking B1830, B1916a and B1918g before a
short note on the federal map goes out under his name). Registration only; a cold chat runs it. Nothing is fetched. The words and bars are
mine [C]. Md5s are of whole files; "read lines a-b only" limits what is read, not what is hashed.

**Why.** B1830 (Nov 17) is "not checked cold" in RESULTS.md, and its two numbers would lead the note: after publication, 22% of
>= 1,000-acre fire origins sit in the map's top 5% of land (n 2,531); in the West 2017-20, fires that destroyed >= 100 structures started at
the same map rank as large fires that destroyed none (medians 88 vs 89; P(catastrophe origin outranks ordinary) 0.47; n 46 vs 1,044).

## The rule for the cold chat
1. Read ONLY: src/analyze.py lines 2-7 (its docstring; md5 36868160341bc9700b6493299893f471) and src/baseline.py lines 2-3 (md5
   e3b9c8b1517f3fabadd990afea7b3f12), and this RULE. Do NOT read the rest of either script, out/RESULTS.txt, out/BASELINE.txt, out/lift.csv,
   out/state_high_share.json, RESULTS.md, or any commit message touching them, until step 3.
2. Build it yourself, single cell at each origin (no 3x3 max), on these inputs only:
   - Map: raw/ed2/CONUS_iBP.tif (md5 3c9efeb619a8d113763531310c03f828). BP < 0 and nodata are not land. Percentile of a value = share of
     CONUS land cells (BP 0 included) with lower BP.
   - (a) raw/wfigs_2020_2025_1000ac.csv (md5 b1f3eb67b992defadcfedbc0293083b0): fires starting 2020-04-01 on, inside lat 24-50, lon -125 to -66.
     Print n and the share of origins in the national top 1 / 5 / 10 / 25% and the median percentile.
   - (b) ~/Projects/whale-mesh/data/raw/wildfire/ics209plus/ics209plus-wildfire.zip (md5 564b028f2c724ab7855f95bbaca74683), member
     ics209plus-wildfire/ics209-plus-wf_incidents_1999to2020.csv: wildfire incidents discovered 2017-2020, final acres >= 1,000, origin =
     largest FPA-FOD point else point of origin, West = origin longitude < -104. Catastrophe = structures destroyed >= 100; ordinary = 0
     destroyed. Print each group's n and median percentile, and P(a random catastrophe origin's percentile > a random ordinary one's), ties
     counted half, with a bootstrap 95% interval (2,000 resamples of each group, seed 0).
   Where the docstrings and this RULE are silent, take the plain reading and write each call in READING.md before step 3. Commit the runner
   alone before it runs; run it.
3. Then open out/BASELINE.txt (lines 9 and 13) and compare.

## The words
- **W-LIFT** ((a) top-5% share): >= 15% (3x chance): CONCENTRATES; 7.5-15%: WEAK; below 7.5%: NONE.
- **W-COIN** ((b) P): interval inside 0.35-0.65 and point 0.40-0.60: COIN FLIP; point above 0.60: SEPARATES; below 0.40: REVERSED;
  otherwise UNCLEAR.
- **W-NUMBER**: (a) within 2 points of 22% and (b) P within 0.03 of 0.47 and both medians within 2 of 88 / 89: AGREES; within 5 points,
  0.06 and 4: CLOSE; otherwise APART (name which).
- NOT READ: all words, if C1 fails.

## Expected [C]
W-LIFT CONCENTRATES, W-COIN COIN FLIP, W-NUMBER AGREES on (a); (b) CLOSE at worst - the structures column and the incident filter
(complexes, duplicate rows) are calls the docstring does not fix.

## Guards
- **C1** - the md5s above at start and close; READING.md states that steps 1-2 were done before step 3 and lists every silent call; n for
  (a) and both n for (b) printed.
- **C2** - git status --porcelain outside every x-spread-*/ folder the same at start and close; nothing written outside the block's folder
  (scratch under /tmp); nothing fetched.

## Beside
- The same (a) at the 3x3 max, and the chance rate under each rule from a random sample of land cells.
- Each silent call against what the first run shows, and what each difference moves.

## Seen by the registering chat
RESULTS.md's B1830 section, out/BASELINE.txt and out/RESULTS.txt's structure lines. Beyond the numbers above, none of it is in this RULE.

## Run
Python: ~/Projects/.venv-shared/bin/python -B. Outputs: x-spread-fsim-lift-cold/ coldrun.py (committed before it runs), COLD.txt, cold.json,
READING.md. Follow COLD-RUN.md. May run beside other cold runs.

Preflight (registering chat, before commit): md5s recorded above; the ICS-209-PLUS zip opens and lists the incidents member; raw/ is
mounted. Nothing computed.
