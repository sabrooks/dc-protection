"""Independent fault-current calculation from the brief. Shares no inputs with the DSS model."""

from cmath import rect
from math import atan, inf, sqrt

# Cable impedance from the switchboard to each fault, ohms per phase.
CABLE_OHM = {"F1": 0j, "F2": 0.002 + 0.001j, "F3": 0.006 + 0.002j, "F4": 0.002 + 0.001j}


def fault_ka(source_mva: float, cable_ohm: complex = 0j) -> float:
    """Bolted three-phase fault current on a 2.5 MVA, 480 V base (0.09216 ohm)."""
    source_pu = 0j if source_mva == inf else rect(2.5 / source_mva, atan(10))
    transformer_pu = rect(0.0575, atan(8))
    z_ohm = (source_pu + transformer_pu) * 0.09216 + cable_ohm
    return 0.480 / (sqrt(3) * abs(z_ohm))


def source_mva_at(limit_ka: float, fault: str) -> float:
    """Source strength at which a fault current reaches a limit; inf if it never does."""
    cable = CABLE_OHM[fault]
    if fault_ka(inf, cable) <= limit_ka:
        return inf
    lo, hi = 1.0, 1e6
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if fault_ka(mid, cable) < limit_ka else (lo, mid)
    return lo
