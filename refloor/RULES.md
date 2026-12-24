# Rules of session refloor

Written 24 December 2026, 17:25 UTC, before any image of round 1 was loaded here. Times from the machine clock.

**Search.** Code of `lead`, slow range (1 to 6 px/day), with commit `b01f9ab` of `methods`: grid peaks are refined from 5.0 instead of 6.0. Nothing else in the search or in the cuts is changed. Final limits stay: z 6.5 for the second-sector list, 7.5 for the survey list.
**Two lists from one search.** The refinement of one grid peak does not depend on the others. So the list "floor 6.0" is made from the same run with the hits whose grid value `z0` is 6.0 or more; cuts, removal of duplicates and local scaling are done for each list on its own. Every result file names both. Counts of the two floors are never added.
**Fields.** Sectors 56 and later: only the rows of image tiles (256 rows, 8 tiles) that hold the box, with the strip loader of `methods` (its test 30). Earlier sectors: whole CCDs where time allows.

**Match.**
- Known place (an orbit from ground images): a forward peak after cuts within 5 px in x and in y, speed within 0.5 px/day.
- Box (orbits that one sector allows): z >= 6.5 after cuts, inside the box widened by 15 px, speed within 0.5 px/day of the range; then one orbit must fit both tracks (`tools/c/link.py`), and the chance links are counted. Otherwise it is only "a peak in the box".
- z >= 6.5 is a match. A peak of 6.0 to 6.5 is reported, and is not a match.

**When a miss counts.** After the real search, 64 objects per row of tiles are planted in the same images before star subtraction, with the predicted speed (within 0.6 px/day in x and y), distance and brightness, and searched blind. Share found at z >= 6.5 with floor 5.0, among those on the chip for over 60% of the time: 80% or more: a miss counts against the object. 50 to 80%: weak. Under 50%: the field is no test.
The brightness comes from the S/N in the first sector and the measured S/N of planted V 20.5 objects there, scaled by the distance from TESS. The first peak was picked because it was high, so this is probably a little too bright (not corrected; about 0.1 mag). Brightness changes of the object and phase are not in it.

**Known answer first.** S19 1-2, slow: the peaks of `results/part-gates/s0019_1_2_slow.json` must come back, and the planted test of `methods` (test 36) must give 42 and 33 of 46 with at most the same number of reversed places over 7.5.

## Round 1: exact places from ground orbits (orbits: `refloor/ground_orbits.json`, collected by session identity-2)
| Field and first row | Object | Predicted x, y at mid-sector | vx, vy px/day | planted V (V - T = 0.65) |
|---|---|---|---|---|
| s0059_1_4_r1536 | A3 | 1203.4, 1565.2 | -3.92, 0.06 | 21.25 |
| s0061_1_4_r1792 | A4 | 347.4, 1837.3 | 3.66, -0.19 | 22.03 |
| s0061_1_4_r1792 | A5 | 1959.9, 1876.8 | 3.38, -0.01 | 21.75 |
| s0058_1_4_r1536 | A11 | 195.7, 1620.7 | -3.67, 0.1 | 21.35 |
| s0085_1_4_r1536 | A11 | 1471.0, 1564.4 | -4.0, -0.1 | 21.34 |
| s0088_1_3_r1792 | A4 | 1693.8, 1898.5 | 3.96, 0.06 | 22.04 |
| s0088_1_4_r1792 | A5 | 1237.2, 2033.5 | 3.58, 0.21 | 21.74 |
| s0057_1_4_r0 | A2 | 1197.9, 201.5 | -5.79, -0.61 | 21.84 |

Seen before by others, so not blind for me: A3 in S59 (lead: no peak; `methods`: 6.6 in a strip with floor 6.0), A4 in S61 (7.2 before the local scaling, under 6.5 after it), A5 in S61 (6.8). I found no record of anybody having searched S58 1-4, S85 1-4, S88 1-3, S88 1-4 or S57 1-4.

## Round 2 (written 17:29 UTC, before any of these fields was loaded here): whole CCDs of Sectors 1 to 48
All of them were searched before with floor 6.0 by the survey sessions, so the lists of floor 6.0 can be compared with theirs. What the floor 5.0 list holds at these places was not known to anybody.
Boxes hold 95% of the orbits allowed by the first peak (`tools/p/ahead.py` of the linking desk, run here at 17:27 with its settings; `refloor/boxes.json`). "Share" is the part of the orbits on the CCD. A miss with a share under 50% says little even when the planted objects are found.
S1_950 is B8 (GCT0130, G. Cerati) and S1_308 is B9 (very probably 2025 NA550, Rubin): real objects of others, so good tests. B9 was not seen in S28 1-4 with floor 6.0.
Order: S20 1-1, S2 1-1, S21 1-1, S11 1-4, S8 1-1, S8 1-2, S28 1-4, S28 1-2, S47 1-1, S1 1-2, S29 1-1, S48 1-2, S39 1-4, S32 1-1, mixed with the strips of round 1, as far as time allows. Fields not reached are named in the report.

