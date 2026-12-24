"""Solve model/lv_path.dss for a three-phase fault or for normal load."""

import tomllib
from pathlib import Path

from dss import DSS

REPO = Path(__file__).resolve().parents[1]
MODEL = REPO / "model" / "lv_path.dss"
CONFIG = tomllib.loads((REPO / "cases.toml").read_text())

# Where each device measures current: element and terminal.
DEVICES = {
    "MV": ("Transformer.T1", 1),    # at 13.8 kV
    "M": ("Transformer.T1", 2),
    "A": ("Line.A", 1),
    "B": ("Line.B", 1),
    "A1": ("Line.A1", 1),
}


def _load_model(source_mva: float) -> None:
    DSS.AllowChangeDir = False
    DSS.Text.Command = f'Redirect "{MODEL}"'
    DSS.Text.Command = f"Edit Vsource.source MVAsc3={source_mva} MVAsc1={source_mva}"


def _solve() -> None:
    DSS.ActiveCircuit.Solution.Solve()
    if not DSS.ActiveCircuit.Solution.Converged:
        raise RuntimeError("power flow did not converge")


def _amps(element: str, terminal: int) -> float:
    """Highest phase-current magnitude at one terminal."""
    DSS.ActiveCircuit.SetActiveElement(element)
    e = DSS.ActiveCircuit.ActiveCktElement
    start = 2 * e.NumConductors * (terminal - 1)
    return max(e.CurrentsMagAng[start : start + 2 * e.NumPhases : 2])


def _device_amps() -> dict[str, float]:
    return {d: _amps(*where) for d, where in DEVICES.items()}


def solve_fault(fault: str, source_mva: float) -> dict:
    """Bolted three-phase fault with loads off. Returns amperes in the fault and in each device."""
    _load_model(source_mva)
    bus = CONFIG["faults"][fault]["bus"]
    DSS.Text.Command = f"New Fault.study phases=3 bus1={bus} r={CONFIG['fault_r_ohm']}"
    _solve()
    return {"fault": _amps("Fault.study", 1), "devices": _device_amps()}


def solve_load(source_mva: float) -> dict[str, float]:
    """Normal load, no fault. Returns amperes in each device."""
    _load_model(source_mva)
    for load in ("A1", "Aother", "B"):
        DSS.Text.Command = f"Edit Load.{load} enabled=yes"
    _solve()
    return _device_amps()
