# SURVEY, worker M

Written 13:58 UTC, 24 December 2026. DRAFT, made while the survey runs.

## Fields done

4 CCD-sectors, 143 square degrees each, 571 in all (sky seen twice counts twice). Counts are forward:reversed after cuts. "50% limit" is the V magnitude at which half of the planted objects are found, for three speed groups (6 to 10, 10 to 14, 14 to 18 px/day; slow: 1 to 2.7, 2.7 to 4.3, 4.3 to 6). It is the full blind test of Sector 22 camera 1 CCD 4 scaled with the depth measured in each field, not a full test in each field. "Known" counts catalogued objects brighter than V 22 and farther than 4.5 au from the Sun that are on the CCD for more than 18 days: found at z of 7.5 or more, of all.

| Field | Part | Range | Ecl. lat. | 6.5 | 7 | 7.5 | 8 | 50% limit, V | Known | Noisy |
|---|---|---|---|---|---|---|---|---|---|---|
| s0005_1_2 | B | fast | -24.1 | 78:31 | 10:3 | 2:0 | 2:0 | 22.2 / 22.3 / 22.4 | 2 of 3 | no |
| s0005_1_2 | B | slow | -24.1 | 11:8 | 9:2 | 5:0 | 5:0 | 21.8 / 22.1 / 22.2 | 3 of 3 | no |
| s0027_1_4 | B | fast | -11.66 | 36:23 | 10:4 | 5:1 | 3:0 | 21.7 / 21.8 / 21.9 | 1 of 2 | no |
| s0027_1_4 | B | slow | -11.66 | 6:1 | 4:1 | 3:0 | 3:0 | 21.2 / 21.5 / 21.7 | 0 of 1 | no |
| s0028_1_4 | C | fast | -11.66 | 29:6 | 4:0 | 1:0 | 1:0 | 21.9 / 22.0 / 22.0 | 0 of 1 | no |
| s0028_1_4 | C | slow | -11.66 | 5:0 | 4:0 | 1:0 | 1:0 | 21.4 / 21.9 / 21.9 | 1 of 2 | no |
| s0017_1_2 | B | fast | 24.1 | 58:36 | 7:4 | 2:1 | 1:0 | 22.0 / 22.1 / 22.1 | 1 of 1 | no |
| s0017_1_2 | B | slow | 24.1 | 3:6 | 1:0 | 1:0 | 1:0 | 21.4 / 21.9 / 21.9 | 1 of 1 | no |

**6 to 18 px/day, 4 fields:** 201:96 at 6.5, 31:11 at 7, 10:2 at 7.5, 7:0 at 8, 6:0 at 9. Median 50% limits 21.95 / 22.02 / 22.09. Known objects found 4 of 7.

**1 to 6 px/day, 4 fields:** 25:15 at 6.5, 18:3 at 7, 10:0 at 7.5, 10:0 at 8, 9:0 at 9. Median 50% limits 21.38 / 21.91 / 21.89. Known objects found 5 of 7.

Claimed but not finished: s0008_1_1.

## Forward peaks with z of 7.5 or more and no known object in the pipeline's own list

| Field | Range | x, y | BTJD | vx, vy | px/day | delta | z | V | shape | What I saw |
|---|---|---|---|---|---|---|---|---|---|---|
| s0027_1_4 | fast | 80.4, 1173.7 | 2048.464 | 11.21, -3.72 | 11.8 | 14.1 | 13.7 | 21.6 | 0.88 | probably a streak along the detector columns, not an object: `results/part-b/s0027_1_4_x80_y1174.md` |
| s0027_1_4 | slow | 819.6, 1979.6 | 2048.485 | 4.43, -0.10 | 4.4 | 34.8 | 12.5 | 22.0 | 0.83 | probably Candidate-1 of Han et al. 2026, second sector of the S13 1-3 object (869, 1928): not our find |
| s0027_1_4 | slow | 740.1, 1969.5 | 2048.485 | 3.97, 0.11 | 4.0 | 31.5 | 10.6 | 22.3 | 0.82 | TNO-9 of Han et al. 2026, second sector of the S13 1-3 object (995, 1995): a recovery |
| s0027_1_4 | fast | 262.3, 326.7 | 2048.464 | 9.62, 3.66 | 10.3 | 15.5 | 8.3 | 20.6 | 0.85 | smeared star residue: drop |
| s0027_1_4 | fast | 386.0, 51.5 | 2048.464 | 15.62, -1.43 | 15.7 | 4.5 | 7.8 | 22.2 | 0.87 | above 14 px/day and z below 8.5: may be lifted by crossing asteroids (`ALERT-FABLE.md`) |
| s0027_1_4 | fast | 1897.5, 1285.1 | 2048.464 | 13.64, -0.51 | 13.6 | 5.3 | 7.6 | 21.9 | 0.88 | at the threshold, uneven segments: probably chance |
| s0017_1_2 | fast | 422.8, 1614.7 | 1777.193 | 15.42, 3.01 | 15.7 | 8.6 | 7.6 | 22.7 | 0.90 | an asteroid trail in part 5 gives most of the S/N: drop |

