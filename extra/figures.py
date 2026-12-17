"""Figures for the preprint. Every value drawn here is read from a file the
analysis scripts already wrote; nothing is recomputed from the rasters.

  Fig. 1  x-spread-fsim-lift-cold/cold.json (1,000-acre row, chance) and
          extra/READINGS.txt (10,000- and 100,000-acre rows)
  Fig. 2  x-spread-reburn-cold/cold.json (by_decile)
  Fig. 3  x-spread-reburn-cold/cold.json (groups)
  Fig. 4  out/editions_points.csv (the first run's sampled points)

Usage:  python figures.py <repository root> <output folder>
"""
import json
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

INK = "#191919"
MUTED = "#666666"
GRID = "#dddddd"
BLUE = "#257de0"     # 2nd edition
ORANGE = "#f47230"   # 3rd edition
BLUES3 = ["#a9cdf5", "#257de0", "#0f3f7a"]  # one hue, light to dark (ordered size classes)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": MUTED,
    "axes.linewidth": 0.6, "axes.labelcolor": INK, "xtick.color": MUTED,
    "ytick.color": MUTED, "text.color": INK, "axes.spines.top": False,
    "axes.spines.right": False, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "pdf.fonttype": 42, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
})


def load(name):
    return json.loads((ROOT / name).read_text().replace("NaN", "null"))


# ---------------------------------------------------------------- Figure 1
lift = load("x-spread-fsim-lift-cold/cold.json")
a = lift["a"]
rows = {"1,000 acres or more": (a["n"], [100 * a[k] for k in ("top1", "top5", "top10", "top25")])}
block = (ROOT / "extra/READINGS.txt").read_text().split("point geometry")[0]
for label, key in (("10,000 acres or more", r">= 10,000 acres"), ("100,000 acres or more", r">= 100,000 acres")):
    m = re.search(key + r"\s+n\s+(\d+)\s+top1\s+(\d+)%\s+top5\s+(\d+)%\s+top10\s+(\d+)%\s+top25\s+(\d+)%", block)
    rows[label] = (int(m.group(1)), [float(m.group(i)) for i in range(2, 6)])
chance = [100 * lift["beside"]["chance_single"][k] for k in ("top1", "top5", "top10", "top25")]

fig, ax = plt.subplots(figsize=(6.3, 2.7))
tiers = ["Top 1%", "Top 5%", "Top 10%", "Top 25%"]
w = 0.24
for i, (label, (n, vals)) in enumerate(rows.items()):
    x = np.arange(4) + (i - 1) * (w + 0.02)
    ax.bar(x, vals, w, color=BLUES3[i], label=f"Fires of {label} (n = {n:,})", zorder=3)
for j, c in enumerate(chance):
    ax.plot([j - 0.42, j + 0.42], [c, c], color=INK, lw=1.3, zorder=4,
            label="Chance (random land cells)" if j == 0 else None)
ax.set_xticks(range(4), [f"{t}\nof land" for t in tiers])
ax.set_ylabel("Share of large-fire origins (%)")
ax.set_ylim(0, 80)
ax.yaxis.grid(True, color=GRID, lw=0.5, zorder=0)
ax.tick_params(axis="x", length=0)
ax.legend(frameon=False, loc="upper left", fontsize=7.5, handlelength=1.4)
fig.savefig(OUT / "fig1_origins.pdf")
plt.close(fig)

# ---------------------------------------------------------------- Figure 2
reb = load("x-spread-reburn-cold/cold.json")
dec = pd.DataFrame(reb["by_decile"]).dropna(subset=["scar_obs"])
fig, axes = plt.subplots(1, 2, figsize=(6.3, 2.9), sharey=True)
panels = (("ctrl", "(a) Comparison land"), ("scar", "(b) Burn scars, 2015–2020"))
for ax, (g, title) in zip(axes, panels):
    x = dec["decile"].to_numpy()
    ax.plot(x, 100 * dec[f"{g}_e2"], color=BLUE, lw=1.6, ls="--", marker="o", ms=4,
            label="Expected, 2nd edition (2014 landscape)", zorder=3)
    ax.plot(x, 100 * dec[f"{g}_e3"], color=ORANGE, lw=1.6, ls="-.", marker="s", ms=4,
            label="Expected, 3rd edition (2020 landscape)", zorder=3)
    ax.plot(x, 100 * dec[f"{g}_obs"], color=INK, lw=1.8, marker="D", ms=4,
            label="Observed, 2021–2025", zorder=4)
    ax.set_title(title, fontsize=8, loc="left", color=INK)
    ax.set_xticks(range(1, 11))
    ax.yaxis.grid(True, color=GRID, lw=0.5, zorder=0)
    ax.set_ylim(0, 15)
