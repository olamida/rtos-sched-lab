"""Render the Mars-Pathfinder priority-inversion example as an animation.

Run from the repository root:
    PYTHONPATH=src python experiments/make_animation.py

The three Gantt rows are the ``trace`` returned by ``rtlab.sim.simulate`` for
the same task set under no protocol, priority inheritance and immediate ceiling.
"""
from __future__ import annotations

import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from rtlab.sim import simulate  # noqa: E402
from rtlab.tasks import Task  # noqa: E402

COLORS = {"H": "#D55E00", "M": "#E69F00", "L": "#0072B2"}


def main() -> None:
    tasks = [Task("H", 2, 50, cs=1, res="bus", phase=3),
             Task("M", 40, 100, phase=1),
             Task("L", 10, 200, cs=8, res="bus")]
    runs = [(protocol, simulate(tasks, protocol=protocol, horizon=100, record=True))
            for protocol in ("none", "pip", "icpp")]

    fig, axes = plt.subplots(3, 1, figsize=(7.2, 4.8), sharex=True)
    for ax, (protocol, res) in zip(axes, runs):
        ax.set_ylabel(protocol, fontsize=9)
        ax.set_ylim(-0.5, 1.5)
        ax.set_yticks([])
        ax.set_xlim(0, 100)
        ax.grid(axis="x", alpha=0.2)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
    axes[-1].set_xlabel("time (ticks)")
    fig.suptitle("Priority inversion: H waits while L holds the bus lock", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))

    segments = []
    for ax, (protocol, res) in zip(axes, runs):
        per_task = []
        for name in ("H", "M", "L"):
            y = {"H": 0.7, "M": 0.0, "L": -0.7}[name]
            (line,) = ax.plot([], [], "|", color=COLORS[name], ms=9, mew=2)
            per_task.append((line, name, y, res.trace))
        segments.append(per_task)

    def frame(k):
        out = []
        for per_task in segments:
            for line, name, y, trace in per_task:
                xs = [t for t, who in enumerate(trace[: k + 1]) if who == name]
                line.set_data(xs, [y] * len(xs))
                out.append(line)
        return out

    out = os.path.join(ROOT, "figures", "demo_schedule.gif")
    anim = FuncAnimation(fig, frame, frames=range(0, 100, 2), blit=False)
    anim.save(out, writer=PillowWriter(fps=12), dpi=80)
    plt.close(fig)
    print(f"wrote {out}")
    for protocol, res in runs:
        print(f"{protocol}: H max response {res.max_response['H']} ticks, "
              f"misses {sum(res.misses.values())}")


if __name__ == "__main__":
    main()
