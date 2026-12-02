# rtos-sched-lab

![ci](https://github.com/olamida/rtos-sched-lab/actions/workflows/ci.yml/badge.svg)

**Question:** can the standard real-time scheduling results (utilisation bounds, exact response-time analysis,
EDF, priority-inversion protocols) be *checked against a simulation* instead of just quoted, so that the choice of schedulability test and locking protocol for a firmware task set rests on evidence? Pure Python, no dependencies
besides matplotlib for the figure.

![results](figures/fig_rt.png)

## At a glance

![Infographic summarising the rtos-sched-lab results](figures/infographic.png)

![Animation: Replay of the repo's scheduler simulator showing priority inversion and two fixes.](figures/anim_inversion.gif)

*Replay of the repo's scheduler simulator showing priority inversion and two fixes. Regenerate with `python experiments/make_media.py`.*

## Research context

**Problem.** Control, avionics and automotive firmware must *demonstrate* that deadlines are met, and priority inversion has caused well-known real-world failures. Textbook utilisation bounds are safe but pessimistic, and exact analysis is easy to get subtly wrong. **Decision it informs:** which schedulability test to use for task admission, and which locking protocol (none, priority inheritance, immediate ceiling) to configure for shared resources.

**Published methods this repository implements or compares.**
* **Rate-monotonic and EDF utilisation bounds** (Liu & Layland 1973).
* **Exact response-time analysis** for fixed priorities, with a blocking term (Joseph & Pandya 1986; Audsley et al. 1993).
* **Priority inheritance and ceiling protocols** (Sha, Rajkumar & Lehoczky 1990) and a **UUniFast** random task-set generator (Bini & Buttazzo 2005).

**Industry tools this maps to (next steps, not used here).** Zephyr and FreeRTOS (priority-inheritance mutexes), RTEMS / POSIX `PRIO_PROTECT` (ceiling), trace tools such as Tracealyzer for measured response times, and schedulability tools such as Cheddar and MAST. None is used here; the next step is to compare these predictions with traces from a real RTOS.

**Open research questions.**
* Do the analysis-versus-simulation agreements survive release jitter, context-switch cost and nested or multiple resources?
* How do the results extend to multicore (partitioned and global EDF)?
* Do measured response times on a real RTOS (Zephyr/FreeRTOS) stay inside the analytic bounds?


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

## References

1. Liu, C. L. and Layland, J. W. (1973). Scheduling algorithms for multiprogramming in a hard-real-time environment. *Journal of the ACM* 20(1), 46-61. doi:10.1145/321738.321743
2. Joseph, M. and Pandya, P. (1986). Finding response times in a real-time system. *The Computer Journal* 29(5), 390-395.
3. Audsley, N., Burns, A., Richardson, M., Tindell, K. and Wellings, A. (1993). Applying new scheduling theory to static priority pre-emptive scheduling. *Software Engineering Journal* 8(5).
4. Sha, L., Rajkumar, R. and Lehoczky, J. P. (1990). Priority inheritance protocols: an approach to real-time synchronization. *IEEE Transactions on Computers* 39(9).
5. Bini, E. and Buttazzo, G. (2005). Measuring the performance of schedulability tests. *Real-Time Systems* 30, doi:10.1007/s11241-005-0507-9 (the UUniFast generator).
