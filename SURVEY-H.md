# SURVEY-H: fields searched by worker H (19:22 UTC, 24 December 2026)

**In short.** 14 CCD-sectors were searched for slowly moving points of light, at 6 to 18 and at 1 to 6 pixels per day, 1,961 square degrees in all, no place twice. In two more CCD-sectors only the slow range was searched, to test links between years. All known objects between V 20 and V 22 that were on a CCD for more than 20 days were found (29 of 29, by catalogue brightness). Twenty forward peaks of z 7.5 or more match no known object in `search/known.py`: from the pictures I judge six to be residue, six doubtful and eight clean, three of these in the extra field S67 1-4. **Two of these peaks each fit one orbit with a peak that another worker found in another year. Both are now linked candidates. One, about 36 au from the Sun, was then seen in a third sector inside a box written down before the images were loaded. The other, about 21.5 au from the Sun, was reached independently by worker E, who also has two ground images that fit. Neither is confirmed from the ground.** Nothing was sent to anyone.

Words: a *CCD-sector* is one of the 16 detectors of TESS during one month. *z* is the signal-to-noise ratio of the summed track after all corrections. *Reversed* means the same search with all motions turned round: what it finds is false by construction and shows how many false peaks to expect. *V* is brightness in magnitudes; a larger number is fainter.

## Results
| Range | Forward, known object | Forward, no match | Reversed | same at z >= 8: known / no match / reversed |
|---|---|---|---|---|
| 6 to 18 px/day | 12 | 14 | 7 | 12 / 6 / 2 |
| 1 to 6 px/day | 35 | 6 | 0 | 32 / 4 / 0 |

The table holds all 14 fields and the slow range of S67 1-4; S45 2-4 is left out (see below). "No match" uses `search/known.py` only. Session K's desk checked these peaks against longer lists; its verdicts are in `KNOWN.csv` on branch `known-desk`.

**Two pairs of peaks** (details, chance counts, boxes and rules: `results/part-a/LINKS-H.md`)
1. **Linked candidate, two TESS sectors and two ground images; worker E has it.** S10 1-1 fast (630, 773), z 8.2, with S37 1-1 fast (1216, 995), z 10.1 (searched by B and E), two years later. Worker E had, without knowing of my peak, found two DECam sources of March 2021 that fit S37, and written a narrow box for Sector 10. My peak, pushed three hours before, lies 1.6 px from its middle with the same velocity. One orbit fits all four (probability 0.76): 21.5 au from the Sun, a about 54 au, e 0.64, tilt 24.65 deg, closest approach about 19.7 au. E's last test, on one more ground image, did not pass; E had noted before that this image is shallow. Not confirmed from the ground. Worker E's separate code supports my S10 peak (S/N 8.5, opposite motion 3.0).
2. **Linked candidate, three TESS sectors:** S13 1-2 slow (73, 1988), z 11.7, found by worker M; S27 1-1 slow (120, 2026), z 7.7; S67 1-4 slow (529, 1565), z 11.3. The first two gave a box of 123 x 42 px in S67; it was pushed at 18:03:12 UTC, then the images were loaded, and the only forward peak in the widened box is this one, with the predicted speed and direction. One orbit fits all three (probability 0.97): 36.0 au from the Sun in 2019, a 43.5 au, e 0.19, tilt 24.4 deg. So it is a body beyond Neptune, not a Centaur. Tried freely against 315 peak lists, the S67 peak links to these two and to nothing else. No JPL object is within 4.4 deg on all three dates. Weak points: one clause of my rule had the wrong sign for this CCD (moving "to smaller x"; explained in the record); the S27 peak is 0.6 mag fainter than the others and has the weakest picture; chance links in the first step were 0.2 to 0.4 for all 12 peaks tried, so the weight rests on the S67 box. A review by a separate AI agent could not break it and found no match in the MPC, JPL, isolated-tracklet and SkyDex/GCT lists (`results/part-a/LINKS-H-REVIEW.md`).

   Second look with worker E's separate code: S13 supported (S/N 7.9), S27 **not** supported (5.4, limit 6), S67 not repeated.

