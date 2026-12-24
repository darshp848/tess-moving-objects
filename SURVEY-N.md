# SURVEY, worker N

Written 19:01 UTC, 24 December 2026. Final version.

Part C of `FIELDS.csv`, from the middle of the unclaimed fields outwards (`ORDER-N.csv`), with the fields named by the linker first. The pipeline is commit `0af6b87`, unchanged. All thresholds are those of `PROTOCOL.md`. Pushed to `survey-n` only. Details with times are in `NOTES-N.md`; all result files are in `results/part-c/` and `results/part-epoch2/`.

## Main results

1. **One object in four TESS sectors: S9 1-1 fast (313, 693), z 9.9; S35 2-3 fast (1375, 540), z 11.3; S62 2-4 fast (371, 1676), z 16.6; S89 2-1 fast (926, 972), z 14.7.** The three later places were written and pushed before their fields were loaded; the last two peaks lie 1 and 0.5 px from the written places, with the predicted speeds. In S35, S62 and S89 it is the only forward fast peak over 7.5. **Worker E found it from the ground** in DECam images of January and February 2019, by a rule written first; neither of us had read the other's result. A separate agent reviewed that claim and added nights of its own (`results/followup/review_e2.md` on `survey-e`: stands with changes; six nights, March 2018 to February 2020). **That reviewer's orbit, from eight DECam places without TESS, passes within 7" of my S62 and S89 tracks, three and five years later; a TESS pixel is 21".** One orbit fits the four sectors and the eight places (chi2 28 for 34): a 245 au (244 to 246), e 0.918, tilt 108.24 deg, closest approach 20.10 au, against the center of mass. No known object was found for it (session K for S9, S35 and S62, JPL for S62 and S89, the review's and worker E's lists, orbit planes). That does not show that nobody has found it. No catalogued asteroid crosses the four paths, and no copy of a bright catalogued object was found. Not settled: the brightness (V 21.9 in 2019 from the S/N in TESS, about 22.4 from DECam). DECam images of eight nights in March 2023 also cover its place; I listed them and opened none (`results/part-c/images_n.csv`).
2. **A reported object found again in two sectors, blind: S5 1-1 slow (697, 1203), z 8.8, and S32 1-1 slow (696, 1275), z 8.7,** the second in a box written first. Very probably GCT0028 of G. Cerati, at V about 22.2. I first wrote it down as a link without a match; that is corrected in `NOTES-N.md`.

## Fields done

**7 CCD-sectors of `FIELDS.csv` (part C, and S32 1-1 of part B), 942 square degrees** summed over sectors, 862 square degrees of different sky (from the pointing in the images). Another 7 second-epoch fields, 941 square degrees, are counted apart, because they were chosen for peaks already seen.

Counts are forward:reversed after cuts. "S/N at V 20.5" is the median S/N of planted objects of V 20.5 in three speed groups (6 to 10, 10 to 14, 14 to 18 px/day; slow: 1 to 2.7, 2.7 to 4.3, 4.3 to 6). "50% limit" is the V at which half of the planted objects are found: the full blind test of Sector 22 camera 1 CCD 4 scaled by that S/N. It is an estimate, not a blind test in each field. "Known" counts listed objects brighter than V 22 that were on the CCD for more than 14 days, and how many came out at z 7.5 or more.

| Field | Range | 6.5 | 7 | 7.5 | 8 | 9 | S/N at V 20.5 | 50% limit, V | Known | Noisy |
|---|---|---|---|---|---|---|---|---|---|---|
| S20 1-1 | fast | 55:51 | 6:4 | 0:0 | 0:0 | 0:0 | 37 / 40 / 44 | 22.3 / 22.3 / 22.4 | 0 of 0 | no |
| S20 1-1 | slow | 10:5 | 5:0 | 3:0 | 3:0 | 3:0 | 24 / 36 / 42 | 21.9 / 22.1 / 22.1 | 1 of 1 | no |
| S34 1-4 | fast | 17:17 | 5:0 | 1:0 | 0:0 | 0:0 | 31 / 36 / 39 | 22.1 / 22.2 / 22.2 | 0 of 0 | no |
| S34 1-4 | slow | 6:1 | 3:1 | 2:0 | 2:0 | 1:0 | 19 / 32 / 38 | 21.6 / 22.0 / 22.0 | 0 of 0 | no |
| S37 1-2 | fast | 71:41 | 7:2 | 3:0 | 1:0 | 1:0 | 34 / 41 / 43 | 22.2 / 22.3 / 22.3 | 0 of 0 | no |
| S37 1-2 | slow | 10:11 | 0:0 | 0:0 | 0:0 | 0:0 | 22 / 34 / 41 | 21.8 / 22.1 / 22.1 | 0 of 0 | no |
| S9 1-1 | fast | 54:53 | 7:2 | 4:0 | 1:0 | 1:0 | 34 / 40 / 43 | 22.2 / 22.3 / 22.3 | 0 of 0 | no |
| S9 1-1 | slow | 7:3 | 2:1 | 2:0 | 2:0 | 2:0 | 22 / 33 / 42 | 21.8 / 22.1 / 22.1 | 2 of 3 | no |
| S8 1-2 | fast | 43:48 | 10:4 | 5:1 | 2:0 | 1:0 | 31 / 37 / 40 | 22.1 / 22.2 / 22.2 | 1 of 1 | no |
| S8 1-2 | slow | 9:8 | 3:2 | 2:1 | 2:0 | 2:0 | 18 / 31 / 39 | 21.6 / 22.0 / 22.0 | 1 of 1 | no |
| S5 1-1 | fast | 43:42 | 1:7 | 0:1 | 0:0 | 0:0 | 39 / 45 / 47 | 22.4 / 22.4 / 22.4 | 0 of 0 | no |
| S5 1-1 | slow | 8:3 | 6:0 | 6:0 | 6:0 | 4:0 | 26 / 38 / 48 | 22.0 / 22.2 / 22.3 | 3 of 3 | no |
| S32 1-1 (part B) | fast | 61:35 | 15:3 | 6:0 | 4:0 | 4:0 | 36 / 43 / 46 | 22.3 / 22.4 / 22.4 | 0 of 0 | no |
| S32 1-1 (part B) | slow | 15:7 | 13:3 | 11:0 | 10:0 | 5:0 | 23 / 35 / 42 | 21.8 / 22.1 / 22.1 | 3 of 4 | no |

