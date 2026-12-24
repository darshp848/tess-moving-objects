# REFLOOR: the slow range again with the lower grid floor (session refloor)

Interim state of 18:45 UTC, 24 December 2026. Work goes on; rules and predicted places: `refloor/RULES.md` (each pushed before the run it applies to). All by one Claude Opus session; no astronomer and no other session has checked it.

**A11 has a second and a third TESS sector.** Blind, both floors:

| Sector | Predicted from its ZTF orbit | Found blind | z | Light |
|---|---|---|---|---|
| S18 1-3 (first peak, again) | 867.1, 1973.5 | 867.2, 1973.5 | 9.0 | 0.54 +- 0.05 e/s |
| S58 1-4, 2022 | 195.7, 1620.7 | 195.6, 1620.7 | 15.1 | 0.64 +- 0.04 e/s |
| S85 1-4, 2024 | 1471.0, 1564.4 | 1471.1, 1564.6 | 8.0 | see table |

Worker E had written the same two places earlier; I pushed them at 17:24, before loading. The orbit used no TESS data of S58 or S85. Both floors find it, so this is not an effect of the repair: I found no record that anybody had searched these fields. Not done: a second code, a review.

**A4: a peak at its place in two more sectors, just over the limit of 6.5.** S61 1-4 z 6.90 and S88 1-3 z 6.95, each 0.4 px from its place at the same moment (the table gives 1.1 px for S88, because prediction and search use mid-times that differ a little). S61 is not a blind result for me: the older whole-CCD run was known, and there the same peak ended under 6.5. So z moves by about 0.5 between two runs on the same images. Planted objects as faint as A4 are found over 6.5 in 62% (S61) and 45% (S88) of cases, so a match there was partly luck. The forced score is the better evidence: 7.7 and 8.0, where 300 displaced copies reach 2.4 and 3.1. Light 0.37 +- 0.04 e/s in S7 and 0.32 +- 0.04 in S88; not measured in S61.

