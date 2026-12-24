"""Study configurations, thresholds, timing margins and equipment duty."""

from math import inf

import pytest

from coordination import (
    EATON,
    feeder_clear_ms,
    i2t_factor,
    main_pickup_ka,
    margin_ms,
    smallest_margin_ms,
)
from hand_check import CABLE_OHM, fault_ka, source_mva_at
from run_study import config_rows, duty_rows, margin_rows, sweep_rows
from tcc import hkd_band, hnd_band, pxr_band

ROWS = {(r["source_mva"], r["config"]): r for r in config_rows()}


@pytest.mark.parametrize("config, weak, strong", [
    ("S1", True, False), ("S2", True, True), ("S3", True, True),
    ("E1", False, False), ("E2", False, False), ("E3", True, True), ("E4", True, True),
    ("E4b", True, True)])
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


@pytest.mark.parametrize("config, clear, margin, smallest, main", [
    ("S1", 25, 55, 55, 140), ("S2", 80, 0, 0, 140), ("S3", 80, 60, 60, 200),
    ("E1", 25.7, 34.3, 8, 100), ("E2", 27.7, 32.3, -25, 100),
    ("E3", 22.9, 37.1, 0, 100), ("E4", 22.9, 43.1, 6, 110),
    ("E4b", 22.9, 89.1, 52, 160)])
def test_main_to_feeder_timing(config, clear, margin, smallest, main):
    r = ROWS[350, config]
    assert (r["feeder_clear_ms"], r["margin_ms"], r["smallest_margin_ms"], r["main_clear_ms"]) == (
        pytest.approx((clear, margin, smallest, main), abs=0.1))
    assert (r["block_b"] == "at risk") == (config == "S2")


def test_only_s1_s3_e1_e4_and_e4b_have_a_margin_at_every_current():
    for mva in (100, 350):
        assert [c for (m, c), r in ROWS.items() if m == mva and r["smallest_margin_ms"] > 0] == [
            "S1", "S3", "E1", "E4", "E4b"]


def test_pdg6_falls_back_to_its_short_delay_below_the_override():
    """17.5 kA +15 % is 20.1 kA. Below that, the 0.05 s delay can take 60 ms."""
    assert feeder_clear_ms("PDG6", "0.05", 19.9) == 60
    assert feeder_clear_ms("PDG6", "0.05", 20.2) < 50
    assert main_pickup_ka("MPS") == pytest.approx(12.16)


def test_e4_is_the_fastest_magnum_setting_with_a_positive_margin():
    ok = [r for r in margin_rows() if r["feeder"] == "PDG6" and r["smallest_margin_ms"] > 0]
    best = min(ok, key=lambda r: r["main_clear_ms"])
    assert (best["feeder_delay"], best["main_delay"]) == ("0.05", "0.11")


def test_e4b_gains_46_ms_of_which_16_is_the_tighter_tolerance():
    """Margins at 0.11, 0.15 and 0.16 s. At -40 %, 0.16 s would trip from 96 ms, not 112."""
    e4, last, e4b = (smallest_margin_ms("MPS", d, "PDG6", "0.05", 37.3)
                     for d in ("0.11", "0.15", "0.16"))
    assert (e4, last, e4b) == (6, 30, 52)
    assert EATON["MPS"]["short"]["0.16"][0] - 0.6 * 160 == pytest.approx(16)


def test_pxr_bands_match_the_printed_tolerances():
    """TD013172EN: 0.1 to 0.15 s are +0/-40 %, 0.16 to 0.19 s +0/-30 %, 0.3 s +0/-20 %."""
    for delay, tol in (("0.1", 0.4), ("0.11", 0.4), ("0.15", 0.4), ("0.16", 0.3), ("0.3", 0.2)):
        low, high = EATON["MPS"]["short"][delay]
        assert high == pytest.approx(1e3 * float(delay))
        assert low == pytest.approx(high * (1 - tol))


def test_eaton_curves_start_at_the_printed_override_tolerance():
    """14.0, 14.4 and 17.5 kA +15 %. This checks how the curves were read from the page."""
    for feeder, ka in (("HND", 14.0), ("PDG5", 14.4), ("PDG6", 17.5)):
        assert EATON[feeder]["clear"][0][0] == pytest.approx(ka * 1.15, rel=0.015)
    with pytest.raises(ValueError):
        feeder_clear_ms("HND", "I", 70)


def test_eaton_bands():
    """At the study fault the HND overlaps the HKD, and the main stays clear of both feeders."""
    main = {"ir_a": 3200, "tr_s": 8, "isd_a": 12800}
    low, high = hnd_band(37.3e3, "I")
    assert low == 0 and high == pytest.approx(0.0257, abs=1e-4)
    assert hkd_band(37.3e3)[1] == pytest.approx(0.0073, abs=1e-4)
    assert [float(t) for t in pxr_band(37.3e3, main, "0.11", "MPS")] == pytest.approx([0.066, 0.11])


def test_override_counts_only_when_certain():
    """The RJ override is 48 kA +/-15 %, so it is certain only from 55.2 kA."""
    assert [feeder_clear_ms("RJ", "0", ka) for ka in (37.3, 48, 55.1, 55.3)] == [80, 80, 80, 25]


def test_s3_is_the_fastest_rj_setting_with_a_positive_margin():
    ok = [r for r in margin_rows() if r["feeder"] == "RJ" and r["smallest_margin_ms"] > 0]
    best = min(ok, key=lambda r: r["main_clear_ms"])
    assert (best["feeder_delay"], best["main_delay"], best["smallest_margin_ms"]) == ("0", "0.2", 60)
    assert margin_ms("MTZ2", "0.2", "RJ", "0.1", 37.3) == 0


def test_i2t_ramp_adds_nothing_with_the_strong_source():
    assert i2t_factor(3200, 37.30) == i2t_factor(1200, 30.71) == 1
    assert i2t_factor(3200, 30.71) == pytest.approx(1.086, abs=0.001)


def test_only_the_existing_board_fails_duty():
    """Every breaker keeps its interrupting capacity, including those past their selectivity limit."""
    assert [(r["source_mva"], r["item"]) for r in duty_rows() if not r["passes"]] == [
        (350, "Board, existing")]


def test_every_main_clears_within_the_upgraded_board_withstand():
    assert all(r["withstand_ok"] for r in ROWS.values())
    assert min(r["withstand_margin_ms"] for r in ROWS.values()) == 300


def test_relative_arc_energy_uses_total_clearing_time():
    assert [ROWS[350, c]["relative_arc_energy"] for c in ("E4", "E4b", "S3")] == pytest.approx(
        [1.0, 1.4545, 1.8182], abs=1e-4)


def test_flat_delay_applies_above_both_mains_pickup_tolerance():
    assert [main_pickup_ka(m, 1) for m in ("MPS", "MTZ2")] == pytest.approx([13.44, 14.08])


def test_only_the_legacy_eaton_main_pair_is_manufacturer_verified():
    assert {c for (_, c), r in ROWS.items() if r["main_pair"] == "manufacturer verified"} == {"E1"}
