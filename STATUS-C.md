# STATUS, survey worker C (24 Dec 2026)

Updated 11:28 UTC. **Part C is running**, code commit 35ee0c5, order of `FIELDS.csv`.

Known-object check on S19 1-2 passed: fast range identical to the lead's result, all saved peaks the same.
Linking tool: `tools/c/README.md`.

## Unexplained peaks (forward, z >= 7.5, no known object)
One sector each. They are peaks, not discoveries. The lead decides on follow-up.

| Field | Range | x, y | RA, Dec at BTJD | vx, vy | delta | z | V | Note |
|---|---|---|---|---|---|---|---|---|
| S3 1-3 | fast | 315.1, 432.0 | 22.5995, 0.5529 at 1395.71 | 17.84, -3.47 | 12.4 | 9.8 | 22.1 | UNEXPLAINED. Point-like, steady growth, no star residue in the picture. Allowed distance about 5 to 12 au. No sector with a good chance of a second look (best 13%) |
| S3 1-3 | slow | 373.7, 1776.3 | 25.5864, -6.4019 at 1395.72 | 4.62, -0.01 | 31.0 | 8.4 | 22.4 | UNEXPLAINED. Point-like, steady growth. Worker E's code: same place, S/N 6.6 forward, 3.0 reversed. Allowed distance about 29 to 44 au. 94% of allowed orbits fall on S30 1-3 (field 44, part B). 2022 QY7 needs a 19 deg shift, unlikely |
| S9 1-4 | fast | 699.8, 810.0 | 164.6497, -4.7964 at 1556.04 | 12.43, -1.81 | 17.4 | 9.9 | 20.2 |  |

## Problem at 11:07 UTC
A check run beside the survey used up the memory and stopped the fields S4 1-4 and S4 1-3. They are run again. Checks now run between fields, never beside one.

## Fields
Counts after cuts at z >= 6.5 / 7 / 7.5. Depth is the median S/N of V 20.5 injections.

| Field | Range | Forward | Reversed | Depth | Flag |
|---|---|---|---|---|---|
| S22 1-3 | fast | 24 / 4 / 0 | 25 / 3 / 1 | 28.9 |  |
| S22 1-3 | slow | 4 / 2 / 1 | 7 / 3 / 1 | 20.78 |  |
| S3 1-3 | fast | 21 / 6 / 3 | 11 / 2 / 0 | 35.24 |  |
| S3 1-3 | slow | 9 / 6 / 6 | 1 / 1 / 1 | 26.68 |  |
| S4 1-4 | fast | not finished | | | |
| S4 1-4 | slow | not finished | | | |
| S4 1-3 | fast | not finished | | | |
| S4 1-3 | slow | not finished | | | |
| S9 1-4 | fast | 32 / 10 / 2 | 21 / 2 / 1 | 34.35 |  |
| S9 1-4 | slow | 7 / 6 / 6 | 0 / 0 / 0 | 25.31 |  |

- Sum, fast: forward 77 / 20 / 5, reversed 57 / 7 / 2
- Sum, slow: forward 20 / 14 / 13, reversed 8 / 4 / 2

## Peaks at z >= 7.5
Also in `results/part-c/peaks_7p5.csv` with sky position, time and distance. One sector only: these are peaks.
Known objects: worker D's tool, rebuilt here from MPC orbits, JPL comets and MPC isolated tracklets. Its extra list of recently reported objects without a designation is not included here.

| Field | Range | Direction | x, y | vx, vy | z | V | Known object | Note |
|---|---|---|---|---|---|---|---|---|
| S22 1-3 | fast | rev | 1532.8, 591.9 | 11.08, 1.17 | 7.7 | 22.7 | nothing known |  |
| S22 1-3 | slow | fwd | 1919.8, 370.0 | -3.63, -0.0 | 8.9 | 22.3 | MATCH (553893) 2012 BW154 V 21.6 |  |
| S22 1-3 | slow | rev | 1593.9, 1175.0 | 2.11, 0.07 | 8.4 | 20.8 | nothing known | reversed track |
| S3 1-3 | fast | fwd | 669.2, 194.7 | 13.94, 0.94 | 21.1 | 20.3 | MATCH C/2012 F3 (PANSTARRS) V 20.7 |  |
| S3 1-3 | fast | fwd | 831.5, 1438.3 | 7.19, -0.62 | 14.3 | 22.0 | MATCH (670321) 2013 NT33 V 21.4 |  |
| S3 1-3 | fast | fwd | 315.1, 432.0 | 17.84, -3.47 | 9.8 | 22.1 | nothing known | UNEXPLAINED. Point-like, steady growth, no star residue in the picture. Allowed distance about 5 to 12 au. No sector with a good chance of a second look (best 13%) |
| S3 1-3 | slow | fwd | 751.5, 1161.7 | 2.81, -0.08 | 23.4 | 21.5 | MATCH (303775) 2005 QU182 V 21.0 |  |
| S3 1-3 | slow | fwd | 536.6, 2030.5 | 4.05, 0.18 | 21.8 | 21.6 | MATCH (523629) 2008 SP266 V 21.3 |  |
| S3 1-3 | slow | fwd | 1668.8, 1466.3 | 3.9, -0.32 | 21.1 | 21.6 | MATCH (523735) 2014 QX441 V 21.2 |  |
| S3 1-3 | slow | fwd | 305.5, 988.7 | 3.65, -0.13 | 19.1 | 21.5 | MATCH (523640) 2010 RO64 V 21.4 |  |
| S3 1-3 | slow | fwd | 1017.6, 1798.1 | 3.6, -0.12 | 13.2 | 22.1 | MATCH (834635) 2010 RN64 V 21.6 |  |
| S3 1-3 | slow | fwd | 373.7, 1776.3 | 4.62, -0.01 | 8.4 | 22.4 | WEAK 2022 QY7 V 22.5 | UNEXPLAINED. Point-like, steady growth. Worker E's code: same place, S/N 6.6 forward, 3.0 reversed. Allowed distance about 29 to 44 au. 94% of allowed orbits fall on S30 1-3 (field 44, part B). 2022 QY7 needs a 19 deg shift, unlikely |
| S3 1-3 | slow | rev | 1010.8, 1537.2 | -5.09, 0.95 | 7.8 | 21.8 | CROSS (1048) Feodosia V 14.1 | reversed track; crosses bright asteroid (1048) Feodosia |
| S9 1-4 | fast | fwd | 699.8, 810.0 | 12.43, -1.81 | 9.9 | 20.2 | CROSS (85) Io V 12.4 |  |
| S9 1-4 | fast | fwd | 877.9, 1298.2 | 7.51, -0.49 | 10.5 | 22.6 | MATCH (559177) 2015 BF518 V 22.4 |  |
| S9 1-4 | fast | rev | 673.5, 811.1 | -10.22, 1.5 | 8.6 | 19.9 | CROSS (85) Io V 12.4 |  |
| S9 1-4 | slow | fwd | 1408.4, 1143.2 | 3.18, 0.04 | 21.5 | 21.5 | MATCH (523671) 2013 FZ27 V 21.1 |  |
| S9 1-4 | slow | fwd | 145.3, 1061.1 | 4.64, -0.03 | 12.3 | 22.2 | MATCH (523771) 2014 XP40 V 21.6 |  |
| S9 1-4 | slow | fwd | 1139.1, 1757.0 | 3.71, -0.11 | 11.3 | 22.3 | MATCH 2014 XW40 V 22.1 |  |
| S9 1-4 | slow | fwd | 1329.5, 1827.6 | 5.09, 0.19 | 10.4 | 22.3 | MATCH (535992) 2015 BF519 V 22.1 |  |
| S9 1-4 | slow | fwd | 1456.9, 1729.5 | 3.51, 0.01 | 9.1 | 22.5 | MATCH 2015 BQ518 V 22.1 |  |
| S9 1-4 | slow | fwd | 1004.1, 1324.2 | 2.05, -0.14 | 8.8 | 22.9 | MATCH (532037) Chiminigagua V 22.1 |  |

