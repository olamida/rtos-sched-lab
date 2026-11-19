"""Discrete-time preemptive scheduler simulation (1 tick resolution).

Policies: "fp" (fixed priority = list order, index 0 highest) and "edf".
Resource protocols for the critical section at the start of a job:
"none" (plain mutex), "pip" (priority inheritance), "icpp" (immediate ceiling).
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from .tasks import Task, hyperperiod


@dataclass
class _Job:
    ti: int
    release: int
    deadline: int
    left: int
    cs_left: int
    holds: bool = False
    done_at: Optional[int] = None
    missed: bool = False


@dataclass
class SimResult:
    max_response: Dict[str, int]
    misses: Dict[str, int]
    jobs: Dict[str, int]
    trace: List[str] = field(default_factory=list)

    @property
    def schedulable(self) -> bool:
        return not any(self.misses.values())


def simulate(ts: List[Task], policy: str = "fp", protocol: str = "none",
             horizon: Optional[int] = None, record: bool = False) -> SimResult:
    horizon = horizon if horizon is not None else hyperperiod(ts) + max(t.phase for t in ts)
    active: List[_Job] = []
    holder: Dict[str, _Job] = {}
    ceil_prio: Dict[str, int] = {}
    for i, t in enumerate(ts):
        if t.cs:
            ceil_prio[t.res] = min(ceil_prio.get(t.res, i), i)
    maxr = {t.name: 0 for t in ts}
    miss = {t.name: 0 for t in ts}
    cnt = {t.name: 0 for t in ts}
    trace: List[str] = []

    def base_prio(j):      # smaller = more urgent
        return (j.deadline, j.ti) if policy == "edf" else (j.ti,)

    for t_now in range(horizon):
        for i, t in enumerate(ts):
            if t_now >= t.phase and (t_now - t.phase) % t.T == 0:
                active.append(_Job(i, t_now, t_now + t.deadline, t.C, t.cs))
                cnt[t.name] += 1
        # blocked jobs: need the lock at the start, lock held by another job
        def blocked(j):
            return j.cs_left > 0 and not j.holds and ts[j.ti].res in holder
        # effective priority with inheritance / ceiling (FP only)
        def eff(j):
            p = j.ti
            if policy == "fp" and protocol in ("pip", "icpp") and j.holds:
                res = ts[j.ti].res
                if protocol == "icpp":
                    p = min(p, ceil_prio[res])
                else:
                    for w in active:
                        if w is not j and blocked(w) and ts[w.ti].res == res:
                            p = min(p, w.ti)
            return (p,) if policy == "fp" else base_prio(j)
        runnable = [j for j in active if not blocked(j)]
        if not runnable:
            continue
        job = min(runnable, key=lambda j: (eff(j), j.release))
        if job.cs_left > 0 and not job.holds:
            job.holds = True
            holder[ts[job.ti].res] = job
        if record:
            trace.append(ts[job.ti].name)
        job.left -= 1
        if job.cs_left > 0:
            job.cs_left -= 1
            if job.cs_left == 0:
                holder.pop(ts[job.ti].res, None)
                job.holds = False
        if job.left == 0:
            job.done_at = t_now + 1
            r = job.done_at - job.release
            nm = ts[job.ti].name
            maxr[nm] = max(maxr[nm], r)
            active.remove(job)
        for j in active:                      # unfinished at its deadline instant = miss (counted once)
            if t_now + 1 >= j.deadline and not j.missed:
                j.missed = True
                miss[ts[j.ti].name] += 1
    return SimResult(maxr, miss, cnt, trace)