**6 to 18 px/day, 7 fields:** 344:287 at 6.5, 51:22 at 7, 19:2 at 7.5, 8:0 at 8, 7:0 at 9. Median 50% limits 22.22 / 22.28 / 22.34. Known objects found 1 of 1.

**1 to 6 px/day, 7 fields:** 65:38 at 6.5, 32:7 at 7, 26:1 at 7.5, 25:0 at 8, 17:0 at 9. Median 50% limits 21.79 / 22.07 / 22.11. Known objects found 10 of 12.

### Second-epoch fields

| Field | Range | 6.5 | 7 | 7.5 | 8 | 9 | S/N at V 20.5 | 50% limit, V | Known | Noisy |
|---|---|---|---|---|---|---|---|---|---|---|
| S43 4-3 | slow | 88:87 | 29:23 | 5:6 | 0:1 | 0:0 | 12 / 25 | 21.1 / 21.7 | 0 of 2 | no |
| S47 1-4 | fast | 26:9 | 8:0 | 4:0 | 3:0 | 2:0 | 29 / 33 / 37 | 22.1 / 22.1 / 22.2 | 2 of 2 | no |
| S47 1-4 | slow | 5:1 | 3:0 | 2:0 | 2:0 | 2:0 | 18 / 27 / 31 | 21.5 / 21.8 / 21.8 | 2 of 2 | no |
| S45 4-2 | slow | 50:45 | 9:6 | 1:1 | 1:0 | 1:0 | 18 / 37 | 21.6 / 22.2 | 1 of 1 | no |
| S43 4-2 | slow | 52:69 | 14:23 | 4:10 | 1:3 | 0:0 | 16 / 35 | 21.5 / 22.1 | 0 of 27 | no |
| S35 2-3 | fast | 64:66 | 4:9 | 1:0 | 1:0 | 1:0 | 31 / 35 / 39 | 22.1 / 22.1 / 22.2 | 0 of 1 | no |
| S35 2-3 | slow | 9:9 | 2:0 | 1:0 | 0:0 | 0:0 | 18 / 29 / 39 | 21.6 / 21.9 / 22.0 | 0 of 0 | no |
| S62 2-4 | fast | 74:76 | 6:7 | 1:0 | 1:0 | 1:0 | 39 / 44 / 46 | 22.4 / 22.4 / 22.4 | 0 of 0 | no |
| S62 2-4 | slow | 6:7 | 0:0 | 0:0 | 0:0 | 0:0 | 27 / 40 / 46 | 22.0 / 22.2 / 22.2 | 0 of 0 | no |
| S89 2-1 | fast | 111:116 | 18:13 | 1:1 | 1:0 | 1:0 | 30 / 36 / 36 | 22.1 / 22.2 / 22.1 | 0 of 0 | no |
| S89 2-1 | slow | 18:16 | 2:4 | 0:0 | 0:0 | 0:0 | 19 / 31 / 42 | 21.6 / 22.0 / 22.1 | 0 of 0 | no |

**1 to 6 px/day, 7 fields:** 228:234 at 6.5, 59:56 at 7, 13:17 at 7.5, 4:4 at 8, 3:0 at 9. Median 50% limits 21.59 / 21.92 / 22.07. Known objects found 3 of 32.

**6 to 18 px/day, 4 fields:** 275:267 at 6.5, 36:29 at 7, 7:1 at 7.5, 6:0 at 8, 5:0 at 9. Median 50% limits 22.10 / 22.16 / 22.19. Known objects found 2 of 3.

## Forward peaks with z of 7.5 or more and no known object in the pipeline's own list

Each is a peak from one sector unless the note says more. V assumes V - T = 0.65. RA and Dec are J2000 at the BTJD given.

