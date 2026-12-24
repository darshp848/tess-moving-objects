# SURVEY-E: report of survey worker E

24 December 2026, 18:52 UTC. Part C, last to first in each group. Nothing was sent to anyone.

## Answer
The search works on real objects: 70 listed known distant objects and comets were found blind, among them the published TESS TNO-3, TNO-7, TNO-8 and TNO-9 and the reported object P9c0002. Reversed peaks at z >= 7.5 are few.

Seven objects without a match in the lists checked were followed beyond one sector. That does not mean nobody has found them.

| Object | State | Orbit |
|---|---|---|
| S7 1-4 (784, 1742) | Confirmed from the ground (ZTF, seven seasons with the review's four). Its orbit gave the place of a blind peak in S34 1-4 before that field was claimed. Reviewed: stands | a 47.6, e 0.07, i 30.9, r 45.6 au |
| S18 1-3 (867, 1974) | Confirmed from the ground (ZTF and DECam). Reviewed: stands | a 54.3, e 0.36, i 16.9, r 35.4 au |
| S6 1-2 (548, 1259) | Confirmed from the ground (ZTF) on the second try. Reviewed: stands, with changes. Four unused seasons show it, but the orbit in the record drifts (14 arcsec by 2026) and the brightness differs from TESS by 0.2 to 0.5 mag | a 40.8, e 0.11, i 32.7, r 41.0 au |
| S9 1-1 (313, 693) | Confirmed from the ground (DECam, six nights, March 2018 to February 2020, two of the added tests blind). Reviewed: stands, with corrections to the record. A steep, long orbit | a 264, i 108.2, q 20.1, r 25 au (eight positions, review) |
| S11 1-4 (973, 1832) and S37 1-2 (375, 1525) | Linked candidate: z 27.0 and 23.4, second box written before loading. Spread-out light in DECam; tests on unused images failed | near-parabolic, q 16.7 au, i 151 |
| S37 1-1 (1216, 995) and S10 1-1 (630, 773) | Confirmed from the ground (DECam, five nights 2018 to 2021) and in two sectors. The S10 place was written before its list was opened. A test of July 2021 was not passed; its depth was not measured. Worker H linked the two peaks separately. Not reviewed | a 53.2, e 0.63, i 24.7, q 19.8, r 20.7 au |
| S1 1-3 (677, 1697) | Linked candidate with one unlinked MPC tracklet | r 7.2 au, i 29 |

DECam images also confirm S13 1-3 (869, 1928), probably Candidate-1 of Han et al. 2026, which had no ground confirmation in that paper.

**Open and worth a second look:** S37 1-1 (1869, 962), z 10.1, about 14 au from TESS. Point-like and steady, 8.5 in my separate stack, no known object found. No partner in the S10 1-1 box.

## Fields and area
26 CCD-sectors finished in the fast range (6 to 18 px/day) and 26 in the slow range (1 to 6), about 3484 sq deg counted with repeats (134 sq deg per CCD). The check field S19 1-2 is not counted. Fields before s0011_1_4 ran on commit 35ee0c5, the rest on 0af6b87; `search/` was not changed.

| Field (sector_camera_CCD) | Fast 6.5 / 7 / 7.5, forward | reversed | Depth | Slow, forward | reversed | Depth |
|---|---|---|---|---|---|---|
| 0012_1_3 | 25 / 3 / 2 | 25 / 3 / 0 | 14 | 3 / 1 / 1 | 6 / 0 / 0 | 8 |
| 0013_1_3 | 38 / 8 / 4 | 28 / 5 / 1 | 24 | 14 / 6 / 3 | 4 / 0 / 0 | 16 |
| 0007_1_4 | 21 / 4 / 4 | 15 / 2 / 0 | 33 | 8 / 4 / 4 | 3 / 1 / 1 | 25 |
| 0011_1_3 | 37 / 7 / 4 | 27 / 5 / 1 | 28 | 3 / 3 / 2 | 5 / 0 / 0 | 21 |
| 0020_1_4 | 43 / 10 / 6 | 21 / 2 / 0 | 31 | 7 / 5 / 4 | 3 / 1 / 0 | 25 |
| 0011_1_4 | 37 / 6 / 3 | 14 / 0 / 0 | 30 | 6 / 4 / 3 | 2 / 0 / 0 | 23 |
| 0018_1_3 | 15 / 4 / 1 | 11 / 1 / 0 | 26 | 4 / 3 / 2 | 4 / 1 / 0 | 17 |
| 0001_1_3 | 47 / 8 / 2 | 25 / 1 / 0 | 33 | 5 / 1 / 0 | 3 / 0 / 0 | 23 |
| 0039_1_4 | 29 / 9 / 2 | 20 / 1 / 0 | 22 | 5 / 2 / 2 | 7 / 2 / 1 | 15 |
| 0032_1_3 | 39 / 12 / 6 | 21 / 1 / 0 | 30 | 10 / 7 / 7 | 4 / 1 / 0 | 25 |
| 0032_1_4 | 19 / 1 / 1 | 8 / 2 / 1 | 33 | 6 / 5 / 5 | 1 / 1 / 0 | 25 |
| 0037_1_3 | 52 / 11 / 4 | 18 / 2 / 0 | 36 | 10 / 8 / 8 | 3 / 1 / 0 | 27 |
| 0037_1_2 | 71 / 7 / 3 | 41 / 2 / 0 | 39 | 10 / 0 / 0 | 11 / 0 / 0 | 31 |
| 0013_1_1 | 29 / 4 / 0 | 37 / 8 / 0 | 23 | 9 / 3 / 1 | 6 / 0 / 0 | 13 |
| 0006_1_2 | 69 / 10 / 3 | 56 / 5 / 0 | 28 | 18 / 2 / 2 | 18 / 4 / 3 | 20 |
| 0007_1_2 | 69 / 7 / 2 | 47 / 2 / 0 | 39 | 12 / 6 / 5 | 9 / 1 / 0 | 34 |
| 0011_1_1 | 69 / 6 / 0 | 48 / 8 / 0 | 33 | 15 / 3 / 2 | 4 / 1 / 1 | 25 |
| 0006_1_1 | 59 / 6 / 1 | 53 / 6 / 1 | 33 | 15 / 7 / 7 | 16 / 3 / 0 | 24 |
| 0010_1_2 | 81 / 8 / 3 | 46 / 0 / 0 | 39 | 7 / 3 / 1 | 1 / 0 / 0 | 29 |
| 0008_1_2 | 43 / 10 / 5 | 48 / 4 / 1 | 36 | 9 / 3 / 2 | 8 / 2 / 1 | 27 |
| 0020_1_1 | 55 / 6 / 0 | 51 / 4 / 0 | 40 | 10 / 5 / 3 | 5 / 0 / 0 | 33 |
| 0009_1_1 | 54 / 7 / 4 | 53 / 2 / 0 | 38 | 7 / 2 / 2 | 3 / 1 / 0 | 30 |
| 0005_1_1 | 43 / 1 / 0 | 42 / 7 / 1 | 43 | 8 / 6 / 6 | 3 / 0 / 0 | 34 |
| 0038_1_2 | 85 / 11 / 2 | 67 / 8 / 1 | 28 | 17 / 3 / 1 | 7 / 0 / 0 | 21 |
| 0033_1_1 | 71 / 7 / 3 | 61 / 8 / 0 | 35 | 13 / 8 / 5 | 8 / 1 / 0 | 30 |
| 0037_1_1 | 68 / 9 / 4 | 56 / 7 / 0 | 40 | 6 / 2 / 1 | 5 / 0 / 0 | 31 |

Depth is the median S/N of 96 or so injections at V = 20.5 measured along the true track. No field was flagged noisy.

## Counts, forward and reversed
| Range | z >= 6.5 | z >= 7 | z >= 7.5 |
|---|---|---|---|
| Fast | 1268 / 939 | 182 / 96 | 69 / 7 |
| Slow | 237 / 149 | 102 / 21 | 79 / 7 |

At z >= 7.5, 80 of the 148 forward peaks match the field lists of known objects (70 different objects). Hand checks add 16 peaks that are known or reported by others, and 9 that were followed beyond one sector. That leaves 35 fast and 8 slow forward peaks that are residue or open, against 7 fast and 7 slow reversed ones. The fast excess is larger than noise alone gives. Residue of bright asteroids moves the forward way and adds to it; reversed tracks do not measure that.

## Completeness
No full blind injection run was made on these fields. The lead's figures for S22 1-4 are 50% at V 22.0 (fast) and 21.6 (slow). The depth check at V 20.5 gives a median S/N from 14 to 43 (middle field 33) in the fast range and 8 to 34 (middle 25) in the slow range.

Known objects on the CCD at mid-sector, found at z >= 7.5 (all from the field lists; many faint ones have poor orbits or catalogue magnitudes, so the last columns are lower limits):

| V | 18.5 to 19.0 | 19.0 to 19.5 | 19.5 to 20.0 | 20.0 to 20.5 | 20.5 to 21.0 | 21.0 to 21.5 | 21.5 to 22.0 | 22.0 to 22.5 |
|---|---|---|---|---|---|---|---|---|
| Fast, beyond 4.5 au | 1/1 | 1/1 | - | 5/5 | 3/3 | 4/6 | 6/8 | 2/12 |
| Slow | - | 1/1 | 3/3 | 2/2 | 8/8 | 6/9 | 14/21 | 21/72 |

## Followed beyond one sector, no match in the lists checked
| Field | Range | x | y | BTJD | vx, vy (px/day) | Delta au | V est. | z | E stack | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| 0007_1_4 | slow | 783.8 | 1741.8 | 1503.89 | 3.34, 0.24 | 41.1 | 22.5 | 8.4 | 6.0 | confirmed from the ground (ZTF), S34 on the same orbit, reviewed |
| 0011_1_4 | fast | 973.4 | 1831.6 | 1610.34 | 13.17, 1.42 | 15.7 | 21.3 | 27.0 | 17.8 | linked candidate with S37 1-2 |
| 0018_1_3 | slow | 867.1 | 1973.5 | 1802.86 | -4.02, -0.11 | 32.5 | 22.4 | 9.6 | 6.5 | confirmed from the ground (ZTF, DECam), reviewed |
| 0001_1_3 | fast | 676.8 | 1697.3 | 1339.25 | 15.97, 5.76 | 6.0 | 22.4 | 9.1 | - | linked candidate with MPC tracklet P10IKok |
| 0037_1_2 | fast | 375.5 | 1525.5 | 2319.94 | -12.22, -0.99 | 17.8 | 21.6 | 23.4 | - | linked candidate with S11 1-4 |
| 0006_1_2 | slow | 548.0 | 1259.1 | 1479.16 | -3.69, 0.33 | 49.5 | 22.1 | 11.6 | 9.1 | confirmed from the ground (ZTF) on the second try, reviewed: stands with changes |
| 0009_1_1 | fast | 313.4 | 692.8 | 1556.05 | -7.93, -1.90 | 22.1 | 22.6 | 9.9 | 6.5 | confirmed from the ground (DECam, six nights 2018 to 2020), reviewed |
| 0037_1_1 | fast | 1215.6 | 994.7 | 2319.94 | -6.21, 0.36 | 22.1 | 22.6 | 10.1 | 9.5 | confirmed from the ground (DECam, five nights) and S10 1-1 (630, 773); not reviewed |
| 0037_1_1 | slow | 1215.5 | 994.8 | 2319.97 | -6.22, 0.37 | 22.5 | 22.4 | 8.1 | - | same object as (1216, 995) fast |

## Peaks outside the field lists that are known or reported by others
| Field | Range | x | y | BTJD | vx, vy (px/day) | Delta au | V est. | z | E stack | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| 0013_1_3 | fast | 954.2 | 1281.8 | 1668.90 | 8.83, -0.07 | 14.5 | 22.3 | 8.9 | 6.0 | 2025 NP607 (tool D, under 0.4 px) |
| 0013_1_3 | slow | 868.5 | 1928.2 | 1668.93 | 4.06, 0.15 | 33.4 | 22.2 | 8.7 | - | probably Candidate-1 of Han et al.; confirmed from the ground here (DECam) |
| 0013_1_3 | slow | 994.7 | 1995.3 | 1668.93 | 4.48, -0.03 | 36.2 | 22.2 | 8.7 | 7.1 | very probably TESS TNO-9 (Han et al.); DECam on six nights |
| 0013_1_3 | slow | 1527.8 | 1959.3 | 1668.93 | 4.59, 0.37 | 29.6 | 22.4 | 7.8 | 7.0 | probably Candidate-3 of Han et al.; linked candidate |
| 0007_1_4 | slow | 335.8 | 1813.4 | 1503.89 | 3.52, 0.19 | 38.0 | 22.3 | 11.3 | 7.8 | TESS TNO-8 (Han et al.); ZTF orbit agrees |
| 0011_1_3 | fast | 220.1 | 582.0 | 1610.34 | 9.30, -0.21 | 13.3 | 22.2 | 8.1 | 9.7 | 2025 MT437 |
| 0020_1_4 | fast | 1768.9 | 50.5 | 1855.67 | -8.39, -0.48 | 16.8 | 22.2 | 7.9 | - | comet C/2005 L3 (McNaught) |
| 0039_1_4 | fast | 1292.0 | 144.1 | 2375.75 | 9.16, -0.85 | 11.8 | 22.2 | 8.3 | 5.6 | 2025 MT437 |
| 0007_1_2 | fast | 303.1 | 887.6 | 1503.86 | -5.73, 0.04 | 21.5 | 22.6 | 8.8 | - | 2026 EC176 (0.16 deg shift along its orbit) |
| 0007_1_2 | slow | 302.9 | 887.7 | 1503.89 | -5.72, 0.05 | 21.9 | 22.4 | 8.5 | - | 2026 EC176 |
| 0010_1_2 | fast | 1435.2 | 1788.0 | 1582.56 | -12.32, -2.64 | 8.7 | 22.2 | 9.9 | - | comet C/2013 U2 (Holvorcem), its tail |
| 0020_1_1 | slow | 331.0 | 364.0 | 1855.70 | 4.60, 0.20 | 30.7 | 22.1 | 12.3 | - | P9c0002 (SkyDex), 2 arcsec |
| 0020_1_1 | slow | 534.1 | 725.0 | 1855.70 | 3.81, 0.14 | 36.2 | 22.5 | 10.6 | - | very probably TESS TNO-3 (Han et al.) |
| 0005_1_1 | slow | 697.3 | 1203.0 | 1450.99 | -4.80, 0.19 | 31.0 | 22.7 | 8.8 | - | probably GCT0028 |
| 0005_1_1 | slow | 415.7 | 979.7 | 1450.99 | -4.05, 0.01 | 36.1 | 22.7 | 8.1 | - | probably GCT0264 |
| 0038_1_2 | slow | 901.6 | 1743.2 | 2347.24 | -3.42, -0.27 | 40.5 | 22.4 | 10.0 | - | NSC0474 (Giorgi), 0.8 px |

## Unexplained peaks (one sector each: peaks, nothing more)
"E stack" is the S/N from my separate code, "-" means not run. Values below 6.0 count as not supported, but the known object 2025 MT437 gets only 5.6 in S39, so a low value does not disprove a faint peak.

| Field | Range | x | y | BTJD | vx, vy (px/day) | Delta au | V est. | z | E stack | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| 0037_1_1 | fast | 1868.8 | 962.3 | 2319.94 | -9.36, -0.62 | 14.3 | 22.5 | 10.1 | 8.4 | point-like and steady, supported by the separate stack; no DECam image near in time; no partner in the S10 1-1 box; next test S64 1-2 |
| 0006_1_2 | fast | 203.4 | 1338.8 | 1479.17 | -14.47, 0.35 | 6.5 | 22.4 | 8.5 | 4.9 | ZTF search not decided |
| 0032_1_4 | slow | 1985.8 | 15.7 | 2187.25 | 2.09, 0.12 | 96.6 | 21.7 | 8.3 | - |  |
| 0006_1_2 | slow | 1123.2 | 1110.9 | 1479.16 | -3.10, -0.01 | 55.6 | 22.5 | 8.2 | 6.0 |  |
| 0007_1_4 | fast | 301.0 | 25.1 | 1503.87 | 10.32, -1.69 | 20.9 | 21.5 | 8.1 | 2.3 |  |
| 0006_1_1 | fast | 661.3 | 1824.6 | 1479.17 | -9.50, -0.95 | 12.0 | 22.6 | 8.1 | - | ZTF does not decide; no partner in S33 1-1 or 1-2: mildly against |
| 0007_1_4 | fast | 1659.2 | 1290.0 | 1503.87 | 17.03, 2.53 | 5.3 | 22.3 | 8.0 | 5.8 |  |
| 0006_1_2 | fast | 1866.7 | 912.4 | 1479.17 | -9.44, 1.45 | 22.0 | 22.3 | 8.0 | 5.2 |  |
| 0006_1_1 | slow | 621.8 | 1526.3 | 1479.16 | -3.02, 0.12 | 67.2 | 22.7 | 8.0 | - | gains late, beside a dark patch: weak |
| 0038_1_2 | fast | 480.0 | 436.8 | 2347.21 | -16.89, -0.30 | 4.9 | 22.4 | 8.0 | - |  |
| 0032_1_3 | fast | 1628.1 | 1921.7 | 2187.24 | 16.61, 3.52 | 4.6 | 22.6 | 7.9 | - |  |
| 0011_1_3 | fast | 1377.3 | 303.2 | 1610.34 | 14.44, 0.94 | 10.5 | 22.2 | 7.8 | 3.9 |  |
| 0032_1_3 | fast | 1179.0 | 806.3 | 2187.24 | 9.78, 1.59 | 10.9 | 22.5 | 7.8 | - |  |
| 0037_1_2 | fast | 610.1 | 1333.2 | 2319.94 | -16.39, -5.01 | 9.0 | 22.5 | 7.8 | - |  |
| 0006_1_2 | fast | 769.6 | 1978.1 | 1479.17 | -17.17, 5.47 | 9.4 | 21.3 | 7.8 | 4.9 |  |
| 0008_1_2 | fast | 442.9 | 536.8 | 1529.71 | -14.63, 2.28 | 10.2 | 22.4 | 7.8 | - |  |
| 0008_1_2 | fast | 494.5 | 1452.2 | 1529.71 | -15.93, -4.91 | 7.4 | 22.7 | 7.8 | - |  |
| 0009_1_1 | fast | 596.4 | 1829.7 | 1556.05 | -17.94, -3.01 | 7.1 | 21.5 | 7.7 | 1.9 |  |
| 0009_1_1 | fast | 1352.9 | 1163.4 | 1556.05 | -17.17, 1.18 | 4.7 | 22.8 | 7.7 | 7.0 |  |
| 0012_1_3 | fast | 1561.3 | 1530.1 | 1639.51 | 14.04, 0.32 | 9.8 | 21.8 | 7.6 | 4.9 |  |
| 0013_1_3 | fast | 1868.0 | -1.0 | 1668.90 | 16.77, 3.79 | 5.2 | 21.5 | 7.6 | 7.0 | enters at the CCD edge; E stack 7.0, mostly from the last quarter |
| 0007_1_4 | fast | 1711.7 | 1679.4 | 1503.87 | 14.41, -0.37 | 8.3 | 22.3 | 7.6 | 2.6 |  |
| 0007_1_4 | slow | 183.9 | 1537.5 | 1503.89 | 3.91, -0.03 | 37.3 | 22.8 | 7.6 | 4.7 |  |
| 0020_1_4 | fast | 487.0 | 1692.4 | 1855.67 | -7.15, 1.29 | 16.8 | 22.6 | 7.6 | 4.5 |  |
| 0037_1_3 | slow | 553.5 | 1789.0 | 2319.97 | 4.43, -0.54 | 29.2 | 22.7 | 7.6 | - |  |
| 0037_1_2 | fast | 1393.3 | 1916.7 | 2319.94 | -17.01, -1.92 | 4.1 | 22.8 | 7.6 | - |  |
| 0010_1_2 | fast | 1476.7 | 1239.0 | 1582.56 | -17.91, -0.80 | 4.8 | 22.7 | 7.6 | - |  |
| 0010_1_2 | slow | 82.8 | 630.7 | 1582.56 | -1.67, -0.16 | 89.7 | 22.8 | 7.6 | - |  |
| 0008_1_2 | fast | 1052.4 | 70.1 | 1529.71 | -11.33, 3.91 | 11.9 | 22.7 | 7.6 | - |  |
| 0033_1_1 | fast | 489.5 | 601.3 | 2214.66 | -13.95, 2.55 | 8.1 | 22.6 | 7.6 | - |  |
| 0010_1_2 | fast | 729.0 | 896.3 | 1582.56 | -17.23, -0.42 | 4.4 | 22.8 | 7.5 | - |  |
| 0009_1_1 | fast | 932.3 | 1085.5 | 1556.05 | -16.98, -1.22 | 4.7 | 22.8 | 7.5 | 5.8 |  |

## Residue
| Field | Range | x | y | BTJD | vx, vy (px/day) | Delta au | V est. | z | E stack | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| 0020_1_4 | fast | 2037.6 | 731.5 | 1855.67 | -16.28, 3.04 | 12.2 | 17.9 | 12.6 | 2.7 | residue of asteroid (87) Sylvia |
| 0020_1_4 | fast | 1546.8 | 200.2 | 1855.67 | -14.39, 1.20 | 9.2 | 20.8 | 9.5 | 3.8 | residue beside asteroid (363) Padua |
| 0032_1_3 | fast | 1044.5 | 562.7 | 2187.24 | 7.86, 0.18 | 27.9 | 19.2 | 9.5 | - | residue of asteroid (201) Penelope |
| 0032_1_3 | fast | 835.7 | 556.9 | 2187.24 | 12.30, 0.44 | 18.7 | 19.2 | 10.3 | - | residue of (201) Penelope |
| 0032_1_3 | fast | 1499.5 | 546.3 | 2187.24 | 18.31, -1.21 | 12.8 | 19.0 | 12.1 | - | residue of (201) Penelope |
| 0032_1_3 | fast | 273.5 | 188.5 | 2187.24 | 9.07, 1.11 | 12.8 | 21.5 | 8.2 | - | smeared star residue |
| 0032_1_3 | slow | 730.9 | 552.2 | 2187.25 | 4.29, 0.18 | 49.2 | 19.2 | 13.6 | - | residue of (201) Penelope (same row and brightness) |
| 0037_1_3 | fast | 1570.4 | 1009.7 | 2319.94 | 16.23, -0.26 | 14.0 | 21.6 | 8.2 | - | broad, same row as (407) Arachne: residue likely |
| 0037_1_3 | fast | 1894.6 | 387.1 | 2319.94 | 16.12, -1.63 | 8.4 | 22.0 | 7.7 | - | broad, residue likely |
| 0037_1_3 | slow | 1444.0 | 1010.8 | 2319.97 | 6.31, -0.14 | 33.0 | 20.6 | 8.9 | - | residue of asteroid (407) Arachne, V 13.1, 0.7 px from the path |
| 0033_1_1 | fast | 1708.1 | 1489.9 | 2214.66 | -10.89, 3.18 | 11.8 | 18.3 | 16.5 | - | residue of asteroid (313) Chaldaea |

## Problems
- **Memory.** My own vetting jobs beside the survey ran the machine out of memory between 10:57 and 12:40 UTC. S13 1-3 and S7 1-4 died and were run again with the same command. The slow step of S32 1-4 died once for an unknown reason and passed on the second run.
- **WCS fault.** I found that the sky mapping moved the reference pixel but not its distortion part, first in my tool and then in the lead's loader (`NOTE-FOR-LEAD-wcs-bug.md`). Worker C found it separately. It was fixed before the survey.
- **Tool D misses short-arc objects of 2025.** 2025 MT437 looked unmatched in two sectors. Open peaks may hide more such cases.
- **`FIELDS.csv`** gives wrong sky positions for the second-epoch sectors. The right fields were run.
- **Our Sector 13 records first missed the match with the tables of Han et al.** An independent review found it; the records carry a correction.
- **Order.** S37 1-2 was run ahead of its group, to test the box written for the S11 1-4 peak. The box was pushed at 14:12 UTC and the field claimed at 14:35.
- An S/N of 8.2 that I first gave for the lead's peak 1 was on a different scale. It is withdrawn; the value is 7.0 with the improved code.

## Not checked
- SkyBoT, embargoed lists, reported objects without a published orbit, and most MPEC texts.
- Second TESS sectors for most open peaks. No open peak below z 8 was followed up.
- My separate stack covers only part of the peaks (see the column).
- NOIRLab archive (connection reset) and most DECam list queries, which got no answer: missing DECam images are not evidence.
- Independent review of S37 1-1 (1216, 995). Its record was not compared with the tables of Han et al. by its author; I compared a, i and r by eye and saw no match. The review of S11 1-4 is with the lead.
- The corrections that `review_e2.md` asks for are not yet made in the S9 1-1 and S6 1-2 records.
- Backward orbits nearer than about 12 au, and objects that are on the CCD for less than half of a sector.

Records: `STATUS-E.md`, `results/part-c/`, `results/followup/` (with `review_e.md`, `review_e2.md`), `results/tool-e/`, `tools/e/`.