axes[0].set_ylabel("Share of land burned in five years (%)")
axes[1].legend(frameon=False, loc="upper left", fontsize=7.2, handlelength=2.6)
fig.subplots_adjust(wspace=0.08)
fig.supxlabel("2nd-edition burn-probability decile, California (10 = highest)", fontsize=8, y=-0.02)
fig.savefig(OUT / "fig2_reburn_deciles.pdf")
plt.close(fig)

# ---------------------------------------------------------------- Figure 3
groups = {g["group"]: g for g in reb["groups"]}
order = [("2019-20", "1–2 years\n(burned 2019–20)"), ("2017-18", "3–4 years\n(burned 2017–18)"),
         ("2015-16", "5–6 years\n(burned 2015–16)")]
fig, ax = plt.subplots(figsize=(4.3, 2.6))
x = np.arange(3)
for ed, color, marker, name, dy in (("ed2", BLUE, "o", "2nd edition", -0.075), ("ed3", ORANGE, "s", "3rd edition", 0.05)):
    y = [groups[k]["rel"][ed] for k, _ in order]
    ax.plot(x, y, color=color, lw=1.6, marker=marker, ms=6, zorder=3)
    for xi, yi in zip(x, y):
        ax.annotate(f"{yi:.2f}", (xi, yi + dy), ha="center", va="bottom" if dy > 0 else "top", fontsize=7.5, color=INK)
    ax.annotate(name, (x[-1] + 0.12, y[-1]), ha="left", va="center", fontsize=8, color=INK)
ax.axhline(1.0, color=INK, lw=0.9, ls=":", zorder=2)
ax.annotate("1.0 = map and record agree", (-0.3, 1.02), fontsize=7.5, color=MUTED, va="bottom")
ax.set_xticks(x, [lab for _, lab in order])
ax.set_xlim(-0.35, 2.75)
ax.set_ylim(0, 1.15)
ax.set_xlabel("Scar age at the start of 2021")
ax.set_ylabel("Relative ratio R (scars vs comparison)")
ax.yaxis.grid(True, color=GRID, lw=0.5, zorder=0)
fig.savefig(OUT / "fig3_scar_age.pdf")
plt.close(fig)

# ---------------------------------------------------------------- Figure 4
pts = pd.read_csv(ROOT / "out/editions_points.csv")
q2, q3 = pts["bp2014"].quantile(0.9), pts["bp2020"].quantile(0.9)
fig, axes = plt.subplots(1, 2, figsize=(6.0, 3.3), sharey=True)
lo, hi = 1e-4, 0.2
for ax, scar, title in zip(axes, (False, True), ("(a) No large fire 2010–2020", "(b) Burned 2010–2020")):
    d = pts[pts["scar"] == scar]
    hb = ax.hexbin(d["bp2014"].clip(lo, hi), d["bp2020"].clip(lo, hi), xscale="log", yscale="log",
                   gridsize=46, extent=(np.log10(lo), np.log10(hi), np.log10(lo), np.log10(hi)),
                   cmap="Blues", mincnt=1, linewidths=0, bins="log", zorder=2)
    ax.plot([lo, hi], [lo, hi], color=MUTED, lw=0.7, zorder=3)
    ax.axvline(q2, color=INK, lw=0.9, ls="--", zorder=3)
    ax.axhline(q3, color=INK, lw=0.9, ls="--", zorder=3)
    keep = ((d["bp2014"] >= q2) & (d["bp2020"] >= q3)).sum() / max((d["bp2014"] >= q2).sum(), 1)
    ax.set_title(f"{title} (n = {len(d):,})\nKept in the top 10%: {100 * keep:.0f}%",
                 fontsize=7.6, loc="left", color=INK, linespacing=1.35)
    box = dict(boxstyle="square,pad=0.15", fc="white", ec="none", alpha=0.85)
    ax.annotate("3rd-edition top 10% above", (1.25e-4, q3 * 1.12), ha="left", va="bottom", fontsize=6.8, color=INK, bbox=box, zorder=5)
    ax.annotate("2nd-edition top 10% to the right", (q2 * 1.13, 1.25e-4), ha="left", va="bottom", fontsize=6.8, color=INK,
                rotation=90, bbox=box, zorder=5)
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_xlabel("Burn probability, 2nd edition")
    ax.set_aspect("equal")
axes[0].set_ylabel("Burn probability, 3rd edition")
fig.subplots_adjust(wspace=0.06)
fig.savefig(OUT / "fig4_editions.pdf")
plt.close(fig)

print("fig1 rows", rows, "chance", [round(c, 1) for c in chance])
print("fig4 thresholds", round(q2, 5), round(q3, 5))
for scar in (False, True):
    d = pts[pts["scar"] == scar]
    print("fig4 first-run keep-share", scar, round(((d.bp2014 >= q2) & (d.bp2020 >= q3)).sum() / (d.bp2014 >= q2).sum(), 3))
