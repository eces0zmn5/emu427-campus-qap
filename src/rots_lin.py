"""Robust Tabu Search for QAP with a linear (bus-stop access) term:
z(p) = sum_{i<k} T_ik d_{p(i)p(k)} + sum_i a_i s_{p(i)}
Optional `fixed` units never move (models buildings that cannot be relocated)."""
import numpy as np

def cost(T, D, a, S, p):
    return 0.5 * float((T * D[np.ix_(p, p)]).sum()) + float((a * S[p]).sum())

def dq(F, D, p, r, s):
    """quadratic swap delta, F = T/2 symmetric zero diagonal"""
    pr, ps = p[r], p[s]
    k = np.ones(len(p), bool); k[[r, s]] = False
    return 2.0 * float(((F[r, k] - F[s, k]) * (D[ps, p[k]] - D[pr, p[k]])).sum())

def lin_deltas(a, S, p):
    Sp = S[p]
    return (a[:, None] - a[None, :]) * (Sp[None, :] - Sp[:, None])  # [r,s]: a_r(S_ps - S_pr) + a_s(S_pr - S_ps)

def local_search(T, D, a, S, p, fixed=()):
    F = T / 2; p = p.copy(); n = len(p); free = [i for i in range(n) if i not in fixed]
    while True:
        L = lin_deltas(a, S, p); best, mv = -1e-9, None
        for x in range(len(free)):
            for y in range(x + 1, len(free)):
                r, s = free[x], free[y]; d = dq(F, D, p, r, s) + L[r, s]
                if d < best: best, mv = d, (r, s)
        if mv is None: return p, cost(T, D, a, S, p)
        r, s = mv; p[r], p[s] = p[s], p[r]

def rots(T, D, a, S, iters, seed=0, p0=None, fixed=()):
    F = T / 2; rng = np.random.default_rng(seed); n = len(F)
    free = np.ones(n, bool); free[list(fixed)] = False
    tmin, tmax, aspir = int(0.9 * n), int(np.ceil(1.1 * n)), 2 * n * n
    if p0 is None:
        p = np.arange(n); fr = np.where(free)[0]; p[fr] = p[rng.permutation(fr)]
    else:
        p = p0.copy()
    c = cost(T, D, a, S, p); best_p, best_c = p.copy(), c
    tabu = -(n * n) * np.ones((n, n), int)
    M = np.zeros((n, n))
    for r in range(n):
        for s in range(r + 1, n): M[r, s] = dq(F, D, p, r, s)
    tenure = rng.integers(tmin, tmax + 1); trace = [(0, c)]
    pairs = [(r, s) for r in range(n - 1) for s in range(r + 1, n) if free[r] and free[s]]
    for it in range(1, iters + 1):
        if it % (2 * n) == 0: tenure = rng.integers(tmin, tmax + 1)
        L = lin_deltas(a, S, p)
        mv, mvd, already = None, np.inf, False
        for r, s in pairs:
            d = M[r, s] + L[r, s]
            allowed = tabu[r, p[s]] < it - tenure or tabu[s, p[r]] < it - tenure
            aspired = tabu[r, p[s]] < it - aspir or tabu[s, p[r]] < it - aspir or c + d < best_c - 1e-9
            if (aspired and (not already or d < mvd)) or (not already and allowed and d < mvd):
                mv, mvd = (r, s), d
                if aspired: already = True
        r, s = mv; old = p.copy()
        p[r], p[s] = p[s], p[r]; c += mvd
        tabu[r, old[r]] = it; tabu[s, old[s]] = it
        if c < best_c - 1e-9: best_c, best_p = c, p.copy(); trace.append((it, best_c))
        for i in range(n - 1):
            for j in range(i + 1, n):
                if i in (r, s) or j in (r, s):
                    M[i, j] = dq(F, D, p, i, j)
                else:
                    pi, pj, pr, ps = p[i], p[j], p[r], p[s]
                    M[i, j] += 2 * (F[r, i] - F[r, j] + F[s, j] - F[s, i]) * (D[ps, pi] - D[ps, pj] + D[pr, pj] - D[pr, pi])
    trace.append((iters, best_c))
    return best_p, best_c, trace
