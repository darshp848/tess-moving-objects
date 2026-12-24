# REFLOOR: the slow range again with the lower grid floor (session refloor)

Final version, 24 December 2026, 19:01 UTC. One Claude Opus session. A Fable subagent read the code and the main results at 18:30 and its points are in; no astronomer has checked any of it. Rules and predicted places: `refloor/RULES.md`. Nothing was sent to anyone.

## Answer first
- **The repair does what `methods` said, and it is small.** On the 46 planted objects of true z 6.5 to 7.5 in S19 1-2, floor 5.0 finds 42 and floor 6.0 finds 33. In the fields below: of 1466 planted objects 1166 are found over 6.5 instead of 1129 (of those found between 6.5 and 7.5, 202 instead of 168); the real lists over 6.5 grow from 76 to 85 forward and from 36 to 39 reversed; over 7.5 from 36 to 37 forward (the extra one is an artefact, see below) and 1 to 1 reversed (S19 1-4 counted once).
- **None of the second-sector matches here comes from the repair.** Every one is also in the list of floor 6.0. What helped was searching the right field.
- **V - T of known slow objects is about 0.94, not 0.65** (task 5).
- **A11 now has three TESS sectors:** S58 1-4 at z 15.1 and S85 1-4 at z 8.0, blind, at places pushed before.
- **A2 has a third TESS sector:** S57 1-4 at z 10.2, blind, 0.1 px from the place pushed before; light 0.48 +- 0.04 e/s against 0.54 +- 0.05 in S17.
- **A4 has a weak match in S61 1-4 and in S88 1-3** (z 6.9 both).
- **A3 in S59 is not a real contradiction.** A blind peak of z 6.2 sits 0.3 px from its place; the light measured in S19 leads one to expect about 7.0, not 9.5. The forced score there is 8.8.
- **A5 stays under 6.5 in S61 (6.46)** where the planted objects say it should pass. The forced score is 6.4. In S88 1-4 it is not found; that field is a weak test.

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
| S47 1-1, rows 256 to 512 | 6.0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| S47 1-1, rows 256 to 512 | 5.0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| S57 1-4, rows 0 to 256 | 6.0 | 1 / 1 / 1 | 0 / 0 / 0 | 0 |
| S57 1-4, rows 0 to 256 | 5.0 | 1 / 1 / 1 | 0 / 0 / 0 | 0 |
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
| S47 1-1, rows 256 to 512 | C49 | x 1617 to 1931, y 411 to 454 (100%) | nothing | 58 and 58 of 64, median z 11.9 at V 21.6 | - |
| S57 1-4, rows 0 to 256 | A2 | 1198, 202 | (1198.0, 201.6) z 10.23 | 60 and 57 of 64, median z 9.7 at V 21.8; with the light of the first sector: median z 9.5, 92% over 6.5 | 11.88 (10.49); planted 11.5 (9.8); highest of 300 copies 2.88; 0.48 +- 0.04 e/s |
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


How to read it. "Rows": only a strip of the CCD was loaded; counts belong to that strip. The two floors are two lists of the same run and are never added. "Planted" are objects of the expected speed and brightness put into the same images; the second and first number are floor 5.0 and 6.0. "Forced" is the S/N along a path known before: **not a blind detection**. "Base" uses the plain template, "fixed" the template that went through the same star removal. S2_430 is Candidate-5 of Han et al. (2025 VS38), S1_950 is GCT0130 (G. Cerati), S1_308 is probably 2025 NA550 (Rubin): objects of others, used as tests.

## A11
| Sector | Predicted from its ZTF orbit | Found blind | z | Light, e/s | Highest of 300 displaced copies, forced |
|---|---|---|---|---|---|
| S18 1-3, 2019 (first peak, again) | 867.1, 1973.5 | 867.2, 1973.5 | 9.0 | 0.54 +- 0.05 | 2.6 (object: 10.1) |
| S58 1-4, 2022 | 195.7, 1620.7 | 195.6, 1620.7 | 15.1 | 0.64 +- 0.04 | 2.8 (16.2) |
| S85 1-4, 2024 | 1471.0, 1564.4 | 1471.1, 1564.6 | 8.0 | 0.51 +- 0.05 | 2.5 (9.5) |

