"""Final QAPLIB comparison with tuned parameters (tenure 0.9n-1.1n, aspiration 5n^2, 1000*n iterations):
 RoTS from a random start, RoTS from the greedy construction (our variant), and SA with the same CPU time.
 10 runs per method, seeds 2000-2009."""
import sys, os, json, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import numpy as np, qap, rots_fast as rf
from sa import sa
from qaplib_io import read_dat, read_sln
root = os.path.join(os.path.dirname(__file__), '..')
INST = ['nug12', 'els19', 'nug20', 'tai20a', 'chr25a', 'nug30', 'kra30a', 'tai30a', 'sko42', 'tai50a']
SEEDS = range(2000, 2010); ASP = 5
out = {}
for name in INST:
    A, B = read_dat(f'{root}/data/qaplib/{name}.dat'); bks = read_sln(f'{root}/data/qaplib/{name}.sln')[0]
    n = len(A); it = 1000 * n
    g = qap.greedy(A.astype(float), B.astype(float))
    row = {'n': n, 'bks': bks, 'iters': it}
    for key, p0 in [('rots_rand', None), ('rots_greedy', g)]:
        cs, ts = [], []
        for s in SEEDS:
            t = time.time(); cs.append(rf.rots(A, B, it, seed=s, p0=p0, aspir=ASP * n * n)[1]); ts.append(time.time() - t)
        row[key] = cs; row[key + '_time'] = float(np.mean(ts))
    t = time.time(); sa(A, B, 20000, seed=0); per = (time.time() - t) / 20000
    moves = int(row['rots_rand_time'] / per); cs = []
    for s in SEEDS: cs.append(sa(A, B, moves, seed=s)[1])
    row['sa'] = cs; row['sa_moves'] = moves
    out[name] = row
    f = lambda k: f"{100*(np.mean(row[k])-bks)/bks:6.3f}%/{sum(c==bks for c in row[k])}"
    print(f"{name:7s} rand {f('rots_rand')} greedy {f('rots_greedy')} SA {f('sa')} t={row['rots_rand_time']:.1f}s", flush=True)
    json.dump(out, open(f'{root}/results/qaplib_final.json', 'w'), indent=1)
