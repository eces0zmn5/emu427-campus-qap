"""Read QAPLIB .dat / .sln files."""
import numpy as np

def read_dat(path):
    v = open(path).read().split()
    n = int(v[0]); x = np.array(v[1:1 + 2 * n * n], dtype=np.int64)
    return x[:n * n].reshape(n, n), x[n * n:].reshape(n, n)   # A (flow), B (distance) as in file

def read_sln(path):
    v = open(path).read().split()
    n, val = int(v[0]), int(v[1])
    return val, np.array(v[2:2 + n], dtype=np.int64) - 1        # 0-based permutation
