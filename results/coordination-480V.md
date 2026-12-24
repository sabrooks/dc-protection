# 480 V breaker selectivity • dc-protection

24 December 2026 · 60 Hz · Three-phase short-circuit screen

Keep the PJ as the baseline. Model an RJ as the revised feeder. A fault at the end of the branch alone would miss the PJ’s 1.00 kA shortfall for a close-in fault.

| Upstream → downstream | Required at downstream load terminals | At study fault | Published limit | Result |
|---|---:|---:|---:|---|
| PJ 1,200 A → JJ 225 A | 37.30 kA | 26.69 kA | 36.3 kA | Branch end covered by table. Terminal exceeds limit |
| RJ 1,200 A → JJ 225 A | 37.30 kA | 26.69 kA | 65 kA | Both covered with 27.70 kA terminal margin |
| MTZ2-32 H1 → PJ | 46.52 kA | 37.30 kA | Unverified | Open |
| MTZ2-32 H1 → RJ | 46.52 kA | 37.30 kA | Unverified | Open |

Currents are supplied study values. The downstream terminal current governs each pair. Exceeding a table limit means selectivity is unproven there. It does not predict simultaneous trips.

## Device record

- Branch [JJL36225](https://www.se.com/us/en/product/JJL36225/) · thermal-magnetic, three poles.
- Baseline [PJL36120U44A](https://www.se.com/us/en/product/PJL36120U44A/) · MicroLogic 6.0 A, three poles, lugs.
- Alternative [RJF36120U44A](https://www.se.com/us/en/product/RJF36120U44A/) · MicroLogic 6.0 A, three poles, busbar. Verify switchboard fit and terminations before specifying. Both feeders have 65 kA interrupting ratings at 480 V, above 46.52 kA on a symmetrical-current screen. Check X/R and assembly ratings separately. A 42 kA board remains inadequate.
- Main · MasterPacT MTZ2-32 H1, 3,200 A, MicroLogic 6.0 X, instantaneous OFF as proposed. Confirm the complete catalog number and assembly. Schneider Digest Table 7.144 places this H1 frame under ANSI/UL 1066. Do not substitute a UL 489 NW row or treat withstand as a pair limit.

## Basis and remaining checks

[Schneider 0100DB0501](https://www.se.com/us/en/download/document/0100DB0501/), November 2016, Appendix B, Table 15, printed page 43. Use the 1,200 A PJ and RJ rows and JJ column in the 250 A frame table. Page 44 covers the J trip-unit note. Page 3 assumes upstream devices already closed and adjustable instantaneous OFF where available, otherwise maximum. Apply this to the feeder for the branch comparison. Retain fixed overrides. No numeric minimum short-time delay was established for these pairs. Check actual short-time and long-time bands separately.

[Schneider NEMA Selectivity Tool](https://tools.se.app/nema-selectivity/), Beta v2.0, refresh 4 December 2026. Login required. No live result obtained. Check both main combinations at 480 V and 46.52 kA, recording the configuration, delay, override and any restrictions. The bulletin’s Appendix C covers ANSI devices and does not establish the mixed MTZ2 / PowerPacT pairs. Hold any full-path selectivity claim until confirmed.
