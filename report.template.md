# Selective coordination in data centers under increasing utility fault levels

**Protection study · 480 V distribution path · Schneider and Eaton · synthetic test system**

**Rising fault current can invalidate a protection design even when every breaker keeps enough interrupting
capacity.** Each breaker in this study is rated for its fault. Three of the five feeder and branch pairs are
still not covered by their manufacturer's selectivity limit at 350 MVA. This study finds where coverage is
lost on one 1.2 MW path, and what each manufacturer's fix costs.

- **The original Schneider design loses its selectivity coverage at {{pj_mva}} MVA** of utility strength.
- **Modernizing the Eaton breakers like for like is not enough.** The legacy pair is covered to 18 kA and its
  modern replacement to 30 kA. The smallest close-in fault studied is 30.7 kA.
- **Both manufacturers fix the branch pair at the feeder.** The Schneider RJ and the larger-frame Eaton PDG6 are
  covered to 65 kA. Even an infinitely strong utility gives only {{inf_close}} kA there.
- **Both fixes need a second step.** With the new feeder, neither main keeps a positive timing margin at its
  original 0.1 s setting. Retiming fixes that. Main-bus faults then clear by 200 ms with Schneider (S3).
  With Eaton, the fastest workable setting clears them by 110 ms with a 6 ms margin (E4). The preferred setting
  takes 160 ms and has a 52 ms margin (E4b).
- **The switchboard also runs out.** Its 42 kA rating is exceeded at {{board_mva}} MVA.

No configuration is proven selective from end to end. Section 8 lists what is still open.

*Evidence labels: **[P]** published by the manufacturer, **[C]** calculated here, **[A]** study assumption.
Tables are generated from [`results/`](results) by `src/build_report.py`.*

## 1. Comparison at 350 MVA

{{table:summary}}

"Not covered" means the fault current exceeds the published limit. It does not predict that both
breakers will trip. The PDU fault is a bolted fault at PDU A. "Smallest margin" is the least at any current
from the main's short-time pickup up to that fault, and is the value the acceptance criterion uses. If feeder A
sticks, the main must clear the fault and healthy block B is lost in every case.

## 2. The system

![Figure 1](figures/fig1_oneline.png)

The network, fault locations, sources and loads are the same for both manufacturers. All are study
assumptions [A]. The UPS is on maintenance bypass, so supply interruption is counted, not IT downtime.

{{table:faults}}

**Fault currents [C]** are bolted three-phase, rms symmetrical, from OpenDSS. An independent hand
calculation agrees within {{max_diff}} %.

## 3. How strong can the utility get?

![Figure 2](figures/fig2_source_strength.png)

The governing case is a **close-in fault** at the branch breaker's load terminals, not one at the end of the
branch cable. At 350 MVA, a branch-end study alone would pass the PJ at {{end_350}} kA and miss the
{{pj_short}} kA shortfall at {{close_350}} kA.

![Figure 5](figures/fig5_selectivity_limits.png)

{{table:thresholds}}

## 4. Schneider: change the feeder breaker

![Figure 3](figures/fig3_feeder_tcc.png)

The PJ has a fixed override near 10 kA, so it trips quickly for a PDU fault. The RJ's override is near 48 kA,
above every fault it sees here. That lets it wait for the branch breaker, but it also means a
PDU fault clears on short-time delay: **by 80 ms instead of 25 ms**.

![Figure 4](figures/fig4_main_retiming.png)

With the main's delay unchanged (S2), its earliest trip and the RJ's latest clearing are both 80 ms.
That is not a predicted failure, but it leaves no margin.

**Acceptance criterion.** The margin must be greater than zero at every current, where

> margin = main's minimum trip time − feeder's maximum clearing time

The published times already include trip-unit tolerance and breaker opening [P], so nothing is added.

### Options for restoring the margin

![Figure 7](figures/fig7_margin_heatmap.png)

