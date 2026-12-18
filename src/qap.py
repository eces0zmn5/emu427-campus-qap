"""Campus facility layout as a QAP: instance generator, construction, local search, Robust Tabu Search."""
import itertools, time, json, sys
import numpy as np

# ---------------- Instances ----------------
UNITS = ["Library", "Eng. Faculty", "Science Faculty", "Econ./Admin. Faculty", "Central Cafeteria",
         "Dormitory A", "Dormitory B", "Sports Center", "Rectorate", "Health Center",
         "Lecture Hall Complex", "Student Center", "Research Labs", "Bus/Metro Stop", "Parking"]

def campus_instance(seed=7):
    """15 units, 15 candidate sites. Flows = estimated daily walking trips (hundreds),
    distances = Manhattan walking distance (100 m) between site coordinates."""
    rng = np.random.default_rng(seed)
    n = len(UNITS)
    # candidate sites on an irregular 5x3 grid with jitter (units of 100 m)
    xs, ys = np.meshgrid(np.arange(5) * 3.0, np.arange(3) * 3.0)
    coords = np.c_[xs.ravel(), ys.ravel()] + rng.uniform(-0.8, 0.8, (n, 2))
    D = np.abs(coords[:, None, :] - coords[None, :, :]).sum(-1)
    F = np.zeros((n, n))
    def f(a, b, v):
        i, j = UNITS.index(a), UNITS.index(b); F[i, j] = F[j, i] = v
    hub = ["Library", "Central Cafeteria", "Lecture Hall Complex", "Student Center"]
    fac = ["Eng. Faculty", "Science Faculty", "Econ./Admin. Faculty"]
    for a in fac:
        f(a, "Lecture Hall Complex", 40); f(a, "Library", 25); f(a, "Central Cafeteria", 30)
    f("Eng. Faculty", "Research Labs", 35); f("Science Faculty", "Research Labs", 30)
    for d in ["Dormitory A", "Dormitory B"]:
        f(d, "Central Cafeteria", 35); f(d, "Bus/Metro Stop", 20); f(d, "Sports Center", 15)
        f(d, "Lecture Hall Complex", 25); f(d, "Library", 15); f(d, "Health Center", 4)
    f("Bus/Metro Stop", "Lecture Hall Complex", 30); f("Bus/Metro Stop", "Rectorate", 6)
    for a in fac: f("Bus/Metro Stop", a, 18)
    f("Parking", "Rectorate", 12); f("Parking", "Research Labs", 8); f("Parking", "Health Center", 5)
    f("Student Center", "Central Cafeteria", 20); f("Student Center", "Library", 10)
    f("Rectorate", "Econ./Admin. Faculty", 5); f("Sports Center", "Student Center", 8)
    f("Lecture Hall Complex", "Library", 20); f("Lecture Hall Complex", "Central Cafeteria", 25)
    f("Dormitory A", "Dormitory B", 6)
    return F, D, coords

def random_instance(n, seed):
    """Taillard-a style: uniform integer flows and distances in [0,99]."""
    rng = np.random.default_rng(seed)
    F = rng.integers(0, 100, (n, n)); F = np.triu(F, 1); F = F + F.T
    D = rng.integers(0, 100, (n, n)); D = np.triu(D, 1); D = D + D.T
    return F.astype(float), D.astype(float)

# ---------------- Objective / deltas ----------------
def cost(F, D, p):
    return float((F * D[np.ix_(p, p)]).sum())

def delta_full(F, D, p, r, s):
    """Cost change of swapping p[r], p[s] (symmetric F, D, zero diagonal) in O(n)."""
    pr, ps = p[r], p[s]
    k = np.ones(len(p), bool); k[[r, s]] = False
    return 2.0 * float(((F[r, k] - F[s, k]) * (D[ps, p[k]] - D[pr, p[k]])).sum())

def all_deltas(F, D, p):
    n = len(p); M = np.zeros((n, n))
    for r in range(n):
        for s in range(r + 1, n):
            M[r, s] = delta_full(F, D, p, r, s)
    return M