| Field | Range | x, y | BTJD | RA, Dec (deg) | vx, vy | px/day | delta au | z | V | shape | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S37 1-2 | fast | 375.5, 1525.5 | 2319.939 | 197.3142 -30.5116 | -12.22, -0.99 | 12.3 | 17.8 | 23.4 | 21.6 | 0.93 | **Second sector of the S11 1-4 fast peak (z 27.0)**, in the box written before loading; the lead found it too and follows it up. Joint orbit backward, i 151 deg. No known object (session K) |
| S62 2-4 | fast | 371.2, 1676.5 | 3001.303 | 140.4954 -28.1301 | 8.60, 2.03 | 8.8 | 22.0 | 16.6 | 22.1 | 0.94 | **Third sector of the S9 1-1 + S35 2-3 link, at the place written before loading** (1 px off). One orbit fits all three: chi2 1.04 for 7 **Seen in DECam on six nights of 2018 to 2020 (worker E and its reviewer).** **Also in S89 2-1 (926, 972), z 14.7.** |
| S89 2-1 | fast | 926.3, 972.0 | 3732.544 |   | -9.24, -2.40 | 9.5 | 20.9 | 14.7 | 22.0 | 0.90 | **Fourth sector of the S9 1-1 + S35 2-3 + S62 2-4 object, half a pixel from the place written before loading, with the predicted speed.** All eight segments positive. One orbit fits all four sectors (chi2 1.9 for 11) and the DECam places of six nights (worker E and its reviewer) |
| S20 1-1 | slow | 331.0, 364.0 | 1855.699 | 127.0036 47.4984 | 4.60, 0.20 | 4.6 | 30.7 | 12.3 | 22.1 | 0.88 | **Known: P9c0002** (SkyDex, December 2026). Its published place at BTJD 1855.71 is 0.1 px from this track (session K, 13:36 UTC). Found blind here. Not our find |
| S35 2-3 | fast | 1375.1, 540.1 | 2267.487 | 147.6752 -22.1004 | 8.37, 2.02 | 8.6 | 22.5 | 11.3 | 22.4 | 0.89 | **Second sector of S9 1-1 (313, 693), z 9.9.** The only fast peak of 7.5 or more in this field. One orbit fits both: chi2 0.9 for 3, r 25.1 au, i 108 deg. JPL lists nothing with a like motion there. Session P gives the grade. **Seen a third time in S62 2-4 (371, 1676), z 16.6** **Seen in DECam on six nights of 2018 to 2020 (worker E and its reviewer).** **Also in S89 2-1 (926, 972), z 14.7.** |
| S20 1-1 | slow | 534.1, 725.0 | 1855.699 | 124.6108 45.9931 | 3.81, 0.14 | 3.8 | 36.2 | 10.6 | 22.5 | 0.92 | Star-like, grows in both orbits. RA 124.6108, Dec +45.9931, 76.1"/day toward 287 deg. Session K: no firm match (weak: GCT0463). **MIT found TESS TNO-3 on this CCD (38.6 au), and this path fits 36.2 au, so it is probably that object**; the paper gives no position |
| S32 1-1 (part B) | fast | 678.6, 1219.7 | 2187.240 | 64.5470 -1.8774 | -17.76, 2.89 | 18.0 | 4.2 | 10.5 | 22.4 | 0.86 | **Star-like, steady growth, all parts positive.** Best distance 4.2 au from TESS, so about where the Trojans of Jupiter are. JPL lists 13 or more asteroids within 0.4 deg, none seen with a like motion. Session K (17:15 UTC): nothing known. Crossing asteroids give no more than a tenth of its height. Open |
| S34 1-4 | slow | 1145.5, 1993.6 | 2241.444 | 118.3475 3.3039 | 3.56, 0.20 | 3.6 | 42.8 | 10.0 | 22.5 | 0.69 | **Fits one orbit with S7 1-4 slow (336, 1813)** z 11.3 (session P: r 42.4, a 43.6, e 0.03, i 26.0), in the box written before loading. **Very probably TESS TNO-8** of Han et al. 2026 (a 43.9, e 0.10, i 25.9, r 42.2), so already published |
| S9 1-1 | fast | 313.4, 692.8 | 1556.047 | 152.5241 -16.2913 | -7.93, -1.90 | 8.2 | 22.1 | 9.9 | 22.6 | 0.90 | **Linked with S35 2-3 (1375, 540), z 11.3, in the box written before that field was loaded** (below). Star-like, even in both orbits (S/N 7.0 and 7.0), all eight segments positive. No known object (session K, 15:09 UTC). No catalogued asteroid to V 22.5 crosses its path. **Seen a third time in S62 2-4 (371, 1676), z 16.6** **Seen in DECam on six nights of 2018 to 2020 (worker E and its reviewer).** **Also in S89 2-1 (926, 972), z 14.7.** |
| S32 1-1 (part B) | fast | 833.4, 1267.9 | 2187.240 | 65.3780 -1.4977 | -11.50, 1.88 | 11.7 | 12.8 | 9.1 | 21.4 | 0.87 | Drop: smeared, gains when something bright crosses |
| S32 1-1 (part B) | fast | 1962.3, 209.2 | 2187.240 | 72.6660 -6.6373 | -13.68, 0.87 | 13.7 | 13.5 | 9.0 | 20.4 | 0.87 | Drop: smeared, gains in two short bursts |
| S32 1-1 (part B) | slow | 645.9, 515.0 | 2187.251 | 64.9593 -5.8233 | -2.84, 0.14 | 2.8 | 52.3 | 8.9 | 22.9 | 0.84 | **NSC0499, a reported object** at its own place (1.1 px, session K) |
| S5 1-1 | slow | 697.3, 1203.0 | 1450.994 | 59.8223 -2.9527 | -4.80, 0.19 | 4.8 | 31.0 | 8.8 | 22.7 | 0.94 | **Very probably GCT0028, reported by G. Cerati** (named first by worker E). Found again in S32 1-1 (696, 1275) in a box written before loading |
| S32 1-1 (part B) | slow | 696.3, 1275.2 | 2187.251 | 64.5996 -1.5515 | -4.85, 0.23 | 4.9 | 28.9 | 8.7 | 22.6 | 0.88 | **Very probably GCT0028, reported by G. Cerati.** Same object as S5 1-1 (697, 1203); the reported orbit passes 15" from it (`tools/n/gct28.py`) |
| S47 1-4 | fast | 1282.7, 1127.3 | 2593.379 | 126.7345 31.7540 | -16.67, -0.54 | 16.7 | 5.6 | 8.6 | 22.4 | 0.95 | Star-like, but little signal between day 2585 and 2590 and steady growth after the gap; no star residue seen. No match in the pipeline list. For session K |
| S43 4-2 | slow | 425.3, 67.1 | 2486.545 | 75.5490 20.6421 | 0.98, -0.67 | 1.2 | 20.3 | 8.5 | 22.6 | 0.86 | Probably chance or star residue: 4 forward against 10 reversed here |
| S34 1-4 | slow | 1666.9, 1962.4 | 2241.444 | 115.5119 4.1602 | 3.42, 0.24 | 3.4 | 54.4 | 8.2 | 22.6 | 0.82 | **Possible link with S7 1-4 slow (784, 1742)** z 8.4 (session P: r 45.4 +- 0.3, a 47.0, e 0.05, i 30.9; c1 0.027), in the box written before loading. No firm known object (session K). RA 115.5119, Dec +4.1602 |
| S5 1-1 | slow | 415.7, 979.7 | 1450.994 | 58.4912 -4.4325 | -4.05, 0.01 | 4.0 | 36.1 | 8.1 | 22.7 | 0.90 | Star-like. Probably GCT0264, a reported object (worker E, 0.6 px; session K calls it weak) |
| S32 1-1 (part B) | slow | 559.6, 330.4 | 2187.251 | 64.6400 -6.8738 | -4.00, 0.18 | 4.0 | 40.2 | 8.0 | 22.9 | 0.91 | **NSC0685, a reported object** at its own place (1.4 px, session K) |
| S43 4-3 | slow | 37.7, 468.4 | 2486.544 | 97.4592 12.1300 | 0.78, -0.49 | 0.9 | 23.2 | 7.9 | 21.7 | 0.78 | Probably chance: crowded field, 5 forward against 6 reversed |
| S43 4-3 | slow | 1026.2, 1937.3 | 2486.544 | 89.0671 17.6924 | -1.35, -0.46 | 1.4 | 22.9 | 7.9 | 22.7 | 0.74 | Probably chance: crowded field, 5 forward against 6 reversed |
| S8 1-2 | fast | 442.9, 536.8 | 1529.709 | 142.0785 -13.6554 | -14.63, 2.28 | 14.8 | 10.2 | 7.8 | 22.4 | 0.89 | Uneven: the first four parts hold broad light beside the track. Weak. For session K |
| S37 1-2 | fast | 610.1, 1333.2 | 2319.939 | 198.2809 -32.0676 | -16.39, -5.01 | 17.1 | 9.0 | 7.8 | 22.5 | 0.83 | Probable artefact: smeared, two of six parts carry it |
| S43 4-2 | slow | 434.3, 660.1 | 2486.545 | 79.0716 20.8202 | 1.48, -1.81 | 2.3 | 21.1 | 7.8 | 22.8 | 0.87 | Probably chance or star residue: 4 forward against 10 reversed here |
| S32 1-1 (part B) | fast | 1366.0, 333.7 | 2187.240 | 69.1654 -6.3709 | -13.72, 5.11 | 14.6 | 8.3 | 7.8 | 21.9 | 0.88 | Drop: broad, one part gives most of it |
| S8 1-2 | fast | 494.5, 1452.2 | 1529.709 | 144.1533 -8.7986 | -15.93, -4.91 | 16.7 | 7.4 | 7.8 | 22.7 | 0.92 | Star-like, growth in both orbits, no star residue seen. But a reversed peak of 7.5 in this field looks the same. For session K and the linker |
| S32 1-1 (part B) | fast | 1631.1, 785.3 | 2187.240 | 70.3257 -3.6739 | -7.94, -0.14 | 7.9 | 14.6 | 7.7 | 22.6 | 0.93 | Star-like but uneven, no growth for 8 days |
| S35 2-3 | slow | 869.4, 1272.7 | 2267.495 | 149.1207 -27.0589 | 2.74, 0.20 | 2.7 | 55.3 | 7.7 | 22.5 | 0.90 | Uneven: most growth in two steps, stretched along the column. Probably chance |
| S43 4-3 | slow | 1323.4, 479.2 | 2486.544 | 97.9581 19.2364 | -0.14, -2.52 | 2.5 | 20.7 | 7.7 | 22.1 | 0.91 | Probably chance: crowded field, 5 forward against 6 reversed |
| S9 1-1 | fast | 596.4, 1829.7 | 1556.047 | 156.8372 -11.1852 | -17.94, -3.01 | 18.2 | 7.1 | 7.7 | 21.5 | 0.83 | Drop: long smear in the first part; an asteroid brighter than V 16 passes within 3 px |
| S47 1-4 | fast | 284.1, 685.9 | 2593.379 | 119.4747 30.6404 | -12.77, 0.55 | 12.8 | 6.9 | 7.7 | 22.5 | 0.92 | Near the threshold; a single bin of S/N 7.6 and a jump there. Probably chance |
| S43 4-3 | slow | 52.4, 1319.5 | 2486.544 | 92.6409 12.2273 | -1.19, -1.12 | 1.6 | 17.0 | 7.7 | 22.7 | 0.90 | Probably chance: crowded field, 5 forward against 6 reversed |
| S9 1-1 | fast | 1352.9, 1163.4 | 1556.047 | 159.1602 -16.5735 | -17.17, 1.18 | 17.2 | 4.7 | 7.7 | 22.8 | 0.88 | **Drop: asteroid (32451) 2000 SP25, V 19.3, lies on the path for 0.6 days** near day 1562 and gives most of the S/N |
| S43 4-2 | slow | 159.4, 568.4 | 2486.545 | 78.3865 22.3694 | -1.40, -1.00 | 1.7 | 21.1 | 7.7 | 22.5 | 0.83 | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | 973.2, 383.6 | 2486.545 | 77.7009 17.6641 | 0.01, -1.43 | 1.4 | 43.0 | 7.6 | 22.3 | 0.88 | Probably chance or star residue: 4 forward against 10 reversed here |
| S37 1-2 | fast | 1393.3, 1916.7 | 2319.939 | 204.6534 -30.5044 | -17.01, -1.92 | 17.1 | 4.1 | 7.6 | 22.8 | 0.96 | Weak: growth in steps, two single bins of S/N 9 and 7 |
| S8 1-2 | fast | 1052.4, 70.1 | 1529.709 | 144.5754 -17.1540 | -11.33, 3.91 | 12.0 | 11.9 | 7.6 | 22.7 | 0.92 | Star-like but weak, growth in both orbits. Session P (16:09 UTC): **possible link** with S35 1-3 fast (1513, 1605) z 6.6 (r 15.0, a 32.6, e 0.58, i 74.9; c1 0.021). Not settled |
| S34 1-4 | fast | 667.0, 423.2 | 2241.414 | 123.2460 11.4341 | 14.40, 3.64 | 14.9 | 13.6 | 7.5 | 22.0 | 0.86 | Probable artefact: broad smear along the motion, uneven growth |
| S32 1-1 (part B) | slow | 1135.7, 1290.5 | 2187.251 | 67.0777 -1.1556 | -5.54, -0.80 | 5.6 | 23.2 | 7.5 | 22.8 | 0.90 | Star-like, at the threshold. No match in session K's lists; S5 1-1 holds 87% of its orbits and shows nothing: unexplained |
| S9 1-1 | fast | 932.3, 1085.5 | 1556.047 | 156.7049 -15.9052 | -16.98, -1.22 | 17.0 | 4.7 | 7.5 | 22.8 | 0.94 | An asteroid trail in the last part adds about 2 to the S/N. Without it about 5. Probably chance |
| S43 4-3 | slow | 1013.8, 713.2 | 2486.544 | 96.4544 17.5263 | -1.49, -0.31 | 1.5 | 18.0 | 7.5 | 22.7 | 0.83 | Probably chance: crowded field, 5 forward against 6 reversed |

