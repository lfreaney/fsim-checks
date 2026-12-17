# Does the national wildfire burn-probability map anticipate the large fires that follow it?

Code, inputs and outputs for the preprint "Does the national wildfire burn-probability map anticipate the large fires that follow it? Three tests of the Forest Service's FSim map against fires of 2017–2025" (Liam Freaney, December 2026). An earlier short note, "Three checks of the federal wildfire burn-probability map", used the same code and numbers.

The map is the USDA Forest Service's FSim national burn probability at 270 m (2nd and 3rd editions), the layer under Wildfire Risk to Communities. The paper asks whether a cell's rating anticipates the large fires that follow, in three tests:

1. **Where big fires start, and which ones take towns.** Large-fire origins (NIFC WFIGS, Apr 2020–2025) against the 2nd edition; and, in the West 2017–2020, fires that destroyed 100+ structures against large fires that destroyed none (ICS-209-PLUS).
2. **Burn scars.** California land burned 2015–2020: how often it re-burned 2021–2025, against comparable unburned land, and what each edition expected.
3. **Editions.** On California land with no fire perimeter 2010–2020, how much of the 2nd edition's top 10% stays in the 3rd edition's top 10%.

## Layout

| Folder | What it is |
|---|---|
| `original/` | The first runs (November 2026): `b1830_lift.py`, `b1916a_reburn.py`, `b1918g_editions.py` |
| `out/` | Their outputs: `lift.csv`, `ten_fires.csv`, `REBURN.txt`, `reburn.csv`, `EDITIONS.txt`, `editions_points.csv` |
| `x-spread-fsim-lift-cold/`, `x-spread-reburn-cold/`, `x-spread-editions-cold/` | The independent rebuilds (15 December 2026). Each has `RULE.md` (the method and the agreement rules, written before the run), `coldrun.py` (written from `RULE.md` alone, without the original code or outputs), `COLD.txt` / `cold.json` (its results) and `READING.md` (the comparison with the originals, made after). All three agree. |
| `extra/` | `figures.py`, which draws the paper's four figures from the outputs above (`python extra/figures.py . <folder>`); and `readings.py` with its output `READINGS.txt`: the numbers the rebuilds do not print (the 10,000- and 100,000-acre rows, the second WFIGS coordinate, the burnable-land and West lift, single-fire readings, the 2021 share of re-burn area) |
| `raw/` | The small inputs, as fetched: WFIGS large-fire points, California perimeters, the California outline |

## How the numbers were checked

Each finding was first computed in November 2026. On 15 December 2026 a separate run rebuilt it from a written description only (`RULE.md`), without seeing the original code or results, and compared its numbers with the originals only after writing its own. The rules for agreement were fixed before each run. The provenance lines at the top of each `RULE.md` and `READING.md` record which session wrote them.

## AI use

The analysis code and the rebuilds were written with Claude (Anthropic), an AI model, under the author's direction; the questions, the framing and the decisions are the author's. Every number in the note is printed by a script in this repository.

## Inputs

See `DATA.md` for every input, its source and its md5. The two FSim rasters (124 MB and 153 MB) and the ICS-209-PLUS archive are not included; download them from the sources listed and place them as `DATA.md` shows.

## Running

Python 3.11+ with numpy, pandas, rasterio, shapely, pyproj. The scripts expect a `raw/` folder beside them laid out as in `DATA.md` (paths inside the scripts are relative to the repository root, except the ICS-209-PLUS zip in `original/b1830_lift.py`, whose path is set near the top of the file).

## License

Code: MIT (see `LICENSE`). Outputs and text: CC BY 4.0. Input data remain under their publishers' terms.
