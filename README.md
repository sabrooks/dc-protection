# Selective coordination in data centers under increasing utility fault levels

<img src="figures/dc-protection-one-pager.png" alt="One-page summary: a stronger utility can undo breaker selectivity, and the fix is a new feeder breaker plus a slower main. Eaton design E4b is preferred, with conditions" width="816">

When a utility connection gets stronger, do the breakers in a data center still trip in the right order?
This study tests one 480 V path with Schneider and Eaton breakers, from 100 to 350 MVA. Rising fault current
can invalidate a protection design even when every breaker keeps enough interrupting capacity.

- **The original Schneider design passes its published selectivity limit at 265 MVA.** The legacy Eaton
  design and its like-for-like modern replacement are not covered at any strength studied.
- **Both manufacturers fix it at the feeder.** The Schneider RJ and the larger-frame Eaton PDG6 are published as
  selective to 65 kA with their branch breakers.
- **Both fixes need the main retimed.** Switchboard faults then clear by 200 ms with Schneider. With
  Eaton, the fastest workable setting clears by 110 ms with a 6 ms margin (E4). The preferred setting clears by
  160 ms with a 52 ms margin (E4b), at 1.45 times the relative arc energy.

**[Read the report](report.md)**

![Fault current against each published selectivity limit](figures/fig2_source_strength.png)

Every feeder-to-branch limit is manufacturer verified. Main-to-feeder selectivity is manufacturer verified only for
the legacy Eaton design and calculated for the rest, so no design is claimed as fully coordinated. The path is a 1.2 MW portion of the
[10 MW data hall](https://github.com/sabrooks/dc-contingency).

## Reproduce

Requires [uv](https://docs.astral.sh/uv/). OpenDSS runs natively on macOS through
[DSS-Python](https://github.com/dss-extensions/DSS-Python).

```sh
uv sync
uv run python src/run_study.py      # writes the tables in results/
uv run python src/build_report.py   # figures and report.md
uv run pytest
```

## Layout

| Path | Purpose |
|---|---|
| `outline/` | Original project brief |
| `docs/devices.md` | Breakers, data sources, open issues and follow-up options |
| `cases.toml` | Sources, faults, ratings, trip times, Eaton curve points and the eight configurations |
| `model/lv_path.dss` | Source, transformer, cables and loads |
| `src/hand_check.py` | Independent fault currents and source-strength thresholds |
| `src/network.py` | Fault and load-flow solves, with the current through each device |
| `src/coordination.py` | Clearing times and margins |
| `src/events.py` | Event logic from the brief, tested with its illustrative times |
| `src/run_study.py` | Runs every case and writes the CSVs |
| `src/tcc.py`, `src/fig_oneline.py`, `src/fig_results.py` | Trip-curve bands and figures |
| `src/build_report.py` | Fills `report.template.md` to write `report.md` |
| `report.template.md` | Report narrative; edit this, not `report.md` |
| `results/` | Generated CSVs. `coordination-480V.md` is written by hand |

All network values are study assumptions for a synthetic system. Code is [MIT](LICENSE).
