"""Vectorised (NumPy) Robust Tabu Search for the plain QAP.
Same logic as qap.rots (Taillard 1991), but every iteration evaluates the whole swap
neighbourhood with array operations, so QAPLIB instances up to n = 50 run in seconds."""
import numpy as np

def cost(F, D, p):
    return int((F * D[np.ix_(p, p)]).sum())

def all_deltas(F, D, p):
    """Full O(n^3) delta matrix for symmetric F, D with zero diagonal (upper triangle used)."""
    Dp = D[np.ix_(p, p)]                       # Dp[i,k] = d(p_i, p_k)
    # delta(r,s) = 2*sum_k (F[r,k]-F[s,k]) * (Dp[s,k]-Dp[r,k]),  k != r,s
    G = F @ Dp.T                               # G[r,s] = sum_k F[r,k] Dp[s,k]
    g = np.diag(G)
    M = 2 * (G.T + G - g[:, None] - g[None, :])  # includes the k = r, s terms; removed below
    # terms k=r and k=s:  (F[r,r]-F[s,r])(Dp[s,r]-Dp[r,r]) + (F[r,s]-F[s,s])(Dp[s,s]-Dp[r,s])
    Fd, Dd = np.diag(F)[:, None], np.diag(Dp)[:, None]
    tr = (Fd - F.T) * (Dp.T - Dd) + (F - Fd.T) * (Dd.T - Dp)
    return M - 2 * tr

def rots(F, D, iters, seed=0, p0=None, tmin=None, tmax=None, aspir=None, record=False):
    rng = np.random.default_rng(seed); n = len(F)
    tmin = tmin or int(0.9 * n); tmax = tmax or int(np.ceil(1.1 * n)); aspir = aspir or 2 * n * n
    p = p0.copy() if p0 is not None else rng.permutation(n)
    c = cost(F, D, p); best_p, best_c = p.copy(), c
    tabu = -(n * n) * np.ones((n, n), np.int64)
    M = all_deltas(F, D, p)
    tenure = rng.integers(tmin, tmax + 1)
    R, S = np.triu_indices(n, 1)
    trace = [(0, best_c)]
    for it in range(1, iters + 1):
        if it % (2 * n) == 0: tenure = rng.integers(tmin, tmax + 1)
        d = M[R, S]
        t1, t2 = tabu[R, p[S]], tabu[S, p[R]]
        authorized = (t1 < it - tenure) | (t2 < it - tenure)
        aspired = (t1 < it - aspir) | (t2 < it - aspir) | (c + d < best_c)
        if aspired.any():   cand = np.where(aspired, d, np.iinfo(np.int64).max)
        elif authorized.any(): cand = np.where(authorized, d, np.iinfo(np.int64).max)
        else: continue
        m = int(cand.argmin()); r, s = int(R[m]), int(S[m]); dm = int(d[m])
        pr_old, ps_old = p[r], p[s]
        p[r], p[s] = ps_old, pr_old; c += dm
        tabu[r, pr_old] = it; tabu[s, ps_old] = it
        if c < best_c:
            best_c, best_p = c, p.copy()
            if record: trace.append((it, best_c))
        # Taillard's O(n^2) update
        pr, ps = p[r], p[s]
        Fr, Fs = F[r], F[s]
        Dps, Dpr = D[ps][p], D[pr][p]
        a = Fr[:, None] - Fr[None, :] + Fs[None, :] - Fs[:, None]          # (F[r,i]-F[r,j]+F[s,j]-F[s,i])
        b = Dps[:, None] - Dps[None, :] + Dpr[None, :] - Dpr[:, None]      # (D[ps,pi]-D[ps,pj]+D[pr,pj]-D[pr,pi])
        M += 2 * a * b
        # rows/cols touching r or s: recompute exactly
        Dp = D[np.ix_(p, p)]
        for u in (r, s):
            # delta(u,j) for all j
            diff = F[u][None, :] - F                                       # F[u,k]-F[j,k]
            dd = Dp - Dp[u][None, :]                                       # Dp[j,k]-Dp[u,k]
            full = (diff * dd).sum(1)
            # remove k=u and k=j terms
            full -= (F[u, u] - F[:, u]) * (Dp[:, u] - Dp[u, u])
            full -= (F[u, np.arange(n)] - F[np.arange(n), np.arange(n)]) * (Dp[np.arange(n), np.arange(n)] - Dp[u, np.arange(n)])
            row = 2 * full
            M[u, :] = row; M[:, u] = row
    if record: trace.append((iters, best_c))
    return best_p, best_c, trace