The places were pushed at 17:24 and the first result at 18:00. Worker E had written the same two places at 14:56. The orbit is made from ZTF images of 2019 to 2022 with a weak pull from the S18 track; no TESS data of S58 or S85 are in it. The reviewer worked out the places with an orbit code of its own and got the same within 0.2 px, and found no known object there. I found no record that anybody had searched these fields. Not done: a second search code, a new orbit fit with all three sectors, a picture for S58 (its signal is positive in all eight parts of the sector).

## A4, A3, A5
- **A4.** S61 is not a blind result for me: the older whole-CCD run was known, and there the same peak ended just under 6.5. So z moves by about 0.5 between two runs on the same images. Planted objects as faint as A4 pass 6.5 in 62% (S61) and 45% (S88) of cases, so by my own rule S88 "is no test" and the match was partly luck. The forced scores are the better evidence: 7.7 and 8.0, where 300 displaced copies reach 2.4 and 3.1. Light 0.37 +- 0.04 e/s in S7, 0.32 +- 0.04 in S88, not measured in S61. The place in S88 is off by 0.4 px, not the 1.1 px of the table: prediction and search use slightly different mid-times.
- **A3.** The forced score in S59 was seen before I had a rule for it. The planted V 21.25 came from the mean depth of S19 1-4, which is 0.6 mag off at the place of A3.
- **A5.** By the letter this is a miss that counts against it in S61 (6.46, limit 6.5; 91% of the planted objects pass). But a blind peak is 0.2 px from the place, and the forced score passes the rule written before (over 5, over all copies). Its light in S61 is lower than in S7 by an amount I did not measure; the noise at that place is 30% above normal.

## Peaks of the C list: boxes with nothing in them
- **C48** (S2 1-1, 100% of the orbits on the CCD), **C49** (S20 1-1 and S47 1-1, 100% each) and **C47** (S21 1-1, 91%): nothing, and 91 to 100% of the planted objects are found. This counts against them. For all C objects the planted brightness comes from the mean depth and can be wrong by 0.6 mag.
- **C36:** two CCDs with 41 and 44% of its orbits, nothing, 94% found: counts against it.
- **C34:** S28 1-2 (100%) and S1 1-2 (62%), nothing over 6.5, 89 and 80% found: counts against it.
- **C15: the miss in S11 1-4 says nothing.** Only 22 of 64 planted objects are found there. `OBJECTS.md` says that this field "counts against it"; that should be taken back.
- **A23** in S29 1-1: the same peak as before (now z 6.8). Only 15 of 64 planted objects as faint as A23 are found, so this field could neither confirm nor remove it.
- **S1_308** is missing in S28 1-4 with both floors, where 55 of 64 planted objects are found.

## Known answers
- **S19 1-2, repeated exactly:** 42 and 33 of 46; z 7.5 to 8.5: 39 and 34 of 41; reversed places over 6.5: 24 and 21; over 7.5: 1 and 1. All 13 forward and 11 reversed peaks of the list on file came back.
- **2003 UP292 in S19 1-4:** the whole-CCD run misses it with both floors; a strip of the same rows finds it with floor 5.0 (z 7.18) and not with 6.0. The reason: its refined z is 6.9 to 7.2, but the grid shows only 4.9 in one version of the images and 5.4 in the other, about 70 to 75% (`refloor/up292.py`, `up292c.py`). So floor 5.0 still loses some objects of true z 7. The cause is the coarse step in speed (0.10 px/day); a finer grid would cure it, a lower floor only eases it. Not tested here.
- Low-weight peaks: with floor 5.0 a forward "peak" of z 7.5 appears in S58 at (1610, 1715) with almost no data behind it (1% of the normal weight). It passes the cuts. A least weight after the refinement would remove such cases; not tested.

