# Selected devices and data sources

Values used in `cases.toml`, checked 2026-12-24. Schneider's own site refused automated downloads, so
the tables were read from distributor-hosted copies. Confirm them against current Schneider documents
before relying on them.

| Device | Selection | Interrupting rating | Other data used |
|---|---|---|---|
| MV | G&W Viper-ST, SEL-651R | 16 kA sym [1] | None: no clearing time or curve yet |
| Schneider main | MasterPacT MTZ2-32 H1, MicroLogic 6.0 X | 65 kA at 480 V [2] | 65 kA short-time withstand, no built-in override [2] |
| Schneider feeder, S1 | PowerPacT PJ, PJL36120U44A | 65 kA at 480 V [3] | Override 10 kA ±10% [4] |
| Schneider feeder, S2–S3 | PowerPacT RJ, RJF36120U44A | 65 kA at 480 V [4] | Override 48 kA ±15% [4] |
| Schneider branch | PowerPacT JJL36225 | 65 kA at 480 V [5] | Magnetic trip 2,250 A, hold 1,125 A [5] |
| Eaton main | Magnum PXR MPS-8XX, 3,200 A | 85 kA class [9] | None |
| Eaton feeder, E1 | HND312T32W, 1,200 A, Digitrip RMS 310 | 65 kA at 480 V [10] | Override 14 kA ±15%, trip curve [11] |
| Eaton branch, E1 | HKD3225 | 65 kA at 480 V [9] | Trip curve [12] |
| Eaton feeder, E2 | PDG53M1200E2NN, 1,200 A, PXR 20 | 65 kA at 480 V [13] | Override 14.4 kA ±15%, trip curve [13] |
| Eaton feeder, E3–E4 | PDG63M1600D4MN, 1,600 A, PXR 20D, set to 1,200 A | 65 kA at 480 V, from a search excerpt | None |
| Eaton branch, E2–E4 | PDG23M0225B2NN, 225 A, PXR 10 | 65 kA at 480 V, from the project owner | Override 2.1 kA ±15% [14], not used |

The PDG5 catalog number was chosen here to match the 1,200 A PXR case. No separate listing was found for the
PDG2 number.

Both Schneider feeders use MicroLogic 6.0 A. At or above the override, they clear within 25 ms [4].

**Short-time element,** I²t off, from the MicroLogic 6.0 A tables [4]:

| Delay setting | 0 | 0.1 s | 0.2 s | 0.3 s | 0.4 s |
|---|---:|---:|---:|---:|---:|
| Minimum trip | 20 ms | 80 ms | 140 ms | 230 ms | 350 ms |
| Maximum clearing | 80 ms | 140 ms | 200 ms | 320 ms | 500 ms |

The main's MicroLogic 6.0 X is assumed to match. A search excerpt of its guide [6] agrees on the minimum
times and gives 80 ms maximum without a ZSI restraint. Its instantaneous settings run from 2 to 15 × In
in 0.5 steps, plus OFF [7], also from an excerpt.

## Selectivity limits

| Pair | Limit | Source | Checked here |
|---|---:|---|---|
| PJ → JJ | 36.3 kA | Schneider 0100DB0501, Table 15, page 43 [8] | Yes, in the bulletin |
| RJ → JJ | 65 kA | Same | Yes, in the bulletin |
| HND → HKD | 18 kA | Eaton IA01200002E, January 2024, Table 2, page 24 | Same value in the August 2016 revision [9] |
| PDG5 → PDG2 | 30 kA | Same, Table 1, page 11 | No |
| PDG6 → PDG2 | 65 kA | Same, Table 1, page 11 | No |
| Magnum → HND | Total | Same, Table 9, page 55 | 2016 revision [9] gives total for the older MDS-8XX, not the MPS-8XX |
| Magnum → PDG5 or PDG6 | Unverified | None | No |

