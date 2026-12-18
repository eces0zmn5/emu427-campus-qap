"""Beytepe campus QAP instance: units, sites, stops, simulation inputs, Monte Carlo flow simulation (same logic as the Excel workbook)."""
import numpy as np

# Coordinates read from the Beytepe campus map (pixel positions on the 615 x 796 map image).
# Scale: 1.8 m per pixel, chosen so the farthest walk from a unit to its own stop is ~690 m.
M_PER_PX = 1.8
DETOUR = 1.2  # walking-path factor applied to straight-line distance
_STOPS_PX = {"Durak 1": (215, 310), "Durak 2": (215, 490), "Durak 3": (215, 660)}  # stops on the central N-S road
_UNITS_PX = [
    ("Kütüphane", 1, 252, 330), ("Yemekhane", 1, 205, 330), ("Stadyum", 1, 165, 272),
    ("Parlar Yurdu", 1, 150, 380), ("Edebiyat Fakültesi", 1, 370, 215), ("Yıldız Amfi", 1, 322, 382),
    ("Biyoloji", 1, 300, 281), ("Matematik", 1, 390, 362), ("İstatistik", 1, 365, 410),
    ("Beytepe Hastanesi", 2, 227, 497), ("BAM (Beytepe AVM)", 2, 290, 500), ("Atatepe Yurdu", 2, 140, 525),
    ("Marketler", 2, 268, 516), ("Yeşil Vadi", 2, 520, 575), ("Kimya Mühendisliği", 2, 395, 572),
    ("Mehmet Akif Ersoy Salonu", 2, 300, 470),
    ("Yabancı Diller", 3, 300, 643), ("İnşaat Mühendisliği", 3, 180, 535), ("Makine Mühendisliği", 3, 250, 745),
    ("Hukuk Fakültesi", 3, 150, 690),
]
# metres, x east, y north (image y axis points down), origin at Durak 2
_O = _STOPS_PX["Durak 2"]
_conv = lambda px, py: (round(M_PER_PX * (px - _O[0])), round(-M_PER_PX * (py - _O[1])))
STOPS = {k: _conv(*v) for k, v in _STOPS_PX.items()}
UNITS = [(nm, s, *_conv(px, py)) for nm, s, px, py in _UNITS_PX]
NAMES = [u[0] for u in UNITS]
XY = np.array([[u[2], u[3]] for u in UNITS], float)

def distances():
    D = DETOUR * np.sqrt(((XY[:, None] - XY[None]) ** 2).sum(-1))
    S = np.array([[DETOUR * np.hypot(x - sx, y - sy) for (sx, sy) in STOPS.values()] for x, y in XY]).min(1)
    return D, S

# ---- population groups: (group, type, home dept unit, size) ----
GROUPS = [
    ("Öğrenci-Edebiyat", "Student", "Edebiyat Fakültesi", 3500), ("Öğrenci-Biyoloji", "Student", "Biyoloji", 1000),
    ("Öğrenci-Matematik", "Student", "Matematik", 1100), ("Öğrenci-İstatistik", "Student", "İstatistik", 1000),
    ("Öğrenci-Kimya Müh.", "Student", "Kimya Mühendisliği", 1200), ("Öğrenci-Yabancı Diller", "Student", "Yabancı Diller", 2700),
    ("Öğrenci-İnşaat", "Student", "İnşaat Mühendisliği", 1500), ("Öğrenci-Makine", "Student", "Makine Mühendisliği", 1500),
    ("Öğrenci-Hukuk", "Student", "Hukuk Fakültesi", 2000),
    ("Personel-Edebiyat", "Staff", "Edebiyat Fakültesi", 600), ("Personel-Biyoloji", "Staff", "Biyoloji", 200),
    ("Personel-Matematik", "Staff", "Matematik", 200), ("Personel-İstatistik", "Staff", "İstatistik", 180),
    ("Personel-Kimya Müh.", "Staff", "Kimya Mühendisliği", 250), ("Personel-Yabancı Diller", "Staff", "Yabancı Diller", 450),
    ("Personel-İnşaat", "Staff", "İnşaat Mühendisliği", 300), ("Personel-Makine", "Staff", "Makine Mühendisliği", 320),
    ("Personel-Hukuk", "Staff", "Hukuk Fakültesi", 500),
    ("Hastane (hasta/ziyaretçi/personel)", "Hospital", "Beytepe Hastanesi", 1500),
]
DORM_SHARE = 0.25   # share of students living on campus
PARLAR_SHARE = 0.5  # of dorm residents, share in Parlar (rest Atatepe)

