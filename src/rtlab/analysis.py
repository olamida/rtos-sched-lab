"""Exact and sufficient schedulability tests."""
from __future__ import annotations
import math
from typing import Dict, List, Optional
from .tasks import Task, liu_layland_bound, utilization


def response_times(ts: List[Task], blocking: Optional[Dict[str, int]] = None,
                   cap: int = 10 ** 6) -> List[Optional[int]]:
    """Fixed-priority exact response-time analysis (ts is sorted high -> low priority).
    R_i = C_i + B_i + sum_{j<i} ceil(R_i / T_j) C_j.  None if it exceeds `cap` (diverges)."""
    out = []
    for i, ti in enumerate(ts):
        b = 0 if blocking is None else blocking.get(ti.name, 0)
        r = ti.C + b
        while True:
            nxt = ti.C + b + sum(math.ceil(r / tj.T) * tj.C for tj in ts[:i])
            if nxt == r:
                out.append(r); break
            if nxt > cap or nxt > 100 * ti.deadline:
                out.append(None); break
            r = nxt
    return out


def rta_schedulable(ts: List[Task], blocking: Optional[Dict[str, int]] = None) -> bool:
    return all(r is not None and r <= t.deadline for r, t in zip(response_times(ts, blocking), ts))


def ll_schedulable(ts: List[Task]) -> bool:
    return utilization(ts) <= liu_layland_bound(len(ts))


def edf_schedulable_implicit(ts: List[Task]) -> bool:
    """EDF with D = T: schedulable iff U <= 1 (Liu & Layland 1973)."""
    return utilization(ts) <= 1.0 + 1e-12


def blocking_bound(ts: List[Task], protocol: str) -> Dict[str, int]:
    """Worst-case blocking per task for single-unit critical sections.
    PIP / ICPP: task i can be blocked at most once, by the longest critical section of a
    lower-priority task on a resource that some task with priority >= i also uses.
    'none': unbounded in general (returns a large sentinel)."""
    out = {}
    for i, ti in enumerate(ts):
        if protocol == "none":
            out[ti.name] = 10 ** 9 if any(t.cs for t in ts[i + 1:]) else 0
            continue
        best = 0
        for lo in ts[i + 1:]:
            if lo.cs and any(h.res == lo.res and h.cs for h in ts[: i + 1]):
                best = max(best, lo.cs)
        out[ti.name] = best
    return out