| Field | Object or peak | First peak | Share | x | y | px/day | planted V |
|---|---|---|---|---|---|---|---|
| S20 1-1 | C49 | s0060_1_1 (221.3, 665.3) z 8.5 | 100% | 177.0 to 1147.7 | 236.0 to 349.7 | 2.5 to 2.8 | 21.57 |
| S2 1-1 | C48 | s0029_1_1 (984.0, 527.7) z 8.6 | 100% | 916.4 to 1846.3 | 832.9 to 909.9 | 4.0 to 4.4 | 22.09 |
| S21 1-1 | C47 | s0048_1_2 (629.7, 1664.7) z 8.7 | 91% | 1160.8 to 2011.4 | 1681.8 to 1756.3 | 3.4 to 3.8 | 21.98 |
| S11 1-4 | C15 | s0038_1_4 (1231.4, 1319.6) z 8.3 | 95% | 55.2 to 1362.3 | 977.3 to 1067.3 | 4.7 to 5.4 | 22.02 |
| S8 1-1 | C36 | s0035_1_1 (1075.3, 648.2) z 9.6 | 41% | 1715.4 to 2045.0 | 562.9 to 620.7 | 2.9 to 3.1 | 21.74 |
| S8 1-2 | C36 | s0035_1_1 (1075.3, 648.2) z 9.6 | 44% | 18.7 to 382.1 | 537.9 to 607.9 | 2.9 to 3.2 | 21.74 |
| S1 1-2 | C34 | s0068_1_2 (1075.8, 1386.7) z 9.9 | 62% | 639.6 to 2020.5 | 980.7 to 1155.1 | 3.1 to 3.9 | 21.81 |
| S28 1-2 | C34 | s0068_1_2 (1075.8, 1386.7) z 9.9 | 100% | 337.3 to 1374.6 | 1078.8 to 1183.8 | 3.2 to 3.6 | 21.81 |
| S28 1-2 | A23 | s0002_1_1 (582.6, 791.5) z 7.9 | 27% | 1655.2 to 2031.6 | 612.6 to 714.9 | 4.5 to 5.1 | 22.41 |
| S28 1-2 | S2_430 | s0002_1_1 (430.0, 931.8) z 8.6 | 32% | 1607.7 to 2026.8 | 955.2 to 1062.0 | 3.9 to 4.4 | 22.19 |
| S28 1-4 | S1_950 | s0001_1_4 (950.2, 1504.3) z 8.9 | 84% | 770.2 to 2025.9 | 1439.3 to 1503.6 | 4.6 to 5.3 | 21.81 |
| S28 1-4 | S1_308 | s0001_1_4 (307.8, 1153.9) z 8.7 | 100% | 421.4 to 1405.2 | 1021.3 to 1087.9 | 3.7 to 4.1 | 21.74 |
| S47 1-1 | C49 | s0060_1_1 (221.3, 665.3) z 8.5 | 100% | 1617.1 to 1930.7 | 411.1 to 453.6 | 2.5 to 2.7 | 21.57 |
| S29 1-1 | A23 | s0002_1_1 (582.6, 791.5) z 7.9 | 69% | 22.0 to 1029.4 | 603.8 to 674.6 | 4.4 to 5.0 | 22.41 |
| S29 1-1 | S2_430 | s0002_1_1 (430.0, 931.8) z 8.6 | 60% | 29.6 to 688.9 | 952.3 to 1013.9 | 3.9 to 4.3 | 22.19 |
| S48 1-2 | C31 | s0021_1_1 (1333.9, 1213.3) z 10.7 | 56% | 15.8 to 786.3 | 1140.2 to 1228.9 | 4.2 to 4.9 | 21.91 |
| S39 1-4 | C9 | s0012_1_4 (917.3, 1765.0) z 8.7 | 66% | 928.4 to 2027.6 | 1631.6 to 1710.1 | 4.8 to 5.6 | 21.29 |
| S32 1-1 | C43 | s0005_1_1 (697.3, 1203.0) z 8.8 | 51% | 25.9 to 913.0 | 1239.5 to 1322.8 | 4.5 to 5.1 | 22.31 |
| S20 1-1 | A13, ground orbit | s0020_1_1 (1120.4, 1823.7) z 7.3 | exact | 1120.4 | 1823.6 | 3.5 | 22.16 |
| S47 1-1 | A13, ground orbit | s0020_1_1 (1120.4, 1823.7) z 7.3 | exact | 1705.0 | 1823.1 | 3.6 | 22.12 |