## Known objects found blind

| Field | Range | x, y | BTJD | RA, Dec (deg) | vx, vy | px/day | delta au | z | V | shape | Object |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S9 1-1 | slow | 49.1, 1687.7 | 1556.067 | 153.7074 -10.5693 | -3.30, -0.03 | 3.3 | 47.8 | 59.8 | 20.0 | 0.89 | (90482) Orcus |
| S8 1-2 | fast | 1893.8, 1002.0 | 1529.709 | 150.9968 -13.6603 | -13.81, -1.67 | 13.9 | 8.2 | 55.3 | 19.6 | 0.98 | (459865) 2013 XZ8 |
| S20 1-1 | slow | 1536.9, 529.8 | 1855.699 | 116.9804 48.6707 | 4.20, 0.44 | 4.2 | 33.1 | 52.8 | 20.1 | 0.94 | (230965) 2004 XA192 |
| S8 1-2 | slow | 113.3, 1302.8 | 1529.712 | 141.7283 -8.8944 | -3.89, -0.23 | 3.9 | 38.1 | 29.5 | 21.3 | 0.85 | (555632) 2014 BZ57 |
| S5 1-1 | slow | 1728.2, 282.8 | 1450.994 | 66.5844 -7.1694 | -3.96, 0.03 | 4.0 | 35.2 | 29.5 | 21.3 | 0.96 | (471210) 2010 VW11 |
| S47 1-4 | slow | 2029.2, 444.4 | 2593.390 | 129.9134 27.0476 | -3.68, 0.28 | 3.7 | 39.5 | 26.0 | 20.5 | 0.90 | (20000) Varuna |
| S32 1-1 (part B) | slow | 1536.1, 264.3 | 2187.251 | 70.1893 -6.6371 | -3.97, 0.05 | 4.0 | 33.4 | 24.7 | 21.4 | 0.90 | (471210) 2010 VW11 |
| S47 1-4 | slow | 1297.1, 616.8 | 2593.390 | 125.8639 28.9712 | -4.58, 0.01 | 4.6 | 31.3 | 24.4 | 21.0 | 0.96 | (523655) 2011 VJ24 |
| S5 1-1 | slow | 1912.9, 1943.6 | 1450.994 | 66.0354 2.4303 | -3.77, -0.20 | 3.8 | 37.3 | 24.3 | 21.7 | 0.89 | (416400) 2003 UZ117 |
| S47 1-4 | fast | 613.2, 1733.1 | 2593.379 | 123.3757 36.1137 | -8.72, 0.31 | 8.7 | 14.5 | 22.5 | 21.7 | 0.90 | (449097) 2012 UT68 |
| S32 1-1 (part B) | slow | 1550.4, 1747.0 | 2187.251 | 69.1003 1.7861 | -3.79, -0.23 | 3.8 | 40.1 | 21.0 | 21.7 | 0.83 | (416400) 2003 UZ117 |
| S45 4-2 | slow | 1145.8, 127.9 | 2538.067 | 152.1585 4.8325 | 1.29, 3.31 | 3.6 | 18.1 | 19.7 | 21.7 | 0.84 | (514312) 2016 AE193 |
| S5 1-1 | slow | 1414.4, 1831.1 | 1450.994 | 63.2624 1.2939 | -4.56, -0.28 | 4.6 | 30.4 | 16.6 | 22.1 | 0.94 | (523766) 2014 WF510 |
| S5 1-1 | slow | 587.6, 109.9 | 1450.994 | 60.3454 -9.0183 | -3.28, -0.02 | 3.3 | 50.2 | 14.4 | 22.3 | 0.91 | (523645) 2010 VK201 |
| S32 1-1 (part B) | slow | 1276.7, 1591.4 | 2187.251 | 67.6427 0.6776 | -4.53, -0.22 | 4.5 | 31.8 | 12.8 | 22.2 | 0.90 | (523766) 2014 WF510 |
| S8 1-2 | slow | 1259.2, 674.5 | 1529.712 | 146.9038 -14.3690 | -3.63, 0.02 | 3.6 | 40.1 | 10.7 | 22.4 | 0.89 | (543376) 2014 BE70 |
| S32 1-1 (part B) | slow | 1591.3, 249.8 | 2187.251 | 70.5154 -6.6787 | -3.07, 0.11 | 3.1 | 52.3 | 10.5 | 22.3 | 0.79 | (386723) 2009 YE7 |
| S32 1-1 (part B) | slow | 2036.0, 1933.6 | 2187.251 | 71.7851 3.2469 | -3.39, 0.18 | 3.4 | 55.3 | 9.4 | 22.5 | 0.88 | (535020) 2014 WG509 |
| S47 1-4 | fast | 1404.8, 885.9 | 2593.379 | 127.0408 30.2640 | -7.97, 0.69 | 8.0 | 16.5 | 9.3 | 22.4 | 0.62 | (797068) 2010 XS58 |
| S9 1-1 | slow | 338.4, 1176.9 | 1556.067 | 153.8656 -13.9097 | -3.32, 0.33 | 3.3 | 47.8 | 9.2 | 22.5 | 0.86 | 2026 BS14 |
| S32 1-1 (part B) | fast | 1380.8, 499.6 | 2187.240 | 69.1172 -5.4464 | -6.07, 0.30 | 6.1 | 22.5 | 9.1 | 22.7 | 0.71 | 2014 UY224 |
| S32 1-1 (part B) | slow | 1687.1, 1124.7 | 2187.251 | 70.3832 -1.7030 | -4.97, -0.22 | 5.0 | 34.9 | 8.6 | 22.6 | 0.91 | 2014 YD100 |
| S8 1-2 | fast | 224.8, 1757.3 | 1529.709 | 143.2383 -6.5996 | -7.81, -0.56 | 7.8 | 16.1 | 8.3 | 22.8 | 0.64 | (559239) 2015 BF568 |
| S32 1-1 (part B) | slow | 1380.6, 499.5 | 2187.251 | 69.1162 -5.4473 | -6.06, 0.31 | 6.1 | 22.2 | 8.1 | 22.5 | 0.87 | 2014 UY224 |

