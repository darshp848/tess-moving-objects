# STATUS, survey worker H
19:22 UTC, 24 Dec 2026.

**First, for G, F, P and the lead (18:30 UTC): a linked candidate in three TESS sectors.** S13 1-2 (73, 1988) z 11.7, S27 1-1 (120, 2026) z 7.7 and S67 1-4 (529, 1565) z 11.3 lie on one orbit (36 au from the Sun, a 43.5 au, tilt 24.4 deg). The box for S67 was pushed before loading. No ground image looked at. Worker E's separate code supports the S13 peak (7.9) but not the S27 one (5.4, limit 6). A separate AI agent reviewed it and could not break it; no match in the lists it searched. **Also:** my S10 1-1 peak (630, 773) belongs to worker E's object of S37 1-1 (1216, 995); E has it. Record: `results/part-a/LINKS-H.md`.

**Survey finished.** Part A is done, no listed field is free. `SURVEY-H.md` has the summary. Pipeline commit `0af6b87`, in its own worktree, nothing in `search/` changed; S67 1-4 with `lead` at `dd42d583`.

**See also `ALERT-H.md`.** **For the lead: peaks that rest on almost no data pass the cuts, in both directions.** At 16:36 UTC, over 268 result files, 4 of 6 reversed peaks of z 9 or more use under 10% of the usual weight. So do 14 unmatched forward peaks of z 9 or more, and no known object does. Table and list: `results/part-a/LOW-WEIGHT.md`. Nothing was changed in the search.

**Check on S19 1-2 (finished 12:57 UTC): identical to the lead's file.** All counts, both depths and every peak of z 7 or more agree to the printed digits, in both speed ranges. Bienor z 47.4, 2006 UX184 z 9.9, the unexplained peak at x 848, y 803 z 9.1. No reversed peak at 7.5.

S22 1-1: the peak at x 169, y 1449 (z 16.0) matches 2016 FH13, one of the four known backward (retrograde) Centaurs named in `ADVICE.md`. The search only has forward paths, so this is one real case where such an object is still caught.

**For G, K and P (15:42 UTC): S17 1-1 fast, x 1156.9, y 1519.9, vx 7.15, vy -0.94, delta about 17 au, z 9.6, V about 22.3.** No match in `search/known.py`. RA 21.8255, Dec +32.1685 at BTJD 1777.193; RA 22.4245, Dec +32.2584 at 1764.714; RA 21.2349, Dec +32.0158 at 1789.672 (seen from TESS). North enough for ZTF. A peak in one sector, not followed up by me.

**For G, K and P (16:58 UTC): S31 1-1 fast, x 1645.2, y 1564.9, vx -17.92, vy -3.11, delta about 5.3 au, z 8.8, V about 22.6.** Clean picture, no match in `search/known.py`. RA 43.6287, Dec -5.4526 at BTJD 2157.238; RA 44.8195, Dec -4.7563 at 2144.537; RA 42.4001, Dec -5.9695 at 2169.939 (seen from TESS). At this speed (18.2 px/day) it is at the fast end of the search, about where Jupiter Trojans begin. A peak in one sector, not followed up by me.

**For G, K and P (17:24 UTC), the best one: S27 1-1 slow, x 1582.4, y 2040.4, vx -4.64, vy -0.35, delta about 29 au (free to vary), z 11.0, V about 22.4.** Clean picture, eight of eight segments positive. No match in `search/known.py`. RA 297.7398, Dec -39.6522 at BTJD 2048.464; RA 298.1522, Dec -39.5531 at 2036.301; RA 297.3243, Dec -39.7208 at 2060.627 (seen from TESS). It runs 2 to 10 px from the CCD edge. A peak in one sector, not followed up by me. Too far south for ZTF.

## Fields
Counts are forward:reversed after cuts at z 6.5 / 7 / 7.5. Depth is the S/N of V = 20.5 injections in five speed bins, slow to fast.

