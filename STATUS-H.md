# STATUS, survey worker H
13:58 UTC, 24 Dec 2026.

Survey running. Driver: `tools/h/survey.py`. Pipeline commit `0af6b87`, in its own worktree, nothing in `search/` changed. Order: part A first to last (partner J comes from the other end), then untouched fields of B and C from the middle.

**Check on S19 1-2 (finished 12:57 UTC): identical to the lead's file.** All counts, both depths and every peak of z 7 or more agree to the printed digits, in both speed ranges. Bienor z 47.4, 2006 UX184 z 9.9, the unexplained peak at x 848, y 803 z 9.1. No reversed peak at 7.5.

## Fields
Counts are forward:reversed after cuts at z 6.5 / 7 / 7.5. Depth is the S/N of V = 20.5 injections in five speed bins, slow to fast.

| Field | 6 to 18 px/day | Depth | 1 to 6 px/day | Depth | Minutes |
|---|---|---|---|---|---|
| s0010_1_3 | 39:13 / 7:0 / 2:0 | 27 30 33 37 39 | 10:1 / 6:0 / 5:0 | 12 20 25 31 36 | 9 |
| s0005_1_3 | 12:15 / 2:0 / 0:0 | 27 31 35 38 41 | 8:1 / 8:0 / 5:0 | 16 22 27 35 39 | 13 |
| s0029_1_3 | 34:12 / 7:1 / 0:0 | 26 29 32 34 37 | 1:0 / 1:0 / 1:0 | 12 16 23 29 33 | 17 |
| s0035_1_3 | - | - | - | - | 0 |

Total 6 to 18 px/day, 3 fields, forward:reversed: 85:40 at 6.5, 16:1 at 7, 2:0 at 7.5, 2:0 at 8.  
Total 1 to 6 px/day, 3 fields, forward:reversed: 19:2 at 6.5, 15:0 at 7, 11:0 at 7.5, 9:0 at 8.  

Claimed, not finished: s0035_1_3.

## Forward peaks, z >= 7.5, no known object found by `search/known.py`
The full known-object check belongs to session K. V is the value printed by the vetting step.

| Peak | x, y | vx, vy | delta | z | V | shape | Note |
|---|---|---|---|---|---|---|---|
| s0005_1_3_slow_fwd5 | 1780.9, 1838.2 | 3.35, -0.37 | 40.9 | 7.7 | 22.9 | 0.93 | Picture clean: point-like, steady growth in all six parts, odd bins stronger than even (5.6, 2.6). Path passes a star near its end. Second epoch in part A: S31 1-3 |

## Forward peaks that match a known object

| Peak | x, y | vx, vy | delta | z | V | shape | Note |
|---|---|---|---|---|---|---|---|
| s0010_1_3_fast_fwd1 | 1664.1, 1422.0 | 12.31, 1.23 | 7.9 | 16.8 | 21.9 | 0.95 | (769015) 2015 GM83 |
| s0010_1_3_fast_fwd2 | 1699.5, 683.5 | 11.57, -3.04 | 9.4 | 9.35 | 22.3 | 0.88 | 2020 FP7 |
| s0010_1_3_slow_fwd1 | 361.4, 533.9 | 3.73, 0.18 | 46.8 | 18.3 | 21.3 | 0.88 | (120132) 2003 FY128 |
| s0010_1_3_slow_fwd2 | 2049.1, 1280.1 | 3.6, -0.27 | 38.3 | 15.7 | 21.7 | 0.88 | (671087) 2014 FY71 |
| s0010_1_3_slow_fwd3 | 1155.4, 1983.3 | 4.48, -0.14 | 32.0 | 11.0 | 22.3 | 0.94 | (690456) 2014 GK65 |
| s0010_1_3_slow_fwd4 | 1294.3, 2015.8 | 3.37, 0.13 | 43.7 | 11.67 | 22.4 | 0.89 | 2026 JD12 |
| s0010_1_3_slow_fwd5 | 1515.5, 1567.7 | 5.24, -0.38 | 23.1 | 7.53 | 22.5 | 0.86 | 2015 GZ89 |
| s0005_1_3_slow_fwd1 | 1742.4, 683.5 | 3.8, -0.36 | 37.6 | 47.02 | 20.6 | 0.92 | (145453) 2005 RR43 |
| s0005_1_3_slow_fwd2 | 1339.4, 1710.6 | 4.61, 0.02 | 29.9 | 16.55 | 22.0 | 0.96 | (523751) 2014 UU224 |
| s0005_1_3_slow_fwd3 | 343.0, 1774.5 | 3.93, 0.31 | 39.9 | 15.91 | 21.9 | 0.9 | (15874) 1996 TL66 |
| s0005_1_3_slow_fwd4 | 1431.2, 1305.1 | 3.65, -0.24 | 36.6 | 8.65 | 22.7 | 0.85 | (523622) 2007 TG422 |
| s0029_1_3_slow_fwd1 | 640.8, 2037.9 | 3.66, 0.12 | 49.2 | 10.83 | 22.3 | 0.88 | (686073) 2010 PT66 |

## Reversed peaks, z >= 7.5

| Peak | x, y | vx, vy | delta | z | V | shape | Note |
|---|---|---|---|---|---|---|---|

## Known objects in the speed range, V < 22.5, on the CCD for more than 20 days

| V | in range | found (any z >= 6) | found z >= 7.5 |
|---|---|---|---|
| 0 to 20 | 0 | 0 | 0 |
| 20 to 21 | 2 | 2 | 2 |
| 21 to 21.5 | 1 | 1 | 1 |
| 21.5 to 22 | 6 | 6 | 6 |
| 22 to 22.5 | 9 | 5 | 2 |
