"""Fault-current and load-flow benchmarks from sections 1 and 2 of the brief."""

from math import inf, sqrt

import pytest

from hand_check import CABLE_OHM, fault_ka
from network import CONFIG, solve_fault, solve_load

BRIEF_KA = {
    ("F1", 100): 36.45, ("F2", 100): 30.71, ("F3", 100): 23.54, ("F4", 100): 30.71,
    ("F1", 500): 48.11, ("F2", 500): 38.28, ("F3", 500): 27.11, ("F4", 500): 38.28,
}


@pytest.mark.parametrize("case, ka", BRIEF_KA.items(), ids=str)
def test_hand_check_and_solver_match_brief(case, ka):
    fault, mva = case
    hand = fault_ka(mva, CABLE_OHM[fault])
    assert hand == pytest.approx(ka, abs=0.006)
    assert solve_fault(fault, mva)["fault"] / 1e3 == pytest.approx(hand, rel=1e-3)


@pytest.mark.parametrize("fault, ka", [("F1", 46.52), ("F2", 37.30), ("F3", 26.69), ("F4", 37.30)])
def test_350_mva_source(fault, ka):
    assert fault_ka(350, CABLE_OHM[fault]) == pytest.approx(ka, abs=0.006)
    assert solve_fault(fault, 350)["fault"] / 1e3 == pytest.approx(ka, rel=1e-3)


def test_infinite_source_limit():
    assert fault_ka(inf) == pytest.approx(52.30, abs=0.006)


@pytest.mark.parametrize("mva", CONFIG["source_mva"])
def test_f2_and_f4_are_symmetric(mva):
    f2, f4 = solve_fault("F2", mva), solve_fault("F4", mva)
    assert f2["fault"] == pytest.approx(f4["fault"], rel=1e-6)
    assert f2["devices"]["A"] == pytest.approx(f4["devices"]["B"], rel=1e-6)


@pytest.mark.parametrize("fault, carrying", [
    ("F1", {"M"}), ("F2", {"M", "A"}), ("F3", {"M", "A", "A1"}), ("F4", {"M", "B"})])
def test_only_devices_upstream_of_the_fault_carry_it(fault, carrying):
    r = solve_fault(fault, 500)
    for d in ("M", "A", "B", "A1"):
        expected = r["fault"] if d in carrying else 0
        assert r["devices"][d] == pytest.approx(expected, rel=1e-4, abs=1)
    assert r["devices"]["MV"] == pytest.approx(r["fault"] * 0.48 / 13.8, rel=1e-4)


def test_board_screen():
    b = CONFIG["board"]
    weak, strong = (solve_fault("F1", mva)["fault"] / 1e3 for mva in (100, 350))
    assert weak < b["sccr_ka"] < strong < b["sccr_alternative_ka"]
    assert strong - b["sccr_ka"] == pytest.approx(4.52, abs=0.01)


@pytest.mark.parametrize("device, kw, amps", [("A1", 100, 123), ("A", 600, 736), ("M", 1200, 1473)])
def test_load_flow(device, kw, amps):
    """The brief's currents are at nominal voltage; solved ones run higher by the voltage drop."""
    nominal = kw / (sqrt(3) * 0.48 * 0.98)
    assert nominal == pytest.approx(amps, abs=0.6)
    assert 1 < solve_load(500)[device] / nominal < 1.05
