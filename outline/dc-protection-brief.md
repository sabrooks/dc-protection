# Can a feeder fault take down both data hall blocks?

**dc-protection · Project brief**  
Short-circuit duty, selective coordination and breaker failure on a 480 V data center distribution path

A stronger utility connection can change which breakers trip for the same downstream fault. Model a feeder fault that should isolate one block. Determine whether the main breaker also trips, how much healthy load loses its supply, and whether the switchboard rating still covers the available fault current.

**Decisions for the report**

1. Does a 42 kA switchboard pass the available-current screen under both utility conditions?
2. Can the feeder clear a fault before the main commits to tripping?
3. If the feeder breaker sticks, which device clears the fault and what else loses power?

The project uses a synthetic system. All numbers below are assumptions or calculated benchmarks. No ETAP or OpenDSS results are claimed.

## 1. Build one radial path

Study a 1.2 MW portion of one supply path in the [10 MW data hall](https://github.com/sabrooks/dc-contingency). Assume the UPS is on maintenance bypass. Stop at the equipment fed by this path. Count interrupted supply separately from actual IT downtime, which depends on the second path and equipment ride-through.

```mermaid
flowchart TD
    S["13.8 kV utility"] --> R["MV breaker and 50/51 relay"]
    R --> T["T1 · 2,500 kVA · Δ to grounded Y"]
    T --> M["M · 3,200 A main"]
    M --> B["F1 · 480 V switchboard"]
    B --> A["A · 1,200 A feeder"]
    B --> C["B · 1,200 A feeder"]
    A --> P["F2 · PDU A bus"]
    C --> Q["F4 · PDU B bus"]
    P --> D["A1 · 225 A branch"]
    D --> L["F3 · 100 kW load"]
    P --> O["Other A loads · 500 kW"]
    Q --> H["Healthy B loads · 600 kW"]
```

A and B are adjacent feeders on the same board. Each PDU is a 480 V distribution bus without another transformer. F1–F4 identify fault locations. The 500 kW group represents other branches aggregated for load accounting.

| Input | Study assumption |
|---|---|
| Utility | 60 Hz, 1.00 pu, 100 and 500 MVA three-phase short-circuit strength, X/R = 10 |
| T1 | 13.8 kV delta to 480Y/277 V, solidly grounded neutral, 5.75% impedance, X/R = 8, nominal tap |
| T1 positive sequence | Total winding R = 0.7132%, leakage X = 5.7056%. Split R equally between windings |
| M and switchboard | Negligible connection impedance. Assembly SCCR 42 kA rms symmetrical at 480 V. Evaluate 65 kA alternative |
| Each feeder | Total positive-sequence impedance 2 + j1 milliohms per phase |
| A1 branch | Additional 4 + j1 milliohms per phase |
| Loads | Balanced, 0.98 lagging power factor. No generator, motor or inverter fault contributions |
| Protection | MV phase overcurrent relay, LV electronic trip units. Record device interrupting ratings independently of the assembly SCCR |

Use the specified impedances as equivalents for a synthetic network. Omit shunt capacitance, magnetizing current and load admittance for the benchmark fault cases. At nominal voltage, the separate load-flow check gives 123 A on A1, 736 A per feeder and 1,473 A at M before losses.

## 2. Establish the fault-current benchmarks

Begin with eight bolted three-phase faults, one at each location under each utility condition. Use the same prefault voltage and impedance assumptions for the independent calculation and DSS-Python. Check the model before introducing trip logic.

| Fault | Intended primary | Backup if primary fails | 100 MVA source | 500 MVA source |
|---|---|---|---:|---:|
| F1 · Switchboard | M | MV relay and breaker | 36.45 kA | 48.11 kA |
| F2 · PDU A | A | M | 30.71 kA | 38.28 kA |
| F3 · Branch end | A1 | A | 23.54 kA | 27.11 kA |
| F4 · PDU B | B | M | 30.71 kA | 38.28 kA |

**Independent check.** Use a 2.5 MVA, 480 V base. The base impedance is 0.09216 Ω. Convert each impedance magnitude and X/R ratio to a complex number before adding.

```python
from cmath import rect
from math import atan, sqrt

def fault_ka(source_mva, cable_ohm=0j):
    source_pu = rect(2.5 / source_mva, atan(10))
    transformer_pu = rect(0.0575, atan(8))
    z_ohm = (source_pu + transformer_pu) * 0.09216 + cable_ohm
    return 0.480 / (sqrt(3) * abs(z_ohm))
```

Use 0j for F1, 0.002 + 0.001j for F2 and F4, and 0.006 + 0.002j for F3. The infinite-source limit at F1 is 52.30 kA. Investigate differences over 1% under matched assumptions. Record any small nonzero fault resistance used by the solver.

**Duty finding to test.** The strong source exceeds the board rating by 6.11 kA. A 65 kA assembly clears this three-phase screening threshold. Changing a trip delay does not change the available fault current. Check each breaker against the available duty at its own installation point. For example, feeder A sits at F1 even when it protects a cable terminating at F2.

Keep assembly SCCR, individual breaker interrupting ratings and short-time withstand separate. Leave missing ratings unverified. A complete equipment evaluation requires applicable device standards, X/R adjustments, rated voltage, contribution timing and any documented series ratings.

## 3. Reproduce a selectivity problem

**Start with F2.** Both A and M carry about 30.71 kA with the weaker source and 38.28 kA with the stronger source. Use a synthetic 35 kA main instantaneous threshold between those values to create a repeatable test.

| Case | What to model | What to look for |
|---|---|---|
| F2, weak source | A operates instantaneously. M is in its short-time region | A clears before M trips. B retains 600 kW of supply |
| F2, strong source | Both A and M enter their instantaneous regions | Check whether M can issue a trip before A clears. Overlapping bands leave selectivity unproven |
| F2, revised protection | Evaluate a documented selective device pair or zone-selective interlocking | A isolates the fault while M remains available as backup |
| F2, A fails to open | A issues a trip but fault current persists | M must clear. Report the additional delay and loss of the healthy B feeder |
| F1, revised protection | Repeat the main bus fault | Quantify any increase in clearing time at the board |

The 35 kA threshold is a software test fixture. For a device-specific conclusion, select a real breaker family, frame, sensor and trip unit. Cite the curve revision, instantaneous override and tested selectivity limit. Check short-time withstand and flag any increase in exposure for a separate arc-flash review.

### Smallest useful timing test

For the strong-source F2 case, assume A issues a trip at 20 ms and clears at 50 ms. Give M a 30 ms trip command in the baseline and a 150 ms command in the revised timing test. Assume M takes 50 ms from command to clearing and committed commands latch.

- **Baseline.** M commits at 30 ms, before A clears. M opens at 80 ms, interrupting the healthy 600 kW feeder too.
- **Revised.** A clears at 50 ms. M resets before issuing a trip. The nominal margin is 100 ms.
- **Stuck A.** M issues its command at 150 ms and clears at 200 ms. The entire 1.2 MW path loses supply.

Use these illustrative times as unit tests for event logic. Replace them with curve-based times for the engineering analysis. Never add breaker opening time to a curve that already gives total clearing time.

## 4. Generate the coordination plots

For each fault, use current through each device. Compare the earliest upstream trip commitment with the latest downstream total clearing time. Report the margin in milliseconds. Treat missing data or overlapping tolerances as unresolved unless tested manufacturer data establishes selectivity.

| Plot | Required annotations |
|---|---|
| A1 versus A | Branch load, F3 current range and short-time overlap |
| A versus M | F2 current range, main instantaneous threshold and existing versus revised response |
| M versus MV relay | F1 current range and MV relay plus breaker clearing time, referred to 480 V for balanced faults |
| MV relay versus T1 | Full-load current, inrush envelope and through-fault damage limit where documented |

Plot current in primary amperes on a declared voltage base and time in seconds on log-log axes. Use bands for tolerances. Identify every synthetic curve. Do not infer sub-cycle selectivity from curve separation alone.

## 5. Scope and validation

**First release.** Run the eight three-phase cases, compare existing and proposed protection, and replay the stuck-feeder event. Solve explicit snapshot faults with DSS-Python on macOS. Process events in Python and export the case table with Polars and static figures with Matplotlib.

**Second release.** Add line-to-line, line-to-ground, double-line-to-ground and resistive ground faults. Define negative- and zero-sequence impedances, return paths and CT locations first. For a secondary ground fault, check LV residual current and individual MV phase currents. The delta winding blocks zero-sequence line current from reaching the MV source. Do not credit an MV residual element as backup for that LV fault without a valid sensing path.

**ETAP comparison.** If available, reproduce F1 and F2 at both source strengths in ETAP. Match fault method, prefault voltage, transformer impedance, conductor data and machine contributions. Compare symmetrical current, current seen by each device and Star sequence of operation. Explain any difference between a snapshot calculation and ANSI duty results. Label the benchmark pending until actually run.

## 6. Publish the study

Deliver a short Markdown report with the one-line, fault-duty table, TCCs and one timing chart showing the three F2 outcomes. Put the calculation script, DSS circuit, device data and tests alongside the report. Include traceable references for each manufacturer curve.

**Finish when** the hand checks agree with the solver, F2 and F4 are symmetric, all three event tests pass, and the report separates the board rating decision from the protection decision. End with the amount of healthy load interrupted in each case and any remaining uncertainty.

### Technical references

- [EPRI OpenDSS — Fault studies and snapshot faults](https://opendss.epri.com/FaultStudies1.html)
- [DSS-Python — macOS installation and API](https://dss-extensions.org/DSS-Python/)
- [ETAP — ANSI/IEEE short-circuit analysis](https://etap.com/short-circuit/short-circuit-software-ansi-ieee)
- [ETAP Star — Protective device coordination](https://etap.com/product/star-protective-device-coordination-software)
- [Eaton Bussmann — Selecting Protective Devices handbook](https://www.eaton.com/content/dam/eaton/products/electrical-circuit-protection/fuses/technical-literature/bus-ele-an-3002-spd.pdf#page=119)
