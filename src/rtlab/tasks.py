from __future__ import annotations
import math, random
from dataclasses import dataclass
from typing import List, Optional, Tuple


@dataclass(frozen=True)
class Task:
    name: str
    C: int                       # worst-case execution time (ticks)
    T: int                       # period
    D: Optional[int] = None      # relative deadline (default = T)
    phase: int = 0
    cs: int = 0                  # length of a critical section at the START of each job (0 = none)
    res: str = ""                # resource guarded by that critical section

    @property
    def deadline(self) -> int:
        return self.T if self.D is None else self.D


def utilization(ts: List[Task]) -> float:
    return sum(t.C / t.T for t in ts)


def hyperperiod(ts: List[Task]) -> int:
    h = 1
    for t in ts:
        h = h * t.T // math.gcd(h, t.T)
    return h


def liu_layland_bound(n: int) -> float:
    return n * (2 ** (1 / n) - 1)


PERIODS = (10, 20, 25, 40, 50, 100, 200, 250, 500, 1000)       # hyperperiod 1000


def uunifast_taskset(n: int, u_total: float, rng: random.Random) -> List[Task]:
    """UUniFast utilisations, periods from a small harmonic-ish set, integer C >= 1.
    Rate-monotonic order (shorter period = higher priority = lower index)."""
    utils, rem = [], u_total
    for i in range(1, n):
        nxt = rem * rng.random() ** (1.0 / (n - i))
        utils.append(rem - nxt)
        rem = nxt
    utils.append(rem)
    ts = []
    for i, u in enumerate(utils):
        T = rng.choice(PERIODS)
        C = max(1, round(u * T))
        ts.append(Task(f"t{i}", min(C, T), T))
    ts.sort(key=lambda t: (t.T, t.name))
    return ts