## Listed objects brighter than V 22 that were missed

| Field | Range | Object | V | px/day | r au | z of the nearest peak |
|---|---|---|---|---|---|---|
| S43 4-3 | slow | (463368) Eurytus | 21.2 | 1.9 | 23.2 | no peak |
| S43 4-3 | slow | P/2015 M2 (PANSTARRS) | 22.0 | 3.7 | 7.9 | no peak |
| S9 1-1 | slow | 2024 GF30 | 21.7 | 4.2 | 35.3 | no peak |
| S43 4-2 | slow | (13062) Podarkes | 18.8 | 4.4 | 5.1 | no peak |
| S43 4-2 | slow | (100475) 1996 TZ36 | 20.4 | 4.9 | 5.1 | no peak |
| S43 4-2 | slow | (226053) 2002 GD118 | 20.4 | 4.1 | 5.0 | no peak |
| S43 4-2 | slow | (124021) 2001 FT110 | 20.4 | 5.9 | 3.3 | no peak |
| S43 4-2 | slow | (72381) 2001 CM10 | 20.5 | 4.0 | 3.5 | no peak |
| S43 4-2 | slow | (99617) 2002 GF82 | 20.5 | 6.1 | 3.4 | no peak |
| S43 4-2 | slow | (129207) 2005 ND41 | 20.6 | 5.4 | 5.0 | no peak |
| S43 4-2 | slow | (141523) 2002 EQ149 | 20.6 | 5.3 | 5.0 | no peak |
| S43 4-2 | slow | (131390) 2001 KN55 | 20.6 | 5.9 | 3.0 | no peak |
| S43 4-2 | slow | (117147) 2004 PZ97 | 20.8 | 4.4 | 3.3 | no peak |
| S43 4-2 | slow | (175471) 2006 QA138 | 20.8 | 6.2 | 5.1 | no peak |
| S43 4-2 | slow | (195505) 2002 GT179 | 20.9 | 5.8 | 4.9 | no peak |
| S43 4-2 | slow | (138031) 2000 DK9 | 21.1 | 6.2 | 5.1 | no peak |
| S43 4-2 | slow | (90075) 2002 VU94 | 21.1 | 6.0 | 3.2 | no peak |
| S43 4-2 | slow | (188562) 2004 TA118 | 21.1 | 6.3 | 3.2 | no peak |
| S43 4-2 | slow | (201137) 2002 JJ97 | 21.1 | 6.1 | 2.9 | no peak |
| S43 4-2 | slow | (315933) 2008 SR275 | 21.1 | 5.1 | 4.9 | no peak |
| S43 4-2 | slow | (321138) 2008 UY152 | 21.2 | 6.4 | 5.1 | no peak |
| S43 4-2 | slow | (165634) 2001 FA171 | 21.2 | 4.8 | 3.2 | no peak |
| S43 4-2 | slow | (196081) 2002 TO84 | 21.4 | 5.5 | 3.7 | no peak |
| S43 4-2 | slow | (435645) 2008 SY224 | 21.8 | 5.5 | 4.9 | no peak |
| S43 4-2 | slow | (510519) 2012 BB155 | 21.9 | 5.7 | 5.1 | no peak |
| S43 4-2 | slow | (589420) 2009 WQ149 | 21.9 | 6.1 | 5.0 | no peak |
| S43 4-2 | slow | (263080) 2007 RU226 | 21.9 | 5.7 | 5.2 | no peak |
| S43 4-2 | slow | (438741) 2008 TG116 | 21.9 | 5.6 | 5.1 | no peak |
| S43 4-2 | slow | (651732) 2013 EZ75 | 21.9 | 4.5 | 5.1 | no peak |
| S43 4-2 | slow | (637566) 2015 HU152 | 21.9 | 4.9 | 5.0 | no peak |
| S35 2-3 | fast | C/2023 C2 (ATLAS) | 20.9 | 13.7 | 11.6 | no peak |
| S32 1-1 (part B) | slow | (523645) 2010 VK201 | 21.7 | 3.4 | 48.0 | 7.4 |

