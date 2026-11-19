import csv, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = os.path.dirname(__file__)
a = list(csv.DictReader(open(f"{H}/../results/acceptance.csv"))); i = list(csv.DictReader(open(f"{H}/../results/inversion.csv")))
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4))
u = [float(r["u_target"]) for r in a]
for k, lab, st in (("ll", "RM: Liu-Layland bound (sufficient)", "s--"), ("rta", "RM: exact response-time analysis", "o-"), ("edf", "EDF: U <= 1 (exact)", "^-")):
    ax[0].plot(u, [float(r[k]) for r in a], st, label=lab)
ax[0].plot(u, [float(r["rm_sim"]) for r in a], "x", color="k", ms=9, label="simulation (RM) - overlaps RTA")
ax[0].set_xlabel("target utilisation (8 tasks)"); ax[0].set_ylabel("fraction of task sets schedulable"); ax[0].legend(fontsize=7)
ax[0].set_title("Schedulability: analysis vs simulation (400 sets/point)")
c = [int(r["c_med"]) for r in i]
for k, lab, st in (("none", "no protocol", "o-"), ("pip", "priority inheritance", "s-"), ("icpp", "immediate ceiling", "^-")):
    ax[1].plot(c, [int(r[k]) for r in i], st, label=lab)
ax[1].axhline(50, color="r", ls=":", label="H deadline"); ax[1].set_xlabel("execution time of unrelated medium task M (ticks)")
ax[1].set_ylabel("worst response of high-priority task H"); ax[1].legend(fontsize=8); ax[1].set_title("Priority inversion (Pathfinder pattern)")
plt.tight_layout(); os.makedirs(f"{H}/../figures", exist_ok=True); plt.savefig(f"{H}/../figures/fig_rt.png", dpi=160)
