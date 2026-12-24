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


def hnd_band(amps):
    """Eaton HND, Digitrip RMS 310, at its 300 ms short delay. No lower bound on the override."""
    i, c, s = np.asarray(amps, dtype=float), EATON["HND"], CONFIG["curves"]["hnd"]
    multiple = i / s["in_a"]
    low, high = (_line(c[k], multiple) for k in ("long_min", "long_max"))
    low = np.where(i >= s["isd_a"] * (1 - c["short_tol"]), c["short_ms"][0], low)
    high = np.where(i >= s["isd_a"] * (1 + c["short_tol"]), c["short_ms"][1], high)
    low = np.where(i >= c["override_min_ka"] * 1e3, 0.0, low)
    on = i >= c["clear"][0][0] * 1e3
    return low / 1e3, np.where(on, interpolate(c["clear"], np.maximum(i, 1) / 1e3), high) / 1e3


def hkd_band(amps):
    """Eaton HKD 225 A: the published envelope over its 5 to 10 x In magnetic settings."""
    i, c = np.asarray(amps, dtype=float), EATON["HKD"]
    low = np.where(i >= c["magnetic_min_a"], 0.0, _line(c["min"], i))
    return low / 1e3, _line(c["max"], i) / 1e3


def _line(points, x):
    """Published line between its end points; the breaker does not operate below the first."""
    return np.where(x < points[0][0], NEVER, interpolate(points, np.minimum(x, points[-1][0])))
