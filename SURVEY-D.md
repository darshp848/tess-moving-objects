# Survey report, worker D

24 December 2026, state at 18:21 UTC. Blind search of TESS camera 1 fields with the lead's pipeline (commit `35ee0c5` for S13 1-4, `0af6b87` for the rest; nothing in `search/` changed). All vetting, follow-up and review was done by AI sessions. No astronomer has checked anything. This worker sent nothing to anyone.

## Result in short
- 17 survey fields and two second-epoch fields (S46 1-4; S46 3-2, slow range only, for the linking desk: no match for its pair).
- **Three objects without a match in the lists checked are seen on the ground:** S32 1-2 (Centaur-type, a 17.6, i 46.7, 19.9 au; TESS S32 and S5, archive DECam images of four nights, ZTF), S6 1-4 (Centaur-type, 13.9 au; another survey has measured it too, tracklet C1M76NP) and S7 1-3 (trans-Neptunian, 38.8 au). Each passed an independent AI review, with corrections that are in the records. "Seen on the ground" means archive images; nobody has pointed a telescope at them.
- **One linked candidate:** S11 1-2 fast (Centaur-type if real, 6.5 au): one sector and one DECam night, no second night, no review.
- **Five peaks turned out to be objects reported by others that the MPC file of 23 December lacks or misplaces:** DP2-U001 (which also fits MIT Candidate-6), GCT0130, NSC0474 = GCT0229, 2026 GW20, and very probably TESS TNO-1.
- Two clean peaks failed in second sectors that held 95 to 100% of their orbits (S38 1-3, S11 1-2 slow). A clean picture in one sector is not enough.

## What was searched
Fields done: the table below. Part B was shared with workers B and M; at 17:08 UTC no field of part A, B or C was free. S28 1-4 was left to M.
Speed 6 to 18 px/day (fast) and 1 to 6 px/day (slow). Check field S19 1-2: identical to the lead's result. Each CCD covers 143 square degrees; several fields show the same sky two years apart, so the areas must not be added up as different sky.

| Field | Fast fwd / rev at 6.5 | at 7 | at 7.5 | Slow fwd / rev at 6.5 | at 7 | at 7.5 | S/N of V 20.5 at 6-10, 10-14, 14-18 px/day | slow, 1-2.7, 2.7-4.3, 4.3-6 |
|---|---|---|---|---|---|---|---|---|
| S01 1-4 | 24 / 13 | 6 / 2 | 2 / 1 | 6 / 4 | 6 / 0 | 4 / 0 | 24, 28, 30 | 14, 27, 32 |
| S06 1-3 | 20 / 18 | 5 / 4 | 2 / 0 | 4 / 3 | 1 / 2 | 1 / 1 | 23, 26, 28 | 15, 20, 24 |
| S06 1-4 | 20 / 16 | 3 / 3 | 2 / 0 | 10 / 6 | 4 / 0 | 2 / 0 | 22, 25, 27 | 15, 21, 27 |
| S07 1-1 | 63 / 58 | 8 / 8 | 2 / 3 | 23 / 14 | 1 / 3 | 1 / 1 | 27, 32, 35 | 16, 25, 31 |
| S07 1-3 | 34 / 20 | 8 / 2 | 3 / 1 | 10 / 1 | 6 / 0 | 5 / 0 | 34, 39, 41 | 22, 33, 40 |
| S11 1-2 | 66 / 47 | 9 / 3 | 1 / 0 | 10 / 9 | 5 / 2 | 2 / 0 | 25, 31, 33 | 16, 24, 31 |
| S12 1-2 | 47 / 37 | 6 / 3 | 1 / 1 | 6 / 10 | 4 / 2 | 2 / 0 | 14, 16, 18 | 6, 11, 12 |
| S13 1-4 | 20 / 20 | 3 / 0 | 1 / 0 | 3 / 7 | 0 / 2 | 0 / 0 | 13, 15, 19 | 7, 11, 16 |
| S18 1-4 | 25 / 4 | 4 / 1 | 4 / 1 | 6 / 2 | 4 / 0 | 3 / 0 | 24, 29, 30 | 12, 21, 27 |
| S20 1-3 | 23 / 16 | 7 / 1 | 4 / 0 | 7 / 4 | 2 / 1 | 2 / 0 | 29, 31, 35 | 17, 27, 32 |
| S32 1-2 | 89 / 76 | 21 / 12 | 10 / 1 | 22 / 10 | 10 / 2 | 8 / 0 | 34, 37, 43 | 22, 33, 42 |
| S33 1-3 | 39 / 26 | 8 / 4 | 4 / 0 | 11 / 9 | 2 / 1 | 1 / 0 | 26, 30, 33 | 16, 26, 32 |
| S33 1-4 | 29 / 20 | 4 / 3 | 2 / 2 | 5 / 6 | 2 / 2 | 2 / 0 | 24, 29, 31 | 15, 24, 28 |
| S38 1-1 | 56 / 60 | 9 / 5 | 3 / 0 | 9 / 9 | 6 / 1 | 6 / 0 | 30, 35, 39 | 17, 27, 35 |
| S38 1-2 | 85 / 67 | 11 / 8 | 2 / 1 | 17 / 7 | 3 / 0 | 1 / 0 | 24, 28, 31 | 17, 23, 30 |
| S38 1-3 | 53 / 44 | 18 / 3 | 7 / 1 | 7 / 6 | 3 / 2 | 2 / 1 | 27, 32, 34 | 16, 27, 34 |
| S38 1-4 | 38 / 11 | 6 / 0 | 1 / 0 | 6 / 3 | 5 / 0 | 5 / 0 | 28, 34, 36 | 19, 29, 35 |
| S46 1-4 (second epoch) | 347 / 76 | 113 / 3 | 38 / 0 | 18 / 2 | 10 / 0 | 7 / 0 | 28, 33, 37 | 18, 30, 33 |