## Known objects brighter than V 22.5 in range, and whether they were found
| Field | Range | Object | V | px/day | x, y | z |
|---|---|---|---|---|---|---|
| S22 1-3 | fast | (847418) 2025 HX36 | 22.1 | 6.9 | 950, 117 | no |
| S22 1-3 | fast | (552474) 2010 AW153 | 22.3 | 6.4 | 2007, 1927 | no |
| S22 1-3 | slow | (553893) 2012 BW154 | 21.6 | 3.6 | 1920, 370 | 8.9 |
| S22 1-3 | slow | (523683) 2014 CP23 | 22.0 | 3.9 | 1626, 463 | no |
| S22 1-3 | slow | (535466) 2015 AK281 | 22.2 | 4.1 | 2016, 1977 | no |
| S22 1-3 | slow | 2024 FX28 | 22.5 | 3.4 | 208, 350 | no |
| S22 1-3 | slow | 2014 YQ99 | 22.5 | 4.2 | 96, 994 | no |
| S3 1-3 | fast | C/2012 F3 (PANSTARRS) | 20.7 | 13.9 | 672, 193 | 21.1 |
| S3 1-3 | fast | (670321) 2013 NT33 | 21.4 | 7.2 | 834, 1437 | 14.3 |
| S3 1-3 | slow | (303775) 2005 QU182 | 21.0 | 2.8 | 752, 1161 | 23.4 |
| S3 1-3 | slow | (523735) 2014 QX441 | 21.2 | 3.9 | 1670, 1465 | 21.1 |
| S3 1-3 | slow | (523629) 2008 SP266 | 21.4 | 4.0 | 538, 2029 | 21.8 |
| S3 1-3 | slow | (523640) 2010 RO64 | 21.4 | 3.6 | 307, 988 | 19.1 |
| S3 1-3 | slow | (834635) 2010 RN64 | 21.6 | 3.6 | 1019, 1798 | 13.2 |
| S3 1-3 | slow | 2014 TB86 | 22.4 | 4.0 | 244, 703 | no |
| S9 1-4 | fast | (543377) 2014 BF70 | 21.5 | 8.2 | 2044, 124 | no |
| S9 1-4 | fast | (559177) 2015 BF518 | 22.4 | 7.5 | 875, 1297 | 10.5 |
| S9 1-4 | slow | (523671) 2013 FZ27 | 21.1 | 3.2 | 1407, 1142 | 21.5 |
| S9 1-4 | slow | (523771) 2014 XP40 | 21.6 | 4.6 | 144, 1060 | 12.3 |
| S9 1-4 | slow | (532037) Chiminigagua | 22.1 | 2.0 | 1004, 1324 | 8.8 |
| S9 1-4 | slow | (535992) 2015 BF519 | 22.1 | 5.1 | 1328, 1827 | 10.4 |
| S9 1-4 | slow | 2014 XW40 | 22.2 | 3.7 | 1138, 1756 | 11.3 |
| S9 1-4 | slow | 2015 BQ518 | 22.2 | 3.5 | 1456, 1729 | 9.1 |
| S9 1-4 | slow | 2026 DM93 | 22.4 | 4.7 | 1674, 1024 | no |
| S9 1-4 | slow | (535993) 2015 BG519 | 22.5 | 3.8 | 42, 1437 | 6.5 |
| S9 1-4 | slow | 2026 EC122 | 22.5 | 3.6 | 13, 540 | no |