| Field | 6 to 18 px/day | Depth | 1 to 6 px/day | Depth | Minutes |
|---|---|---|---|---|---|
| s0010_1_3 | 39:13 / 7:0 / 2:0 | 27 30 33 37 39 | 10:1 / 6:0 / 5:0 | 12 20 25 31 36 | 9 |
| s0005_1_3 | 12:15 / 2:0 / 0:0 | 27 31 35 38 41 | 8:1 / 8:0 / 5:0 | 16 22 27 35 39 | 13 |
| s0029_1_3 | 34:12 / 7:1 / 0:0 | 26 29 32 34 37 | 1:0 / 1:0 / 1:0 | 12 16 23 29 33 | 17 |
| s0035_1_3 | 44:15 / 6:3 / 3:1 | 26 29 33 36 38 | 6:0 / 5:0 / 5:0 | 12 19 25 32 38 | 14 |
| s0022_1_1 | 84:62 / 9:10 / 1:1 | 30 33 37 40 43 | 4:1 / 2:0 / 1:0 | 15 22 30 38 44 | 15 |
| s0002_1_2 | 117:55 / 15:10 / 2:2 | 37 41 46 50 54 | 9:7 / 4:1 / 4:0 | 18 26 35 44 51 | 14 |
| s0021_1_2 | 68:56 / 8:5 / 0:0 | 37 39 43 45 48 | 3:0 / 1:0 / 1:0 | 18 31 36 42 45 | 15 |
| s0010_1_1 | 87:35 / 14:3 / 4:0 | 30 33 37 41 43 | 4:1 / 1:0 / 0:0 | 15 22 29 37 42 | 13 |
| s0017_1_1 | 42:32 / 3:2 / 2:0 | 25 28 31 34 37 | 9:4 / 2:0 / 1:0 | 9 12 18 23 27 | 13 |
| s0030_1_1 | 66:38 / 8:7 / 2:1 | 29 32 35 40 42 | 5:1 / 4:1 / 1:0 | 13 20 30 34 39 | 21 |
| s0035_1_2 | 67:44 / 7:1 / 3:0 | 31 33 37 41 42 | 6:4 / 2:2 / 2:0 | 13 22 31 36 43 | 14 |
| s0030_1_2 | 81:30 / 13:4 / 2:0 | 35 38 43 46 49 | 14:7 / 5:0 / 4:0 | 18 24 33 40 44 | 17 |
| s0031_1_1 | 89:51 / 12:8 / 2:2 | 34 36 39 43 45 | 11:6 / 6:0 / 5:0 | 17 22 29 36 39 | 16 |
| s0027_1_1 | 67:56 / 9:7 / 3:0 | 26 28 32 36 38 | 6:6 / 3:1 / 2:0 | 9 14 21 27 33 | 24 |
| s0045_2_4 | - | - | - | - | 0 |
| s0067_1_4 | - | - | 9:6 / 5:0 / 4:0 | 9 12 17 22 27 | 21 |

Total 6 to 18 px/day, 14 fields, forward:reversed: 897:514 at 6.5, 120:61 at 7, 26:7 at 7.5, 17:2 at 8.  
Total 1 to 6 px/day, 15 fields, forward:reversed: 105:45 at 6.5, 55:5 at 7, 41:0 at 7.5, 36:0 at 8.  

No result file: s0045_2_4.

## Forward peaks, z >= 7.5, no known object found by `search/known.py`
The full known-object check belongs to session K. V is the value printed by the vetting step.

