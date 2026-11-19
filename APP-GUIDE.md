# APP-GUIDE — rtos-sched-lab

**Question:** Can textbook real-time scheduling results be checked against a simulation instead of just quoted?

**One-line summary:** Tick-level preemptive scheduler plus analysis code for RTA, utilisation bounds, EDF and priority-inversion protocols.

This guide records what the application/project has already done and what is still
to be done. It is the session-to-session entry point: read this first, then
`USER-GUIDE.md` to run it, `SYSTEM-DOCUMENTATION.md` to change it, and
`PENDING-TASKS.md` for the live work ledger.

## Work already executed

- Implemented Liu–Layland, exact fixed-priority response-time analysis with a blocking term, EDF utilisation test and blocking bounds for PIP/ICPP.
- Implemented a tick-level preemptive simulator with a mutex and no-protocol/PIP/ICPP resource protocols.
- Added a UUniFast task-set generator with integer WCETs and implicit deadlines.
- Compared analysis and simulation over 3600 random task sets (9 utilisation levels x 400) and reproduced the Mars-Pathfinder inversion pattern.
- Wrote 9 tests including exact RTA-vs-simulation agreement and a blocking-bound coverage check.
- Rendered `figures/demo_schedule.gif` from three recorded traces of the same task set under different protocols.

## Work to be executed (next)

- Add release offsets and jitter, where RTA becomes an upper bound rather than an equality.
- Add context-switch costs, multiple resources and multicore scheduling.
- Validate against an RTOS trace or hardware measurements.
- Extend to sporadic tasks and hierarchical scheduling.

## High-level flow

1. Configure a seeded scenario / task set / signal.
2. Run the simulator or experiment script in this repository.
3. Metrics are written to `results/`; figures to `figures/`.
4. The animation in `figures/demo_schedule.gif` is rendered from the same simulator state.

## Commands at a glance

| Purpose | Command |
|---|---|
| Install | `pip install -r requirements.txt` |
| Verify | `PYTHONPATH=src python -m pytest -q tests` |
| Experiments | `python experiments/run_experiments.py && python experiments/make_figures.py` |
| Animation | `python experiments/make_animation.py` |

## Where this connects

Verification companion to `stc-formal`; embedded-systems context shared with `embedded-autonomy-sim`.

## Honesty notes

All numbers quoted in this repository come from files under `results/`.
Simulation-only results are not hardware measurements, and the documented
limitations in `README.md` are part of the deliverable.
