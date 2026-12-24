"""Trip sequence for a fault at F2: feeder A is the primary device and main M is the backup."""


def replay_f2(a_trip_ms: float, a_clear_ms: float, m_trip_ms: float, m_opening_ms: float,
              a_sticks: bool, loads_kw: dict[str, float]) -> dict:
    """Times run from fault inception. M's trip command latches if current is still flowing when it
    is due; otherwise M resets. A tie counts as a trip."""
    if a_clear_ms < a_trip_ms:
        raise ValueError("A cannot clear before it trips")
    m_trips = a_sticks or m_trip_ms <= a_clear_ms
    m_open = m_trip_ms + m_opening_ms if m_trips else None
    a_open = None if a_sticks else a_clear_ms
    cleared = min(t for t in (a_open, m_open) if t is not None)
    healthy = loads_kw["B"] if m_trips else 0.0
    return {
        "a_open_ms": a_open,
        "m_open_ms": m_open,
        "fault_cleared_ms": cleared,
        "margin_ms": None if a_sticks else m_trip_ms - a_clear_ms,
        "faulted_block_lost_kw": loads_kw["A"],
        "healthy_lost_kw": healthy,
        "total_lost_kw": loads_kw["A"] + healthy,
    }
