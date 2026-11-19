import random
import pytest
from rtlab import (Task, blocking_bound, edf_schedulable_implicit, hyperperiod, liu_layland_bound,
                   response_times, rta_schedulable, simulate, utilization, uunifast_taskset)


def test_textbook_rta_example():
    ts = [Task("a", 1, 4), Task("b", 2, 6), Task("c", 3, 13)]
    assert response_times(ts) == [1, 3, 10]


def test_rta_matches_simulation_exactly_for_schedulable_sets():
    rng = random.Random(1)
    checked = 0
    for _ in range(300):
        ts = uunifast_taskset(6, rng.uniform(0.4, 0.95), rng)
        r = response_times(ts)
        if not rta_schedulable(ts):
            sim = simulate(ts, "fp")
            assert not sim.schedulable           # analysis says unschedulable -> sim must miss
            continue
        sim = simulate(ts, "fp")
        assert sim.schedulable
        for t, ri in zip(ts, r):
            assert sim.max_response[t.name] == ri      # synchronous release = critical instant
        checked += 1
    assert checked > 50


def test_liu_layland_bound_implies_rm_schedulable():
    rng = random.Random(2)
    n = 0
    for _ in range(200):
        k = rng.randint(2, 8)
        ts = uunifast_taskset(k, liu_layland_bound(k) * 0.98, rng)
        if utilization(ts) <= liu_layland_bound(k):
            assert rta_schedulable(ts) and simulate(ts, "fp").schedulable
            n += 1
    assert n > 50


def test_edf_is_schedulable_iff_u_le_1_for_implicit_deadlines():
    rng = random.Random(3)
    for _ in range(150):
        ts = uunifast_taskset(6, rng.uniform(0.6, 1.2), rng)
        assert simulate(ts, "edf").schedulable == edf_schedulable_implicit(ts)


def test_edf_beats_rm_on_a_known_set():
    ts = [Task("a", 2, 5), Task("b", 4, 7)]      # U = 0.971 > RM bound, EDF ok
    assert simulate(ts, "edf").schedulable and not simulate(ts, "fp").schedulable
    assert not rta_schedulable(ts)


def _pathfinder(c_med):
    return [Task("H", 2, 50, cs=1, res="bus", phase=3),
            Task("M", c_med, 100, phase=1),
            Task("L", 10, 200, cs=8, res="bus")]


def test_priority_inversion_unbounded_without_protocol_bounded_with():
    rs = {p: simulate(_pathfinder(40), "fp", p).max_response["H"] for p in ("none", "pip", "icpp")}
    assert rs["none"] > rs["pip"] and rs["none"] > rs["icpp"]
    small = simulate(_pathfinder(5), "fp", "none").max_response["H"]
    assert rs["none"] > small                        # H's delay grows with M's length
    assert rs["pip"] == simulate(_pathfinder(5), "fp", "pip").max_response["H"]   # independent of M


@pytest.mark.parametrize("protocol", ["pip", "icpp"])
def test_blocking_bound_covers_simulation(protocol):
    ts = _pathfinder(40)
    b = blocking_bound(ts, protocol)
    r = response_times(ts, b)
    sim = simulate(ts, "fp", protocol)
    for t, ri in zip(ts, r):
        assert sim.max_response[t.name] <= ri


def test_deterministic():
    ts = uunifast_taskset(6, 0.8, random.Random(9))
    assert simulate(ts, "fp") == simulate(ts, "fp")