| Option | Result |
|---|---|
| Increase the main's delay to 0.2 s (S3) | **60 ms margin [C].** Switchboard faults clear by 200 ms instead of 140 ms |
| Reduce the feeder's delay | Not possible. The RJ is already at its minimum setting |
| Use an I²t short-time curve | No help at 350 MVA. The ramp ends at 10 × Ir, or 32 kA for the main [P], below the {{close_350}} kA fault |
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
certain to act above 16.1 kA, and its delay setting no longer matters. There the HND and HKD bands overlap.

**Overlapping bands do not settle the question.** The curves use prospective current, and a branch breaker can
limit the current that actually flows. Eaton's tests include that effect, so the published limits govern. The
PDG6 shows the difference: its override is certain above 20.1 kA, yet Eaton lists it as selective with the PDG2
to 65 kA.

**E2, modern replacement.** The PDG5 and PDG2 pair is selective to 30 kA [P], reached at {{pdg5_mva}} MVA.

**E3, improved selectivity.** Moving to the larger PDG6 frame raises the published limit to 65 kA [P]. The
design uses a 1,600 A breaker set to 1,200 A, which is within its published 700 to 1,600 A range [P].

### Main to feeder

At a bolted PDU fault the PDG6's override clears it by 23 ms, well before the main can trip at 60 ms. **The weak
spot is at lower current.** Between about 12 and 20 kA, the main can pick up but the PDG6's override is not
certain to act. The PDG6 may then take its full 60 ms short delay, which leaves no margin. Arcing or
higher-impedance faults can fall in this range.

![Figure 6c](figures/fig6c_eaton_retiming.png)

**The retimed main** is a 3,200 A Magnum MPS-832 with a PXR 25 LSIG trip unit, flat short delay (I²t off) and
adjustable instantaneous off. The PXR 25 sets its delay in 10 ms steps [P]. The PXR 20 has no setting between 0.1
and 0.2 s [P].

| Main delay | Tolerance [P] | Main can trip from [P] | Smallest margin [C] | Bus fault clears by [P] |
|---|---:|---:|---:|---:|
| 0.10 s (E3) | +0/−40 % | 60 ms | 0 ms | 100 ms |
| **0.11 s (E4)** | +0/−40 % | 66 ms | **6 ms** | **110 ms** |
| 0.15 s | +0/−40 % | 90 ms | 30 ms | 150 ms |
| **0.16 s (E4b)** | **+0/−30 %** | 112 ms | **52 ms** | **160 ms** |
| 0.20 s | +0/−20 % | 150 ms, as drawn | 90 ms | 200 ms |

At 0.20 s, the printed tolerance gives 160 ms. The study uses the drawn 150 ms because it is less favourable.

**E4 is the minimum feasible setting.** At 0.11 s it is the fastest main with a positive margin at every current, the
same rule that gives S3.

**E4b is the preferred design candidate.** Moving to 0.16 s adds 46 ms of margin for 50 ms more clearing time. The longer
delay alone would add 30 ms. The other 16 ms comes from the tighter tolerance, which changes at exactly 0.16 s. That
last 10 ms step, from 0.15 s, therefore gains 22 ms of margin.

E4b suits a design that values margin over clearing speed. Its margin is close to S3's 60 ms, and bus faults clear
40 ms sooner. It remains subject to full coordination, equipment withstand and arc-flash checks. Compared with E4,
bus faults can last about 45 % longer, and incident energy rises roughly in proportion.

The main's maintenance mode must also be off in normal operation. The MPS-832 has no
fixed instantaneous trip [P]. Eaton lists the Magnum and HND as totally coordinated [P], with suitable settings.
**Its bulletin has no result for the Magnum with the PDG5 or PDG6**, so those margins are calculated only.

**Why not a current-limiting branch breaker?** An earlier version of this study used Eaton's LCL, which is
published as selective with the HND to 65 kA. It is kept only as a historical comparison. Eaton's November
2022 software notes removed it from new panelboards and switchboards because it is no longer permitted in
UL assemblies.