# ---------------- Heuristics ----------------
def greedy(F, D):
    """Busiest unit to most central site, next unit chosen by flow to placed units, site by incremental cost."""
    n = len(F)
    p = -np.ones(n, int); free = set(range(n)); placed = []
    u0 = int(F.sum(1).argmax()); l0 = int(D.sum(1).argmin())
    p[u0] = l0; free.discard(l0); placed.append(u0)
    while len(placed) < n:
        rest = [u for u in range(n) if p[u] < 0]
        u = max(rest, key=lambda u: F[u, placed].sum())
        best = min(free, key=lambda l: sum(F[u, v] * D[l, p[v]] for v in placed))
        p[u] = best; free.discard(best); placed.append(u)
    return p

def local_search(F, D, p):
    """Best-improvement pairwise interchange until 2-opt local optimum."""
    p = p.copy(); c = cost(F, D, p); n = len(p)
    while True:
        best, mv = 0.0, None
        for r in range(n):
            for s in range(r + 1, n):
                d = delta_full(F, D, p, r, s)
                if d < best - 1e-9: best, mv = d, (r, s)
        if mv is None: return p, c
        r, s = mv; p[r], p[s] = p[s], p[r]; c += best

def rots(F, D, iters, seed=0, p0=None, tmin=None, tmax=None, aspir=None):
    """Taillard's Robust Tabu Search (1991).
    tabu[i, l]: last iteration at which unit i left site l; a move placing i back on l is tabu
    for a random tenure in [0.9n, 1.1n]. Aspiration: improve best; or a unit not moved for
    `aspir` iterations is forced (diversification)."""
    rng = np.random.default_rng(seed); n = len(F)
    tmin = tmin or int(0.9 * n); tmax = tmax or int(np.ceil(1.1 * n)); aspir = aspir or 2 * n * n
    p = p0.copy() if p0 is not None else rng.permutation(n)
    c = cost(F, D, p); best_p, best_c = p.copy(), c
    tabu = -(n * n) * np.ones((n, n), int)
    M = all_deltas(F, D, p)
    tenure = rng.integers(tmin, tmax + 1)
    trace = [(0, best_c)]
    for it in range(1, iters + 1):
        if it % (2 * n) == 0: tenure = rng.integers(tmin, tmax + 1)
        mv, mvd, already = None, np.inf, False
        for r in range(n - 1):
            for s in range(r + 1, n):
                d = M[r, s]
                autorized = (tabu[r, p[s]] < it - tenure) or (tabu[s, p[r]] < it - tenure)
                aspired = (tabu[r, p[s]] < it - aspir) or (tabu[s, p[r]] < it - aspir) or (c + d < best_c - 1e-9)
                if (aspired and not already) or (aspired and already and d < mvd) or (not already and autorized and d < mvd):
                    mv, mvd = (r, s), d
                    if aspired: already = True
        if mv is None: continue
        r, s = mv
        p_old = p.copy()
        p[r], p[s] = p[s], p[r]; c += mvd
        tabu[r, p_old[r]] = it; tabu[s, p_old[s]] = it
        if c < best_c - 1e-9:
            best_c, best_p = c, p.copy(); trace.append((it, best_c))
        # O(n^2) delta update (Taillard): moves disjoint from {r,s} updated in O(1)
        for i in range(n - 1):
            for j in range(i + 1, n):
                if i in (r, s) or j in (r, s):
                    M[i, j] = delta_full(F, D, p, i, j)
                else:
                    pi, pj, pr, ps = p[i], p[j], p[r], p[s]
                    M[i, j] += 2 * (F[r, i] - F[r, j] + F[s, j] - F[s, i]) * \
                               (D[ps, pi] - D[ps, pj] + D[pr, pj] - D[pr, pi])
    trace.append((iters, best_c))
    return best_p, best_c, trace

def brute(F, D):
    n = len(F); best = (np.inf, None)
    for perm in itertools.permutations(range(n)):
        p = np.array(perm); c = cost(F, D, p)
        if c < best[0]: best = (c, p)
    return best