## Forced score with the "fixed" template (task 4)
Written anew from the text; the original code is not in the repository. It returns the planted light within 5% (that only shows that it agrees with its own model). Gain in S/N over the plain template on 502 planted objects: +0.10 +- 0.01 mag; 1 to 3 px/day +0.01 +- 0.04, 3 to 4 px/day +0.09 +- 0.02, 4 to 6.3 px/day +0.13 +- 0.02. On 35 real known objects: +0.11 +- 0.03 mag. At 3 to 6 px/day this agrees with Astra's own table (+0.08 to +0.23). Below 3 px/day, where Astra has the larger gains (+0.29 and +0.41 on average), I see none, but on few objects, all at 2.4 to 3.0 px/day. Only the 20 best peaks of each strip were scored again, not the 50 of every field.

## V - T of known objects (task 5)
Light measured at the JPL place of every known object of V under 22.5 at 1 to 6 px/day in 5 fields of Sectors 3 to 10 (`refloor/light_*.json`, 43 objects), whether the search had found it or not. **V - T = 0.95 +- 0.04 (n 31, scatter 0.18) for forced S/N of 7 or more**; V under 21.5, no limit on S/N: 0.92 +- 0.03 (n 10, scatter 0.07); all with S/N over 3: 0.94 +- 0.04 (n 36, scatter 0.21). V is the catalogue value and is itself uncertain by 0.1 to 0.2 mag. 7 of the 43 objects have a forced S/N under 3.
All objects with no signal (S/N under 3) have 2026 designations; probably their orbits are too poor for a place good to a pixel, so I read nothing into them.
A cruder way (`refloor/colour.py`, from the S/N in the saved lists of all branches and the mean depth of each field) gives 0.92 +- 0.03 for the slow range (119 sightings, scatter 0.28) and 1.03 +- 0.03 for the fast one (47, scatter 0.16). I had expected it to come out too large, because found objects lie in the better places of a field; for the slow range the two ways agree. **0.65 is too small for these objects:** slow-range limits in V that were worked out with 0.65 are about 0.3 mag too bright. That agrees in size with the gap between planted and known objects in `methods.md` (problem 2). The fast range was not measured with the light itself.

## For the linking desk
`results/part-refloor/PEAKS-FLOOR5.csv`: every peak over 6.5 after cuts, forward and reversed, with `in_floor6_list`. The files `*_slow_floor5.json` hold both lists. Their names do not match the pattern that the desk collects, on purpose, so that the floors are not mixed. New over 6.5 with floor 5.0 only:

| Field | Direction | x, y | z | z on the grid | Remark |
|---|---|---|---|---|---|
| S1 1-2 | forward | 1325, 1077 | 6.76 | 5.72 |  |
| S1 1-2 | forward | 352, 1113 | 6.58 | 5.58 |  |
| S1 1-2 | forward | 109, 960 | 6.50 | 5.92 |  |
| S1 1-2 | reversed | 1179, 1174 | 6.73 | 5.96 |  |
| S2 1-1 | forward | 1369, 612 | 6.51 | 5.80 |  |
| S2 1-1 | reversed | 1674, 294 | 6.51 | 5.82 |  |
| S19 1-4 | forward | 70, 844 | 7.18 | 5.40 | known: (757460) 2003 UP292 |
| S19 1-4 | forward | 337, 745 | 6.63 | 5.72 |  |
| S20 1-1 | reversed | 1326, 1883 | 6.53 | 5.88 |  |
| S21 1-1 | forward | 1221, 1523 | 6.59 | 5.85 |  |
| S21 1-1 | forward | 1738, 1503 | 6.58 | 5.44 |  |
| S28 1-2 | forward | 275, 1134 | 7.01 | 5.37 |  |
| S58 1-4 | forward | 1610, 1715 | 7.53 | 5.66 | almost no data, artefact |

## Not done
- S48 1-2 (C31), S39 1-4 (C9), S32 1-1 (C43) and S70 3-1 (A2) were not reached. A1 was not run again.
- Predicted speeds are taken over one day at mid-sector, found ones over the whole sector. They can differ by 0.3 px/day from TESS's own motion, inside the limit of 0.5.
- The scaling with first-sector light uses the distance from TESS only and does not carry the 10% error of the light.
- No second code for A2 in S57; its picture is `results/part-refloor/s0057_1_4_r0_A2_1.png`.
- For the first two strips (S59, S61) the light was not measured.
