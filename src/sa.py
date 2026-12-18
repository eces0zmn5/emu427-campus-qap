"""Simulated annealing for the QAP (swap neighbourhood, geometric cooling) - comparison baseline."""
import numpy as np

def sa(F, D, moves, seed=0, p0=None, acc0=0.5, tf_ratio=1e-3):
    rng = np.random.default_rng(seed); n = len(F)
    p = p0.copy() if p0 is not None else rng.permutation(n)
    def delta(r, s):
        pr, ps = p[r], p[s]
        d = (F[r] - F[s]) * (D[ps, p] - D[pr, p])
        return 2 * int(d.sum() - d[r] - d[s])
    c = int((F * D[np.ix_(p, p)]).sum()); best_c, best_p = c, p.copy()
    # initial temperature: accept an average uphill move with probability acc0
    up = [d for d in (delta(*rng.choice(n, 2, replace=False)) for _ in range(200)) if d > 0]
    T = (np.mean(up) if up else 1.0) / -np.log(acc0); alpha = tf_ratio ** (1.0 / moves)
    R = rng.integers(0, n, moves); S = rng.integers(0, n - 1, moves); S = S + (S >= R); U = rng.random(moves)
    for k in range(moves):
        r, s = R[k], S[k]; d = delta(r, s)
        if d <= 0 or U[k] < np.exp(-d / T):
            p[r], p[s] = p[s], p[r]; c += d
            if c < best_c: best_c, best_p = c, p.copy()
        T *= alpha
    return best_p, best_c
