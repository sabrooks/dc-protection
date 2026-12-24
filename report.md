# Selective coordination in data centers under increasing utility fault levels

**Protection study · 480 V distribution path · Schneider and Eaton · synthetic test system**

**Rising fault current can invalidate a protection design even when every breaker keeps enough interrupting
capacity.** Each breaker in this study is rated for its fault. Three of the five feeder and branch pairs are
still not covered by their manufacturer's selectivity limit at 350 MVA. This study finds where coverage is
lost on one 1.2 MW path, and what each manufacturer's fix costs.

- **The original Schneider design loses its selectivity coverage at 265 MVA** of utility strength.
- **Modernizing the Eaton breakers like for like is not enough.** The legacy pair is covered to 18 kA and its
  modern replacement to 30 kA. The smallest close-in fault studied is 30.7 kA.
- **Both manufacturers fix the branch pair at the feeder.** The Schneider RJ and the larger-frame Eaton PDG6 are
  covered to 65 kA. Even an infinitely strong utility gives only 40.76 kA there.
- **The Schneider fix creates a second problem.** The RJ clears a PDU fault more slowly, so the main must be
  retimed, which lengthens main-bus faults from 140 to 200 ms. Whether the PDG6 does the same is unknown,
  because its trip curve was not available.
- **The switchboard also runs out.** Its 42 kA rating is exceeded at 177 MVA.

No configuration is proven selective from end to end. Section 8 lists what is still open.

*Evidence labels: **[P]** published by the manufacturer, **[C]** calculated here, **[A]** study assumption.
Tables are generated from [`results/`](results) by `src/build_report.py`.*

## 1. Comparison at 350 MVA

| Case | Feeder → branch | Change | Branch selectivity [P] | Main to feeder | Feeder clears by [P] | Timing margin [C] | Healthy block B, PDU A fault |
|---|---|---|---|---|---|---|---|
| **S1** Schneider | PJ → JJ | Original design | **Not covered**, 36.3 kA | Unverified | 25 ms | 55 ms | Retained in timing model |
| **S2** Schneider | RJ → JJ | Feeder replaced | Covered, 65 kA | Unverified | 80 ms | 0 ms | At risk |
| **S3** Schneider | RJ → JJ | Feeder replaced, main retimed | Covered, 65 kA | Unverified | 80 ms | 60 ms | Retained in timing model |
| **E1** Eaton | HND → HKD | Legacy baseline | **Not covered**, 18 kA | Total, with conditions [P] | 26 ms | Not available | Retained if Eaton's conditions are met |
| **E2** Eaton | PDG5 → PDG2 | Modern replacement | **Not covered**, 30 kA | Unverified | 28 ms | Not available | Not established |
| **E3** Eaton | PDG6 → PDG2 | Improved selectivity | Covered, 65 kA | Unverified | No curve | Not available | Not established |
| **E4** Eaton | PDG6 → PDG2 | Timing optimization, pending curves | Covered, 65 kA | Unverified | No curve | Not available | Not established |

"Not covered" means the fault current exceeds the published limit. It does not predict that both
breakers will trip. "Feeder clears by" is the longest published time for a PDU A fault. If feeder A sticks, the
main must clear the fault and block B is lost in every case. **E4 has the same hardware as E3 and no results
of its own yet.** It is a placeholder for retiming once the PDG6 and Magnum PXR curves are checked.

## 2. The system

![Figure 1](figures/fig1_oneline.png)

The network, fault locations, sources and loads are the same for both manufacturers. All are study
assumptions [A]. The UPS is on maintenance bypass, so supply interruption is counted, not IT downtime.

| Fault | Location | 100 MVA | 350 MVA |
|---|---|---:|---:|
| F1 | Switchboard | 36.45 kA | 46.52 kA |
| F2 | PDU A, and close-in branch fault | 30.71 kA | 37.30 kA |
| F3 | Branch end | 23.53 kA | 26.69 kA |
| F4 | PDU B | 30.71 kA | 37.30 kA |

**Fault currents [C]** are bolted three-phase, rms symmetrical, from OpenDSS. An independent hand
calculation agrees within 0.01 %.

## 3. How strong can the utility get?

![Figure 2](figures/fig2_source_strength.png)

The governing case is a **close-in fault** at the branch breaker's load terminals, not one at the end of the
branch cable. At 350 MVA, a branch-end study alone would pass the PJ at 26.69 kA and miss the
1.00 kA shortfall at 37.30 kA.

![Figure 5](figures/fig5_selectivity_limits.png)

