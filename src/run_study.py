"""Run every case and write results/.
    uv run python src/run_study.py
"""

from math import inf, sqrt

import polars as pl

from coordination import evaluate, short_time, smallest_margin_ms
from events import replay_f2
from hand_check import CABLE_OHM, fault_ka, source_mva_at
from network import CONFIG, REPO, solve_fault

RESULTS = REPO / "results"
CONFIGS = CONFIG["configs"]


def ka(fault: str, mva: float) -> float:
    return solve_fault(fault, mva)["fault"] / 1e3


def fault_rows() -> list[dict]:
    rows = []
    for mva in CONFIG["source_mva"]:
        for name, f in CONFIG["faults"].items():
            r = solve_fault(name, mva)
            dss, hand = r["fault"] / 1e3, fault_ka(mva, CABLE_OHM[name])
            amps = r["devices"]
            rows.append({
                "fault": name, "source_mva": mva, "primary": f["primary"], "backup": f["backup"],
                "hand_ka": hand, "dss_ka": dss, "diff_pct": 100 * (dss / hand - 1),
                "mv_a_at_13_8kv": amps["MV"],
                **{f"{d.lower()}_ka": amps[d] / 1e3 for d in ("M", "A", "B", "A1")},
            })
    return rows


def duty_rows() -> list[dict]:
    """Available current where each device is installed, against its rating."""
    board = CONFIG["board"]
    items = [("Board, existing", "Assembly SCCR", "swbd", board["sccr_ka"]),
             ("Board, upgraded", "Assembly SCCR", "swbd", board["upgrade"]["sccr_ka"])]
    items += [(d, v["model"], v["bus"], v["interrupting_ka"]) for d, v in CONFIG["devices"].items()]
    rows = []
    for mva in CONFIG["source_mva"]:
        duty = {"hv": mva / (sqrt(3) * 13.8), "swbd": ka("F1", mva), "pdua": ka("F2", mva)}
        rows += [{"source_mva": mva, "item": i, "model": m, "duty_ka": duty[bus], "rating_ka": r,
                  "margin_ka": r - duty[bus], "passes": duty[bus] <= r} for i, m, bus, r in items]
    return rows


def sweep_rows() -> list[dict]:
    """Close-in branch fault, at the branch breaker's load terminals, against each limit."""
    s = CONFIG["sweep_mva"]
    rows = []
    for mva in range(s["start"], s["stop"] + 1, s["step"]):
        close_in = ka("F2", mva)
        rows.append({"source_mva": mva, "f1_ka": ka("F1", mva), "close_in_ka": close_in,
                     "branch_end_ka": ka("F3", mva)}
                    | {f"{n}_covered": close_in <= c["branch_limit_ka"]
                       for n, c in CONFIGS.items()})
    return rows


def config_rows() -> list[dict]:
    """Relative arc energy is the main's clearing time over E4's, at one arcing current."""
    board = CONFIG["board"]["upgrade"]
    e4_ms = short_time("MPS")[CONFIGS["E4"]["main_delay"]][1]
    rows = []
    for mva in CONFIG["source_mva"]:
        close_in, end = ka("F2", mva), ka("F3", mva)
        for name, c in CONFIGS.items():
            limit = c["branch_limit_ka"]
            crossing = source_mva_at(limit, "F2")
            timing = evaluate(c, close_in)
            clear = timing["main_clear_ms"]
            rows.append({
                "source_mva": mva, "config": name, "maker": c["maker"], "purpose": c["purpose"],
                "main": c["main"], "feeder": c["feeder"], "branch": c["branch"],
                "close_in_ka": close_in, "branch_end_ka": end, "branch_limit_ka": limit,
                "branch_margin_ka": limit - close_in, "branch_covered": close_in <= limit,
                "branch_end_covered": end <= limit,
                "limit_reached_mva": None if crossing == inf else crossing,
                "main_pair": c["main_pair"],
            } | timing | {
                "withstand_margin_ms": board["withstand_ms"] - clear,
                "withstand_ok": ka("F1", mva) <= board["withstand_ka"]
                and clear <= board["withstand_ms"],
                "relative_arc_energy": clear / e4_ms,
            })
    return rows


def margin_rows() -> list[dict]:
    """Smallest margin at any current, for each feeder setting and main delay."""
    f2 = ka("F2", max(CONFIG["source_mva"]))
    pairs = [("MTZ2", "PJ"), ("MTZ2", "RJ"), ("MPS", "HND"), ("MPS", "PDG5"), ("MPS", "PDG6")]
    return [{"main": m, "feeder": f, "feeder_delay": fd, "main_delay": md,
             "smallest_margin_ms": smallest_margin_ms(m, md, f, fd, f2),
             "main_clear_ms": short_time(m)[md][1]}
            for m, f in pairs for fd in short_time(f) for md in short_time(m)]


def timing_rows() -> list[dict]:
    """The brief's illustrative event-logic cases."""
    t = CONFIG["timing"]
    common = {k: t[k] for k in ("a_trip_ms", "a_clear_ms", "m_opening_ms")}
    return [{"case": name} | replay_f2(**common, **case, loads_kw=CONFIG["loads_kw"])
            for name, case in t["cases"].items()]


def main():
    RESULTS.mkdir(exist_ok=True)
    tables = {"fault_currents": fault_rows(), "equipment_duty": duty_rows(),
              "source_sweep": sweep_rows(), "configurations": config_rows(),
              "timing_margins": margin_rows(), "f2_timing": timing_rows()}
    for name, rows in tables.items():
        df = pl.DataFrame(rows, infer_schema_length=None)
        out = RESULTS / f"{name}.csv"
        df.with_columns(pl.selectors.float().round(4)).write_csv(out)
        print(f"{df.height} rows -> {out.relative_to(REPO)}")


if __name__ == "__main__":
    main()
