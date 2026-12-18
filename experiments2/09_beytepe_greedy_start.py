"""BEYTEPE-20: RoTS from random start vs from the greedy construction (our variant).
Reports final cost and the iteration at which the best layout was first reached (10 runs, 3000 iterations)."""
import numpy as np
from common import save_json, load_beytepe
import rots_lin as R
T, a, D, S = load_beytepe(); n = len(T)
p = -np.ones(n, int); free = set(range(n)); placed = []
u0 = int((T.sum(1) + a).argmax()); l0 = min(free, key=lambda l: D[l].sum())
p[u0] = l0; free.discard(l0); placed.append(u0)
while len(placed) < n:
    u = max((u for u in range(n) if p[u] < 0), key=lambda u: T[u, placed].sum() + a[u])
    l = min(free, key=lambda l: sum(T[u, v] * D[l, p[v]] for v in placed) + a[u] * S[l])
    p[u] = l; free.discard(l); placed.append(u)
out = {}
for key, p0 in [('random_start', None), ('greedy_start', p)]:
    best, first = [], []
    for k in range(10):
        bp, bc, tr = R.rots(T, D, a, S, 3000, seed=k, p0=p0)
        best.append(bc / 1000); first.append(next(i for i, c in tr if abs(c - bc) < 1e-6))
    out[key] = dict(costs=best, iter_to_best=first, mean_iter_to_best=float(np.mean(first)))
    print(key, round(min(best)), round(max(best)), first)
save_json(out, 'beytepe_greedy_start.json')
