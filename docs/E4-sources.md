# Eaton 480 V coordination checks

Verified 24 December 2026. Eaton's documents are copyrighted and not included here. Links go to Eaton's copies.

## Device cross-reference

All three are three-pole Power Defense breakers with 65 kA interrupting ratings at 480 V.

| Role | Eaton catalog | Frame and trip unit |
|---|---|---|
| Branch | [PDG23M0225B2NN](https://www.eaton.com/us/en-us/skuPage.PDG23M0225B2NN.html) | 225 A PXR10 LSI |
| E2 feeder | [PDG53M1200E2NN](https://www.eaton.com/us/en-us/skuPage.PDG53M1200E2NN.html) | 1,200 A PXR20 LSI |
| E3/E4 feeder | [PDG63M1600D4MN](https://www.eaton.com/us/en-us/skuPage.PDG63M1600D4MN.html) | 1,600 A PXR20D LSI with ARMS |

## Reproduce the selectivity lookup

[IA01200002E](https://www.eaton.com/content/dam/eaton/products/electrical-circuit-protection/molded-case-circuit-breakers/selective-coordination-application-paper-ia01200002e.pdf#page=11), January 2024, Table 1, page 11. Locate the 225 A row in the PDG2 PXR block. Read across to the following PXR columns. Margins equal the table limit minus available current at the branch breaker load terminals.

| Upstream trip range | Limit | 30.71 kA | 37.30 kA |
|---|---:|---:|---:|
| PDG5 500–1,200 A | 30 kA | −0.71 kA | −7.30 kA |
| PDG6 700–1,600 A | 65 kA | +34.29 kA | +27.70 kA |

A negative margin means the table does not guarantee selectivity there. Check low-current settings separately. The result covers only the feeder and branch. Table 9 addresses Series C/G and cannot establish Magnum to PDG6 timing.

## Curve index for E4

- [TD012068EN](https://www.eaton.com/content/dam/eaton/products/electrical-circuit-protection/molded-case-circuit-breakers/power-defense-molded-case-circuit-breakers/power-defense-time-current-curve-frame6-pd6-td012068en.pdf), November 2019. Use pages 5, 9 and 19 for PXR20D flat short delay, inverse short delay and instantaneous protection, respectively. Page 5 allows Ir = 1,200 A in the 700–1,600 A range. Nominal long-delay pickup is 110% of Ir. Page 19 gives a 17.5 kA fixed override with ±15% tolerance. Model this independently of adjustable delays. Keep the tested pair limit separate from the override pickup.
- [TD013172EN](https://www.eaton.com/content/dam/eaton/products/electrical-circuit-protection/circuit-breakers/magnum-pxr/magnum-pxr-tcc-td013172en-2023_05.pdf), March 2025. Confirm the installed Magnum trip unit. For PXR25 with I²t long delay, see pages 16–17 and 25–26. For PXR20, see pages 7–8 and 13–14. Check the main's fixed override and maintenance mode before reporting margins. No timing results are implied by this lookup.

## Original Eaton downloads

- [Magnum PXR](https://www.eaton.com/content/dam/eaton/products/electrical-circuit-protection/circuit-breakers/magnum-pxr/magnum-pxr-tcc-td013172en-2023_05.pdf)
- [Frame 6](https://www.eaton.com/content/dam/eaton/products/electrical-circuit-protection/molded-case-circuit-breakers/power-defense-molded-case-circuit-breakers/power-defense-time-current-curve-frame6-pd6-td012068en.pdf)
- [Coordination bulletin](https://www.eaton.com/content/dam/eaton/products/electrical-circuit-protection/molded-case-circuit-breakers/selective-coordination-application-paper-ia01200002e.pdf)
