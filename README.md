# rtos-sched-lab

![ci](https://github.com/olamida/rtos-sched-lab/actions/workflows/ci.yml/badge.svg)


**Question:** can the standard real-time scheduling results (utilisation bounds, exact response-time analysis,
EDF, priority-inversion protocols) be *checked against a simulation* instead of just quoted? Pure Python, no dependencies
besides matplotlib for the figure.

![results](figures/fig_rt.png)

## What is here
* `analysis.py`: Liu-Layland bound, exact fixed-priority **response-time analysis** (with a blocking term), EDF utilisation test, blocking bounds for priority inheritance / immediate ceiling.
* `sim.py`: tick-level preemptive simulator (fixed priority and EDF) with a mutex and three protocols: none, **priority inheritance (PIP)**, **immediate ceiling (ICPP)**.
* `tasks.py`: UUniFast task-set generator (8 tasks, periods from {10,...,1000}, hyperperiod 1000, integer WCETs).

## Results (`results/`)
1. **Analysis and simulation agree exactly.** Over 3600 random task sets (9 utilisation levels x 400), the exact RTA verdict equalled the
   simulation verdict for **all of them (0 mismatches)**, and in the test suite (300 random sets) the analytic worst response time equalled the maximum observed
   response for every schedulable set (synchronous release, the critical instant). EDF's `U <= 1` test also matched simulation on every set.
2. **The Liu-Layland bound is very pessimistic:** at target utilisation 0.75 only 3% of sets pass the bound, while 100% are schedulable by RTA (400 sets); at 0.85, 0% vs 96%.
3. **EDF accepts more than RM** near full load (target 0.95: 65% vs 57%).
4. **Priority inversion (Mars-Pathfinder pattern):** a high-priority task H shares a bus lock with a low-priority task L; an unrelated medium task M of
   length `C_M` can preempt L while it holds the lock. With no protocol H's worst response grows linearly with `C_M` (8 -> 87 ticks) and **misses its 50-tick
   deadline by `C_M = 60`** (still met at 40); with PIP it stays at 9 and with ICPP at 7, independent of `C_M`. The analytic bound with blocking (10) covers the simulation.

## Limitations
* Single processor, one resource, critical section at the start of a job, no release jitter, no context-switch cost, implicit deadlines in the random study.
* Utilisations are *targets*: integer WCETs round the true utilisation of each set slightly.
* The equality of RTA and simulation is a consequence of synchronous release; with offsets or jitter RTA is only an upper bound.

## Reproduce
```bash
pip install matplotlib pytest
PYTHONPATH=src python -m pytest -q tests          # 9 passed
python experiments/run_experiments.py && python experiments/make_figures.py
```
MIT licensed.


## Simulated animation

[![Priority inversion under none/PIP/ICPP protocols](figures/demo_schedule.gif)](figures/demo_schedule.gif)

*Priority inversion under none/PIP/ICPP protocols. Regenerate with `python experiments/make_animation.py`; the frames are produced by this project's own simulator.*


## How this connects

Verification companion to [`stc-formal`](https://github.com/olamida/stc-formal); embedded context shared with [`embedded-autonomy-sim`](https://github.com/olamida/embedded-autonomy-sim).

## Portfolio documentation

- [`APP-GUIDE.md`](APP-GUIDE.md) — work executed and work still to do.
- [`USER-GUIDE.md`](USER-GUIDE.md) — end-user manual.
- [`PENDING-TASKS.md`](PENDING-TASKS.md) — AI session-continuity ledger.
- [`SYSTEM-DOCUMENTATION.md`](SYSTEM-DOCUMENTATION.md) — developer/architecture reference.
