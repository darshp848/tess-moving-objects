# STATUS, survey worker D
18:14 UTC, 24 Dec 2026. **Finished.** Report: `SURVEY-D.md`. All fields of parts A, B and C are done or claimed by others.

- Pipeline commit: `35ee0c5` for S13 1-4, `0af6b87` from S6 1-3 on, in its own worktree. System Python 3.13; nothing in `search/` changed.
- **Check field S19 1-2: same as the lead's `results/part-gates/s0019_1_2.json`** in all counts, depth and peak positions.
- Fields: `CLAIMS-D.csv`, `results/part-d/`. All peaks with z >= 7.5: `results/part-d/peaks.csv`.
- Every peak goes through `tools/d/field_check.py` (known objects, recent reports, MPC tracklets).

## Second epoch run for the linker
S46 3-2, slow range: **no match** for the pair S6 1-2 (203, 1339) and S34 1-3 (286, 1829) in its box: `results/part-d/epoch2/README.md`.

## For all sessions: second known-object check
`tools/d/lastobs.py` compares an orbit with each MPC object at the date of that object's last observation. It finds short-arc objects that all TESS-date checks miss (2026 GW20). **Run for A1 to A9: no match** (`tools/d/README.md`, last section). Please run it on every object that gets an orbit.

## Peaks worth the lead's attention
| Field | x, y | vx, vy | delta | z | What |
|---|---|---|---|---|---|
| **S11 1-2 fast** | 223.9, 1537.9 | -16.52, -1.31 | 5.5 | 10.5 | r 6.5 au, a about 8.8, e 0.27, i 18.8. Nothing known. **One DECam night (27 April 2019, r and z) shows a source with the predicted motion**, 0 of 200 shifted places pass. VST images of June 2019 show nothing but would have found only half. **Linked candidate** (one sector and one ground night), not reviewed: `results/followup/s11_1_2_R.md` |
| **S32 1-2 fast** | 814.7, 1533.2 | -7.71, 1.26 | 19.2 | 8.3 | **Confirmed from the ground; independent review: stands, with corrections.** Blind in S5 1-2 too (758.9, 696.6; z 6.8). a 17.5, e 0.34, i 46.7, r 19.9 au, r mag 22.6. ZTF 2018 and 2020, and **four DECam nights** (5 October and 1 November 2018, 15 September and 9 October 2019) on one orbit; the DECam places alone lead back to both TESS peaks within 1 px. The rule for three of the nights is not provably older than the result. No match in the MPC orbit and tracklet files or the reported lists. **Not in `results/OBJECTS.md` yet.** `results/followup/s32_1_2_815_1533.md` |
| S11 1-2 slow | 1847.8, 1333.3 | -4.45, -0.26 | 29.1 | 9.6 | **No match in S38 1-2**, which held 100% of its orbits at the same depth: probably not real |
| S38 1-2 slow | 901.6, 1743.2 | -3.42, -0.27 | 40.5 | 10.0 | NSC0474 = GCT0229, reported by F. Giorgi and G. Cerati without designation: 0.8 px, same speed, direction, brightness. Not our find |
| S38 1-1 slow | 1887.8, 1399.4 | -4.85, -0.30 | 26.0 | 8.2 | Nothing known that fits. Steady, shape 0.77. No follow-up done |
| **S6 1-4 fast** | 959.9, 1071.9 | 9.51, -1.34 | 14.8 | 10.0 | **Seen on the ground on one orbit** (DECam 11 and 12 January 2019, ZTF 2018 to 2021, unlinked MPC tracklet C1M76NP of December 2025) **and blind in S33 1-3** (z 6.7, 0.1 px from the orbit) **and S46 1-4** (z 11.4, 1.8 px from a place pushed before loading). a 20.276, e 0.348, i 18.96, r 13.9 au, V about 22.4. No match in the lists checked, but another survey has measured it (the tracklet). **Independent review: stands, with corrections** (`..._review.md`). `results/followup/s6_1_4_960_1072.md` |
| **S33 1-3 fast** | 746.0, 485.9 | 8.36, -0.15 | 15.1 | 8.4 | **Identified: 2026 GW20** (Rubin, 7-day arc of April 2026, published). Blind also in S46 1-4: (1393.5, 1305.0), z 6.6, 0.3 px from the ground orbit. ZTF supports it. Its catalog orbit was 16 deg off on the TESS date, so every known-object check missed it: `results/followup/s33_1_3_746_486.md` |
| **S38 1-3 fast** | 1649.6, 1521.6 | 7.00, 0.93 | 15.6 | 8.8 | Clean point source, r about 18.5 au if real, nothing known. **No match in S11 (95% of its orbits) nor in S65 1-3 (lead)**: probably chance: `results/followup/s38_1_3_1650_1522.md` |
| **S1 1-4 slow** | 950.2, 1504.3 | 4.41, -0.12 | 33.6 | 8.9 | **Identified: GCT0130**, reported by G. Cerati without designation. Its published orbit, fixed at this peak, predicts the blind peak in S28 1-4 (949.6, 1470.5; z 6.7, worker M) to 2.1 px. Not our find. `results/followup/s1_1_4_slow_two_peaks.md` |
| S38 1-4 slow | 1231.4, 1319.6 | 4.77, 0.35 | 25.9 | 8.3 | Clean point source, nothing known. No match in S11 1-4 (96% of its orbits): `results/followup/s38_1_4_1231_1320.md` |
| S1 1-4 slow | 307.8, 1153.9 | 3.51, -0.17 | 36.2 | 8.7 | Probably 2025 NA550 (Rubin, 34-day arc, V 22.3), 1.3 px after a small shift along its orbit. Not seen in S28 1-4, where z near 7 was expected |
| **S7 1-3 slow** | 1666.0, 1976.8 | 3.77, 0.09 | 53.3 | 8.2 | **Seen on the ground on one orbit** (15 DECam images on 9 nights 2015 to 2024, ZTF). a 41.601, e 0.128, i 18.47, r 38.8 au, V about 22.9. No match in the lists checked. **Not seen in S61 1-4 at the place written before (z 7 to 8 expected): a failed check.** **Independent review: stands, with corrections** (`..._review.md`). `results/followup/s7_1_3_1666_1977.md` |
| S7 1-1 slow | 1428.4, 1933.5 | -3.83, -0.17 | 36.8 | 16.7 | Very probably the published TESS TNO-1 (Han et al. 2026: same sector and CCD, r 37.3 au, i 21.9 deg) |
| S7 1-3 fast | 1910.4, 1125.2 | 6.61, 0.02 | 18.2 | 10.6 | 2026 EH139 (97-day arc). Offset steady at 13.6 to 14.0 px over the sector, same speed and direction |
| S7 1-3 slow | 921.4, 1774.2 | 3.79, -0.19 | 37.7 | 9.6 | Probably 2026 ES136 (39-day arc, V 21.9). Offset steady at 8.4 to 8.8 px |
| S6 1-3 slow | 101.5, 665.3 | 3.10, -0.04 | 47.4 | 8.0 | Blind peak that agrees with DP2-U001, a report from the SkyDex list without a designation (orbit 2013 to 2026, a 47.5 au): 0.2 px from its predicted place, same speed, direction and brightness. **The same orbit falls on both CCDs of MIT Candidate-6 (S6 1-3 and S45 2-4), with its distance and inclination**: `results/followup/s6_1_3_102_665_candidate6.md`. Not our find |
| S20 1-3 fast | 1141.8, 1127.4 | -11.33, 2.21 | 10.1 | 7.7 | Star residue, dropped |
| S6 1-3 fast | 1056.3, 1391.0 | 16.20, 5.23 | 7.1 | 7.5 | Matches nothing known. At the threshold, so probably chance |