## Reversed peaks with z of 7.5 or more

| Field | Range | x, y | BTJD | vx, vy | px/day | delta au | z | V | shape | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| S43 4-2 | slow | 412.0, 35.9 | 2486.545 | 1.00, 1.19 | 1.6 | 29.7 | 8.6 | 22.4 | 0.87 | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-3 | slow | 1073.1, 669.8 | 2486.544 | 1.12, -0.12 | 1.1 | 17.0 | 8.4 | 22.4 | 0.89 | Probably chance: crowded field, 5 forward against 6 reversed |
| S43 4-2 | slow | 1124.0, 2044.2 | 2486.545 | -1.87, -0.02 | 1.9 | 22.0 | 8.2 | 22.0 | 0.83 | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | 637.6, 1963.3 | 2486.545 | -0.31, 1.03 | 1.1 | 19.5 | 8.2 | 22.5 | 0.79 | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | 663.2, 620.8 | 2486.545 | -1.57, 0.81 | 1.8 | 20.3 | 8.0 | 22.9 | 0.84 | Probably chance or star residue: 4 forward against 10 reversed here |
| S5 1-1 | fast | 236.4, 1113.7 | 1451.000 | 9.82, 1.46 | 9.9 | 12.9 | 8.0 | 21.9 | 0.93 | Broad light from a crossing object in one part |
| S43 4-2 | slow | 133.0, 7.8 | 2486.545 | -0.64, 2.13 | 2.2 | 33.1 | 7.9 | 22.4 | 0.87 | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | 290.6, 604.0 | 2486.545 | -0.27, 2.49 | 2.5 | 17.7 | 7.8 | 22.8 | 0.84 | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | 1026.1, 705.1 | 2486.545 | -1.15, 1.59 | 2.0 | 33.7 | 7.8 | 22.6 | 0.79 | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-3 | slow | 1363.6, 421.1 | 2486.544 | 0.14, 2.23 | 2.2 | 20.5 | 7.8 | 22.4 | 0.84 | Probably chance: crowded field, 5 forward against 6 reversed |
| S43 4-3 | slow | 830.3, 1951.7 | 2486.544 | 1.82, -0.56 | 1.9 | 18.0 | 7.7 | 22.4 | 0.92 | Probably chance: crowded field, 5 forward against 6 reversed |
| S43 4-3 | slow | 504.4, 685.0 | 2486.544 | -0.94, -0.08 | 0.9 | 23.8 | 7.7 | 22.7 | 0.79 | Probably chance: crowded field, 5 forward against 6 reversed |
| S43 4-2 | slow | 1059.4, 2017.7 | 2486.545 | -1.03, 0.22 | 1.0 | 25.7 | 7.7 | 22.5 | 0.89 | Probably chance or star residue: 4 forward against 10 reversed here |
| S8 1-2 | slow | 1260.3, 1151.8 | 1529.712 | 3.74, 0.22 | 3.7 | 54.1 | 7.6 | 22.8 | 0.86 | Uneven: two single bins of S/N 10 and 6 |
| S45 4-2 | slow | 339.9, 695.9 | 2538.067 | -1.32, -1.29 | 1.8 | 19.6 | 7.6 | 22.4 | 0.85 | Stretched along the detector column, near a bright star |
| S89 2-1 | fast | 1249.6, 259.0 | 3732.544 | 8.93, 2.16 | 9.2 | 12.9 | 7.6 | 22.5 | 0.96 |  |
| S43 4-3 | slow | 779.2, 1080.6 | 2486.544 | 2.74, 0.90 | 2.9 | 22.3 | 7.5 | 22.5 | 0.90 | Probably chance: crowded field, 5 forward against 6 reversed |
| S8 1-2 | fast | 1703.1, 1758.9 | 1529.709 | 11.32, -2.55 | 11.6 | 9.2 | 7.5 | 22.7 | 0.89 | Looks like a point source with steady growth: what chance can give at this level. Two faint asteroids cross its path for 0.1 days |
| S43 4-2 | slow | 1026.4, 672.5 | 2486.545 | -1.05, 2.35 | 2.6 | 26.9 | 7.5 | 22.5 | 0.86 | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | 232.6, 205.6 | 2486.545 | -2.31, 2.95 | 3.7 | 20.0 | 7.5 | 22.2 | 0.91 | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-3 | slow | 36.4, 463.8 | 2486.544 | 1.07, 0.82 | 1.3 | 47.0 | 7.5 | 21.8 | 0.80 | Probably chance: crowded field, 5 forward against 6 reversed |

