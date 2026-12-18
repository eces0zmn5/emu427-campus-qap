"""Step 5 - figures for the report (Figure 1 convergence, Figure 2 Gantt chart).
Output: report/conv.pdf, report/gantt.pdf
"""
import csv, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import RESULTS, REPORT
import json

plt.rcParams.update({"font.family": "serif", "font.size": 9})

# Figure 1
with open(os.path.join(RESULTS, "convergence_rand30.csv")) as f:
    rows = [(int(r[0]), float(r[1])) for r in list(csv.reader(f))[1:]]
ls_best = json.load(open(os.path.join(RESULTS, "random_instances.json")))["RAND-30"]["local_search"]["best"]
x = [r[0] for r in rows]; y = [r[1] / 1e6 for r in rows]
fig, ax = plt.subplots(figsize=(6, 2.4))
ax.step(x, y, where="post", color="#1f5fa8", lw=1.6); ax.plot(x[1:], y[1:], "o", color="#1f5fa8", ms=3)
ax.axhline(ls_best / 1e6, ls="--", color="grey", lw=1)
ax.text(x[-1], ls_best / 1e6, f"best local-search run: {ls_best:,.0f}", ha="right", va="bottom", fontsize=8, color="dimgray")
ax.set_xlabel("RoTS iteration"); ax.set_ylabel("Best cost (millions)"); ax.set_xlim(0, x[-1] * 1.02)
ax.set_ylim(min(y) - 0.005, min(y[0], 1.84)); ax.grid(alpha=.3); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(REPORT, "conv.pdf"))

# Figure 2
tasks = [("Problem definition (topic approved)", 5, 6), ("Literature review", 5, 7),
         ("Mathematical model & campus instance", 6, 8), ("Algorithm design (RoTS)", 6, 7),
         ("Implementation & validation", 7, 9), ("Progress report", 8, 9), ("Validate campus data", 10, 11),
         ("QAPLIB tests & parameter tuning", 10, 12), ("Own contribution & SA comparison", 11, 12),
         ("Final report (due W13)", 11, 13), ("Oral presentation", 13, 14)]
fig, ax = plt.subplots(figsize=(6.8, 3.2))
for i, (t, s, e) in enumerate(tasks):
    done = e <= 9
    ax.barh(i, e - s + 1, left=s - 0.5, height=0.6, color="#bdbdbd" if done else "#9ec1ea",
            edgecolor="#7a7a7a" if done else "#1f5fa8")
ax.set_yticks(range(len(tasks))); ax.set_yticklabels([t[0] for t in tasks]); ax.set_ylim(len(tasks) - 0.4, -1.6)
ax.set_xticks(range(5, 15)); ax.set_xticklabels([f"W{w}" for w in range(5, 15)]); ax.set_xlim(4.5, 14.5)
ax.axvline(9.5, ls="--", color="k", lw=1); ax.text(9.4, -1.0, "progress report due (27 Nov)", fontsize=7.5, ha="right", va="center")
ax.grid(axis="x", alpha=.3); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(REPORT, "gantt.pdf"))
print("saved report/conv.pdf, report/gantt.pdf")
