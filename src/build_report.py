"""Draw the figures and fill report.template.md from saved results, writing report.md.
    uv run python src/build_report.py

Every {{placeholder}} in the template must be filled; the build fails if any is left.
"""

import re
import subprocess
import sys
from importlib.metadata import version
from math import ceil, inf

import polars as pl

from coordination import main_pickup_ka
from fig_oneline import draw as draw_oneline
from fig_results import draw_all
from hand_check import CABLE_OHM, fault_ka, source_mva_at
from network import CONFIG, REPO
from run_study import RESULTS

TEMPLATE = REPO / "report.template.md"
REPORT = REPO / "report.md"
STRONG = max(CONFIG["source_mva"])


def read(name: str) -> pl.DataFrame:
    return pl.read_csv(RESULTS / f"{name}.csv")


def table(header, rows, right=()):
    rule = "|" + "".join("---:|" if i in right else "---|" for i in range(len(header)))
    return "\n".join(["| " + " | ".join(header) + " |", rule]
                     + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def summary() -> str:
    rows = []
    for r in read("configurations").filter(pl.col("source_mva") == STRONG).iter_rows(named=True):
        covered = "Covered" if r["branch_covered"] else "**Not covered**"
        ms = [f"{ceil(r['feeder_clear_ms'])} ms", f"{r['margin_ms']:.0f} ms",
              f"{r['smallest_margin_ms']:.0f} ms".replace("-", "−"), f"{r['main_clear_ms']:.0f} ms"]
        rows.append([
            f"**{r['config']}** {r['maker']}", f"{r['feeder']} → {r['branch']}", r["purpose"],
            f"{covered}, {r['branch_limit_ka']:g} kA",
            r["main_pair"].capitalize(), *ms])
    return table(["Case", "Feeder → branch", "Change", "Branch pair at 37.3 kA [P]",
                  "Main to feeder evidence", "Feeder clears PDU fault by [P]", "Margin at PDU fault [C]",
                  "Smallest margin [C]", "Main clears bus fault by [P]"], rows)


def verification() -> str:
    """Each breaker pair, its evidence class and what that evidence shows at the strong source."""
    df = read("configurations").filter(pl.col("source_mva") == STRONG)
    names = {"MTZ2": "MTZ2", "MPS": "Magnum"}
    branch, main = {}, {}
    for r in df.iter_rows(named=True):
        verdict = "covers" if r["branch_covered"] else "**does not cover**"
        branch[f"{r['maker']} {r['feeder']} → {r['branch']}"] = (
            "Manufacturer verified", (f"Published to {r['branch_limit_ka']:g} kA, which {verdict} the "
            f"{r['close_in_ka']:.1f} kA fault"))
        found = ("Published as total, with instantaneous off" if r["main_pair"] != "calculated" else
                 "Trip bands only" + (". Assumes 6.0 X times match the 6.0 A" if r["main"] == "MTZ2"
                                      else ""))
        main[f"{r['maker']} {names[r['main']]} → {r['feeder']}"] = (r["main_pair"].capitalize(), found)
    mv = {"MV recloser → either main": ("Unverified", "No recloser curve or settings")}
    return table(["Breaker pair", "Verification", "What it shows"],
                 [[k, *v] for k, v in (branch | main | mv).items()])


def tradeoff() -> str:
    """Withstand and relative arc energy for the three retimed designs."""
    df = read("configurations").filter(pl.col("source_mva") == STRONG)
    rows = [df.row(by_predicate=pl.col("config") == n, named=True) for n in ("E4", "E4b", "S3")]
    return table(["Case", "Main delay setting", "Main clears bus fault by [P]", "Room to 500 ms [C]",
                  "Relative arc energy [C]", "Smallest margin [C]"], [
        [f"**{r['config']}**", f"{CONFIG['configs'][r['config']]['main_delay']} s",
         f"{r['main_clear_ms']:.0f} ms", f"{r['withstand_margin_ms']:.0f} ms",
         f"{r['relative_arc_energy']:.2f}", f"{r['smallest_margin_ms']:.0f} ms"] for r in rows],
        right=(1, 2, 3, 4, 5))


def faults() -> str:
    df = read("fault_currents")
    where = {"F1": "Switchboard", "F2": "PDU A, and close-in branch fault", "F3": "Branch end",
             "F4": "PDU B"}
    cell = {(r["fault"], r["source_mva"]): r["dss_ka"] for r in df.iter_rows(named=True)}
    return table(["Fault", "Location", *(f"{m} MVA" for m in CONFIG["source_mva"])],
                 [[f, w, *(f"{cell[f, m]:.2f} kA" for m in CONFIG["source_mva"])]
                  for f, w in where.items()], right=(2, 3))


def thresholds() -> str:
    def row(what, limit, fault, note):
        mva = source_mva_at(limit, fault)
        reached = ("Never on this network" if mva == inf else
                   f"{mva:.0f} MVA" + (", below the study range" if mva < 100 else ""))
        return [what, f"{limit:g} kA", reached, note]
    c = CONFIG["configs"]
    return table(["Limit [P]", "Value", "Reached at [C]", "Governing fault"], [
        row("Eaton HND → HKD", c["E1"]["branch_limit_ka"], "F2", "Close-in branch"),
        row("Eaton PDG5 → PDG2", c["E2"]["branch_limit_ka"], "F2", "Close-in branch"),
        row("Existing switchboard [A]", CONFIG["board"]["sccr_ka"], "F1", "Switchboard"),
        row("Schneider PJ → JJ", c["S1"]["branch_limit_ka"], "F2", "Close-in branch"),
        ["MV recloser", "16 kA", f"{16 * 3 ** 0.5 * 13.8:.0f} MVA, above the study range",
         "13.8 kV bus"],
        row("Schneider RJ → JJ", c["S2"]["branch_limit_ka"], "F2", "Close-in branch"),
        row("Eaton PDG6 → PDG2", c["E3"]["branch_limit_ka"], "F2", "Close-in branch"),
    ], right=(1,))


def duty() -> str:
    df = read("equipment_duty").filter(pl.col("source_mva") == STRONG)
    return table(["Equipment", "Fault current [C]", "Rating [P]", "Margin", "Result"], [
        [r["item"] + " [A]" if r["item"].startswith("Board") else r["model"],
         f"{r['duty_ka']:.2f} kA", f"{r['rating_ka']:g} kA",
         f"{r['margin_ka']:.2f} kA".replace("-", "−"), "Pass" if r["passes"] else "**Fail**"]
        for r in df.iter_rows(named=True)], right=(1, 2, 3))


def count_tests() -> int:
    out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q"], cwd=REPO,
                         capture_output=True, text=True, check=True).stdout
    return int(re.search(r"(\d+) tests? collected", out).group(1))