## Claimed but not finished

None.

## Problems

- **S43 4-2, S43 4-3 and S45 4-2: fast range not searched.** Far from opposition the fast grid has up to 270,000 tracks per tile, ten times the normal number, and the search did not fit in 16 GB. Only the slow range ran (an option of the pipeline).
- **S43 4-2 and S43 4-3 say little in the slow range too.** They give as many peaks backward as forward, or more. In S43 4-2 none of 27 listed objects brighter than V 22 reached z 7.5. The peaks they were meant to test could be missed there. The one from S6 1-4 (960, 1072) was settled elsewhere: worker D has it in Sector 46 (z 11.4) and the lead confirmed it from the ground.
- **Sectors after 55.** The frozen code computes the paths of known objects only to Sector 55, so S62 2-4 stopped once after loading. I left the code as it is and made the missing files with the lead's later version of the same tool (`tools/n/states_late.py`). My driver left out all fields of Sectors 56 and later that the linker names, because one takes 45 minutes or more.
- **Weak slow peaks are lost.** The frozen search refines only grid peaks above 6.0. The owner's review found that with a floor of 5.0 it finds 42 instead of 33 of 46 planted slow objects of true S/N 6.5 to 7.5 (`ADVICE.md`, 17:25 UTC; branch `methods`). I was told not to change the pipeline, so all my slow counts have the floor of 6.0, and an empty slow box between z 6.5 and 7.5 says less than it seems.
- **The reversed count is not a fair measure of chance in the fast range.** The review session found that crossing asteroids lift forward tracks at 14 px/day and more, but not reversed ones (`ALERT-FABLE.md` on `fable-review`). Its rate from shuffled images is about 1.2 false forward peaks per field at z 7.5 or more. So the surplus of forward over reversed peaks above must not be read as real objects, and no fast peak under about z 9 is called strong here. In the slow range the reversed count is fair as far as that session tested.