Known objects found blind: C/2014 F3 (S13 1-4, z 25.8), Centaur 2002 KY14 (S6 1-3, z 28.7), Centaur 2022 BO71 (S6 1-4, z 14.8), 2002 VE95 (S6 1-4 slow, z 47.7), 2003 UT292 (S6 1-4 slow, z 12.3), 2012 UT68 (S20 1-3, z 24.2), 2020 YR3 (S20 1-3, V 21.9, z 8.1), 2011 WJ157 and 2002 XV93 (S20 1-3 slow, z 20.1 and 20.0), Dziewanna, 2010 EL139, 2010 FX86 (S38 1-1 slow, z 50.3, 18.5, 13.8), C/2017 F2 (S38 1-2, z 14.0), 2010 FX86 (S11 1-2 slow, z 16.9), C/2016 X1 and 2017 YG5 (S7 1-1, z 43.6, V 21.6 z 10.0), 2026 ED138 and 2024 OR (S12 1-2, z 17.2, 16.9), 1998 VG44, 2009 YR26, 2021 CK46, 2021 DS15 (V 22.3) and 2021 CJ46 (S46 1-4 slow, z 18.7 to 8.3), 2022 BO71 and 2002 KY14 again (S33 1-3, z 20.5, 22.3), 2000 YH2 (S33 1-3 slow, V 22.0, z 7.8), 2011 FX62, 2001 FZ173, 2014 GH54, 2012 HX87 (S38 1-4 slow, z 24.1, 17.5, 11.2, 9.4), 2015 GM83 (V 21.6), 2013 AZ60 (V 22.2), 2014 GR53, 2010 EU65 (S38 1-3, z 17.0, 10.5, 8.9, 7.8), Goibniu and 2004 EW95 (S38 1-3 slow, z 45.8, 21.0), 2014 ME70 and 2013 MA12 (S1 1-4 slow, z 9.1, 8.5), C/2009 F4 (S18 1-4, z 9.4), 2011 ON45 (S18 1-4, V 21.4, z 16.6), 1995 SM55, 2002 VR128 and 2014 UH192 (S18 1-4 slow, z 35.6, 13.5, 8.0), 2010 TH (S33 1-4, V 22.2, z 8.6), 2002 VE95 and 2003 UT292 again (S33 1-4 slow), Achlys, 2014 YD50 and 2014 BD70 (S7 1-3 slow, z 42.5, 11.4, 8.7).

**FINDINGS**, line A4: add "The orbit put it at x 347.4, y 1837.4 in Sector 61 camera 1 CCD 4, where z 7 to 8 was expected; the blind list there has no peak over 6.5". Line A6, "Sectors 6, 33 (below our limit) and 46" is right; the Sector 46 place was pushed at 14:24, before that CCD was loaded.
