"""Figures for the final report: QAPLIB mean gaps by method, and RoTS budget sensitivity."""
import os, json
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
root = os.path.join(os.path.dirname(__file__), '..'); fig_dir = f'{root}/results/figures'
BLUE, ORANGE, AQUA, INK, MUTED, GRID = '#257de0', '#f47230', '#00b894', '#1f1f1f', '#6b6b6b', '#e6e6e6'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.edgecolor': MUTED, 'axes.labelcolor': INK,
                     'xtick.color': MUTED, 'ytick.color': INK, 'axes.spines.top': False, 'axes.spines.right': False})
R = json.load(open(f'{root}/results/qaplib_final.json'))
names = [k for k in R if k != 'chr25a']
gap = lambda k, m: 100 * (np.mean(R[k][m]) - R[k]['bks']) / R[k]['bks']
meth = [('rots_rand', 'RoTS, random start', BLUE), ('rots_greedy', 'RoTS, greedy start (ours)', ORANGE), ('sa', 'Simulated annealing (same time)', AQUA)]
fig, ax = plt.subplots(figsize=(7.2, 4.6)); y = np.arange(len(names)); h = 0.26
for j, (m, lab, c) in enumerate(meth):
    ax.barh(y + (j - 1) * h, [gap(k, m) for k in names], height=h - 0.03, color=c, label=lab, edgecolor='white', linewidth=1)
ax.set_yticks(y, [f"{k} (n={R[k]['n']})" for k in names]); ax.invert_yaxis()
ax.set_xlabel('Mean gap to best-known solution (%), 10 runs'); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.legend(frameon=False, loc='lower right'); fig.tight_layout(); fig.savefig(f'{fig_dir}/qaplib_gaps.png', dpi=200)
T = json.load(open(f'{root}/results/tuning.json'))['budget']
fig, ax = plt.subplots(figsize=(6.4, 3.6)); B = [250, 500, 1000, 2000, 5000]
for inst, c in [('tai30a', BLUE), ('tai50a', ORANGE)]:
    v = [T[f'{inst}|{b}'] for b in B]; ax.plot(B, v, color=c, lw=2, marker='o', ms=7, mec='white', mew=2)
    ax.annotate(inst, (B[-1], v[-1]), xytext=(8, 0), textcoords='offset points', va='center', color=INK)
ax.set_xscale('log'); ax.set_xticks(B, [f'{b}n' for b in B]); ax.minorticks_off()
ax.set_xlabel('Iteration budget'); ax.set_ylabel('Mean gap to BKS (%)'); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.set_xlim(200, 9000); ax.set_ylim(0, 1.9); fig.tight_layout(); fig.savefig(f'{fig_dir}/budget.png', dpi=200)
print('ok')