## Asteroids that cross the fast peaks

`results/part-c/cross_n.csv` lists, for each fast peak of z 7.5 or more, the catalogued asteroids to V 22.5 within 1.5 px of its path (code `tools/n/cross.py`, method of the review session). What they explain is in the notes above. None crosses any of the four peaks of the first object.

## Two kinds of V in this report

The tables give V from the light in the stack, without a correction for light that the star removal takes away. The V in "Main results" comes from the S/N of planted objects in the same field. For fast peaks the first is about 0.7 mag fainter. Both assume V - T = 0.65.

**Check on known objects (18:37 UTC, all result files on all branches):** for known objects found blind, V from planted objects minus the listed V is -0.01 mag in the middle for 68 fast matches of z 7.5 to 12 (68% between -0.46 and +0.31), and -0.28 for 172 slow ones (-0.58 to -0.03). Only found objects count, which favors bright moments. So the scale of the planted objects agrees with the catalogs, and the V in the tables is too faint. For the four-sector object the scale of the planted objects gives V 21.9 in 2019; DECam gives r 22.2 to 22.4 and g 22.6 to 22.8 (review on `survey-e`, header zero points), so V about 22.4 to 22.5. I did not find the reason for the 0.5 mag. The known object 2026 BS14, listed at V 21.7, has about the same S/N as this one both in S9 (z 9.2 and 9.9) and in the DECam images, so its listed V may be too bright as well.

## Not checked

- Known objects beyond the pipeline's own list. Session K does that (`KNOWN.csv` on `known-desk`); its answers are in the notes where I have them.
- No independent stack was made and no ground image was looked at by me for any peak. The orbit of the four-sector object was fitted with session P's code and with one of my own; both use the same peaks. The other links are quoted from session P and the lead.
- For the four-sector object: the DECam images themselves (I took the eight places as the review on `survey-e` gives them and measured nothing again); how often chance would give the TESS links (the ground images make this less important; session P and `safeguards` count it for pairs); copies of a source inside the camera in the pixels (I tested only the catalogued objects brighter than V 17, `results/part-c/copy_n.json`); the true error of a TESS point (I assumed 4.2").
- The 50% limits are scaled from one field of the lead. I made no blind test in my own fields.
- Speeds under 1 and over 18 pixels per day; objects that were not on the CCD at the middle of the sector; objects closer than 4.5 au to TESS. Orbits that go backward around the Sun are not in the grid: beyond about 13 au most are caught by a forward path, nearer ones are not searched. Very bright stars leave holes that I did not map.
- Peaks between z 6.5 and 7.5 are listed in the result files. I looked at none of them one by one, except those in a box of the linker.
