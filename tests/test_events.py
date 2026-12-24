"""The three F2 timing cases from section 3 of the brief."""

import pytest

from events import replay_f2
from run_study import timing_rows

CASES = {r["case"]: r for r in timing_rows()}


@pytest.mark.parametrize("case, a_open, m_open, cleared, margin, healthy, total", [
    ("baseline", 50, 80, 50, -20, 600, 1200),
    ("revised", 50, None, 50, 100, 0, 600),
    ("stuck_a", None, 200, 200, None, 600, 1200),
])
def test_brief_cases(case, a_open, m_open, cleared, margin, healthy, total):
    r = CASES[case]
    assert (r["a_open_ms"], r["m_open_ms"], r["fault_cleared_ms"]) == (a_open, m_open, cleared)
    assert (r["margin_ms"], r["healthy_lost_kw"], r["total_lost_kw"]) == (margin, healthy, total)


@pytest.mark.parametrize("m_trip, trips", [(49, True), (50, True), (51, False)])
def test_main_trips_unless_the_feeder_clears_first(m_trip, trips):
    r = replay_f2(20, 50, m_trip, 50, False, {"A": 600, "B": 600})
    assert (r["m_open_ms"] is not None) == trips
