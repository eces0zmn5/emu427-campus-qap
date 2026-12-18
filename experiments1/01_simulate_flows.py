"""Step 1 - Monte Carlo flow simulation for BEYTEPE-20 (Section 2.5).
Same logic as the Excel workbook: 20,000 people, one simulated day per replication, 30 replications (seeds 1000-1029).
Output: data/beytepe_flows_30day_mean.csv, data/beytepe_bus_trips_30day_mean.csv,
        data/beytepe_flows_ci95_halfwidth.csv, data/beytepe_units.csv, results/simulation_summary.json
"""
import csv, os
import numpy as np
from common import DATA, save_json, save_matrix_csv
import model as M

REPS = 30
Ts, As = [], []
for k in range(REPS):
    T, a = M.simulate_day(np.random.default_rng(1000 + k)); Ts.append(T); As.append(a)
Ts, As = np.array(Ts), np.array(As)
Tm, Am = Ts.mean(0), As.mean(0)
hw = 1.96 * Ts.std(0, ddof=1) / np.sqrt(REPS)

save_matrix_csv(Tm, M.NAMES, "beytepe_flows_30day_mean.csv")
save_matrix_csv(hw, M.NAMES, "beytepe_flows_ci95_halfwidth.csv")
with open(os.path.join(DATA, "beytepe_bus_trips_30day_mean.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["unit", "bus_trips_per_day"])
    for nm, v in zip(M.NAMES, Am): w.writerow([nm, f"{v:.1f}"])
D, S = M.distances()
with open(os.path.join(DATA, "beytepe_units.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["site_no", "unit", "current_stop", "x_m", "y_m", "walk_to_nearest_stop_m"])
    for i, (nm, st, x, y) in enumerate(M.UNITS): w.writerow([i + 1, nm, st, x, y, f"{S[i]:.0f}"])
    for nm, (x, y) in M.STOPS.items(): w.writerow(["", nm, "", x, y, ""])

iu = np.triu_indices(len(M.NAMES), 1); big = Tm[iu] > 200
top = np.argsort(-Tm[iu])[:5]
summary = dict(replications=REPS,
               trips_between_units_per_day=float(Tm.sum() / 2), bus_trips_per_day=float(Am.sum()),
               max_rel_ci_halfwidth_pairs_over_200=float((hw[iu][big] / Tm[iu][big]).max()),
               unit_totals={nm: float(v) for nm, v in zip(M.NAMES, Tm.sum(1))},
               top_pairs=[(M.NAMES[iu[0][t]], M.NAMES[iu[1][t]], float(Tm[iu][t])) for t in top],
               max_walk_to_stop_m=float(S.max()))
print(summary)
save_json(summary, "simulation_summary.json")
