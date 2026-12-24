"""Main-to-feeder timing at PDU A, from published breaker times.

A calculated timing margin is not proof of selectivity: that needs the manufacturer's tables.
Acceptance criterion: margin > 0. The published minimum trip and maximum clearing times already
include trip-unit tolerance and breaker opening, so nothing is added to them.
"""

import numpy as np

from network import CONFIG

DEVICES, EATON = CONFIG["devices"], CONFIG["eaton_curves"]


def short_time(device: str) -> dict:
    """Delay setting -> [minimum trip, maximum clearing] in ms."""
    return EATON[device]["short"] if device in EATON else CONFIG["short_time"]


def interpolate(points, x):
    """Straight lines between points on log-log axes, as the curves are printed."""
    px, py = np.log(np.array(points, dtype=float)).T
    return np.exp(np.interp(np.log(x), px, py, left=np.inf, right=np.nan))


def feeder_clear_ms(feeder: str, delay: str, ka: float) -> float:
    """Longest clearing time: short-time delay, or the override where it is certain and faster."""
    limit = short_time(feeder)[delay][1]
    if feeder in EATON:
        clear = EATON[feeder]["clear"]
        if ka > clear[-1][0]:
            raise ValueError(f"{ka} kA is beyond the {feeder} override curve")
        return min(limit, float(interpolate(clear, ka)))
    f = DEVICES[feeder]
    certain = ka >= f["override_ka"] * (1 + f["override_tol"])
    return min(limit, CONFIG["override"]["clear_ms"]) if certain else limit


def margin_ms(main: str, main_delay: str, feeder: str, feeder_delay: str, ka: float) -> float:
    """Main's minimum trip time less the feeder's maximum clearing time."""
    return short_time(main)[main_delay][0] - feeder_clear_ms(feeder, feeder_delay, ka)


def main_pickup_ka(main: str, side: int = -1) -> float:
    """Current at which the main's short-time element can (-1) or must (+1) pick up."""
    curves = CONFIG["curves"]
    tol = EATON[main]["short_tol"] if main in EATON else curves["mtz_short_tol"]
    return curves["main"]["isd_a"] * (1 + side * tol) / 1e3


def smallest_margin_ms(main: str, main_delay: str, feeder: str, feeder_delay: str,
                       max_ka: float) -> float:
    """Least margin at any current from the main's short-time pickup to the largest PDU fault."""
    return min(margin_ms(main, main_delay, feeder, feeder_delay, ka)
               for ka in np.geomspace(main_pickup_ka(main), max_ka, 400))


def i2t_factor(ir_a: float, ka: float) -> float:
    """How much an I2t short-time ramp lengthens the delay. The ramp ends at 10 x Ir."""
    return max(1.0, (10 * ir_a / (ka * 1e3)) ** 2)


def evaluate(config: dict, f2_ka: float) -> dict:
    """Timing and block B supply for a PDU A fault. Block B is always lost if feeder A sticks."""
    pair = (config["main"], config["main_delay"], config["feeder"], config["feeder_delay"])
    margin = margin_ms(*pair, f2_ka)
    return {
        "feeder_clear_ms": feeder_clear_ms(config["feeder"], config["feeder_delay"], f2_ka),
        "margin_ms": margin,
        "smallest_margin_ms": smallest_margin_ms(*pair, f2_ka),
        "main_clear_ms": short_time(config["main"])[config["main_delay"]][1],
        "block_b": "retained in timing model" if margin > 0 else "at risk",
    }
