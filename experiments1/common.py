"""Shared paths and helpers for the experiment scripts."""
import os, sys, json, csv
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, DATA, RESULTS, REPORT = (os.path.join(ROOT, d) for d in ("src", "data", "results", "report"))
sys.path.insert(0, SRC)
os.makedirs(RESULTS, exist_ok=True)


def save_json(obj, name):
    path = os.path.join(RESULTS, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False, default=float)
    print("saved", os.path.relpath(path, ROOT))


def save_matrix_csv(M, names, name, fmt="{:.1f}"):
    path = os.path.join(DATA, name)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow([""] + names)
        for nm, row in zip(names, M):
            w.writerow([nm] + [fmt.format(v) for v in row])
    print("saved", os.path.relpath(path, ROOT))


def load_matrix_csv(name):
    with open(os.path.join(DATA, name), encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    return np.array([[float(v) for v in r[1:]] for r in rows[1:]])


def load_beytepe():
    """Flows T (both directions), bus trips a, distances D and stop distances S for BEYTEPE-20."""
    import model as M
    T = load_matrix_csv("beytepe_flows_30day_mean.csv")
    with open(os.path.join(DATA, "beytepe_bus_trips_30day_mean.csv"), encoding="utf-8-sig") as f:
        a = np.array([float(r[1]) for r in list(csv.reader(f))[1:]])
    D, S = M.distances()
    return T, a, D, S