Totals without second-epoch fields (z >= 6.5 / 7 / 7.5 / 8):
- fast fwd: 731 / 136 / 51 / 32
- fast rev: 553 / 62 / 12 / 2
- slow fwd: 162 / 64 / 47 / 40
- slow rev: 110 / 20 / 3 / 3

fields 18 area sq deg about 2426

Known objects beyond 4.5 au, fast : bin, on CCD, found z>=7.5, found z>=6.5
| V 0 to 20.5 | 3 | 2 | 2 |
| V 20.5 to 21 | 2 | 2 | 2 |
| V 21 to 21.5 | 7 | 7 | 7 |
| V 21.5 to 22 | 5 | 5 | 5 |
| V 22 to 22.5 | 10 | 3 | 3 |
  missed brighter than V 21.5: [('s0033_1_4', '2026 GW20', (20.28, 10.3, 0))]

Known objects beyond 4.5 au, slow : bin, on CCD, found z>=7.5, found z>=6.5
| V 0 to 20.5 | 8 | 8 | 8 |
| V 20.5 to 21 | 4 | 4 | 4 |
| V 21 to 21.5 | 7 | 7 | 7 |
| V 21.5 to 22 | 15 | 6 | 7 |
| V 22 to 22.5 | 47 | 9 | 13 |
  missed brighter than V 21.5: []

Forward counts contain known objects; reversed ones do not. No field had more than 10 reversed peaks at z 7.5 (`noisy`). Injected test objects for every field are in the S/N columns. Full blind injection tests were not run by me; the lead's 50% limits are V 22.0 (fast) and 21.6 (slow).

**2026 GW20 counts as missed in S33 1-4 in the table above only because its catalog orbit is wrong. It was found in S33 1-3.** The catalog magnitude of comets is not reliable.

## Peaks with z >= 7.5 that match no catalog object within the tool's limits
"Reported" objects, residues and open peaks together. Positions at mid-sector. S46 1-4 is left out: it lies near quadrature and has 38 forward and no reversed fast peaks at 7.5, most of them probably faint asteroids near their stationary points. None of those was followed, except the S6 1-4 object, found there at the predicted place.