| Limit [P] | Value | Reached at [C] | Governing fault |
|---|---:|---|---|
| Eaton HND → HKD | 18 kA | 26 MVA, below the study range | Close-in branch |
| Eaton PDG5 → PDG2 | 30 kA | 91 MVA, below the study range | Close-in branch |
| Existing switchboard [A] | 42 kA | 177 MVA | Switchboard |
| Schneider PJ → JJ | 36.3 kA | 265 MVA | Close-in branch |
| MV recloser | 16 kA | 382 MVA, above the study range | 13.8 kV bus |
| Schneider RJ → JJ | 65 kA | Never on this network | Close-in branch |
| Eaton PDG6 → PDG2 | 65 kA | Never on this network | Close-in branch |

## 4. Schneider: change the feeder breaker

![Figure 3](figures/fig3_feeder_tcc.png)

The PJ has a fixed override near 10 kA, so it trips quickly for a PDU fault. The RJ's override is near 48 kA,
above every fault it sees here. That lets it wait for the branch breaker, but it also means a
PDU fault clears on short-time delay: **by 80 ms instead of 25 ms**.

![Figure 4](figures/fig4_main_retiming.png)

With the main's delay unchanged (S2), its earliest trip and the RJ's latest clearing are both 80 ms.
That is not a predicted failure, but it leaves no margin.

**Acceptance criterion.** The margin must be greater than zero, where

> margin = main's minimum trip time − feeder's maximum clearing time

The published times already include trip-unit tolerance and breaker opening [P], so nothing is added.

### Options for restoring the margin

![Figure 7](figures/fig7_margin_heatmap.png)

The Eaton rows show feeder clearing times only. Section 5 explains why.

| Option | Result |
|---|---|
| Increase the main's delay to 0.2 s (S3) | **60 ms margin [C].** Switchboard faults clear by 200 ms instead of 140 ms |
| Reduce the feeder's delay | Not possible. The RJ is already at its minimum setting |
| Use an I²t short-time curve | No help at 350 MVA. The ramp ends at 10 × Ir, or 32 kA for the main [P], below the 37.30 kA fault |
| Rely on the RJ's override | Not possible. It is certain to operate only from 55.2 kA [P] |
| Zone selective interlocking | Left for follow-up work |

S3 clears main-bus faults faster than any other RJ setting with a positive margin. **The cost is 60 ms more
fault duration at the switchboard.** At the same current, incident energy rises roughly in
proportion to clearing time, about 43 %. This study does not calculate arc flash.

![Figure 6a](figures/fig6a_timeline.png)

## 5. Eaton: modernizing is not the same as fixing

**E1, legacy baseline.** The HND and HKD pair is selective to 18 kA [P], below every fault in this study,
including the branch end at 100 MVA.

![Figure 6b](figures/fig6b_eaton_tcc.png)

The curves show why changing the HND's delay does not help. Its fixed override is 14 kA ±15 % [P], so it is
certain to act above 16.1 kA. Its delay setting, even at the 300 ms maximum, no longer matters. In that region the
HND and HKD bands overlap. The curves use prospective current. The HKD can limit the current
that actually flows, so they do not predict which breakers trip. Eaton's 18 kA limit governs.

**E2, modern replacement.** The PDG5 and PDG2 pair is selective to 30 kA [P], reached at 91 MVA. The
PDG5 has a similar override, 14.4 kA ±15 % [P]. This is the same kind of limit as the Schneider PJ.

**E3, improved selectivity.** Moving to the larger PDG6 frame raises the published limit to 65 kA [P]. The
design uses a 1,600 A breaker set to 1,200 A [A]. That setting and the conductor protection need checking.

**E4, timing optimization, is pending.** No timing is estimated for it.

### Main to feeder

| Pair | Manufacturer result | Timing |
|---|---|---|
| Magnum PXR → HND | Total [P], if the main's instantaneous trip is off and settings are suitable | HND clears by 26 ms at 350 MVA [P] |
| Magnum PXR → PDG5 | Unverified | PDG5 clears by 28 ms at 350 MVA [P] |
| Magnum PXR → PDG6 | Unverified | No curve available |

A margin also needs the main's minimum trip time, and no readable copy of the Magnum PXR curve was found.
So **no Eaton margin is calculated**. The requirement is known, though: at 350 MVA, the main must not trip
before 26 ms with the HND, or 28 ms with the PDG5.

**Why not a current-limiting branch breaker?** An earlier version of this study used Eaton's LCL, which is
published as selective with the HND to 65 kA. It is kept only as a historical comparison. Eaton's November
2022 software notes removed it from new panelboards and switchboards because it is no longer permitted in
UL assemblies.

## 6. Equipment ratings

