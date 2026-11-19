# SYSTEM-DOCUMENTATION — rtos-sched-lab

Deep technical / developer documentation. For running instructions see
`USER-GUIDE.md`; for the work ledger see `PENDING-TASKS.md`.

## 1. Purpose and scope

Tick-level preemptive scheduler plus analysis code for RTA, utilisation bounds, EDF and priority-inversion protocols.

Research question: **Can textbook real-time scheduling results be checked against a simulation instead of just quoted?**

This is a simulation study. No hardware measurements, external datasets or
proprietary data are involved. The repository is intentionally small enough to
be read end-to-end by a reviewer in one sitting.

## 2. Architecture

| Component | Responsibility |
|---|---|
| `src/rtlab/analysis.py` | Utilisation tests, exact RTA, blocking bounds. |
| `src/rtlab/tasks.py` | Task model, UUniFast generator, hyperperiod. |
| `src/rtlab/sim.py` | Preemptive tick simulator with resource protocols and optional trace recording. |
| `experiments/run_experiments.py` | Acceptance and inversion sweeps. |

Dependencies flow one way: configuration/scenario → model/algorithm →
experiment runner → results → figures/animation. The simulator does not read
its own results; results are an output only.

## 3. Data flow

1. A seeded scenario, task set, signal or topology is constructed.
2. The core model advances in discrete steps (ticks or control steps).
3. Metrics are accumulated independently of the decision logic where possible
   (for example, a ground-truth collision checker rather than the agents' beliefs).
4. `experiments/` writes machine-readable results under `results/`.
5. `make_figures.py` and `make_animation.py` read those results or re-run the
   seeded simulator to produce visual artefacts.

## 4. Algorithms / numerical methods

See `README.md` for the high-level description and, where present,
`docs/DESIGN.md` or `DEVELOPMENT_GUIDE.md` for the full derivation. The
implementation is the authoritative reference: start at the module table in
section 2 and follow the entry point used by `PYTHONPATH=src python -m pytest -q tests`.

Reproducibility rules:
- Every stochastic component is driven by an explicit seed.
- Experiment parameters are recorded in the result rows.
- A change to a result number requires regenerating the CSV/JSON, not editing prose.

## 5. Results and evidence

- Analysis and simulation agreed on all 3600 random task sets; 0 mismatches — `results/acceptance.csv`.
- At target utilisation 0.75 only 3% of sets pass Liu–Layland while 100% are schedulable by RTA — `results/acceptance.csv`.
- At target 0.95, EDF accepts 65% vs RM 57% — `results/acceptance.csv`.
- Priority inversion: H response grows 8 → 87 ticks with medium-task length 1 → 80 without a protocol, but stays 9 (PIP) and 7 (ICPP) — `results/inversion.csv`.

## 6. Animation pipeline

`python experiments/make_animation.py` renders `figures/demo_schedule.gif`. It uses the project's own simulator
(or an explicitly documented pure-Python reference of the same controller) and
Matplotlib's Pillow writer. Frames are subsampled to keep the GIF small; the
underlying trajectory is not resampled or smoothed. Gantt-style replay of the Mars-Pathfinder pattern under no protocol, priority inheritance and immediate ceiling protocol.

## 7. Build, test and CI

```bash
pip install -r requirements.txt
PYTHONPATH=src python -m pytest -q tests
python experiments/run_experiments.py && python experiments/make_figures.py
python experiments/make_animation.py
```

CI (`.github/workflows/ci.yml`) runs on push and pull request. Jobs install the
documented dependencies, set `PYTHONPATH=src` where required, and run the test
suite. Repositories that call C code install a system compiler in CI; footprint
measurement with cross-compilers is deliberately optional.

## 8. Extension points

- Add a new scenario/policy by extending the corresponding factory or registry
  and a seeded test, then re-run the full experiment suite.
- Add a new metric by writing it into the result row and updating
  `experiments/summarize.py` and the README table together.
- Add a new animation by recording the relevant simulator state (prefer an
  optional `record` flag over duplicating the stepping logic) and saving via
  `FuncAnimation`/`PillowWriter` in `experiments/`.

## 9. Known limitations

- Single processor, one resource, critical section at the start of a job, no release jitter or context-switch cost.
- Utilisations are targets; integer WCETs round the realised utilisation.
- Exact RTA/simulation equality follows from synchronous release; with offsets or jitter RTA is only an upper bound.

## 10. Relation to the rest of the portfolio

Verification companion to `stc-formal`; embedded-systems context shared with `embedded-autonomy-sim`.

## 11. Release metadata

`CITATION.cff` carries title, author (Yusuf Ndanusa Yahaya), version 0.1.0,
release date, repository URL and MIT license. No DOI or ORCID is claimed.