Correction 17:29: A21 (S6 1-2) is not a test for S33 1-1. Its ZTF orbit puts it at x 2061, off the chip (`refloor/places2.csv`). The peak of S33 1-1 at (1762, 1448), z 7.2, in its older box is not A21.

## Forced score at a known place (written 17:36 UTC)
Task 4 of `tasks/repairs.md`. `refloor/fixed.py` scores a track with a template that went through the same star subtraction as the data ("fixed") and with the plain template ("base"). It is written anew from the text of GPT-6.3 Astra; his code is not in the repository.
**One result was seen before this rule: A3 in S59 1-4** at the place of its ground orbit, 8.8 (fixed) and 7.5 (base), 40 displaced copies, highest 3.6. So for A3 this is not a test with a rule written first.
For all others from now on: 300 displaced copies (10 to 110 px away, same speed). "Light at the known place": fixed S/N of 5 or more and higher than every copy. Expected value: the median of the planted objects of the same field, scored the same way. Under half of that is a contradiction to the object's brightness. Nothing is fitted: the path is that of the ground orbit.
A forced score is never a blind detection and does not count as a match in the table.
The 20 best forward (none for whole CCDs since 17:48; task 4 asks for 50; cut for time, 24 displaced copies each) and reversed peaks of each field are scored again too. That only sorts peaks; no limit is set on it here, and no peak is accepted or dropped by it.

Added 17:37 UTC, before loading: S19 1-4, whole CCD, as a second known answer. 2003 UP292 is in no list with floor 6.0; `methods` measured a true z of 6.8 to 7.2 for it. Test: is it in the list with floor 5.0, within 5 px of its JPL place? A3 is there too (z 9.8 on file). No objects are planted.

Added 17:49 UTC: the forced score also gives the light of the source, `flux` in e/s = sum(t r / sd2) / sum(t t / sd2), corrected for what the star removal takes away (T = 20.44 - 2.5 log10 flux), and `sens`, the S/N per e/s at that place, beside the median of the displaced copies. The planted objects show how well the flux comes back. S59 and S61 ran before this was added.

Added 17:59 UTC, after the result for A3 in S19 1-4 was seen: **the planted brightness of round 1 was probably too high.** The mean depth of a field does not hold at every place: S19 1-4 gives A3 a flux of 0.50 +- 0.05 e/s (V 21.84 with V - T = 0.65), not V 21.26 as I had worked out from its S/N and the mean depth. So the flux of A4, A5, A11 and A2 is measured in their first sectors too (strips of S7 1-3, S7 1-4, S18 1-3, S17 1-3, forced at the place of the ground orbit). The expected S/N in the second sector is then the median S/N of the planted objects times (first-sector flux / planted flux), corrected for distance. The limits (80%, 50%) are applied to the share of planted objects whose S/N, scaled like that, is over 6.5. Nothing else changes. Both numbers are reported.
Box objects (C list) keep the brightness from the mean depth. It can be wrong by 0.6 mag or so; their misses are to be read with that.

Changed 18:03 UTC, for time: the fields S28 1-4, S28 1-2, S47 1-1, S29 1-1, S48 1-2, S39 1-4, S32 1-1, S8 1-1, S8 1-2 and S1 1-2 are run as strips of rows that hold the boxes, not as whole CCDs. Boxes are unchanged. None of them had been searched here. S19 1-4 rows 768 to 1024 is added to find out why 2003 UP292 is missing.

Added 18:21 UTC, before loading: **light of known objects** (task 5). The first estimate (`refloor/colour.py`, from the S/N in the saved lists and the mean depth of the field) has a flaw that A3 showed: recovered objects lie in the better places of a field, so it makes V - T too large. Second way (`refloor/known_light.py`): S4 1-3, S10 1-4, S5 1-4, S3 1-3 and S9 1-4, picked because their old lists hold the most peaks; every known object of V under 22.5 at 1 to 6 px/day that stays on the chip, found or not, forced at its JPL place. Reported: V - T of those with a forced S/N of 7 or more, median and scatter, and the S/N of "fixed" against "base" for the same objects. With a limit on S/N the faint end is biased to bright ones; the numbers for V under 21.5 are given beside it.
