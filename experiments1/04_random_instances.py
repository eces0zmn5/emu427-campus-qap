"""Step 4 - random Taillard-style instances RAND-20 and RAND-30 (Section 6.3, Table 9, Figure 1).
Flows and distances uniform integers in [0, 99], generator seed = n. 10 runs per stochastic method (seeds 0-9).
Output: results/random_instances.json, results/convergence_rand30.csv
"""
import csv, os, time
import numpy as np
from common import RESULTS, save_json
import qap as Q

out = {}
for n, iters in ((20, 1500), (30, 10000)):
    F, D = Q.random_instance(n, n)
    rng = np.random.default_rng(0)
    g = Q.greedy(F, D)
    ls = [Q.local_search(F, D, np.random.default_rng(k).permutation(n))[1] for k in range(10)]
    rt, tt = [], []
    for k in range(10):
        t = time.time(); rt.append(Q.rots(F, D, iters, seed=k)[1]); tt.append(time.time() - t)
    out[f"RAND-{n}"] = dict(
        random_mean=float(np.mean([Q.cost(F, D, rng.permutation(n)) for _ in range(1000)])),
        greedy=Q.cost(F, D, g), greedy_ls=Q.local_search(F, D, g)[1],
        local_search=dict(runs=ls, best=min(ls), mean=float(np.mean(ls)), std=float(np.std(ls, ddof=1))),
        rots=dict(runs=rt, best=min(rt), mean=float(np.mean(rt)), std=float(np.std(rt, ddof=1)),
                  runs_at_best=int(sum(abs(x - min(rt)) < 1e-6 for x in rt)),
                  time_per_run_s=float(np.mean(tt)), iterations=iters))
    print(f"RAND-{n}", {k: v for k, v in out[f'RAND-{n}'].items()})

# Figure 1: best-so-far trace of the best of seeds 0-4 on RAND-30, 10,000 iterations
F, D = Q.random_instance(30, 30)
traces = [Q.rots(F, D, 10000, seed=k)[2] for k in range(5)]
best = min(traces, key=lambda tr: tr[-1][1])
with open(os.path.join(RESULTS, "convergence_rand30.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["iteration", "best_cost"]); w.writerows(best)
print("saved results/convergence_rand30.csv")
save_json(out, "random_instances.json")