| Field | Floor | Forward over 6.5 / 7 / 7.5 | Reversed over 6.5 / 7 / 7.5 | Known objects over 6.5 |
|---|---|---|---|---|
| S1 1-2, rows 768 to 1280 | 6.0 | 1 / 0 / 0 | 3 / 0 / 0 | 0 |
| S1 1-2, rows 768 to 1280 | 5.0 | 4 / 0 / 0 | 4 / 0 / 0 | 0 |
| S2 1-1 | 6.0 | 9 / 4 / 2 | 4 / 1 / 1 | 0 |
| S2 1-1 | 5.0 | 10 / 4 / 2 | 5 / 1 / 1 | 0 |
| S7 1-3, rows 1792 to 2048 | 6.0 | 2 / 1 / 1 | 1 / 0 / 0 | 0 |
| S7 1-3, rows 1792 to 2048 | 5.0 | 2 / 1 / 1 | 1 / 0 / 0 | 0 |
| S7 1-4, rows 1536 to 1792 | 6.0 | 2 / 2 / 2 | 1 / 0 / 0 | 0 |
| S7 1-4, rows 1536 to 1792 | 5.0 | 2 / 2 / 2 | 1 / 0 / 0 | 0 |
| S8 1-1, rows 512 to 768 | 6.0 | 1 / 1 / 0 | 2 / 0 / 0 | 0 |
| S8 1-1, rows 512 to 768 | 5.0 | 1 / 1 / 0 | 2 / 0 / 0 | 0 |
| S8 1-2, rows 512 to 768 | 6.0 | 4 / 1 / 1 | 0 / 0 / 0 | 1 |
| S8 1-2, rows 512 to 768 | 5.0 | 4 / 1 / 1 | 0 / 0 / 0 | 1 |
| S11 1-4 | 6.0 | 6 / 4 / 3 | 2 / 0 / 0 | 3 |
| S11 1-4 | 5.0 | 6 / 4 / 3 | 2 / 0 / 0 | 3 |
| S17 1-3, rows 1536 to 1792 | 6.0 | 2 / 1 / 1 | 1 / 0 / 0 | 0 |
| S17 1-3, rows 1536 to 1792 | 5.0 | 2 / 1 / 1 | 1 / 0 / 0 | 0 |
| S18 1-3, rows 1792 to 2048 | 6.0 | 1 / 1 / 1 | 1 / 1 / 0 | 0 |
| S18 1-3, rows 1792 to 2048 | 5.0 | 1 / 1 / 1 | 1 / 1 / 0 | 0 |
| S19 1-4, rows 768 to 1024 | 6.0 | 0 / 0 / 0 | 1 / 0 / 0 | 0 |
| S19 1-4, rows 768 to 1024 | 5.0 | 1 / 1 / 0 | 1 / 0 / 0 | 1, new: (757460) 2003 UP292 (V 21.9, z 7.2, 0.1 px off) |
| S19 1-4 | 6.0 | 6 / 5 / 5 | 3 / 0 / 0 | 4 |
| S19 1-4 | 5.0 | 7 / 5 / 5 | 3 / 0 / 0 | 4 |
| S20 1-1 | 6.0 | 10 / 5 / 3 | 5 / 0 / 0 | 1 |
| S20 1-1 | 5.0 | 10 / 5 / 3 | 6 / 0 / 0 | 1 |
| S21 1-1 | 6.0 | 10 / 7 / 6 | 4 / 0 / 0 | 4 |
| S21 1-1 | 5.0 | 12 / 7 / 6 | 4 / 0 / 0 | 4 |
| S28 1-2, rows 768 to 1280 | 6.0 | 1 / 0 / 0 | 0 / 0 / 0 | 0 |
| S28 1-2, rows 768 to 1280 | 5.0 | 2 / 1 / 0 | 0 / 0 / 0 | 0 |
| S28 1-4, rows 896 to 1536 | 6.0 | 1 / 0 / 0 | 0 / 0 / 0 | 0 |
| S28 1-4, rows 896 to 1536 | 5.0 | 1 / 0 / 0 | 0 / 0 / 0 | 0 |
| S29 1-1, rows 512 to 1024 | 6.0 | 3 / 2 / 2 | 1 / 0 / 0 | 0 |
| S29 1-1, rows 512 to 1024 | 5.0 | 3 / 2 / 2 | 1 / 0 / 0 | 0 |
| S58 1-4, rows 1536 to 1792 | 6.0 | 2 / 2 / 1 | 0 / 0 / 0 | 0 |
| S58 1-4, rows 1536 to 1792 | 5.0 | 3 / 3 / 2 | 0 / 0 / 0 | 0 |
| S59 1-4, rows 1536 to 1792 | 6.0 | 2 / 1 / 1 | 1 / 0 / 0 | 1 |
| S59 1-4, rows 1536 to 1792 | 5.0 | 2 / 1 / 1 | 1 / 0 / 0 | 1 |
| S61 1-4, rows 1792 to 2048 | 6.0 | 3 / 1 / 1 | 0 / 0 / 0 | 0 |
| S61 1-4, rows 1792 to 2048 | 5.0 | 3 / 1 / 1 | 0 / 0 / 0 | 0 |
| S85 1-4, rows 1536 to 1792 | 6.0 | 2 / 2 / 1 | 2 / 0 / 0 | 0 |
| S85 1-4, rows 1536 to 1792 | 5.0 | 2 / 2 / 1 | 2 / 0 / 0 | 0 |
| S88 1-3, rows 1792 to 2048 | 6.0 | 1 / 0 / 0 | 1 / 0 / 0 | 0 |
| S88 1-3, rows 1792 to 2048 | 5.0 | 1 / 0 / 0 | 1 / 0 / 0 | 0 |
| S88 1-4, rows 1792 to 2048 | 6.0 | 6 / 5 / 4 | 4 / 3 / 0 | 1 |
| S88 1-4, rows 1792 to 2048 | 5.0 | 6 / 5 / 4 | 4 / 3 / 0 | 1 |

