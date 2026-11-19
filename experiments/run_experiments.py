"""1) acceptance ratio vs utilisation (analysis vs simulation); 2) priority inversion sweep."""
import csv, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from rtlab import *
from rtlab.analysis import ll_schedulable
OUT = os.path.join(os.path.dirname(__file__), "..", "results"); os.makedirs(OUT, exist_ok=True)
N = 60 if "--quick" in sys.argv else 400
rows, mismatch = [], 0
for u in [0.5, 0.6, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0]:
    rng = random.Random(int(u * 1000))
    c = dict(ll=0, rta=0, rm_sim=0, edf=0, edf_sim=0)
    for _ in range(N):
        ts = uunifast_taskset(8, u, rng)
        a = rta_schedulable(ts); s = simulate(ts, "fp").schedulable
        mismatch += (a != s)
        e = edf_schedulable_implicit(ts)
        c["ll"] += ll_schedulable(ts); c["rta"] += a; c["rm_sim"] += s
        c["edf"] += e; c["edf_sim"] += simulate(ts, "edf").schedulable
    rows.append(dict(u_target=u, n_sets=N, **{k: v / N for k, v in c.items()}))
    print(rows[-1], flush=True)
print("RTA-vs-simulation verdict mismatches:", mismatch)
with open(f"{OUT}/acceptance.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
open(f"{OUT}/mismatches.txt", "w").write(f"{mismatch} of {len(rows) * N} task sets\n")

def pf(cm): return [Task("H", 2, 50, cs=1, res="bus", phase=3), Task("M", cm, 100, phase=1), Task("L", 10, 200, cs=8, res="bus")]
rows = []
for cm in (1, 5, 10, 20, 30, 40, 60, 80):
    row = dict(c_med=cm)
    for p in ("none", "pip", "icpp"):
        row[p] = simulate(pf(cm), "fp", p).max_response["H"]
    row["H_deadline"] = 50
    row["rta_bound_pip"] = response_times(pf(cm), blocking_bound(pf(cm), "pip"))[0]
    rows.append(row); print(row)
with open(f"{OUT}/inversion.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