DESTS = ["Kütüphane", "Yemekhane", "Stadyum", "Yıldız Amfi", "BAM (Beytepe AVM)", "Marketler", "Yeşil Vadi",
         "Mehmet Akif Ersoy Salonu", "Beytepe Hastanesi", "DEPT", "STAY"]
# probabilities per (type, slot); slot 1 morning, 2 lunch, 3 afternoon, 4 evening activity. Order = DESTS
P = {
    ("Student", 1): [0.05, 0, 0, 0.20, 0, 0, 0, 0, 0, 0.75, 0],
    ("Student", 2): [0.03, 0.40, 0, 0, 0.12, 0.12, 0.10, 0, 0, 0, 0.23],
    ("Student", 3): [0.20, 0, 0, 0.15, 0, 0, 0.05, 0, 0, 0.55, 0.05],
    ("Student", 4): [0.12, 0.04, 0.10, 0, 0.08, 0.10, 0.05, 0.04, 0.02, 0, 0.45],
    ("Staff", 1): [0, 0, 0, 0, 0, 0, 0, 0, 0, 1.0, 0],
    ("Staff", 2): [0, 0.50, 0, 0, 0.08, 0.07, 0, 0, 0, 0, 0.35],
    ("Staff", 3): [0.05, 0, 0, 0, 0, 0, 0, 0, 0, 0.95, 0],
    ("Staff", 4): [0, 0, 0.03, 0, 0.05, 0.05, 0, 0, 0.02, 0, 0.85],
    ("Hospital", 1): [0, 0, 0, 0, 0, 0, 0, 0, 0, 1.0, 0],
    ("Hospital", 2): [0, 0, 0, 0, 0.10, 0.10, 0, 0, 0, 0, 0.80],
    ("Hospital", 3): [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1.0],
    ("Hospital", 4): [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1.0],
}

def simulate_day(rng):
    """Returns T (symmetric trips between units, both directions summed) and a (bus trips to/from each unit)."""
    n = len(NAMES); idx = {nm: i for i, nm in enumerate(NAMES)}
    BUS = -1
    types, depts = [], []
    for g, t, d, sz in GROUPS:
        types += [t] * sz; depts += [idx[d]] * sz
    types = np.array(types); depts = np.array(depts); N = len(types)
    stud = types == "Student"
    r = rng.random(N); r2 = rng.random(N)
    home = np.full(N, BUS)
    dorm = stud & (r < DORM_SHARE)
    home[dorm] = np.where(r2[dorm] < PARLAR_SHARE, idx["Parlar Yurdu"], idx["Atatepe Yurdu"])
    dest_idx = np.array([idx.get(d, -9) for d in DESTS])  # -9 placeholder for DEPT/STAY
    prev = home.copy(); chain = [home]
    for slot in (1, 2, 3, 4):
        cur = np.empty(N, int)
        for t in ("Student", "Staff", "Hospital"):
            m = types == t
            k = np.searchsorted(np.cumsum(P[(t, slot)]), rng.random(m.sum()), side="right")
            k = np.minimum(k, len(DESTS) - 1)
            code = np.array(DESTS)[k]
            val = dest_idx[k].copy()
            val[code == "DEPT"] = depts[m][code == "DEPT"]
            val[code == "STAY"] = prev[m][code == "STAY"]
            cur[m] = val
        chain.append(cur); prev = cur
    chain.append(home)
    T = np.zeros((n, n)); a = np.zeros(n)
    for A, B in zip(chain[:-1], chain[1:]):
        mv = A != B
        for u, v in zip(A[mv], B[mv]):
            if u == BUS: a[v] += 1
            elif v == BUS: a[u] += 1
            else: T[u, v] += 1; T[v, u] += 1
    return T, a
