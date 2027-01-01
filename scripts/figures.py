"""Paper figures from results/comparison/ (grayscale-safe; identity is carried by marker shape, not colour alone).

Usage: python figures.py COMPARISON_DIR FIG_DIR

fig1_agreement.pdf  exact date-set agreement (%) per release, by release date; primary vs follow-up releases
fig2_time_to_fix.pdf  duration of each disagreement episode in days; fixed (filled) vs censored (open)
"""
import collections
import csv
import datetime as dt
import sys

from audit_paths import FIGURES, child, results_dir, within

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, MUTED, GRID = "#1a1a1a", "#6b6b6b", "#d9d9d9"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42})

src, out = results_dir(sys.argv[1]), within(sys.argv[2], FIGURES)
out.mkdir(parents=True, exist_ok=True)

per = collections.defaultdict(lambda: [0, 0, None, None])
for p in csv.DictReader(open(child(src, "pairs.csv"), encoding="utf8")):
    s = per[p["version"]]
    s[0] += 1
    s[1] += p["exact"] == "True"
    s[2] = dt.date.fromisoformat(p["release_date_pkt"])
    s[3] = p["analysis"]

fig, ax = plt.subplots(figsize=(6.0, 2.6))
for analysis, marker, face, label in [("primary", "o", INK, "Primary (v0.19-v0.105)"),
                                      ("follow-up", "s", "white", "Follow-up (v0.106-v0.110)")]:
    pts = sorted((s[2], 100 * s[1] / s[0]) for s in per.values() if s[3] == analysis and s[0])
    if pts:
        ax.plot([d for d, _ in pts], [v for _, v in pts], color=MUTED, linewidth=1, zorder=1)
        ax.scatter([d for d, _ in pts], [v for _, v in pts], marker=marker, s=14, facecolor=face, edgecolor=INK,
                   linewidth=0.8, zorder=2, label=label)
ax.set_ylim(0, 100)
ax.set_ylabel("Exact agreement (%)")
ax.set_xlabel("Release date")
ax.grid(axis="y", color=GRID, linewidth=0.6)
ax.legend(frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig(child(out, "fig1_agreement.pdf"), metadata={"CreationDate": None})

eps = [e for e in csv.DictReader(open(child(src, "episodes.csv"), encoding="utf8")) if e["analysis"] == "primary"]
fig, ax = plt.subplots(figsize=(6.0, 2.2))
rows = sorted(eps, key=lambda e: int(e["days"]))
for i, e in enumerate(rows):
    fixed = e["outcome"] == "fixed"
    ax.scatter(int(e["days"]), i, marker="o", s=16, facecolor=INK if fixed else "white", edgecolor=INK, linewidth=0.8)
ax.set_yticks([])
ax.set_xlabel("Observed days from episode start to agreement or last observed release")
ax.scatter([], [], marker="o", facecolor=INK, edgecolor=INK, label="Fixed")
ax.scatter([], [], marker="o", facecolor="white", edgecolor=INK, label="Still open at last release (censored)")
ax.legend(frameon=False, loc="upper left")
ax.grid(axis="x", color=GRID, linewidth=0.6)
fig.tight_layout()
fig.savefig(child(out, "fig2_time_to_fix.pdf"), metadata={"CreationDate": None})
print(f"figures written to {out}")
