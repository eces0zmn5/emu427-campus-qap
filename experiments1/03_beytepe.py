"""Step 3 - BEYTEPE-20 experiments (Section 6.2, Tables 7 and 8, Appendix A).
Methods: random layouts, current layout, greedy (Algorithm 1), local search (Algorithm 2), RoTS (Algorithm 3),
and RoTS with hospital, stadium and both dormitories fixed. 10 runs per stochastic method (seeds 0-9).
Output: results/beytepe.json
"""
import time
import numpy as np
from common import save_json, load_beytepe
import model as M, rots_lin as R

T, a, D, S = load_beytepe(); n = len(T); NAMES = M.NAMES
F = T / 2
km = lambda z: z / 1000.0  # trip-metres -> trip-km
parts = lambda p: (km(0.5 * float((T * D[np.ix_(p, p)]).sum())), km(float((a * S[p]).sum())))
total_trips = T.sum() / 2 + a.sum()
out = {"units": NAMES}

def layout_row(p):
    q, l = parts(p)
    return dict(between_units=q, bus_access=l, total=q + l, avg_walk_per_trip_m=(q + l) * 1000 / total_trips)

cur = np.arange(n); out["current"] = layout_row(cur)
rng = np.random.default_rng(0)
out["random_mean"] = km(np.mean([R.cost(T, D, a, S, rng.permutation(n)) for _ in range(1000)]))

# Greedy construction (Algorithm 1) with the bus-stop term
p = -np.ones(n, int); free = set(range(n)); placed = []
u0 = int((T.sum(1) + a).argmax()); l0 = min(free, key=lambda l: D[l].sum())
p[u0] = l0; free.discard(l0); placed.append(u0)
while len(placed) < n:
    u = max((u for u in range(n) if p[u] < 0), key=lambda u: T[u, placed].sum() + a[u])
    l = min(free, key=lambda l: sum(T[u, v] * D[l, p[v]] for v in placed) + a[u] * S[l])
    p[u] = l; free.discard(l); placed.append(u)
out["greedy"] = km(R.cost(T, D, a, S, p))
out["greedy_ls"] = km(R.local_search(T, D, a, S, p)[1])
out["current_ls"] = km(R.local_search(T, D, a, S, cur)[1])
ls = [km(R.local_search(T, D, a, S, np.random.default_rng(k).permutation(n))[1]) for k in range(10)]
out["local_search"] = dict(runs=ls, best=min(ls), mean=float(np.mean(ls)), std=float(np.std(ls, ddof=1)))

def rots_runs(fixed=(), iters=3000):
    vals, times, best = [], [], None
    for k in range(10):
        t = time.time(); bp, bc, tr = R.rots(T, D, a, S, iters, seed=k, fixed=fixed); times.append(time.time() - t)
        vals.append(km(bc))
        if best is None or bc < best[1]: best = (bp, bc)
    return dict(runs=vals, best=min(vals), mean=float(np.mean(vals)), std=float(np.std(vals, ddof=1)),
                runs_at_best=int(sum(abs(v - min(vals)) < 1e-6 for v in vals)), time_per_run_s=float(np.mean(times)),
                iterations=iters, layout={NAMES[i]: NAMES[best[0][i]] for i in range(n)},
                **layout_row(best[0]))

out["rots"] = rots_runs()
fixed = [NAMES.index(x) for x in ["Beytepe Hastanesi", "Stadyum", "Parlar Yurdu", "Atatepe Yurdu"]]
out["rots_fixed"] = rots_runs(fixed=fixed); out["rots_fixed"]["fixed_units"] = [NAMES[i] for i in fixed]
out["rots_long_20000"] = km(R.rots(T, D, a, S, 20000, seed=123)[1])
for k in ("current", "random_mean", "greedy", "greedy_ls", "current_ls", "rots_long_20000"): print(k, out[k])
for k in ("local_search", "rots", "rots_fixed"):
    print(k, {x: out[k][x] for x in out[k] if x not in ("runs", "layout")})
save_json(out, "beytepe.json")