| Field | Object or first peak | Predicted place (share of orbits) | Blind, floor 5.0 | Planted objects found over 6.5, floor 5.0 and 6.0 | Forced: fixed (base) |
|---|---|---|---|---|---|
| S1 1-2, rows 768 to 1280 | C34 | x 640 to 2020, y 981 to 1155 (62%) | nothing | 102 and 98 of 128, median z 7.9 at V 21.8 | - |
| S2 1-1 | C48 | x 916 to 1846, y 833 to 910 (100%) | nothing | 62 and 61 of 64, median z 8.9 at V 22.1 | - |
| S8 1-1, rows 512 to 768 | C36 | x 1715 to 2045, y 563 to 621 (41%) | nothing | 60 and 59 of 63, median z 9.4 at V 21.7 | - |
| S8 1-2, rows 512 to 768 | C36 | x 19 to 382, y 538 to 608 (44%) | nothing | 59 and 58 of 63, median z 9.7 at V 21.7 | - |
| S11 1-4 | C15 | x 55 to 1362, y 977 to 1067 (95%) | nothing | 22 and 18 of 64, median z 5.9 at V 22.0 | - |
| S19 1-4, rows 768 to 1024 | 2003 UP292 | 70, 843 | (70.5, 843.5) z 7.18 NEW with 5.0 = (757460) 2003 UP292 | - | - |
| S19 1-4 | 2003 UP292 | 70, 843 | nothing | - | - |
| S20 1-1 | C49 | x 177 to 1148, y 236 to 350 (100%) | nothing | 64 and 64 of 64, median z 13.0 at V 21.6 | - |
| S21 1-1 | C47 | x 1161 to 2011, y 1682 to 1756 (91%) | nothing | 61 and 61 of 64, median z 9.7 at V 22.0 | - |
| S28 1-2, rows 768 to 1280 | C34 | x 337 to 1375, y 1079 to 1184 (100%) | nothing | 57 and 55 of 64, median z 8.2 at V 21.8 | - |
| S28 1-2, rows 768 to 1280 | S2_430 | x 1608 to 2027, y 955 to 1062 (32%) | nothing | 30 and 26 of 64, median z 6.3 at V 22.2 | - |
| S28 1-4, rows 896 to 1536 | S1_950 | x 770 to 2026, y 1439 to 1504 (84%) | (949.5, 1470.4) z 6.92. Orbit: (949.5, 1470.4) LINK. Chance links 0.0925 (every random place links: the orbit test selects nothing here) | 50 and 47 of 64, median z 7.6 at V 21.8 | - |
| S28 1-4, rows 896 to 1536 | S1_308 | x 421 to 1405, y 1021 to 1088 (100%) | nothing. Orbit: -. Chance links 0.0 | 55 and 50 of 64, median z 8.2 at V 21.7 | - |
| S29 1-1, rows 512 to 1024 | A23 | x 22 to 1029, y 604 to 675 (69%) | (962.7, 653.4) z 6.82. Orbit: (962.7, 653.4) LINK. Chance links 0.0997 | 15 and 13 of 64, median z 2.8 at V 22.4 | - |
| S29 1-1, rows 512 to 1024 | S2_430 | x 30 to 689, y 952 to 1014 (60%) | (538.8, 988.9) z 8.45. Orbit: (538.8, 988.9) LINK. Chance links 0.0557 | 43 and 42 of 64, median z 7.1 at V 22.2 | - |
| S58 1-4, rows 1536 to 1792 | A11 | 196, 1621 | (195.6, 1620.7) z 15.12 | 63 and 63 of 63, median z 16.4 at V 21.4; with the light of the first sector: median z 11.5, 100% over 6.5 | 16.15 (14.67); planted 18.8 (17.5); highest of 300 copies 2.76; 0.64 +- 0.04 e/s |
| S59 1-4, rows 1536 to 1792 | A3 | 1203, 1565 | (1203.1, 1565.2) z 6.22 | 59 and 59 of 63, median z 11.9 at V 21.2; with the light of the first sector: median z 7.0, 71% over 6.5 | 8.82 (7.48); planted ? (?); highest of 40 copies 3.61 |
| S61 1-4, rows 1792 to 2048 | A4 | 347, 1837 | (347.8, 1837.3) z 6.90 | 26 and 26 of 32, median z 7.9 at V 22.0; with the light of the first sector: median z 6.7, 62% over 6.5 | 7.68 (7.51); planted 9.7 (9.6); highest of 300 copies 2.39 |
| S61 1-4, rows 1792 to 2048 | A5 | 1960, 1877 | (1959.8, 1876.6) z 6.46 | 31 and 31 of 32, median z 11.1 at V 21.8; with the light of the first sector: median z 10.0, 91% over 6.5 | 6.44 (6.21); planted 12.6 (11.8); highest of 300 copies 3.58 |
| S85 1-4, rows 1536 to 1792 | A11 | 1471, 1564 | (1471.1, 1564.6) z 8.04 | 60 and 60 of 63, median z 12.3 at V 21.3; with the light of the first sector: median z 8.6, 94% over 6.5 | 9.45 (8.89); planted 13.9 (12.6); highest of 300 copies 2.47; 0.51 +- 0.05 e/s |
| S88 1-3, rows 1792 to 2048 | A4 | 1694, 1898 | (1692.8, 1898.0) z 6.95 | 35 and 35 of 64, median z 7.2 at V 22.0; with the light of the first sector: median z 6.1, 45% over 6.5 | 8.0 (7.25); planted 9.6 (9.1); highest of 300 copies 3.06; 0.32 +- 0.04 e/s |
| S88 1-4, rows 1792 to 2048 | A5 | 1237, 2034 | nothing | 36 and 33 of 64, median z 6.8 at V 21.7; with the light of the first sector: median z 6.1, 45% over 6.5 | 5.13 (5.22); planted 9.2 (8.6); highest of 300 copies 2.88; 0.34 +- 0.07 e/s |
| S7 1-3, rows 1792 to 2048 | A4 (first peak, again) | 1666, 1977 | (1666.0, 1976.8) z 8.34 | - | 8.94 (8.7); planted ? (?); highest of 300 copies 3.35; 0.37 +- 0.04 e/s |
| S7 1-4, rows 1536 to 1792 | A5 (first peak, again) | 784, 1742 | (783.8, 1741.7) z 8.27 | - | 10.89 (9.22); planted ? (?); highest of 300 copies 3.09; 0.49 +- 0.04 e/s |
| S17 1-3, rows 1536 to 1792 | A2 (first peak, again) | 956, 1607 | (955.9, 1606.6) z 7.76 | - | 9.85 (10.02); planted ? (?); highest of 300 copies 2.96; 0.54 +- 0.05 e/s |
| S18 1-3, rows 1792 to 2048 | A11 (first peak, again) | 867, 1974 | (867.2, 1973.5) z 9.02 | - | 10.12 (9.36); planted ? (?); highest of 300 copies 2.57; 0.54 +- 0.05 e/s |
| S19 1-4 | A3 (first peak, again) | 72, 1900 | (71.9, 1900.3) z 9.84 | - | 10.36 (10.19); planted ? (?); highest of 300 copies 3.05; 0.50 +- 0.05 e/s |
| S20 1-1 | A13 (first peak, again) | 1120, 1824 | (1120.4, 1823.7) z 7.30 | 58 and 56 of 64, median z 8.0 at V 22.2 | 7.3 (7.41); planted ? (?); highest of 300 copies 2.91; 0.29 +- 0.04 e/s |


**Known answer, S19 1-2: repeated.** 400 planted objects. True z 6.5 to 7.5: 42 of 46 found with floor 5.0, 33 of 46 with 6.0. 7.5 to 8.5: 39 and 34 of 41. Reversed places over 6.5: 24 and 21; over 7.5: 1 and 1. These are the numbers of session `methods` (test 36).
**Second known answer, S19 1-4: failed.** 2003 UP292 (true z 6.8 to 7.2 by session `methods`) is not in the list with floor 5.0 either.

"Forced" is the S/N summed along a path that was known before. It is not a blind detection. The planted brightness of A3, A4, A5, A11 and A2 comes from the mean depth of the first field and is probably too high; see the entry of 17:59 in the rules.
