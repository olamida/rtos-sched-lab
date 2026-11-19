# USER-GUIDE — rtos-sched-lab

End-user manual. You do not need to edit code to follow this guide.

## 1. What you can do with it

Tick-level preemptive scheduler plus analysis code for RTA, utilisation bounds, EDF and priority-inversion protocols.

The research question is: *Can textbook real-time scheduling results be checked against a simulation instead of just quoted?*

## 2. Install

```bash
git clone https://github.com/olamida/rtos-sched-lab.git
cd rtos-sched-lab
pip install -r requirements.txt
```

Python 3.10+ is assumed. On Windows use `.venv\Scripts\activate` instead of
`source .venv/bin/activate` if you create a virtual environment.

## 3. Watch the animation

Open `figures/demo_schedule.gif` directly on GitHub or in any image viewer; GitHub plays
GIFs inline. The animation shows: Gantt-style replay of the Mars-Pathfinder pattern under no protocol, priority inheritance and immediate ceiling protocol.

To regenerate it from source:

```bash
python experiments/make_animation.py
```

## 4. Verify the installation

```bash
PYTHONPATH=src python -m pytest -q tests
```

A passing run prints a test summary with no failures. If a C compiler is
mentioned as missing, install a system C compiler (gcc on Linux, Xcode command
line tools on macOS, MinGW/MSVC on Windows) and rerun.

## 5. Run the full experiments

```bash
python experiments/run_experiments.py && python experiments/make_figures.py
```

Outputs appear in `results/` (CSV/JSON/Markdown tables) and `figures/`
(PNG/GIF). Re-running with the shipped seeds should reproduce the shipped
numbers; small differences can occur with different library versions.

## 6. How to read the outputs

- Analysis and simulation agreed on all 3600 random task sets; 0 mismatches — `results/acceptance.csv`.
- At target utilisation 0.75 only 3% of sets pass Liu–Layland while 100% are schedulable by RTA — `results/acceptance.csv`.
- At target 0.95, EDF accepts 65% vs RM 57% — `results/acceptance.csv`.
- Priority inversion: H response grows 8 → 87 ticks with medium-task length 1 → 80 without a protocol, but stays 9 (PIP) and 7 (ICPP) — `results/inversion.csv`.

## 7. Known limitations (please read)

- Single processor, one resource, critical section at the start of a job, no release jitter or context-switch cost.
- Utilisations are targets; integer WCETs round the realised utilisation.
- Exact RTA/simulation equality follows from synchronous release; with offsets or jitter RTA is only an upper bound.

## 8. Troubleshooting

| Symptom | Likely cause | Action |
|---|---|---|
| `ModuleNotFoundError` | Running from the wrong directory or missing `PYTHONPATH=src` | Run from the repository root and use the exact command in section 4. |
| Build fails with "gcc not found" | No system C compiler | Install gcc/Xcode CLT/MinGW; the pure-Python reference is only for the animation. |
| Animation script cannot find sibling repo | `stc-corridors` not beside `stc-formal` | Clone both repositories side by side, or install `stc` into the environment. |
| Numbers differ from README | Different seeds or library versions | Use the command in section 5 and compare against `results/` in the repo. |

## 9. Getting help

Open an issue with the exact command, your OS/Python version and the last 20
lines of output. Please do not attach private or employer data.