def main():
    draw_oneline()
    draw_all()
    s1 = read("configurations").row(
        by_predicate=(pl.col("config") == "S1") & (pl.col("source_mva") == STRONG), named=True)
    values = {
        "pj_mva": f"{s1['limit_reached_mva']:.0f}",
        "board_mva": f"{source_mva_at(CONFIG['board']['sccr_ka'], 'F1'):.0f}",
        "inf_close": f"{fault_ka(inf, CABLE_OHM['F2']):.2f}",
        "close_350": f"{s1['close_in_ka']:.2f}",
        "end_350": f"{s1['branch_end_ka']:.2f}",
        "pj_short": f"{-s1['branch_margin_ka']:.2f}",
        "pdg5_mva": f"{source_mva_at(CONFIG['configs']['E2']['branch_limit_ka'], 'F2'):.0f}",
        "max_diff": "0.01" if read("fault_currents")["diff_pct"].abs().max() < 0.01 else None,
        "n_tests": count_tests(),
        "dss_python": version("dss-python"),
        "polars": version("polars"),
        "table:summary": summary(),
        "slowest_ms": f"{read('configurations')['main_clear_ms'].max():.0f}",
        "flat_ka": f"{max(main_pickup_ka(m, 1) for m in ('MTZ2', 'MPS')):.1f}",
        "table:verification": verification(),
        "table:tradeoff": tradeoff(),
        "table:faults": faults(),
        "table:thresholds": thresholds(),
        "table:duty": duty(),
    }
    if None in values.values():
        raise ValueError("solver and hand calculation differ by 0.01 % or more")
    text = TEMPLATE.read_text()
    for k, v in values.items():
        if "{{" + k + "}}" not in text:
            raise ValueError(f"unused value: {k}")
        text = text.replace("{{" + k + "}}", str(v))
    if left := re.findall(r"\{\{.*?\}\}", text):
        raise ValueError(f"unfilled placeholders: {left}")
    REPORT.write_text(text)
    print(REPORT.relative_to(REPO))


if __name__ == "__main__":
    main()
