"""Infographic + animation for rtos-sched-lab. Animation replays the repo's own simulator on the priority-inversion task set."""
import os, sys, csv
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "src"))
from media_kit import *
from rtlab.sim import simulate
from rtlab.tasks import Task
FIG = os.path.join(HERE, "..", "figures"); RES = os.path.join(HERE, "..", "results")
inv = list(csv.DictReader(open(os.path.join(RES, "inversion.csv")))); acc = list(csv.DictReader(open(os.path.join(RES, "acceptance.csv"))))
cm40 = [r for r in inv if r["c_med"] == "40"][0]
pf = lambda cm: [Task("H", 2, 50, cs=1, res="bus", phase=3), Task("M", cm, 100, phase=1), Task("L", 10, 200, cs=8, res="bus")]


def info():
    mism = open(os.path.join(RES, "mismatches.txt")).read().strip().splitlines()
    infographic(os.path.join(FIG, "infographic.png"), kicker="rtos-sched-lab  |  real-time systems",
        title="A low-priority task holds the key that your most urgent task needs. How long does the urgent one wait?",
        story="Picture an ambulance stuck behind a parked van, while a bus (medium priority) keeps the road busy so the van's driver never gets to move. That is priority inversion. "
              "This lab simulates it on a tiny scheduler, shows how locking rules fix it, and checks the textbook formulas against the simulation.",
        steps=[("Set a trap", "High-priority H and low-priority L share a lock. A medium-priority task M can run while L holds it."),
               ("Try three locking rules", "No protocol, priority inheritance (PIP), and the immediate priority ceiling protocol (ICPP)."),
               ("Compare with theory", "Response-time analysis predicts the worst case; the simulator must agree on random task sets.")],
        stats=[(f"{cm40['none']} vs {cm40['icpp']}", f"ticks H waits to finish when M runs 40 ticks: no protocol vs ceiling protocol (deadline {cm40['H_deadline']})"),
               (f"{cm40['pip']}", "ticks with priority inheritance, and the analytic bound is " + cm40["rta_bound_pip"]),
               (f"{len(acc[0])*0 + int(sum(int(r['n_sets']) for r in acc)):,}", "random task sets compared between analysis and simulation")],
        caveat="One processor, no context-switch cost, no jitter, no interrupts, and a single shared resource in the inversion study. Passing here shows the models agree with each other, not that a real RTOS meets its deadlines.",
        accent="indigo", repo="github.com/olamida/rtos-sched-lab")


def anim():
    protos = [("none", "No protocol", ACC["coral"]), ("pip", "Priority inheritance", ACC["amber"]), ("icpp", "Priority ceiling (ICPP)", ACC["teal"])]
    col = {"H": ACC["coral"], "M": ACC["amber"], "L": ACC["indigo"]}
    res = {p: simulate(pf(40), "fp", p, horizon=100, record=True) for p, _, _ in protos}
    n = 54
    fig, _, _ = stage(10.4, 5.6, "The urgent task H is released at tick 3", "Replay of the repo's simulator. H (red) needs the lock held by L (blue); M (amber) is medium priority.")
    axs = [fig.add_axes([0.22, 0.60 - i * 0.215, 0.74, 0.15]) for i in range(3)]
    pat = []
    for ax, (p, nm, c) in zip(axs, protos):
        ax.set_xlim(0, n); ax.set_ylim(0, 1); ax.set_yticks([]); ax.set_xticks(range(0, n + 1, 10)); ax.tick_params(labelsize=8); ax.set_ylabel(nm, rotation=0, ha="right", va="center", fontsize=9.5, fontweight="bold")
        ax.axvline(3, color=ACC["coral"], ls=":", lw=1.4); ax.spines["left"].set_visible(False)
        ax.set_facecolor("#fbf9f4"); pat.append(ax)
    resp = [ax.text(n - 0.5, 0.5, "", ha="right", va="center", fontsize=11, fontweight="bold", color=c) for ax, (_, _, c) in zip(axs, protos)]
    drawn = [0, 0, 0]; ct = caption(fig, "")
    first_h = {p: next(i for i, t in enumerate(res[p].trace) if t == "H") for p, _, _ in protos}
    def upd(i):
        k = min(i, n)
        for a, (p, nm, c) in enumerate(protos):
            tr = res[p].trace
            while drawn[a] < k and drawn[a] < len(tr):
                t = tr[drawn[a]]; axs[a].add_patch(Rectangle((drawn[a], 0.1), 1, 0.8, fc=col[t], ec="white", lw=0.5)); drawn[a] += 1
            if k >= 3 and k > first_h[p] + 2: resp[a].set_text(f"H finished after {res[p].max_response['H']} ticks")
        ct.set_text("Without a protocol M runs while L holds the lock, so H waits behind both." if k < 42 else "Inheritance and ceiling let L finish its critical section quickly, then H runs.")
    print("gif", render_gif(fig, upd, n + 4, os.path.join(FIG, "anim_inversion.gif"), fps=9, colors=48, hold_last=22))
if __name__ == "__main__": info(); anim()