## 6. Equipment ratings

{{table:duty}}

**Every breaker passes, and only the existing 42 kA switchboard fails.** Passing this check says nothing about
selectivity: the PJ, HND and PDG5 all pass it. The switchboard needs a higher rating, because changing breakers or
settings does not fix it. The Magnum main also has an 85 kA short-time withstand rating [P]. This is a symmetrical-current screen and does not include X/R adjustments.

## 7. Comparing the strategies

![Figure 8](figures/fig8_strategies.png)

**The path is the same for both.** Replacing the feeder fixes the branch pair, then the main must be retimed. A
like-for-like modern replacement (E2) fixes neither.

**The cost differs.** The RJ waits out its short delay for every fault, so its main must wait 0.2 s. The PDG6
clears high faults on its override, so its main can stay faster. E4 is the fastest of the three but has only 6 ms of
margin. E4b and S3 have similar margins, 52 and 60 ms, and E4b clears bus faults by 160 ms rather than 200 ms.

This compares two sets of published data and assumed settings, not the two manufacturers in general.

## 8. Conclusions and open items

**S3 and E4b are the design candidates.** Both are covered at the branch and have a positive calculated margin at
every current. E4 also meets the criterion and marks the fastest feasible setting, but with little room. None of the
three has a manufacturer result between the main and the feeder. E2 should not be built as
drawn for this fault level.

| Open item | Affects |
|---|---|
| MTZ2 with PJ or RJ: no manufacturer selectivity result found | S1, S2, S3 |
| Main's MicroLogic 6.0 X times assumed equal to the published 6.0 A times | S1, S2, S3 |
| Minimum RJ delay for use with the JJ is not published. At 0.1 s, the main would need 0.3 s | S2, S3 |
| Magnum PXR with PDG5 or PDG6: no manufacturer selectivity result | E2, E3, E4, E4b |
| Switchboard withstand time is not specified. A 3-cycle (50 ms) rating would be shorter than every main clearing time here | All |
| Arc-flash energy at the switchboard | S3, E4, E4b |
| Ground-fault settings of the LSIG main | E1, E2, E3, E4, E4b |
| Branch settings for low-level faults, which the selectivity tables do not cover | All |
| Conductor protection with a 1,600 A feeder frame set to 1,200 A | E3, E4, E4b |

## 9. Method and evidence

| Evidence | Source |
|---|---|
| Schneider branch limits [P] | Bulletin 0100DB0501, November 2016, Table 15, page 43 |
| Schneider trip times and overrides [P] | Catalog 0612CT0101, 2012 revision |
| Eaton legacy branch limit [P] | IA01200002E, January 2024, Table 2, page 24. The August 2016 revision gives the same 18 kA |
| Eaton Power Defense branch limits [P] | IA01200002E, January 2024, Table 1, page 11 |
| Eaton main and HND [P] | IA01200002E, January 2024, Table 9, page 55 |
| Eaton feeder and branch curves [P] | TD012029EN, TD012067EN, TD012068EN and TD012034EN, read from the vector drawings |
| Magnum main bands [P] | TD013172EN, March 2025, pages 7 and 16 |
| Fault currents, thresholds and margins [C] | OpenDSS model and Python, checked by {{n_tests}} automated tests |
| Main breaker, trip unit and delay choices [A] | Project owner's specification: MPS-832, PXR 25 LSIG |
| Network, loads and curve settings [A] | `cases.toml` and `model/lv_path.dss` |

Links, ratings and caveats are in [devices and sources](docs/devices.md).

**Out of scope.** ZSI, arc-flash energy, ground faults, motor contribution, recloser settings and an ETAP
comparison. No ETAP results are claimed.

**Reproduce.** See [README](README.md). Built with DSS-Python {{dss_python}} and Polars {{polars}}.
