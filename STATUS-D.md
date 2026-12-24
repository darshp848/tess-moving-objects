# STATUS, survey worker D
14:18 UTC, 24 Dec 2026. Survey running.

- Pipeline commit: `35ee0c5` for S13 1-4, `0af6b87` from S6 1-3 on, in its own worktree. System Python 3.13; nothing in `search/` changed.
- **Check field S19 1-2: same as the lead's `results/part-gates/s0019_1_2.json`** in all counts, depth and peak positions.
- Fields: `CLAIMS-D.csv`, `results/part-d/`. All peaks with z >= 7.5: `results/part-d/peaks.csv`.
- Every peak goes through `tools/d/field_check.py` (known objects, recent reports, MPC tracklets).

## Peaks worth the lead's attention
| Field | x, y | vx, vy | delta | z | What |
|---|---|---|---|---|---|
| **S6 1-4 fast** | **959.9, 1071.9** | **9.51, -1.34** | **14.8** | **10.0** | **Matches nothing known or reported, no MPC tracklet. Eight of eight segments positive, chi-square 2.3 for 7, shape 0.87, V about 22.1. RA 86.8438, Dec +11.4576 at BTJD 1479.167, 9.25 units of 21"/day toward 277 deg. Highest reversed peak in the field 7.2. Path in `results/part-d/s0006_1_4_known.json`. ZTF stack (tool B) sees nothing, but test sources of r 21.7 are not seen there either, so this says nothing. A subagent repeats it with the IRSA list and other archives. **S33 1-4 was searched at the written box (59% of allowed orbits): no match.** See `results/followup/s6_1_4_960_1072.md`** |
| **S33 1-3 fast** | 746.0, 485.9 | 8.36, -0.15 | 15.1 | 8.4 | Clean point source, steady, r about 17.6 au if real, i probably 9 to 26 deg, nothing known. S6 1-3 (60%) shows no match but is too shallow to count. **I run S46 1-4 next** (94% of its orbits in a band 35 px wide, not in the field list), rule written first: `results/followup/s33_1_3_746_486.md` |
| **S38 1-3 fast** | 1649.6, 1521.6 | 7.00, 0.93 | 15.6 | 8.8 | Clean point source, steady, r about 18.5 au if real, nothing known. **No match in S11 1-3 and 1-4 (95% of its orbits, same depth)**, which counts against it: `results/followup/s38_1_3_1650_1522.md` |
| **S1 1-4 slow** | 950.2, 1504.3 | 4.41, -0.12 | 33.6 | 8.9 | **Identified: GCT0130**, reported by G. Cerati without designation. Its published orbit, fixed at this peak, predicts the blind peak in S28 1-4 (949.6, 1470.5; z 6.7, worker M) to 2.1 px. Not our find. `results/followup/s1_1_4_slow_two_peaks.md` |
| S38 1-4 slow | 1231.4, 1319.6 | 4.77, 0.35 | 25.9 | 8.3 | Clean point source, nothing known. No match in S11 1-4 (96% of its orbits): `results/followup/s38_1_4_1231_1320.md` |
| S1 1-4 slow | 307.8, 1153.9 | 3.51, -0.17 | 36.2 | 8.7 | Probably 2025 NA550 (Rubin, 34-day arc, V 22.3), 1.3 px after a small shift along its orbit. Not seen in S28 1-4, where z near 7 was expected |
| **S7 1-3 slow** | 1666.0, 1976.8 | 3.77, 0.09 | 53.3 | 8.2 | No firm match. Point source, steady growth, V about 22.8. Orbit cloud: S61 1-4 holds 81% of the orbits in a band 80 px wide. Archive search by a subagent under way |
| S7 1-3 fast | 1910.4, 1125.2 | 6.61, 0.02 | 18.2 | 10.6 | 2026 EH139 (97-day arc). Offset steady at 13.6 to 14.0 px over the sector, same speed and direction |
| S7 1-3 slow | 921.4, 1774.2 | 3.79, -0.19 | 37.7 | 9.6 | Probably 2026 ES136 (39-day arc, V 21.9). Offset steady at 8.4 to 8.8 px |
| S6 1-3 slow | 101.5, 665.3 | 3.10, -0.04 | 47.4 | 8.0 | Blind peak that agrees with DP2-U001, a report from the SkyDex list without a designation (orbit 2013 to 2026, a 47.5 au): 0.2 px from its predicted place, same speed, direction and brightness. **The same orbit falls on both CCDs of MIT Candidate-6 (S6 1-3 and S45 2-4), with its distance and inclination**: `results/followup/s6_1_3_102_665_candidate6.md`. Not our find |
| S20 1-3 fast | 1141.8, 1127.4 | -11.33, 2.21 | 10.1 | 7.7 | Star residue, dropped |
| S6 1-3 fast | 1056.3, 1391.0 | 16.20, 5.23 | 7.1 | 7.5 | Matches nothing known. At the threshold, so probably chance |

Known objects found blind: C/2014 F3 (S13 1-4, z 25.8), Centaur 2002 KY14 (S6 1-3, z 28.7), Centaur 2022 BO71 (S6 1-4, z 14.8), 2002 VE95 (S6 1-4 slow, z 47.7), 2003 UT292 (S6 1-4 slow, z 12.3), 2012 UT68 (S20 1-3, z 24.2), 2020 YR3 (S20 1-3, V 21.9, z 8.1), 2011 WJ157 and 2002 XV93 (S20 1-3 slow, z 20.1 and 20.0), 2022 BO71 and 2002 KY14 again (S33 1-3, z 20.5, 22.3), 2000 YH2 (S33 1-3 slow, V 22.0, z 7.8), 2011 FX62, 2001 FZ173, 2014 GH54, 2012 HX87 (S38 1-4 slow, z 24.1, 17.5, 11.2, 9.4), 2015 GM83 (V 21.6), 2013 AZ60 (V 22.2), 2014 GR53, 2010 EU65 (S38 1-3, z 17.0, 10.5, 8.9, 7.8), Goibniu and 2004 EW95 (S38 1-3 slow, z 45.8, 21.0), 2014 ME70 and 2013 MA12 (S1 1-4 slow, z 9.1, 8.5), C/2009 F4 (S18 1-4, z 9.4), 2011 ON45 (S18 1-4, V 21.4, z 16.6), 1995 SM55, 2002 VR128 and 2014 UH192 (S18 1-4 slow, z 35.6, 13.5, 8.0), 2010 TH (S33 1-4, V 22.2, z 8.6), 2002 VE95 and 2003 UT292 again (S33 1-4 slow), Achlys, 2014 YD50 and 2014 BD70 (S7 1-3 slow, z 42.5, 11.4, 8.7).
