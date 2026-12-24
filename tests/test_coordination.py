"""Study configurations, thresholds, timing margins and equipment duty."""

from math import inf

import pytest

from coordination import EATON, eaton_clear_ms, feeder_clear_ms, i2t_factor, margin_ms
from hand_check import CABLE_OHM, fault_ka, source_mva_at
from run_study import config_rows, duty_rows, margin_rows, sweep_rows
from tcc import hkd_band, hnd_band

ROWS = {(r["source_mva"], r["config"]): r for r in config_rows()}


@pytest.mark.parametrize("config, weak, strong", [
    ("S1", True, False), ("S2", True, True), ("S3", True, True),
    ("E1", False, False), ("E2", False, False), ("E3", True, True), ("E4", True, True)])
def test_branch_selectivity(config, weak, strong):
    assert (ROWS[100, config]["branch_covered"], ROWS[350, config]["branch_covered"]) == (
        weak, strong)


def test_branch_end_fault_hides_the_pj_shortfall_but_not_the_hkd():
    assert ROWS[350, "S1"]["branch_end_covered"]
    assert ROWS[350, "S1"]["branch_margin_ka"] == pytest.approx(-1.00, abs=0.01)
    assert not ROWS[100, "E1"]["branch_end_covered"]


def test_source_strength_thresholds():
    assert source_mva_at(36.3, "F2") == pytest.approx(264.7, abs=0.1)
    assert source_mva_at(42.0, "F1") == pytest.approx(177.3, abs=0.1)
    assert source_mva_at(18.0, "F2") < 100
    assert source_mva_at(30.0, "F2") == pytest.approx(91.4, abs=0.1)
    assert source_mva_at(65.0, "F2") == inf
    assert fault_ka(inf, CABLE_OHM["F2"]) == pytest.approx(40.76, abs=0.01)


def test_sweep_steps_and_pj_crossing():
    rows = sweep_rows()
    assert [r["source_mva"] for r in rows] == list(range(100, 351, 5))
    assert max(r["source_mva"] for r in rows if r["S1_covered"]) == 260


@pytest.mark.parametrize("config, clear, margin, main, block_b", [
    ("S1", 25, 55, 140, "retained in timing model"),
    ("S2", 80, 0, 140, "at risk"),
    ("S3", 80, 60, 200, "retained in timing model")])
@pytest.mark.parametrize("mva", [100, 350])
def test_schneider_main_to_feeder_timing(mva, config, clear, margin, main, block_b):
    r = ROWS[mva, config]
    assert (r["feeder_clear_ms"], r["margin_ms"], r["main_clear_ms"], r["block_b"]) == (
        clear, margin, main, block_b)


@pytest.mark.parametrize("config, weak, strong, block_b", [
    ("E1", 29.1, 25.7, "retained if Eaton's conditions are met"),
    ("E2", 29.7, 27.7, "not established"),
    ("E3", None, None, "not established"), ("E4", None, None, "not established")])
def test_eaton_has_feeder_times_but_never_a_margin(config, weak, strong, block_b):
    for mva, clear in ((100, weak), (350, strong)):
        r = ROWS[mva, config]
        assert r["feeder_clear_ms"] == (clear and pytest.approx(clear, abs=0.1))
        assert r["margin_ms"] is r["main_clear_ms"] is None
        assert r["block_b"] == block_b


def test_eaton_curves_start_at_the_printed_override_tolerance():
    """14.0 and 14.4 kA +15 %. This checks how the curves were read from the page."""
    assert EATON["HND"]["clear"][0][0] == pytest.approx(14.0 * 1.15, rel=0.015)
    assert EATON["PDG5"]["clear"][0][0] == pytest.approx(14.4 * 1.15, rel=0.015)
    with pytest.raises(ValueError):
        eaton_clear_ms("HND", 10)


def test_e1_bands():
    """Short delay holds at 10 kA; at study faults the HND override overlaps the HKD."""
    assert [float(t) for t in hnd_band(10e3)] == pytest.approx([0.25, 0.30])
    low, high = hnd_band(37.3e3)
    assert low == 0 and high == pytest.approx(0.0257, abs=1e-4)
    assert hkd_band(37.3e3)[1] == pytest.approx(0.0073, abs=1e-4)


def test_override_counts_only_when_certain():
    """The RJ override is 48 kA +/-15 %, so it is certain only from 55.2 kA."""
    assert [feeder_clear_ms("RJ", "0", ka) for ka in (37.3, 48, 55.1, 55.3)] == [80, 80, 80, 25]


def test_s3_is_the_fastest_rj_setting_with_a_positive_margin():
    ok = [r for r in margin_rows() if r["feeder"] == "RJ" and r["margin_ms"] > 0]
    best = min(ok, key=lambda r: r["main_clear_ms"])
    assert (best["feeder_delay_s"], best["main_delay_s"], best["margin_ms"]) == ("0", "0.2", 60)
    assert margin_ms("RJ", "0.1", "0.2", 37.3) == 0


def test_i2t_ramp_adds_nothing_with_the_strong_source():
    assert i2t_factor(3200, 37.30) == i2t_factor(1200, 30.71) == 1
    assert i2t_factor(3200, 30.71) == pytest.approx(1.086, abs=0.001)


def test_only_the_existing_board_fails_duty():
    """Every breaker keeps its interrupting capacity, including those past their selectivity limit."""
    assert [(r["source_mva"], r["item"]) for r in duty_rows() if not r["passes"]] == [
        (350, "Board, existing")]