| Field, range | x, y | vx, vy | delta | z | V | State |
|---|---|---|---|---|---|---|
| s0001_1_4 fast | 1122.7, 1220.9 | 17.89, -1.43 | 4.5 | 8.15 | 22.3 | residue: wide, most of the signal in the first sixth |
| s0001_1_4 fast | 1257.1, 1068.9 | 17.17, -1.82 | 5.1 | 7.51 | 22.3 | unexplained, at the threshold |
| s0001_1_4 slow | 950.2, 1504.3 | 4.41, -0.12 | 33.6 | 8.9 | 22.4 | GCT0130 (reported by G. Cerati, no designation): its orbit fixed at this peak predicts the blind S28 1-4 peak (949.6, 1470.5) to 2.1 px |
| s0001_1_4 slow | 307.8, 1153.9 | 3.51, -0.17 | 36.2 | 8.74 | 22.5 | probably 2025 NA550 (34-day arc), 1.3 px after a shift of 0.19 deg; not seen in S28 1-4, where z near 7 was expected |
| s0006_1_3 fast | 1056.3, 1391.0 | 16.2, 5.23 | 7.1 | 7.54 | 22.3 | unexplained; point-like (0.86), all six parts positive |
| s0006_1_3 slow | 101.5, 665.3 | 3.1, -0.04 | 47.4 | 8.02 | 22.3 | agrees with DP2-U001 (SkyDex list) and MIT Candidate-6; see results/followup/s6_1_3_102_665_candidate6.md |
| s0006_1_4 fast | 959.9, 1071.9 | 9.51, -1.34 | 14.8 | 10.04 | 22.1 | seen on the ground (DECam, ZTF, Pan-STARRS1, MPC tracklet C1M76NP) and blind in S33 1-3 and S46 1-4; review: stands with corrections: results/followup/s6_1_4_960_1072.md |
| s0007_1_1 slow | 1428.3, 1933.5 | -3.83, -0.17 | 36.8 | 16.67 | 22.0 | very probably TESS TNO-1 (Han et al. 2026): same CCD and sector, r 37.3 au there against 38 to 47 au for our orbits, i 21.9 deg inside our range |
| s0007_1_3 fast | 1868.2, 338.2 | 15.54, 1.54 | 7.9 | 8.06 | 21.7 | star residue: smeared in parts 3, 5 and 6 |
| s0007_1_3 fast | 376.6, 1841.8 | 15.86, -0.54 | 10.3 | 7.57 | 22.1 | path crosses asteroid Thusnelda (V 13.3) |
| s0007_1_3 slow | 1666.0, 1976.8 | 3.77, 0.09 | 53.3 | 8.21 | 22.8 | seen on the ground (DECam 2015 to 2024, ZTF); review: stands with corrections; not seen in S61 1-4: results/followup/s7_1_3_1666_1977.md |
| s0011_1_2 fast | 223.9, 1537.9 | -16.52, -1.31 | 5.5 | 10.52 | 22.2 | linked candidate: r 6.5 au, one DECam night with the predicted place and motion; no second night: results/followup/s11_1_2_R.md |
| s0011_1_2 slow | 1847.8, 1333.3 | -4.45, -0.26 | 29.1 | 9.55 | 22.1 | no match in S38 1-2, which held 100% of its orbits at the same depth: probably not real |
| s0012_1_2 slow | 1317.6, 770.9 | -4.19, 0.25 | 30.3 | 7.97 | 21.3 | star residue: dark patches, nearly all signal at the end |
| s0018_1_4 fast | 1802.3, 1039.8 | -6.11, 0.74 | 26.7 | 8.54 | 21.8 | most of the signal comes from the first sixth, dark and bright pairs beside it, asteroid Brouwer (V 14.8) crosses: residue |
| s0018_1_4 fast | 48.4, 373.2 | -13.81, 1.74 | 8.4 | 7.54 | 21.2 | unexplained, at the threshold, at the CCD edge |
| s0020_1_3 fast | 940.2, 2007.7 | -15.21, -3.05 | 8.4 | 7.8 | 21.5 | path crosses asteroid Fringilla (V 13.6), at the edge of the CCD |
| s0020_1_3 fast | 1141.8, 1127.4 | -11.33, 2.21 | 10.1 | 7.68 | 21.7 | star residue: smeared in parts 2 and 5, nothing in part 4 |
| s0032_1_2 fast | 729.9, 123.5 | -10.11, -2.63 | 11.1 | 8.05 | 22.7 | two bins with S/N over 10 at BTJD 2181 carry it, probably a crossing asteroid; streaks in parts 5 and 6 |
| s0032_1_2 fast | 814.7, 1533.2 | -7.71, 1.26 | 19.2 | 8.27 | 22.8 | seen on the ground: S5 1-2, ZTF, four DECam nights on one orbit, r 19.9 au; review: stands with corrections: results/followup/s32_1_2_815_1533.md |
| s0032_1_2 fast | 712.5, 1197.9 | -14.83, -3.99 | 5.5 | 7.65 | 22.7 | one of six peaks with nearly the same direction and speed (14 to 17 px/day toward 245 to 252 deg): probably a common disturbance, not studied |
| s0032_1_2 fast | 781.8, 1179.7 | -15.26, -3.97 | 5.4 | 7.76 | 22.8 | one of six peaks with nearly the same direction and speed (14 to 17 px/day toward 245 to 252 deg): probably a common disturbance, not studied |
| s0032_1_2 fast | 1209.8, 1069.9 | -17.51, -3.39 | 5.5 | 7.94 | 22.6 | one of six peaks with nearly the same direction and speed (14 to 17 px/day toward 245 to 252 deg): probably a common disturbance, not studied |
| s0032_1_2 fast | 1180.6, 1077.6 | -14.33, -4.25 | 6.0 | 7.54 | 22.7 | one of six peaks with nearly the same direction and speed (14 to 17 px/day toward 245 to 252 deg): probably a common disturbance, not studied |
| s0032_1_2 fast | 1164.6, 1081.1 | -17.18, -3.45 | 5.1 | 7.53 | 22.7 | one of six peaks with nearly the same direction and speed (14 to 17 px/day toward 245 to 252 deg): probably a common disturbance, not studied |
| s0032_1_2 fast | 1236.9, 770.6 | -15.75, -2.68 | 9.6 | 7.66 | 21.9 | at the threshold; one of six peaks with nearly the same direction and speed: probably a common disturbance |
| s0032_1_2 slow | 365.0, 1019.4 | -1.49, -0.1 | 113.5 | 8.24 | 21.5 | slow edge of the range, shape 0.75; not followed |
| s0032_1_2 slow | 1311.5, 783.3 | -3.43, -0.57 | 52.3 | 8.22 | 21.7 | residue, asteroid Seppina (V 13.6) crosses |
| s0032_1_2 slow | 893.0, 18.8 | -1.35, -0.09 | 140.3 | 7.55 | 23.1 | slow edge of the range, near the CCD edge; at the threshold |
| s0032_1_2 slow | 1389.1, 1789.5 | -1.88, 0.03 | 79.1 | 7.55 | 22.8 | at the threshold, shape 0.67 |
| s0033_1_3 fast | 746.0, 485.9 | 8.36, -0.15 | 15.1 | 8.36 | 22.6 | 2026 GW20 (Rubin, 7-day arc, published): results/followup/s33_1_3_746_486.md |
| s0033_1_3 fast | 1626.5, 561.9 | 12.44, 3.42 | 15.9 | 7.55 | 21.5 | at the threshold; V 21.5 for z 7.6 means a noisy place; not followed |
| s0033_1_4 fast | 1252.7, 335.0 | 13.87, -1.28 | 16.6 | 9.53 | 20.8 | residue: steps in the running S/N, dark patches, wide shape; V 20.8 for z 9.5 means a noisy place |
| s0038_1_1 fast | 142.2, 2003.3 | -13.97, 4.28 | 5.9 | 7.9 | 22.5 | below z 8, near the CCD edge |
| s0038_1_1 fast | 1508.6, 5.2 | -14.38, -1.3 | 13.5 | 7.6 | 22.0 | at the threshold, at the CCD edge |
| s0038_1_1 fast | 1187.0, 1874.2 | -11.04, -0.41 | 19.7 | 7.52 | 22.7 | at the threshold |
| s0038_1_1 slow | 1887.8, 1399.4 | -4.85, -0.3 | 26.0 | 8.22 | 22.6 | unexplained, shape 0.77; no orbit computed |
| s0038_1_1 slow | 2032.7, 1450.1 | -2.38, 0.04 | 62.7 | 7.66 | 22.0 | at the threshold and at the CCD edge |
| s0038_1_1 slow | 365.2, 48.1 | -2.3, 0.23 | 68.7 | 7.62 | 22.4 | at the threshold, near the CCD edge |
| s0038_1_2 fast | 480.0, 436.8 | -16.89, -0.3 | 4.9 | 7.98 | 22.4 | unexplained, z below 8 |
| s0038_1_2 slow | 901.6, 1743.2 | -3.42, -0.27 | 40.5 | 10.03 | 22.4 | NSC0474 = GCT0229 (reported by Giorgi and Cerati, no designation): 0.8 px, same speed, direction and brightness |
| s0038_1_3 fast | 1649.6, 1521.6 | 7.0, 0.93 | 15.6 | 8.76 | 22.6 | clean point source, r about 18.5 au if real; no match in S11 (95% of its orbits) nor in S65 1-3 (lead): probably chance |
| s0038_1_3 fast | 291.3, 1434.4 | 15.11, -1.42 | 9.2 | 7.61 | 22.1 | at the threshold; star residue in parts 4 to 6 |
| s0038_1_4 fast | 1021.5, 1328.2 | 13.2, -1.18 | 16.6 | 8.01 | 22.4 | star residue: long streaks in parts 2 and 5 |
| s0038_1_4 slow | 1231.4, 1319.6 | 4.77, 0.35 | 25.9 | 8.28 | 22.6 | unexplained point source; no match in S11 1-4 (96% of orbits): results/followup/s38_1_4_1231_1320.md |