Eaton's guide uses the next larger row when a trip rating is not listed: 400 A for the HKD. The PDG6 limit is
for the 1,600 A row. Its breaker-to-breaker limits are test data. Its power-breaker results come from trip curves with
instantaneous off, and are total up to the main's interrupting rating. The feeder's own 65 kA rating
still applies. The [Schneider coordination record](../results/coordination-480V.md) covers how that table was used.

## Eaton trip curves

Points were read from the vector drawings in the PDFs and stored in `cases.toml`. As a check, the reading
reproduces the printed override tolerances and delay settings within about 1%.

| Prospective current | HND clears by [11] | PDG5 clears by [13] | HKD clears by [12] |
|---|---:|---:|---:|
| 30.71 kA (100 MVA) | 29.1 ms | 29.7 ms | 7.8 ms |
| 37.30 kA (350 MVA) | 25.7 ms | 27.7 ms | 7.3 ms |

- These are maximum total clearing times. No minimum is published for the overrides.
- The later Digitrip 310+ unit has a different override, 14.4 kA ±20% [11]. It is also certain to act at every
  study fault. Confirm which unit the HND312T32W has.
- **Missing:** Magnum PXR (TD013172EN) and PDG6 (TD012068EN). The Magnum PXR short delay is adjustable from 50 to
  500 ms [15], but nominal settings are not minimum trip times, so they are not used.

## Retired: Eaton LCL

The LCL 250 family is published as selective with the HND to 65 kA (January 2024, Table 2, page 24; same in the
2016 revision). Eaton's November 2022 [BidManager release notes](https://bidmanager.eaton.com/BidManager/Help/Sales/en-US/Training_Resources_/Release_Notes/Past_Release_Notes/2022_11%20November%20Bidmanager%20Release%20Notes.pdf)
disabled it for new panelboards and switchboards as no longer permitted in UL assemblies (read as a search
excerpt). The manufacturing status of the LCL3225 itself was not confirmed.

## Changes from the original plan

- **Main breaker code.** The 2020 digest lists no N or N1 code for the 3,200 A MTZ2. Its codes are H1,
  H2, H3 and L1, all in the ANSI C37/UL 1066 columns; UL 489 frames are listed at 2,500/3,000 A and
  4,000 A and up. H1 is the lowest rating and covers the 46.52 kA duty.
- **Strong source.** 500 MVA gives 20.92 kA at 13.8 kV, above the 16 kA recloser rating. 350 MVA gives
  14.64 kA. G&W also offers a 12.5 kA version, which would not be enough.
- **Main instantaneous.** It is off, as both manufacturers' tables assume. The brief's 35 kA test threshold is
  not used.

## Open issues

1. **MTZ2 with PJ or RJ:** no manufacturer selectivity result. The bulletin does not cover the MTZ2.
2. **Main timing:** the MicroLogic 6.0 X is assumed to match the published 6.0 A times.
3. **RJ delay:** the study uses setting 0 (20 ms minimum trip). The bulletin gives no minimum for use with the
   JJ. If the RJ needs 0.1 s, it clears by 140 ms and the main needs 0.3 s, clearing by 320 ms.
4. **Eaton documents:** Eaton's site refused automated downloads. The January 2024 tables were read by the project
   owner, not here. The curves came from distributor copies, which may not be the latest revisions.
5. **Eaton E2–E4:** the Magnum pairings, PDG6 override and 1,200 A setting, PDG6 feeder conductor protection and PDG2
   rating are unverified. E4 cannot be evaluated until the two missing curves are supplied.
6. **MV protection:** the recloser must not reclose onto a transformer or switchboard fault. SEL-651R
   settings, clearing time and asymmetrical duty are not evaluated.

## Follow-up options

- **ZSI.** An excerpt of the MicroLogic X guide [6] gives 80 ms maximum clearing when no feeder restrains
  the main. That would cut S3's switchboard fault time from 200 to 80 ms.
