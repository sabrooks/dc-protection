"""Time-current bands from published tolerances and curves. Settings are study assumptions."""

import numpy as np

from coordination import EATON, interpolate
from network import CONFIG

NEVER = np.inf


def band(amps, settings: dict, delay: str, override: dict | None = None):
    """Shortest and longest operating time in seconds at each current, I2t short-time off.

    Long time trips between 1.05 and 1.20 x Ir, with time tolerance -20 % to 0. Short-time pickup is
    +/-10 %. Above its override, the breaker clears within 25 ms; no lower bound is published, so
    the shortest time there is 0.
    """
    i = np.asarray(amps, dtype=float)
    ir, isd = settings["ir_a"], settings["isd_a"]
    lo_ms, hi_ms = CONFIG["short_time"][delay]
    long_time = settings["tr_s"] * (6 * ir / i) ** 2
    low = np.where(i >= 1.05 * ir, 0.8 * long_time, NEVER)
    high = np.where(i >= 1.20 * ir, long_time, NEVER)
    low = np.where(i >= 0.9 * isd, lo_ms / 1e3, low)
    high = np.where(i >= 1.1 * isd, hi_ms / 1e3, high)
    if override:
        ka, tol = override["override_ka"] * 1e3, override["override_tol"]
        low = np.where(i >= ka * (1 - tol), 0.0, low)
        clear = CONFIG["override"]["clear_ms"] / 1e3
        high = np.where(i >= ka * (1 + tol), clear, high)
    return low, high


def hnd_band(amps, delay: str):
    """Eaton HND, Digitrip RMS 310."""
    c, s = EATON["HND"], CONFIG["curves"]["hnd"]
    multiple = np.asarray(amps, dtype=float) / s["in_a"]
    low, high = (_line(c[k], multiple) for k in ("long_min", "long_max"))
    return _eaton_short(amps, low, high, s["isd_a"], delay, c)


def pxr_band(amps, settings: dict, delay: str, device: str):
    """Eaton PXR trip unit: PDG6 feeder or Magnum main.

    Long-delay pickup is 110 % of Ir, +/-5 %, with time tolerance -30 % to 0.
    """
    i = np.asarray(amps, dtype=float)
    long_time = 1e3 * settings["tr_s"] * (6 * settings["ir_a"] / i) ** 2
    low = np.where(i >= 1.045 * settings["ir_a"], 0.7 * long_time, NEVER)
    high = np.where(i >= 1.155 * settings["ir_a"], long_time, NEVER)
    return _eaton_short(amps, low, high, settings["isd_a"], delay, EATON[device])


def _eaton_short(amps, low, high, isd, delay, c):
    """Add the flat short delay and, if the breaker has one, the fixed override. Returns seconds."""
    i = np.asarray(amps, dtype=float)
    lo_ms, hi_ms = c["short"][delay]
    low = np.where(i >= isd * (1 - c["short_tol"]), lo_ms, low)
    high = np.where(i >= isd * (1 + c["short_tol"]), hi_ms, high)
    if "clear" in c:
        low = np.where(i >= c["override_min_ka"] * 1e3, 0.0, low)
        on = i >= c["clear"][0][0] * 1e3
        high = np.where(on, np.minimum(high, interpolate(c["clear"], i / 1e3)), high)
    return low / 1e3, high / 1e3


def hkd_band(amps):
    """Eaton HKD 225 A: the published envelope over its 5 to 10 x In magnetic settings."""
    i, c = np.asarray(amps, dtype=float), EATON["HKD"]
    low = np.where(i >= c["magnetic_min_a"], 0.0, _line(c["min"], i))
    return low / 1e3, _line(c["max"], i) / 1e3


def _line(points, x):
    """Published line between its end points; the breaker does not operate below the first."""
    return np.where(x < points[0][0], NEVER, interpolate(points, np.minimum(x, points[-1][0])))
