# EMU427 – Beytepe Campus Layout as a Quadratic Assignment Problem

Term project for **EMU427 Heuristic Methods for Optimization** (Hacettepe University, Fall 2026).
The units of the Hacettepe Beytepe campus (faculties, library, cafeteria, dormitories, hospital, …) are assigned to
candidate sites so that the total daily walking load is minimised. The problem is modelled as a QAP with a linear
bus-stop access term and solved with **Robust Tabu Search (RoTS)**, compared against a greedy construction and a
best-improvement 2-swap local search.

Our own variant starts RoTS from the greedy construction. The method is tuned and benchmarked on 10 QAPLIB
instances and compared with simulated annealing (SA) given the same CPU time.

Every number in the progress and final reports can be regenerated with the scripts below.

## Repository structure

```
src/                 algorithm and model code
  qap.py             plain QAP: instance generator, cost, greedy (Alg. 1), local search (Alg. 2), RoTS (Alg. 3), enumeration
  rots_lin.py        QAP with bus-stop term: cost, swap deltas, local search, RoTS with optional fixed units
  model.py           BEYTEPE-20 instance: units, map coordinates, stops, distances, flow-simulation model
  rots_fast.py       vectorised (NumPy) RoTS for the plain QAP, same logic as qap.rots, ~20x faster
  sa.py              simulated annealing baseline (swap neighbourhood, geometric cooling)
  qaplib_io.py       readers for QAPLIB .dat and .sln files
experiments/         scripts that produce every result in the report (run in numeric order)
  01_simulate_flows.py    Monte Carlo flows, 30 simulated days            -> data/*.csv, results/simulation_summary.json
  02_validate.py          delta checks, enumeration (n = 9), toy example   -> results/validation.json
  03_beytepe.py           Tables 7, 8 and Appendix A                       -> results/beytepe.json
  04_random_instances.py  Table 9 and Figure 1 data                        -> results/random_instances.json, results/convergence_rand30.csv
  05_figures.py           Figures 1 and 2                                  -> report/conv.pdf, report/gantt.pdf
  06_qaplib.py            QAPLIB baseline: greedy, greedy + LS, RoTS       -> results/qaplib.json
  07_tuning.py            tenure x aspiration grid, iteration budget       -> results/tuning.json
  08_final_qaplib.py      tuned RoTS (random / greedy start) vs SA         -> results/qaplib_final.json
  09_beytepe_greedy_start.py  greedy vs random start on BEYTEPE-20         -> results/beytepe_greedy_start.json
  10_final_figures.py     final report figures                             -> results/figures/*.png
data/                instance files as CSV for the code (UTF-8, comma-separated)
  qaplib/            10 QAPLIB instances (.dat) and best-known solutions (.sln)
results/             raw result files (JSON / CSV) behind every table and figure
excel/               Excel flow-simulation workbook and the script that builds it
report/              progress report (LaTeX source and PDF)
run_all.sh           runs the whole pipeline
```

## Installation

Requires Python 3.10 or newer (tested with Python 3.13.18 on Linux).

```bash
git clone <repository-url>
cd emu427-campus-qap
python3 -m pip install -r requirements.txt
```

## Running

Whole pipeline (about 25–30 minutes on one CPU core; the QAPLIB experiments take most of it):

```bash
bash run_all.sh
```

Or step by step, from the repository root:

```bash
python3 experiments/01_simulate_flows.py     # ~5 s
python3 experiments/02_validate.py           # ~10 s (enumerates 3 x 9! permutations)
python3 experiments/03_beytepe.py            # ~1-2 min
python3 experiments/04_random_instances.py   # ~4 min (RAND-30 with 10,000 iterations)
python3 experiments/05_figures.py            # ~2 s
python3 excel/build_xlsx.py                  # rebuilds the Excel workbook
python3 experiments/06_qaplib.py             # ~3 min
python3 experiments/07_tuning.py             # ~8 min
python3 experiments/08_final_qaplib.py       # ~10 min
python3 experiments/09_beytepe_greedy_start.py  # ~40 s
python3 experiments/10_final_figures.py      # ~2 s
```

All random numbers come from fixed seeds (simulation: 1000–1029; BEYTEPE-20 heuristics: 0–9; random instances:
generator seed = n; QAPLIB test runs: 2000–2009; tuning runs: 3000–3004), so the results are reproducible.

## Running the algorithm on a single instance

```python
import sys; sys.path.insert(0, "src")
import numpy as np, qap

F, D = qap.random_instance(20, 20)              # or load your own symmetric flow / distance matrices
p, z, trace = qap.rots(F, D, iters=1500, seed=0)
print("best cost", z)
print("assignment (unit -> site)", p)
```

For the campus objective with the bus-stop term use `rots_lin.rots(T, D, a, S, iters, seed, fixed=())`,
where `T` is the flow matrix (both directions), `a` the bus trips per unit and `S` the site-to-stop distances;
`experiments/common.py::load_beytepe()` loads BEYTEPE-20.

## Output

Each script prints a short summary and writes its raw results to `results/` (JSON or CSV).
Costs on BEYTEPE-20 are reported in trip-km per day; on the random instances in the original integer units.

## Excel workbook

`excel/Beytepe_QAP_Akis_Simulasyonu.xlsx` contains the same flow simulation with Excel formulas
(20,000 people, `RAND()`, `COUNTIFS`). Press F9 to simulate a new day. Input cells (blue) on the
`Girdiler` and `Birimler` sheets can be changed; the `Yerleşim` sheet recomputes the cost of the current and
RoTS layouts with formulas.

## Instance data

* **BEYTEPE-20** – 20 units around bus stops 1–3 of the Beytepe campus. Coordinates were read from the official
  campus map (1 pixel = 1.8 m, walking distance = 1.2 × straight-line distance). Flows are simulated; population
  sizes and activity probabilities are the group's estimates (see `src/model.py` and the Excel `Girdiler` sheet).
* **RAND-20, RAND-30** – Taillard-style random instances, generated by `qap.random_instance(n, seed=n)`.
* **QAPLIB** – nug12, els19, nug20, tai20a, chr25a, nug30, kra30a, tai30a, sko42, tai50a, with best-known
  solutions, from QAPLIB (Burkard, Karisch & Rendl, 1997; https://qaplib.mgi.polymtl.ca/).