## Records
| Object or peak | File in `results/followup/` |
|---|---|
| S6 1-4 (959.9, 1071.9) | `s6_1_4_960_1072.md`, `_review.md` |
| S7 1-3 (1666.0, 1976.8) | `s7_1_3_1666_1977.md`, `_review.md` |
| S11 1-2, two peaks | `s11_1_2_two_peaks.md`, `s11_1_2_R.md`, `s11_1_2_T.md` |
| S33 1-3 (746.0, 485.9) = 2026 GW20 | `s33_1_3_746_486.md` |
| S6 1-3 (101.5, 665.3) = DP2-U001 | `s6_1_3_102_665_candidate6.md` |
| S1 1-4, two peaks | `s1_1_4_slow_two_peaks.md` |
| S38 1-3 and 1-4 | `s38_1_3_1650_1522.md`, `s38_1_4_1231_1320.md` |
| S32 1-2 (814.7, 1533.2) with S5 1-2 (758.9, 696.6) | `s32_1_2_815_1533.md`, `_review.md` |

Code, logs and rules of the helpers and reviewers: `results/followup/code_d/`. Known-object tools: `tools/d/`.

## Failed checks and problems
- S7 1-3 object: no peak in S61 1-4 at the place written before (z 7 to 8 expected). TESS shows it in one sector only.
- The known-object check at the TESS date misses short-arc objects: 2026 GW20 was 16 deg off. `tools/d/lastobs.py` closes this for objects with an orbit. One-sector peaks without an orbit stay exposed to it.
- In the slow range many poor or incomplete orbits pass near any track. WEAK and REPORTED mean something only with a small shift, or when the place along the orbit is published.
- The first DECam analysis of the S6 1-4 object said "nothing there" because a mask removed moving objects. Corrected and reviewed.
- An early bug in my orbit code made the first tests slow, not wrong. My loop lost some minutes at restarts. One field (S28 1-4) was started twice by two workers and stopped here.
- Several time stamps in notes were typed by hand and were a few minutes wrong. The commit times count.
- I downloaded two public CSV files of the SkyDex repository before adding it to the session in the proper way.
- Hosts: `astroarchive.noirlab.edu` resets connections, the Data Lab often answers 500, SkyBoT failed, `skydex.org` shows a browser check (not tried further).

- For the S32 object the DECam rule and its result came in one commit, so the order cannot be proven for three of its four nights.

## Not checked
- Peaks between z 6.5 and 7.5 (saved for the linking desk). Peaks marked "at the threshold" got only a look at the picture or none.
- Moving electronic ghosts of bright bodies, except for the S11 1-2 fast peak.
- Objects at less than about 4.5 au, faster than 18 px/day, or on the CCD for less than half of the sector.
- Fields of part B not done by B, D or M by the end: see the claims files.