| Peak | x, y | vx, vy | delta | z | V | shape | Note |
|---|---|---|---|---|---|---|---|
| s0067_1_4_slow_fwd1 | 529.1, 1564.7 | 3.86, -0.36 | 32.6 | 11.3 | 22.1 | 0.78 | **Third sector of pair 2**, in the box written before loading. Point-like, stronger in the first ten days. LINKS-H.md |
| s0027_1_1_slow_fwd1 | 1582.4, 2040.4 | -4.64, -0.35 | 29.3 | 11.04 | 22.4 | 0.8 | **Best unmatched peak of this worker.** Point-like in odd and even bins and in all six parts, eight of eight segments positive, chi 4.2 for 7, reversed peaks of the field stay under 7.5. Caution: 2 to 10 px from the upper edge of the CCD, so part of the surroundings is missing |
| s0067_1_4_slow_fwd3 | 625.8, 1801.7 | 3.68, -0.31 | 40.1 | 10.72 | 22.2 | 0.91 | Clean, point-like, both orbits. RA 292.9550, Dec -39.7622 at BTJD 3140.527. No link in 315 lists. Picture seen after the field was finished |
| s0017_1_1_fast_fwd2 | 1156.9, 1519.9 | 7.15, -0.94 | 17.0 | 9.65 | 22.3 | 0.76 | Bright point-like core in parts 1, 2, 4 and 5 of 6, steady growth outside a gap, six of six weighted segments positive, chi 3.1 for 6, normal weight. Dark spot beside the core (shape 0.76). Reversed peaks of the field stay under 7.5 |
| s0067_1_4_slow_fwd4 | 389.7, 1461.2 | 4.33, -0.04 | 28.2 | 8.99 | 22.2 | 0.9 | Clean, point-like, both orbits. RA 294.2836, Dec -37.5658 at BTJD 3140.527. No link in 315 lists |
| s0031_1_1_fast_fwd2 | 1645.2, 1564.9 | -17.92, -3.11 | 5.3 | 8.82 | 22.6 | 0.92 | **Clean picture:** point-like in odd and even bins, steady growth in both orbits, eight of eight segments positive, chi 7.2 for 7, normal weight, no bright star on the path |
| s0027_1_1_fast_fwd1 | 54.6, 1006.2 | -12.61, -2.17 | 15.2 | 8.57 | 21.4 | 0.9 | Residue near the left edge: broad, most of the signal in two short stretches, V 21.4 would give a much higher z. Leaves the CCD after two thirds. Drop |
| s0002_1_2_fast_fwd1 | 1068.8, 1588.0 | -6.75, 0.05 | 18.0 | 8.21 | 22.9 | 0.6 | Point-like core, steady growth, but dark row-like residue under the source in part 4/6, shape 0.60. Weak. Highest reversed peak away from the corner is below it |
| s0010_1_1_fast_fwd2 | 630.0, 773.1 | -6.19, 0.27 | 21.7 | 8.2 | 22.8 | 0.81 | Point-like, growth uneven (flat for 5 days in the middle, partly the gap between orbits). **Fits one orbit with S37 1-1 (1216, 995), z 10.1: LINKS-H.md, pair 1** |
| s0035_1_3_fast_fwd1 | 298.6, 254.8 | 17.94, 2.22 | 12.5 | 8.0 | 22.3 | 0.93 | Core present in all parts, steady growth, but dark row residue and a broad halo in several parts. Doubtful (seen only at 18:08 UTC, missed before) |
| s0035_1_3_fast_fwd2 | 621.8, 1364.3 | 15.72, -6.2 | 7.7 | 7.91 | 22.6 | 0.94 | Point-like in odd bins (6.6), weak in even (3.7); streak of a crossing mover in part 1/6, first S/N jump comes from it. Doubtful |
| s0035_1_3_fast_fwd3 | 100.5, 279.7 | 15.88, 1.76 | 6.0 | 7.84 | 22.2 | 0.93 | Residue: starts with a jump where the path enters the CCD, bright crescent in part 2/6. Drop |
| s0010_1_1_fast_fwd3 | 1923.9, 458.3 | -14.91, 1.32 | 11.0 | 7.77 | 22.5 | 0.93 | Light of a crossing bright mover: most of the signal comes in one jump on day 1578, streak in parts 2/6 and 3/6. Drop |
| s0002_1_2_fast_fwd2 | 134.9, 1968.7 | -16.04, -4.65 | 11.4 | 7.74 | 22.8 | 0.9 | Point-like but most of the signal comes in two jumps (parts 2/6 and 4/6, top bins near 5 sigma). On the CCD for 5 of 6 parts. Doubtful |
| s0005_1_3_slow_fwd5 | 1780.9, 1838.2 | 3.35, -0.37 | 40.9 | 7.7 | 22.9 | 0.93 | Picture clean: point-like, steady growth in all six parts, odd bins stronger than even (5.6, 2.6). Path passes a star near its end. Second epoch in part A: S31 1-3 |
| s0030_1_1_fast_fwd2 | 138.1, 1370.9 | -13.64, 0.75 | 11.3 | 7.68 | 22.5 | 0.9 | Smeared along the motion, two thirds of the signal from one short stretch (days 2131 to 2133), chi 27 for 7. Residue; drop |
| s0027_1_1_slow_fwd2 | 119.6, 2026.1 | -4.03, 0.32 | 32.1 | 7.68 | 22.4 | 0.7 | Point-like core but beside a dark spot, signal fades in the last third, crowded star field near the left edge. Doubtful. **Fits one orbit with S13 1-2 (73, 1988), z 11.7: LINKS-H.md, pair 2** |
| s0010_1_1_fast_fwd4 | 1499.7, 1819.0 | -14.03, -2.18 | 12.3 | 7.57 | 22.9 | 0.93 | Point-like in parts 2 to 5; faint streaks of crossing movers in the same stamps, some bins of 5 to 6 sigma. Doubtful |
| s0027_1_1_fast_fwd3 | 1304.7, 1026.5 | -14.95, -2.1 | 7.4 | 7.55 | 22.6 | 0.9 | Streak of a crossing asteroid gives a third of the signal in one jump (day 2051). Drop |
| s0030_1_2_fast_fwd2 | 1216.6, 246.2 | -17.21, -5.2 | 4.8 | 7.54 | 22.7 | 0.97 | Bright asteroid crossing: more than half of the signal in one jump on day 2123 (streak in part 2/6). Drop |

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
| s0035_1_3_slow_fwd1 | 1786.0, 1284.2 | 3.16, 0.07 | 51.2 | 18.26 | 21.9 | 0.84 | (523681) 2014 BV64 |
| s0035_1_3_slow_fwd2 | 1182.7, 1404.7 | 3.75, -0.05 | 36.1 | 10.68 | 22.4 | 0.8 | (531017) 2012 BA155 |
| s0035_1_3_slow_fwd3 | 1210.9, 297.6 | 3.52, 0.11 | 41.5 | 8.76 | 22.5 | 0.92 | (535027) 2014 WY509 |
| s0035_1_3_slow_fwd4 | 374.8, 242.5 | 3.89, 0.31 | 36.1 | 8.57 | 22.2 | 0.84 | (119878) 2002 CY224 |
| s0035_1_3_slow_fwd5 | 230.8, 916.4 | 3.78, -0.05 | 36.4 | 7.96 | 22.5 | 0.91 | (620088) 2015 DJ249 |
| s0022_1_1_fast_fwd1 | 168.6, 1448.8 | 15.19, -4.27 | 12.3 | 16.0 | 21.5 | 0.96 | (518151) 2016 FH13 |
| s0022_1_1_slow_fwd1 | 1719.1, 411.6 | 3.82, -0.09 | 34.7 | 9.12 | 22.6 | 0.77 | 2011 EZ90 |
| s0002_1_2_slow_fwd1 | 223.3, 1528.2 | -2.76, 0.17 | 53.4 | 28.9 | 21.6 | 0.9 | (589683) 2010 RF43 |
| s0002_1_2_slow_fwd2 | 166.5, 1906.8 | -3.45, -0.01 | 53.0 | 13.81 | 22.5 | 0.94 | 2010 RM45 |
| s0002_1_2_slow_fwd3 | 1699.2, 419.2 | -3.82, -0.17 | 41.3 | 12.35 | 22.4 | 0.84 | 2010 RN45 |
| s0002_1_2_slow_fwd4 | 18.6, 1996.4 | -3.24, -0.01 | 59.0 | 9.27 | 22.7 | 0.86 | (686081) 2010 QQ7 |
| s0021_1_2_slow_fwd1 | 1142.4, 1176.2 | 4.11, -0.48 | 32.9 | 15.86 | 22.0 | 0.92 | (523774) 2014 XV40 |
| s0010_1_1_fast_fwd1 | 1891.6, 269.2 | -13.77, -2.6 | 9.6 | 13.14 | 22.1 | 0.78 | (315898) 2008 QD4 |
| s0017_1_1_fast_fwd1 | 763.7, 1538.7 | 16.61, 4.72 | 6.5 | 10.43 | 21.8 | 0.96 | 2019 UO14 |
| s0017_1_1_slow_fwd1 | 860.6, 860.4 | 3.52, -0.07 | 38.1 | 39.16 | 20.5 | 0.9 | (55636) 2002 TX300 |
| s0030_1_1_fast_fwd1 | 1342.1, 1970.6 | -8.43, -1.31 | 15.3 | 25.47 | 21.7 | 0.91 | (471931) 2013 PH44 |
| s0030_1_1_slow_fwd1 | 1948.2, 367.3 | -4.03, 0.01 | 32.3 | 28.99 | 21.2 | 0.96 | (523736) 2014 QA442 |
| s0035_1_2_fast_fwd1 | 1270.2, 18.3 | -12.65, -0.86 | 7.6 | 31.57 | 19.8 | 0.95 | C/2016 X1 (Lemmon) |
| s0035_1_2_fast_fwd2 | 1344.5, 1996.8 | -13.54, 3.28 | 6.9 | 20.19 | 21.7 | 0.96 | 2017 YG5 |
| s0035_1_2_fast_fwd3 | 681.4, 1412.6 | -8.15, -0.52 | 15.6 | 10.71 | 22.6 | 0.89 | (559239) 2015 BF568 |
| s0035_1_2_slow_fwd1 | 1307.5, 1688.8 | -3.2, -0.07 | 43.2 | 46.3 | 20.1 | 0.87 | (90482) Orcus |
| s0035_1_2_slow_fwd2 | 706.2, 740.1 | -3.57, 0.03 | 39.9 | 9.11 | 22.6 | 0.71 | (543376) 2014 BE70 |
| s0030_1_2_fast_fwd1 | 936.3, 610.2 | -14.1, 5.38 | 11.9 | 18.53 | 20.9 | 0.9 | C/2018 S3 (TESS) |
| s0030_1_2_slow_fwd1 | 405.8, 498.2 | -3.93, -0.14 | 34.3 | 16.83 | 21.9 | 0.94 | (728767) 2010 RF64 |
| s0030_1_2_slow_fwd2 | 115.9, 1286.4 | -3.72, 0.3 | 38.3 | 13.91 | 22.2 | 0.84 | (834655) 2010 RD188 |
| s0030_1_2_slow_fwd3 | 497.2, 1225.2 | -3.49, 0.16 | 49.0 | 9.13 | 22.6 | 0.8 | 2014 WA556 |
| s0030_1_2_slow_fwd4 | 1172.8, 720.3 | -3.65, 0.26 | 54.1 | 8.45 | 22.7 | 0.73 | 2014 SS373 |
| s0031_1_1_fast_fwd1 | 1151.8, 1055.1 | -7.03, -0.55 | 17.8 | 17.4 | 22.0 | 0.85 | (523734) 2014 QV441 |
| s0031_1_1_slow_fwd1 | 1018.7, 1294.1 | -5.03, 0.16 | 29.3 | 44.54 | 20.4 | 0.96 | (523643) 2010 TY53 |
| s0031_1_1_slow_fwd2 | 1018.3, 1976.6 | -5.4, 0.03 | 26.4 | 13.55 | 22.1 | 0.86 | (547375) 2010 PC88 |
| s0031_1_1_slow_fwd3 | 840.8, 2001.3 | -4.49, -0.37 | 30.9 | 10.55 | 22.4 | 0.89 | (883538) 2016 SE56 |
| s0031_1_1_slow_fwd4 | 842.0, 1569.3 | -3.44, -0.27 | 39.7 | 9.81 | 22.7 | 0.68 | (483002) 2014 QS441 |
| s0031_1_1_slow_fwd5 | 1748.6, 1386.0 | -4.47, 0.16 | 28.2 | 7.72 | 22.7 | 0.88 | 2014 UQ277 |
| s0027_1_1_fast_fwd2 | 1182.8, 873.0 | -9.74, -0.37 | 13.7 | 9.11 | 22.4 | 0.93 | (328884) 2010 LJ109 |
| s0067_1_4_slow_fwd2 | 192.3, 366.6 | 4.97, -0.21 | 32.1 | 11.28 | 21.8 | 0.94 | 2025 NE203 |