## Reversed peaks with z of 7.5 or more

| Field | Range | x, y | BTJD | vx, vy | px/day | delta | z | V | shape | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| s0017_1_2 | fast | 375.5, 1511.7 | 1777.193 | -16.55, 6.55 | 17.8 | 7.8 | 7.9 | 22.6 | 0.86 |  |
| s0027_1_4 | fast | 1922.5, 1665.4 | 2048.464 | -13.50, -3.73 | 14.0 | 6.9 | 7.6 | 22.3 | 0.95 |  |

## Known objects found blind

| Field | Range | x, y | BTJD | vx, vy | px/day | delta | z | V | shape | Object |
|---|---|---|---|---|---|---|---|---|---|---|
| s0005_1_2 | slow | 861.4, 1579.3 | 1450.985 | -3.44, 0.16 | 3.4 | 39.7 | 55.4 | 20.3 | 0.91 | (229762) G!kun\|\|'homdima |
| s0028_1_4 | fast | 1785.6, 1320.5 | 2074.485 | 18.39, 1.96 | 18.5 | 6.3 | 46.2 | 19.9 | 0.98 | (145627) 2006 RY102 |
| s0017_1_2 | slow | 44.6, 766.2 | 1777.193 | 3.11, -0.01 | 3.1 | 43.7 | 30.2 | 21.1 | 0.86 | (202421) 2005 UQ513 |
| s0005_1_2 | slow | 1719.2, 1164.6 | 1450.985 | -5.03, -0.02 | 5.0 | 28.0 | 27.7 | 21.3 | 0.94 | (523644) 2010 VX11 |
| s0005_1_2 | slow | 564.5, 497.0 | 1450.985 | -6.40, -0.19 | 6.4 | 19.4 | 24.5 | 21.3 | 0.98 | (600217) 2011 QY100 |
| s0005_1_2 | fast | 564.5, 497.1 | 1450.985 | -6.40, -0.20 | 6.4 | 19.8 | 24.5 | 21.7 | 0.86 | (600217) 2011 QY100 |
| s0005_1_2 | fast | 1342.6, 1496.9 | 1450.985 | -15.52, -0.39 | 15.5 | 7.5 | 14.4 | 18.6 | 0.92 | C/2011 KP36 (Spacewatch) |
| s0005_1_2 | slow | 338.5, 1850.8 | 1450.985 | -3.37, 0.12 | 3.4 | 46.4 | 12.9 | 22.4 | 0.94 | (535020) 2014 WG509 |
| s0017_1_2 | fast | 1711.9, 1167.5 | 1777.193 | 8.09, 1.34 | 8.2 | 16.2 | 12.3 | 22.1 | 0.87 | 2017 SX398 |
| s0027_1_4 | fast | 880.8, 15.1 | 2048.464 | 6.46, -0.49 | 6.5 | 21.3 | 12.0 | 22.0 | 0.81 | (55576) Amycus |
| s0027_1_4 | slow | 881.0, 15.3 | 2048.485 | 6.44, -0.49 | 6.5 | 18.3 | 12.0 | 21.7 | 0.93 | (55576) Amycus |
| s0028_1_4 | slow | 88.5, 378.1 | 2074.500 | 3.74, 0.06 | 3.7 | 39.4 | 11.8 | 22.0 | 0.82 | 2010 PU75 |
| s0005_1_2 | slow | 765.4, 1965.0 | 1450.985 | -4.04, -0.22 | 4.0 | 32.5 | 8.2 | 22.8 | 0.82 | (856771) 2011 VZ24 |

## Problems