| Equipment | Fault current [C] | Rating [P] | Margin | Result |
|---|---:|---:|---:|---|
| Board, existing [A] | 46.52 kA | 42 kA | −4.52 kA | **Fail** |
| Board, alternative [A] | 46.52 kA | 65 kA | 18.48 kA | Pass |
| G&W Viper-ST, SEL-651R | 14.64 kA | 16 kA | 1.36 kA | Pass |
| Schneider MasterPacT MTZ2-32 H1, MicroLogic 6.0 X | 46.52 kA | 65 kA | 18.48 kA | Pass |
| Schneider PowerPacT PJL36120U44A, MicroLogic 6.0 A | 46.52 kA | 65 kA | 18.48 kA | Pass |
| Schneider PowerPacT RJF36120U44A, MicroLogic 6.0 A | 46.52 kA | 65 kA | 18.48 kA | Pass |
| Schneider PowerPacT JJL36225 | 37.30 kA | 65 kA | 27.70 kA | Pass |
| Eaton Magnum PXR MPS-8XX, 3,200 A | 46.52 kA | 85 kA | 38.48 kA | Pass |
| Eaton HND312T32W, Digitrip RMS 310 | 46.52 kA | 65 kA | 18.48 kA | Pass |
| Eaton HKD3225 | 37.30 kA | 65 kA | 27.70 kA | Pass |
| Eaton PDG53M1200E2NN, PXR 20 | 46.52 kA | 65 kA | 18.48 kA | Pass |
| Eaton PDG23M0225B2NN, PXR 10 | 37.30 kA | 65 kA | 27.70 kA | Pass |
| Eaton PDG63M1600D4MN, PXR 20D | 46.52 kA | 65 kA | 18.48 kA | Pass |

**Every breaker passes, and only the existing 42 kA switchboard fails.** Passing this check says nothing about
selectivity: the PJ, HND and PDG5 all pass it. The switchboard needs a higher rating, because changing breakers or
settings does not fix it. This is a symmetrical-current screen and does not include X/R adjustments.

## 7. Comparing the strategies

![Figure 8](figures/fig8_strategies.png)

**The two problems have the same shape.** A feeder with a low fixed override trips quickly, but cannot wait for the
branch breaker. With both manufacturers, moving to a different feeder frame raises the published limit to 65 kA.

**The evidence is not equal.** For Schneider, the cost of the fix can be calculated: retiming the main and 60 ms
more fault duration at the switchboard. For Eaton, the PDG6 fixes the branch pair on paper, but its effect on
the main is unknown. That is missing data, not an advantage or a fault.

## 8. Conclusions and open items

**Use S3 and E3 as the design candidates.** S3 has a positive calculated margin but no manufacturer result
for its main. E3 has neither. E2 should not be built as drawn for this fault level.

| Open item | Affects |
|---|---|
| MTZ2 with PJ or RJ: no manufacturer selectivity result found | S1, S2, S3 |
| Main's MicroLogic 6.0 X times assumed equal to the published 6.0 A times | S1, S2, S3 |
| Minimum RJ delay for use with the JJ is not published. At 0.1 s, the main would need 0.3 s | S2, S3 |
| Magnum PXR trip band (TD013172EN) | E1, E2, E3, E4 |
| PDG6 trip curve and override, and its 1,200 A setting | E3, E4 |
| Magnum PXR with PDG5 or PDG6: no manufacturer selectivity result | E2, E3, E4 |
| January 2024 Eaton tables not read directly here; values supplied by the project owner | E1, E2, E3, E4 |
| PDG2 catalog number and its 65 kA rating with PXR 10 | E2, E3, E4 |

## 9. Method and evidence

| Evidence | Source |
|---|---|
| Schneider branch limits [P] | Bulletin 0100DB0501, November 2016, Table 15, page 43 |
| Schneider trip times and overrides [P] | Catalog 0612CT0101, 2012 revision |
| Eaton legacy branch limit [P] | IA01200002E, January 2024, Table 2, page 24. The August 2016 revision gives the same 18 kA |
| Eaton Power Defense branch limits [P] | IA01200002E, January 2024, Table 1, page 11 |
| Eaton main and HND [P] | IA01200002E, January 2024, Table 9, page 55 |
| Eaton feeder and branch curves [P] | TD012029EN, TD012067EN and TD012034EN, read from the vector drawings |
| Fault currents, thresholds and margins [C] | OpenDSS model and Python, checked by 55 automated tests |
| Network, loads and curve settings [A] | `cases.toml` and `model/lv_path.dss` |

Links, ratings and caveats are in [devices and sources](docs/devices.md).

**Out of scope.** ZSI, arc-flash energy, ground faults, motor contribution, recloser settings and an ETAP
comparison. No ETAP results are claimed.

**Reproduce.** See [README](README.md). Built with DSS-Python 0.15.7 and Polars 2.2.0.
