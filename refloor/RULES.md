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
