"""Parameter tuning of RoTS on a tuning subset (5 runs each, seeds 3000-3004, 1000*n iterations).
Grid: tabu tenure range x aspiration threshold. Then iteration budget sensitivity."""
import sys, os, json, itertools
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import numpy as np, rots_fast as rf
from qaplib_io import read_dat, read_sln
root = os.path.join(os.path.dirname(__file__), '..')
TUNE = ['tai20a', 'chr25a', 'kra30a', 'tai30a']
TEN = {'0.5n-0.7n': (0.5, 0.7), '0.9n-1.1n': (0.9, 1.1), '1.5n-2.0n': (1.5, 2.0)}
ASP = {'n^2': 1, '2n^2': 2, '5n^2': 5}
out = {'grid': {}, 'budget': {}}
data = {k: (read_dat(f'{root}/data/qaplib/{k}.dat'), read_sln(f'{root}/data/qaplib/{k}.sln')[0]) for k in TUNE}
for (tk, (lo, hi)), (ak, af) in itertools.product(TEN.items(), ASP.items()):
    gaps = {}
    for k, ((A, B), bks) in data.items():
        n = len(A)
        r = [rf.rots(A, B, 1000 * n, seed=s, tmin=max(1, int(lo * n)), tmax=int(np.ceil(hi * n)), aspir=af * n * n)[1]
             for s in range(3000, 3005)]
        gaps[k] = 100 * (np.mean(r) - bks) / bks
    gaps['avg'] = float(np.mean(list(gaps.values())))
    out['grid'][f'{tk}|{ak}'] = gaps
    print(tk, ak, {k: round(v, 3) for k, v in gaps.items()}, flush=True)
for k in ['tai30a', 'tai50a']:
    A, B = read_dat(f'{root}/data/qaplib/{k}.dat'); bks = read_sln(f'{root}/data/qaplib/{k}.sln')[0]; n = len(A)
    for m in [250, 500, 1000, 2000, 5000]:
        r = [rf.rots(A, B, m * n, seed=s)[1] for s in range(3000, 3005)]
        out['budget'][f'{k}|{m}'] = float(100 * (np.mean(r) - bks) / bks)
        print(k, m, round(out['budget'][f'{k}|{m}'], 3), flush=True)
json.dump(out, open(f'{root}/results/tuning.json', 'w'), indent=1)
