"""Step 2 - correctness checks (Section 5, 'Verification'; Section 6.1, Table 6).
  * O(n) swap delta vs. full recomputation (plain QAP and campus objective with bus-stop term)
  * RoTS vs. complete enumeration on three random n = 9 instances
  * 4-unit illustrative example: best-improvement swaps and enumeration
Output: results/validation.json
"""
import itertools, time
import numpy as np
from common import save_json, load_beytepe
import qap as Q, rots_lin as R

out = {}
# delta checks
rng = np.random.default_rng(1)
F, D = Q.random_instance(15, 7)
for _ in range(200):
    p = rng.permutation(15); r, s = sorted(rng.choice(15, 2, replace=False))
    q = p.copy(); q[r], q[s] = q[s], q[r]
    assert abs(Q.cost(F, D, q) - Q.cost(F, D, p) - Q.delta_full(F, D, p, r, s)) < 1e-6
T, a, Db, S = load_beytepe()
for _ in range(200):
    p = rng.permutation(20); r, s = sorted(rng.choice(20, 2, replace=False))
    q = p.copy(); q[r], q[s] = q[s], q[r]
    d = R.dq(T / 2, Db, p, r, s) + R.lin_deltas(a, S, p)[r, s]
    assert abs(R.cost(T, Db, a, S, q) - R.cost(T, Db, a, S, p) - d) < 1e-4
out["delta_checks"] = "200 + 200 random swaps: exact match"

# enumeration vs RoTS, n = 9
checks = []
for seed in range(3):
    Fs, Ds = Q.random_instance(9, 100 + seed)
    t = time.time(); opt, _ = Q.brute(Fs, Ds); tb = time.time() - t
    _, cr, _ = Q.rots(Fs, Ds, 300, seed=seed)
    checks.append(dict(instance=f"rand9-seed{100+seed}", optimum=opt, rots=cr, enumeration_s=round(tb, 1)))
out["enumeration_n9"] = checks

# illustrative example (Table 2 / Table 6)
names = ["Library", "Cafeteria", "Dormitory", "Lecture Hall"]
Ft = np.array([[0, 1, 2, 4], [1, 0, 6, 5], [2, 6, 0, 3], [4, 5, 3, 0]], float)
pos = np.arange(4); Dt = np.abs(pos[:, None] - pos[None, :]).astype(float)
pair = lambda p: Q.cost(Ft, Dt, np.array(p)) / 2
allc = sorted(pair(p) for p in itertools.permutations(range(4)))
p = np.arange(4); steps = [("start", [names[i] for i in np.argsort(p)], pair(p))]
while True:
    best, mv = 0, None
    for r in range(4):
        for s in range(r + 1, 4):
            d = Q.delta_full(Ft, Dt, p, r, s)
            if d < best: best, mv = d, (r, s)
    if mv is None: break
    r, s = mv; p[r], p[s] = p[s], p[r]
    steps.append((f"{names[r]} <-> {names[s]}", [names[i] for i in np.argsort(p)], pair(p)))
out["toy_example"] = dict(steps=steps, optimum_pair_sum=allc[0], worst_pair_sum=allc[-1],
                          rots_pair_sum=Q.rots(Ft, Dt, 50, seed=0)[1] / 2)
for k, v in out.items(): print(k, v)
save_json(out, "validation.json")