## Reversed peaks, z >= 7.5

| Peak | x, y | vx, vy | delta | z | V | shape | Note |
|---|---|---|---|---|---|---|---|
| s0035_1_3_fast_rev1 | 1669.0, 1451.3 | -15.18, -1.47 | 7.3 | 7.57 | 22.8 | 0.8 | Picture: weak vertical streak beside the track, not quite point-like. Reversed, so false by construction |
| s0022_1_1_fast_rev1 | 1601.5, 1877.1 | -14.74, 3.07 | 11.9 | 7.54 | 22.9 | 0.9 | Not looked at in detail; reversed, so false by construction |
| s0002_1_2_fast_rev1 | 1988.5, 1978.8 | 16.9, -4.93 | 5.5 | 13.28 | 19.0 | 0.83 | Residue at the CCD corner near a bright star: half of the signal in a few bins just before the path leaves the CCD, streak shape |
| s0002_1_2_fast_rev2 | 1953.0, 1988.0 | 12.13, -3.11 | 16.4 | 7.84 | 20.7 | 0.83 | Same corner, residue, streak shape |
| s0030_1_1_fast_rev1 | 693.2, 557.2 | 16.08, -4.57 | 5.3 | 8.16 | 22.0 | 0.82 | Broad patch 6 px wide in part 5/6: scattered light or star residue. Chi-square 23 for 7, limit 28.5 |
| s0031_1_1_fast_rev1 | 1494.1, 949.2 | 8.26, -1.22 | 24.8 | 7.78 | 23.1 | 0.75 | Star ghost or scattered light in the second orbit: noisy bins, broad gradients, jumps. Beside a bleeding star |
| s0031_1_1_fast_rev2 | 1786.4, 1373.0 | 13.59, -0.14 | 7.6 | 7.51 | 22.6 | 0.8 | Point-like with steady growth, apart from a wide patch in part 5/6. A reversed peak can look almost as good as a real one: a clean picture near 7.5 proves little |

## Known objects in the speed range, V < 22.5, farther than 4 au from the Sun, on the CCD for more than 20 days

| V | in range | found (any z >= 6) | found z >= 7.5 |
|---|---|---|---|
| 0 to 20 | 3 | 3 | 3 |
| 20 to 21 | 5 | 5 | 5 |
| 21 to 21.5 | 8 | 8 | 8 |
| 21.5 to 22 | 16 | 16 | 16 |
| 22 to 22.5 | 28 | 17 | 12 |
