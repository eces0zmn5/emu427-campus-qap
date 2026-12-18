"""QAPLIB benchmark: greedy, greedy + local search, RoTS (10 runs, 1000*n iterations)."""
import sys, os, json, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import numpy as np, qap, rots_fast as rf
from qaplib_io import read_dat, read_sln

INST = ['nug12', 'els19', 'nug20', 'tai20a', 'chr25a', 'nug30', 'kra30a', 'tai30a', 'sko42', 'tai50a']
RUNS, SEEDS = 10, range(2000, 2010)
root = os.path.join(os.path.dirname(__file__), '..')
out = {}
for name in INST:
    A, B = read_dat(f'{root}/data/qaplib/{name}.dat'); bks, _ = read_sln(f'{root}/data/qaplib/{name}.sln')
    n = len(A); iters = 1000 * n
    g = qap.greedy(A.astype(float), B.astype(float)); cg = rf.cost(A, B, g)
    gl, _ = qap.local_search(A.astype(float), B.astype(float), g); cgl = rf.cost(A, B, gl)
    res, times = [], []
    for sd in SEEDS:
        t = time.time(); _, c, _ = rf.rots(A, B, iters, seed=sd); times.append(time.time() - t); res.append(c)
    res = np.array(res); gap = lambda v: 100 * (v - bks) / bks
    out[name] = dict(n=n, bks=bks, iters=iters, greedy=cg, greedy_ls=cgl, rots=res.tolist(),
                     best=int(res.min()), mean=float(res.mean()), std=float(res.std(ddof=1)),
                     gap_greedy=gap(cg), gap_greedy_ls=gap(cgl), gap_best=gap(res.min()), gap_mean=gap(res.mean()),
                     hits=int((res == bks).sum()), time_s=float(np.mean(times)))
    o = out[name]
    print(f"{name:7s} n={n:2d} BKS={bks:>9d} greedy {o['gap_greedy']:5.2f}% G+LS {o['gap_greedy_ls']:5.2f}% "
          f"RoTS best {o['gap_best']:.3f}% mean {o['gap_mean']:.3f}% hits {o['hits']}/10 {o['time_s']:.1f}s", flush=True)
json.dump(out, open(f'{root}/results/qaplib.json', 'w'), indent=1)
