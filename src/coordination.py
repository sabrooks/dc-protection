"""Main-to-feeder timing at PDU A, from published breaker times.

A calculated timing margin is not proof of selectivity: that needs the manufacturer's tables.
Acceptance criterion: margin > 0. The published minimum trip and maximum clearing times already
include trip-unit tolerance and breaker opening, so nothing is added to them.

Eaton margins are not calculated: only the feeder half of the timing data is available.
"""

import numpy as np

from network import CONFIG

SHORT_TIME, DEVICES = CONFIG["short_time"], CONFIG["devices"]
EATON = CONFIG["eaton_curves"]
UNPROVEN = {"conditional": "retained if Eaton's conditions are met",
            "unverified": "not established"}


def interpolate(points, x):
    """Straight lines between points on log-log axes, as the curves are printed."""
    px, py = np.log(np.array(points, dtype=float)).T
    return np.exp(np.interp(np.log(x), px, py, left=np.inf, right=np.nan))


def eaton_clear_ms(feeder: str, ka: float) -> float | None:
    """Maximum clearing time on the feeder's override, or None if its curve is not available."""
    if feeder not in EATON:
        return None
    clear = EATON[feeder]["clear"]
    if not clear[0][0] <= ka <= clear[-1][0]:
        raise ValueError(f"{ka} kA is outside the {feeder} override curve")
    return float(interpolate(clear, ka))


def feeder_clear_ms(feeder: str, delay: str, ka: float) -> float:
    """Longest clearing time: the override if it is certain to operate, else short-time delay."""
    f = DEVICES[feeder]
    if ka >= f["override_ka"] * (1 + f["override_tol"]):
        return CONFIG["override"]["clear_ms"]
    return SHORT_TIME[delay][1]


def margin_ms(feeder: str, feeder_delay: str, main_delay: str, ka: float) -> float:
    """Main's minimum trip time less the feeder's maximum clearing time."""
    return SHORT_TIME[main_delay][0] - feeder_clear_ms(feeder, feeder_delay, ka)


def i2t_factor(ir_a: float, ka: float) -> float:
    """How much an I2t short-time ramp lengthens the delay. The ramp ends at 10 x Ir."""
    return max(1.0, (10 * ir_a / (ka * 1e3)) ** 2)


def evaluate(config: dict, f2_ka: float) -> dict:
    """Timing and block B supply for a PDU A fault. Block B is always lost if feeder A sticks."""
    r = dict.fromkeys(("feeder_clear_ms", "margin_ms", "main_clear_ms"))
    if "main_delay" not in config:
        return r | {"feeder_clear_ms": eaton_clear_ms(config["feeder"], f2_ka),
                    "block_b": UNPROVEN[config["main_pair"]]}
    d = config["main_delay"]
    margin = margin_ms(config["feeder"], config["feeder_delay"], d, f2_ka)
    return {
        "feeder_clear_ms": feeder_clear_ms(config["feeder"], config["feeder_delay"], f2_ka),
        "margin_ms": margin,
        "main_clear_ms": SHORT_TIME[d][1],
        "block_b": "retained in timing model" if margin > 0 else "at risk",
    }