**Single peaks worth a look** (one sector each, "peak" and no more)
- S27 1-1 slow (1582, 2040), z 11.0, V about 22.4: clean, eight of eight segments positive, but 2 to 10 px from the CCD edge. No link in 299 lists. Worker E's separate code supports it (S/N 7.3, opposite motion 3.0). Session K names one weak entry, GCT0112, whose place along the orbit is not published; 91 of 1,883 shifted tracks get such an entry by chance.
- S17 1-1 fast (1157, 1520), z 9.6, V about 22.3: clean core with a dark spot beside it. No link.
- S31 1-1 fast (1645, 1565), z 8.8, V about 22.6, 18.2 px/day: clean. No link.
- S5 1-3 slow (1781, 1838), z 7.7: clean. No link.
- S67 1-4 slow (626, 1802), z 10.7, and (390, 1461), z 9.0: clean, no match in `search/known.py`, no link in 315 lists. Positions in `STATUS-H.md`. Session K has not seen them yet.

**S45 2-4** was searched in the slow range for a third sighting of S6 1-4 (960, 1072) with S33 1-3 (1412, 169). Nothing in the box passes the cuts; the field is too noisy for that to mean much. It does hold a peak 2.7 px from the place that worker D had predicted for DP2-U001, very probably Candidate-6 of Han et al. 2026. `results/part-epoch2/s0045_2_4_note.md`.

**A warning for the whole survey.** Some peaks pass all cuts on a few percent of the usual amount of data, in both directions. Over 268 result files, 4 of 6 reversed peaks of z 9 or more are of this kind, and none of 436 peaks of known objects is. `results/part-a/LOW-WEIGHT.md`. This was seen after the fact and is not a tested cut.

## Fields
All fields of part A were claimed by H, J or the lead; H did the ones below, then free fields of parts B and C (S30 1-2, S31 1-1, S27 1-1), all stored under `results/part-a/`. No listed field was free any more at 17:45 UTC.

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

## Known objects as a test
| V | in range | found (any z >= 6) | found z >= 7.5 |
|---|---|---|---|
| 0 to 20 | 3 | 3 | 3 |
| 20 to 21 | 5 | 5 | 5 |
| 21 to 21.5 | 8 | 8 | 8 |
| 21.5 to 22 | 16 | 16 | 16 |
| 22 to 22.5 | 28 | 17 | 12 |

This is a test on real objects, but the brightness is the catalogue value (error 0.3 mag or more) and most are slow: only 13 are in the fast range (12 of them found; the miss is comet C/2022 R3, V 22.45). No full injection test was run in these fields; the "Depth" columns are the protocol's short test (S/N of V 20.5 sources put into the images, measured along the true track, not found blind).

## Forward peaks, z >= 7.5, no match in `search/known.py`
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

## How it was done
- Check before the first field: S19 1-2 gave the lead's file again, all counts, depths and peaks of z 7 or more to the printed digits.
- Pipeline commit `0af6b87`, own worktree, nothing changed, no threshold or cut changed. Exception: S67 1-4 needs the newer loader and known-object code (`lead` at `dd42d583`), because `0af6b87` knows sectors up to 55 only. The search code is the same.
- Driver, tables and link scripts: `tools/h/`. The link scripts call session P's code unchanged.

## Problems
- This machine needed 14 to 26 minutes for a field.
- JPL's Horizons service cut connections several times. The driver then started the same command again; finished steps are kept.
- S67 1-4: slow range only, for lack of time.
- S45 2-4 (second epoch, near the ecliptic): the fast range was stopped by me after 28 minutes, half done, because the machine ran out of memory for it. There is no fast result for that field. Its slow result file was not finished either; the note uses the peak lists.

## Not checked
- No ground images for any peak of mine, the linked candidate included. S102 1-3, a further test of pair 1, was not run. Worker E's code was run on S13 1-2, S27 1-1 and S10 1-1 only.
- All peaks were judged from one picture each, by me alone. Clean pictures prove little near z 7.5: a reversed peak in S31 1-1 looks almost as good.
- Known-object checks of the joint orbits do not cover reports without published orbits, embargoed lists, or tracklets before June 2018.
- Objects on a CCD for less than about half of the month, objects that leave it before mid-sector, and backward orbits nearer than about 13 au are not covered by the method.