- **PowerPacT PK feeder.** Table 15 [8] gives 50 kA with the JJ. Its 24 kA ±10% override [4] clears a PDU fault in
  25 ms, so the main could stay at 0.1 s. Its 50 kA rating leaves only 3.48 kA of interrupting margin.
- **Arc-flash energy** at the switchboard for S1 and S3.

## Sources

1. [G&W Viper-ST specification](https://www.gwelectric.com/wp-content/uploads/2026/03/ViperST_Spec.pdf), ratings table
2. [Square D Digest section 7](https://images.thdstatic.com/catalog/pdfImages/8b/8b331411-5a2f-4064-b778-503942617f97.pdf), 12/2/2020, Table 7.137, page 7-66
3. [PowerPacT P-frame digest pages](https://cdn.shopify.com/s/files/1/0074/7149/7286/files/PJL36100_Catalogue.pdf)
4. [Catalog 0612CT0101 R07/12](https://docs.ips.us/docs/W1000972.pdf), Tables 2 and 4, MicroLogic settings, and Table 99 (page 143). This is a 2012 revision
5. [JJL36225 data sheet](https://cdn.shopify.com/s/files/1/0074/7149/7286/files/JJL36225_Technical_Specification.pdf), 7 March 2023
6. [MicroLogic X user guide DOCA0102](https://www.productinfo.schneider-electric.com/micrologicxuserguide/doca0102-micrologic-x/English/BM_MasterPact%20MTZ%20MicroLogic%20X_b5effd44_T001599214.xml/$/TPC_ShortTimeOvercurrent_b5effd44_T001599592), short-time protection
7. [MasterPacT MTZ catalog 0614CT1701](https://www.productinfo.schneider-electric.com/masterpact-mtz/5bec4d46347bdf0001da09b7/Masterpact%20MTZ%20Circuit%20Breakers%20and%20Switches%20Catalog/English/0614CT1701%20Masterpact%20MTZ%20Catalog%20(bookmap)_0000146854.xml/$/MicrologicXControlUnit-AF3A21C6), MicroLogic X control unit
8. [Bulletin 0100DB0501](https://media.distributordatasolutions.com/228/schneider_synd_json/4d22e8a93859a962fd710d2e9a4c6a121e71ca45.pdf), November 2016, distributor copy
9. [Eaton IA01200002E](https://www.newark.com/wcsstore/ExtendedSitesCatalogAssetStore/cms/asset/pdf/americas/common/eaton/IA01200002E.pdf), August 2016 revision, distributor copy. Tables 7, 8, 10 and 13. The 85 kA main rating is for the older MDS-832
10. [Eaton HND312T32W](https://www.eaton.com/us/en-us/skuPage.HND312T32W.html), product page, read as a search excerpt
11. [Eaton TD012029EN](https://cdn-e.soneparcanada.io/PIM_Docs/Docs/STEP_ASSETS_PDF/303127770.pdf), N-frame curves, February 2016, distributor copy. Page 16, SC-5376-92A
12. [Eaton TD012034EN](https://cdn.shopify.com/s/files/1/0074/7149/7286/files/HKD3125_Data-Sheet.pdf), K-frame curves, September 2015, distributor copy. Printed page 17, SC-4118-87B
13. [Eaton TD012067EN](https://rexel-cdn.com/Products/Eaton/PDG53M1200E3RN.pdf?i=4CEA860D-7306-44C3-AF97-4F724E9D3B6F), Power Defense Frame 5 curves, February 2019, distributor copy. Table 4 and Figures 22 and 25
14. [Eaton TD012064EN](https://media.distributordatasolutions.com/csv_eaton/2020q2/documents/8d92ca0bf399cfc8f9fa1222c85c441118a290f8.pdf), Power Defense Frame 2 curves, December 2019, distributor copy. Figure 26
15. [Eaton MN013015EN](https://econtent.adhq.com/dam/Original/1098/EATON_MAUX2_User_Manual.pdf), Magnum PXR trip unit manual, October 2024, distributor copy
