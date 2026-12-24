# STATUS, survey worker C (24 Dec 2026)

Updated 18:17 UTC. **All part C fields are finished. The summary is `SURVEY-C.md`.** Code commit 0af6b87, order of `FIELDS.csv`. S30 1-3 was moved forward from part B for the second look at a peak.

Known-object check on S19 1-2 passed: fast range identical to the lead's result, all saved peaks the same.
Linking tool: `tools/c/README.md`.

## Unexplained peaks (forward, z >= 7.5, no known object)
One sector each. They are peaks, not discoveries. The lead decides on follow-up.

| Field | Range | x, y | RA, Dec at BTJD | vx, vy | delta | z | V | Note |
|---|---|---|---|---|---|---|---|---|
| S36 1-4 | fast | 792.1, 791.9 | 170.7691, -7.2959 at 2293.46 | 11.2, 3.29 | 10.7 | 10.9 | 22.3 | UNEXPLAINED, open. Clean point source; worker E's code sees it too (6.6 forward, 3.3 reversed, V nearer 22.6, best at 10 to 12 au). Not found in S63 1-2, which holds 64% of the weighted orbits: counts moderately against it. ZTF too shallow at that brightness. See results/followup/s0036_792_792.md |
| S34 1-3 | fast | 286.4, 1828.9 | 135.6025, 0.0384 at 2241.41 | 15.25, -2.0 | 6.8 | 8.1 | 22.6 | OPEN, weak: point-like and steady, but z 8.1 at 15.4 px/day, where the Fable review finds that most forward peaks of this strength are made by crossing asteroids. No follow-up unless more evidence |
| S34 1-3 | slow | 1343.2, 1127.5 | 130.7321, 5.4722 at 2241.44 | 6.44, 0.01 | 22.0 | 7.6 | 22.6 | Same as the fast peak: probably 2026 EH139 |
| S34 1-4 | slow | 1666.9, 1962.4 | 115.5124, 4.1601 at 2241.44 | 3.42, 0.24 | 54.4 | 8.2 | 22.6 | LINKED with S7 1-4 slow (783.8, 1741.8): chi2 0.1 for 3, a 47.0, e 0.05, i 30.9. This is object A5 of the lead's list, confirmed from the ground by session fable-followup (a 47.59, e 0.064, i 30.86) |
| S37 1-4 | fast | 944.4, 1089.3 | 193.014, -18.659 at 2319.94 | 16.1, -1.33 | 7.2 | 7.5 | 22.3 | Crossed by asteroid (639) Latona, V 13.1; z at the threshold: not followed |
| S3 1-1 | slow | 2022.9, 1983.5 | 16.9476, -13.0666 at 1395.72 | -3.75, 0.23 | 34.2 | 11.7 | 22.3 | CONFIRMED FROM THE GROUND: DECam, 9 nights (2015 to 2020) pass rules written before looking. a 66.21, e 0.469, i 22.7, q 35.2, r 36.7 au. A second AI session measured all 20 images again with its own code and agrees. No match in the lists searched on 24 December 2026. See results/followup/s0003_1_1_2023_1984_ground.md and _review.md |
| S3 1-1 | slow | 1311.0, 1565.8 | 13.9817, -16.9555 at 1395.72 | -3.64, -0.25 | 35.7 | 8.2 | 22.7 | OPEN, doubtful: one faint DECam source on two nights of Sept 2018 moves as TESS asks (one image passes strictly, looks double), but S30 1-1 shows nothing in the box where all its orbits fall and z near 8 was expected |
| S21 1-1 | fast | 781.8, 287.3 | 157.522, 39.906 at 1884.11 | 14.79, -6.36 | 10.0 | 8.0 | 22.6 | OPEN, weak: z 8.0 at 16.1 px/day, bright patch in the first part; the asteroid warning applies. No follow-up |
| S21 1-1 | slow | 1333.9, 1213.3 | 151.1405, 36.5823 at 1884.12 | 4.65, -0.06 | 27.3 | 10.7 | 22.4 | CONFIRMED FROM THE GROUND: Bok images; ZTF sums. A second AI session finds it on five clean nights (2016 to 2018), two of them in images not tested before. a 39.42, e 0.271, i 22.4, q 28.7, r 30.5 au. No catalogued orbit fits, but others measured it: MPC isolated tracklet C1M26KP of 24 February 2026. See results/followup/s0021_1334_1213_ground.md and _review.md |
| S21 1-1 | slow | 1537.1, 617.1 | 151.5202, 40.1931 at 1884.12 | 3.88, -0.14 | 34.3 | 7.6 | 22.7 | Weak (z 7.6). NOT found in S48 1-2, which holds 90% of its orbits; expected z there about 7 to 8 |
| S4 1-2 | fast | 252.4, 2003.2 | 43.6742, -2.7311 at 1423.88 | -14.28, -4.29 | 6.5 | 8.0 | 22.7 | OPEN, weak: z 8.0 at 14.9 px/day; the asteroid warning applies and (20320) Eloypena, V 16.8, crosses. No follow-up |
| S4 1-2 | fast | 708.1, 189.7 | 49.5057, -11.7436 at 1423.88 | -15.55, -5.12 | 8.9 | 7.6 | 22.7 | OPEN, weak: z 7.6 at 16.4 px/day; the asteroid warning applies. No follow-up |
| S48 1-2 | slow | 629.7, 1664.7 | 148.449, 34.6179 at 2622.0 | 3.86, -0.09 | 39.3 | 8.7 | 22.7 | OPEN. Compact, steady. NSC0004 is excluded by its elements. ZTF is too shallow in that season (no test). S21 1-1 holds 86% of its orbits and shows no peak of z 6.5 or more that links, which counts mildly against it. See results/followup/s0048_630_1665_ground.md |

## Problem at 11:07 UTC
A check run beside the survey used up the memory and stopped the fields S4 1-4 and S4 1-3. They are run again. Checks now run between fields, never beside one.

Fields S22 1-3, S3 1-3, S9 1-4 and S4 1-4 ran with 35ee0c5, later ones with 0af6b87. The new slow-range segment test was applied to the saved peaks of those four (`results/part-c/slow_recut_0af6b87.json`). At z >= 7.5 nothing changes in S3 1-3, S9 1-4 and S4 1-4. In S22 1-3 three forward and nine reversed peaks pass only now, making 4 forward and 10 reversed. All twelve lie at x 1605 to 1653, a strip of columns, so they are an artefact. The table below keeps the counts as first run.

## Fields
Counts after cuts at z >= 6.5 / 7 / 7.5. Depth is the median S/N of V 20.5 injections.

| Field | Range | Forward | Reversed | Depth | Flag |
|---|---|---|---|---|---|
| S22 1-3 | fast | 24 / 4 / 0 | 25 / 3 / 1 | 28.9 |  |
| S22 1-3 | slow | 4 / 2 / 1 | 7 / 3 / 1 | 20.78 |  |
| S3 1-3 | fast | 21 / 6 / 3 | 11 / 2 / 0 | 35.24 |  |
| S3 1-3 | slow | 9 / 6 / 6 | 1 / 1 / 1 | 26.68 |  |
| S4 1-4 | fast | 25 / 4 / 0 | 14 / 0 / 0 | 30.14 |  |
| S4 1-4 | slow | 8 / 5 / 4 | 1 / 0 / 0 | 23.31 |  |
| S4 1-3 | fast | 25 / 3 / 2 | 14 / 1 / 0 | 31.79 |  |
| S4 1-3 | slow | 15 / 12 / 9 | 1 / 0 / 0 | 22.8 |  |
| S9 1-4 | fast | 32 / 10 / 2 | 21 / 2 / 1 | 34.35 |  |
| S9 1-4 | slow | 7 / 6 / 6 | 0 / 0 / 0 | 25.31 |  |
| S30 1-3 | fast | 47 / 14 / 2 | 16 / 2 / 0 | 29.34 |  |
| S30 1-3 | slow | 10 / 9 / 7 | 2 / 0 / 0 | 21.04 |  |
| S43 1-1 | fast | not finished | | | |
| S43 1-1 | slow | not finished | | | |
| S10 1-4 | fast | 57 / 15 / 4 | 18 / 1 / 0 | 32.0 |  |
| S10 1-4 | slow | 9 / 9 / 9 | 0 / 0 / 0 | 24.23 |  |
| S21 1-3 | fast | 32 / 6 / 3 | 7 / 1 / 0 | 30.86 |  |
| S21 1-3 | slow | 9 / 7 / 6 | 1 / 1 / 0 | 24.15 |  |
| S29 1-4 | fast | 41 / 10 / 1 | 10 / 2 / 1 | 29.77 |  |
| S29 1-4 | slow | 2 / 1 / 1 | 1 / 0 / 0 | 20.67 |  |
| S30 1-4 | fast | 33 / 12 / 4 | 5 / 0 / 0 | 32.4 |  |
| S30 1-4 | slow | 7 / 5 / 5 | 0 / 0 / 0 | 25.82 |  |
| S28 1-4 | fast | 29 / 4 / 1 | 6 / 0 / 0 | 28.99 |  |
| S28 1-4 | slow | 5 / 4 / 1 | 0 / 0 / 0 | 21.55 |  |
| S36 1-4 | fast | 18 / 6 / 5 | 14 / 2 / 1 | 34.43 |  |
| S36 1-4 | slow | 9 / 7 / 6 | 4 / 1 / 0 | 27.45 |  |
| S34 1-3 | fast | 32 / 10 / 5 | 20 / 4 / 1 | 36.83 |  |
| S34 1-3 | slow | 11 / 7 / 6 | 0 / 0 / 0 | 28.72 |  |
| S34 1-4 | fast | 17 / 5 / 1 | 17 / 0 / 0 | 36.06 |  |
| S34 1-4 | slow | 6 / 3 / 2 | 1 / 1 / 0 | 27.39 |  |
| S37 1-4 | fast | 54 / 8 / 6 | 14 / 0 / 0 | 35.21 |  |
| S37 1-4 | slow | 13 / 11 / 10 | 3 / 1 / 1 | 27.23 |  |
| S3 1-1 | fast | 64 / 11 / 2 | 38 / 3 / 1 | 39.63 |  |
| S3 1-1 | slow | 8 / 4 / 3 | 2 / 1 / 0 | 31.24 |  |
| S23 1-1 | fast | 107 / 14 / 1 | 100 / 8 / 1 | 33.15 |  |
| S23 1-1 | slow | 7 / 1 / 1 | 11 / 2 / 0 | 22.86 |  |
| S21 1-1 | fast | 49 / 7 / 3 | 39 / 4 / 0 | 38.4 |  |
| S21 1-1 | slow | 10 / 7 / 6 | 4 / 0 / 0 | 33.29 |  |
| S4 1-2 | fast | 60 / 11 / 2 | 34 / 3 / 0 | 37.53 |  |
| S4 1-2 | slow | 13 / 5 / 4 | 1 / 0 / 0 | 32.72 |  |
| S48 1-2 | fast | 30 / 4 / 2 | 26 / 2 / 0 | 37.18 |  |
| S48 1-2 | slow | 10 / 5 / 4 | 1 / 0 / 0 | 30.49 |  |
| S36 1-1 | fast | 52 / 1 / 0 | 42 / 2 / 0 | 40.39 |  |
| S36 1-1 | slow | 9 / 5 / 2 | 4 / 0 / 0 | 33.14 |  |
| S34 1-2 | fast | 50 / 4 / 1 | 53 / 2 / 0 | 41.21 |  |
| S34 1-2 | slow | 13 / 6 / 5 | 6 / 2 / 1 | 33.55 |  |
| S34 1-1 | fast | 40 / 4 / 1 | 45 / 6 / 0 | 35.46 |  |
| S34 1-1 | slow | 6 / 2 / 1 | 8 / 3 / 1 | 28.04 |  |
| S63 1-2 | fast | not finished | | | |
| S63 1-2 | slow | not finished | | | |

- Sum, fast: forward 939 / 173 / 51, reversed 589 / 50 / 7
- Sum, slow: forward 200 / 129 / 105, reversed 59 / 16 / 5

## Peaks at z >= 7.5
Also in `results/part-c/peaks_7p5.csv` with sky position, time and distance. One sector only: these are peaks.
Known objects: worker D's tool, rebuilt here from MPC orbits, JPL comets and MPC isolated tracklets. Its extra list of recently reported objects (SkyDex, GCT, Giorgi) was added at 12:50 UTC; fields S22 1-3, S9 1-4, S4 1-3 and S4 1-4 are being checked again with it.

| Field | Range | Direction | x, y | vx, vy | z | V | Known object | Note |
|---|---|---|---|---|---|---|---|---|
| S22 1-3 | fast | rev | 1532.8, 591.9 | 11.08, 1.17 | 7.7 | 22.7 | nothing known |  |
| S22 1-3 | slow | fwd | 1919.8, 370.0 | -3.63, -0.0 | 8.9 | 22.3 | MATCH (553893) 2012 BW154 V 21.6 |  |
| S22 1-3 | slow | rev | 1593.9, 1175.0 | 2.11, 0.07 | 8.4 | 20.8 | nothing known | reversed track |
| S3 1-3 | fast | fwd | 669.2, 194.7 | 13.94, 0.94 | 21.1 | 20.3 | MATCH C/2012 F3 (PANSTARRS) V 20.7 |  |
| S3 1-3 | fast | fwd | 831.5, 1438.3 | 7.19, -0.62 | 14.3 | 22.0 | MATCH (670321) 2013 NT33 V 21.4 |  |
| S3 1-3 | fast | fwd | 315.1, 432.0 | 17.84, -3.47 | 9.8 | 22.1 | nothing known | NOT SEEN FROM THE GROUND: two DECam z images (22 Sept and 19 Oct 2018), deep enough by 0.4 mag or more in the first, cover the whole 99% region and show nothing that passes the rule written before. Probably a false alarm; cause not found. Worker E's code does see it in the TESS images (6.9 forward, 3.7 reversed). See results/followup/s0003_315_432.md |
| S3 1-3 | slow | fwd | 751.5, 1161.7 | 2.81, -0.08 | 23.4 | 21.5 | MATCH (303775) 2005 QU182 V 21.0 |  |
| S3 1-3 | slow | fwd | 536.6, 2030.5 | 4.05, 0.18 | 21.8 | 21.6 | MATCH (523629) 2008 SP266 V 21.3 |  |
| S3 1-3 | slow | fwd | 1668.8, 1466.3 | 3.9, -0.32 | 21.1 | 21.6 | MATCH (523735) 2014 QX441 V 21.2 |  |
| S3 1-3 | slow | fwd | 305.5, 988.7 | 3.65, -0.13 | 19.1 | 21.5 | MATCH (523640) 2010 RO64 V 21.4 |  |
| S3 1-3 | slow | fwd | 1017.6, 1798.1 | 3.6, -0.12 | 13.2 | 22.1 | MATCH (834635) 2010 RN64 V 21.6 |  |
| S3 1-3 | slow | fwd | 373.7, 1776.3 | 4.62, -0.01 | 8.4 | 22.4 | WEAK 2022 QY7 V 22.5; REPORTED GCT0204 V 22.0 | REAL AND ALREADY KNOWN: 2026 XB1 = GCT0204 (Cerati, SkyDex). Linked blind to S30 1-3, then confirmed on DECam images of 3 nights (2015, 2017, 2018). No more work needed. See results/followup/s0003_374_1776_ground.md |
| S3 1-3 | slow | rev | 1010.8, 1537.2 | -5.09, 0.95 | 7.8 | 21.8 | CROSS (1048) Feodosia V 14.1 | reversed track; crosses bright asteroid (1048) Feodosia |
| S4 1-4 | slow | fwd | 510.9, 1812.8 | 4.25, 0.09 | 17.2 | 21.8 | MATCH (504555) 2008 SO266 V 21.7 |  |
| S4 1-4 | slow | fwd | 253.0, 705.1 | 4.21, -0.06 | 10.3 | 22.0 | MATCH (669235) 2012 TC324 V 22.0 |  |
| S4 1-4 | slow | fwd | 136.1, 2027.5 | 3.88, -0.35 | 9.8 | 22.6 | MATCH (534073) 2014 QL441 V 22.2 |  |
| S4 1-4 | slow | fwd | 1432.1, 1875.4 | 4.5, 0.34 | 8.9 | 22.4 | MATCH (883538) 2016 SE56 V 22.1 |  |
| S4 1-3 | fast | fwd | 927.5, 1158.7 | 13.13, -2.02 | 23.5 | 21.3 | MATCH (332685) 2009 HH36 V 20.9 |  |
| S4 1-3 | fast | fwd | 966.1, 1052.1 | 10.96, 3.45 | 17.6 | 21.7 | MATCH (418993) 2009 MS9 V 21.5 |  |
| S4 1-3 | slow | fwd | 1714.6, 239.7 | 4.68, -0.12 | 49.1 | 20.0 | MATCH (47171) Lempo V 19.8 |  |
| S4 1-3 | slow | fwd | 1047.2, 185.1 | 3.79, 0.24 | 46.7 | 20.3 | MATCH (55637) Uni V 19.9 |  |
| S4 1-3 | slow | fwd | 1248.7, 636.0 | 3.8, 0.04 | 36.4 | 20.6 | MATCH (144897) 2004 UX10 V 20.3 |  |
| S4 1-3 | slow | fwd | 943.3, 1399.6 | 3.87, 0.16 | 12.6 | 22.1 | MATCH (145474) 2005 SA278 V 21.9 |  |
| S4 1-3 | slow | fwd | 1323.6, 542.0 | 3.66, 0.1 | 11.2 | 22.1 | MATCH (26308) 1998 SM165 V 21.9 |  |
| S4 1-3 | slow | fwd | 1870.5, 316.8 | 5.09, 0.73 | 8.8 | 21.2 | nothing known | ARTEFACT, probable: broad smear, uneven growth, star residue in the parts, V 21.2 at only z 8.8 |
| S4 1-3 | slow | fwd | 350.9, 300.5 | 4.65, -0.14 | 8.7 | 22.2 | MATCH (523618) 2007 RT15 V 21.9 |  |
| S4 1-3 | slow | fwd | 1786.5, 1092.0 | 3.5, -0.19 | 7.7 | 22.7 | MATCH 2016 SP56 V 22.7 |  |
| S4 1-3 | slow | fwd | 1564.0, 1807.2 | 3.5, 0.06 | 7.7 | 22.8 | MATCH (674546) 2015 PF312 V 22.4 |  |
| S9 1-4 | fast | fwd | 699.8, 810.0 | 12.43, -1.81 | 9.9 | 20.2 | CROSS (85) Io V 12.4 | ARTEFACT: residue of asteroid (85) Io, V 12.4, which crosses the path. Broad smear, about 2% of the usual weight, reversed peak z 8.6 at the same place |
| S9 1-4 | fast | fwd | 877.9, 1298.2 | 7.51, -0.49 | 10.5 | 22.6 | MATCH (559177) 2015 BF518 V 22.4 |  |
| S9 1-4 | fast | rev | 673.5, 811.1 | -10.22, 1.5 | 8.6 | 19.9 | CROSS (85) Io V 12.4 | reversed track; residue of (85) Io |
| S9 1-4 | slow | fwd | 1408.4, 1143.2 | 3.18, 0.04 | 21.5 | 21.5 | MATCH (523671) 2013 FZ27 V 21.1 |  |
| S9 1-4 | slow | fwd | 145.3, 1061.1 | 4.64, -0.03 | 12.3 | 22.2 | MATCH (523771) 2014 XP40 V 21.6 |  |
| S9 1-4 | slow | fwd | 1139.1, 1757.0 | 3.71, -0.11 | 11.3 | 22.3 | MATCH 2014 XW40 V 22.1 |  |
| S9 1-4 | slow | fwd | 1329.5, 1827.6 | 5.09, 0.19 | 10.4 | 22.3 | MATCH (535992) 2015 BF519 V 22.1 |  |
| S9 1-4 | slow | fwd | 1456.9, 1729.5 | 3.51, 0.01 | 9.1 | 22.5 | MATCH 2015 BQ518 V 22.1 |  |
| S9 1-4 | slow | fwd | 1004.1, 1324.2 | 2.05, -0.14 | 8.8 | 22.9 | MATCH (532037) Chiminigagua V 22.1 |  |
| S30 1-3 | fast | fwd | 793.7, 1341.5 | 9.71, -1.9 | 11.6 | 22.2 | REPORTED GCT0088 V 21.8 | REAL AND ALREADY KNOWN: Centaur GCT0088 (Cerati, SkyDex; listed there as not submitted to the MPC). Confirmed in three DECam nights. See results/followup/s0030_794_1341_ground.md |
| S30 1-3 | fast | fwd | 565.0, 1535.9 | 7.93, -0.48 | 8.2 | 21.8 | nothing known | ARTEFACT: almost all the signal comes from the second half; the first half is masked and shows stripes |
| S30 1-3 | slow | fwd | 407.7, 1049.2 | 1.73, -0.11 | 53.0 | 19.9 | MATCH (136199) Eris V 18.6 |  |
| S30 1-3 | slow | fwd | 916.7, 1112.0 | 2.76, -0.07 | 18.5 | 21.6 | MATCH (303775) 2005 QU182 V 21.1 |  |
| S30 1-3 | slow | fwd | 1647.2, 1246.4 | 3.92, -0.33 | 14.2 | 21.7 | MATCH (523735) 2014 QX441 V 21.2 |  |
| S30 1-3 | slow | fwd | 1041.0, 1689.8 | 3.6, -0.15 | 9.5 | 22.0 | MATCH (834635) 2010 RN64 V 21.6 |  |
| S30 1-3 | slow | fwd | 317.4, 865.9 | 3.65, -0.09 | 12.9 | 21.6 | MATCH (523640) 2010 RO64 V 21.4 |  |
| S30 1-3 | slow | fwd | 290.6, 124.8 | 4.21, -0.32 | 7.6 | 20.7 | REPORTED HSC0017 V 23.8; REPORTED HSC0060 V 23.7; REPORTED GCT0257 V 22.4; REPORTED GCT0436 V 22.8; REPORTED GCT0483 V 23.8; REPORTED GCT0556 V 22.9 | ARTEFACT, probable: two peaks 30 px apart on the same strip, V 20.7 at z 7.6 means very low weight |
| S30 1-3 | slow | fwd | 267.0, 105.2 | 3.86, -0.32 | 8.2 | 21.0 | WEAK 2007 TC418 V 23.5; REPORTED HSC0017 V 23.8; REPORTED GCT0257 V 22.4 | ARTEFACT, probable: see the peak at 291, 125 |
| S10 1-4 | fast | fwd | 1586.4, 1024.7 | 7.28, -1.28 | 30.7 | 21.1 | MATCH (523770) 2014 XO40 V 20.8 |  |
| S10 1-4 | fast | fwd | 95.8, 535.0 | 6.42, 0.05 | 14.4 | 22.0 | MATCH (748122) 2013 FN28 V 21.5 |  |
| S10 1-4 | fast | fwd | 432.5, 1448.4 | 6.61, -0.35 | 14.2 | 22.1 | MATCH (558168) 2014 XQ40 V 21.6 |  |
| S10 1-4 | fast | fwd | 518.9, 1645.3 | 14.3, 4.2 | 7.6 | 22.6 | nothing known | ARTEFACT: a diagonal streak, a faster asteroid crossing the path |
| S10 1-4 | slow | fwd | 1270.4, 1128.1 | 3.41, -0.08 | 10.8 | 22.1 | MATCH (471288) 2011 GM27 V 21.6 |  |
| S10 1-4 | slow | fwd | 95.9, 535.1 | 6.43, 0.03 | 12.3 | 21.8 | MATCH (748122) 2013 FN28 V 21.5 |  |
| S10 1-4 | slow | fwd | 1715.1, 1041.4 | 5.44, -0.82 | 11.3 | 22.0 | MATCH (523787) 2015 DV224 V 21.9 |  |
| S10 1-4 | slow | fwd | 284.0, 1424.2 | 4.12, 0.06 | 9.8 | 22.4 | MATCH 2015 BL518 V 22.2 |  |
| S10 1-4 | slow | fwd | 1443.0, 229.9 | 3.99, 0.4 | 8.6 | 22.5 | MATCH (471150) 2010 FC49 V 21.8 |  |
| S10 1-4 | slow | fwd | 354.2, 1853.0 | 3.66, 0.24 | 8.4 | 22.8 | MATCH 2010 EQ65 V 22.3 |  |
| S10 1-4 | slow | fwd | 1033.6, 1911.1 | 3.71, -0.02 | 7.9 | 22.7 | MATCH (560552) 2015 GO50 V 22.2 |  |
| S10 1-4 | slow | fwd | 1273.4, 1886.3 | 3.81, 0.01 | 7.7 | 22.8 | NEAR 2026 ER137 V 22.7; WEAK 2026 DF89 V 23.2; WEAK 2026 DN89 V 23.0; WEAK 2026 EK132 V 24.0; WEAK 2026 FU37 V 23.4; WEAK 2026 GH21 V 23.0; WEAK 2026 GR130 V 23.5; WEAK 2026 HR21 V 23.9; REPORTED GCT0127 V 23.1; CROSS (12387) Tomokofujiwara V 16.7 | 2026 ER137 is within 15 px with a similar rate (class NEAR): probably that object |
| S10 1-4 | slow | fwd | 232.3, 368.9 | 5.02, -0.11 | 7.6 | 22.5 | MATCH (532027) 2013 EH154 V 22.3 |  |
| S21 1-3 | fast | fwd | 1785.3, 609.9 | -8.24, -0.38 | 16.0 | 21.6 | MATCH (136204) 2003 WL7 V 20.9 |  |
| S21 1-3 | fast | fwd | 896.9, 1900.3 | -7.14, 0.58 | 12.2 | 22.2 | MATCH (636872) 2014 YX49 V 21.9 |  |
| S21 1-3 | fast | fwd | 1512.4, 596.3 | -11.8, 0.83 | 7.6 | 21.3 | nothing known | ARTEFACT: nearly all signal from the last days, uneven growth |
| S21 1-3 | slow | fwd | 674.0, 1526.3 | -3.54, 0.1 | 14.2 | 21.8 | MATCH (523757) 2014 WH509 V 21.4 |  |
| S21 1-3 | slow | fwd | 1251.6, 910.6 | -3.79, 0.18 | 13.6 | 22.0 | MATCH (523758) 2014 WJ509 V 21.6 |  |
| S21 1-3 | slow | fwd | 868.4, 425.5 | -5.98, -0.3 | 11.2 | 20.1 | CROSS (83) Beatrix V 11.6 | ARTEFACT: horizontal smear, signal from a few bins at orbit starts; bright asteroid (83) Beatrix crosses |
| S21 1-3 | slow | fwd | 1328.2, 329.6 | -3.93, 0.17 | 10.9 | 22.1 | MATCH (469421) 2001 XD255 V 21.6 |  |
| S21 1-3 | slow | fwd | 1976.2, 1521.1 | -3.83, 0.15 | 8.0 | 22.5 | MATCH (558224) 2014 YC50 V 22.3 |  |
| S21 1-3 | slow | fwd | 913.4, 583.0 | -4.04, 0.12 | 7.7 | 22.6 | MATCH 2011 BN170 V 22.2 |  |
| S29 1-4 | fast | fwd | 576.8, 1278.0 | 16.56, -3.17 | 8.1 | 22.5 | MATCH 2014 HY195 V 22.6 |  |
| S29 1-4 | fast | rev | 1417.9, 413.2 | -9.73, -1.29 | 7.7 | 21.4 | CROSS (415) Palatia V 12.6 |  |
| S29 1-4 | slow | fwd | 731.5, 1313.4 | 3.49, -0.04 | 35.2 | 21.0 | MATCH (175113) 2004 PF115 V 20.7 |  |
| S30 1-4 | fast | fwd | 1166.1, 1680.6 | 16.93, 6.86 | 14.8 | 21.8 | MATCH 2020 RP11 V 21.6 |  |
| S30 1-4 | fast | fwd | 1484.0, 985.7 | 9.79, 0.38 | 15.5 | 21.8 | MATCH (606988) 2020 RR5 V 21.6 |  |
| S30 1-4 | fast | fwd | -2.4, 1914.1 | 17.75, -0.8 | 8.0 | 22.4 | nothing known | ARTEFACT: streak of a faster asteroid in the last days |
| S30 1-4 | fast | fwd | 1725.8, 26.9 | 17.52, 0.09 | 7.5 | 22.1 | nothing known | Probably edge glow: at the CCD edge, blotchy parts, z at the threshold |
| S30 1-4 | slow | fwd | 229.7, 1417.6 | 3.81, -0.38 | 22.0 | 21.5 | MATCH (305543) 2008 QY40 V 21.1 |  |
| S30 1-4 | slow | fwd | 628.9, 1984.4 | 3.52, 0.07 | 17.0 | 22.1 | MATCH (523617) 2007 PS45 V 21.6 |  |
| S30 1-4 | slow | fwd | 1935.9, 1201.1 | 3.02, -0.14 | 15.7 | 21.8 | MATCH (523639) 2010 RE64 V 21.4 |  |
| S30 1-4 | slow | fwd | 1623.9, 1039.7 | 3.78, 0.24 | 15.0 | 21.8 | MATCH (653589) 2014 QW441 V 21.1 |  |
| S30 1-4 | slow | fwd | 847.9, 710.3 | 3.44, 0.16 | 9.7 | 22.4 | MATCH (469372) 2001 QF298 V 21.7 |  |
| S28 1-4 | fast | fwd | 1785.6, 1320.5 | 18.39, 1.96 | 46.2 | 19.9 | MATCH (145627) 2006 RY102 V 19.6 |  |
| S28 1-4 | slow | fwd | 88.5, 378.1 | 3.74, 0.06 | 11.8 | 22.0 | MATCH 2010 PU75 V 21.5 |  |
| S36 1-4 | fast | fwd | 626.4, 583.0 | 8.82, 0.53 | 29.0 | 21.3 | MATCH (543377) 2014 BF70 V 20.9 |  |
| S36 1-4 | fast | fwd | 1855.0, 1293.2 | 9.0, -0.23 | 23.4 | 21.4 | MATCH (523740) 2014 TV85 V 21.0 |  |
| S36 1-4 | fast | fwd | 1707.7, 2035.2 | 13.81, -2.44 | 11.6 | 20.6 | CROSS (409) Aspasia V 11.1 | ARTEFACT: CCD edge, smear, low weight, bright asteroid (409) Aspasia crosses |
| S36 1-4 | fast | fwd | 792.1, 791.9 | 11.2, 3.29 | 10.9 | 22.3 | nothing known | UNEXPLAINED, open. Clean point source; worker E's code sees it too (6.6 forward, 3.3 reversed, V nearer 22.6, best at 10 to 12 au). Not found in S63 1-2, which holds 64% of the weighted orbits: counts moderately against it. ZTF too shallow at that brightness. See results/followup/s0036_792_792.md |
| S36 1-4 | fast | fwd | 138.1, 954.7 | 7.52, -0.52 | 9.4 | 22.5 | MATCH (559177) 2015 BF518 V 22.3 |  |
| S36 1-4 | fast | rev | 1709.6, 2035.9 | -9.4, 2.8 | 9.3 | 21.2 | CROSS (409) Aspasia V 11.1 |  |
| S36 1-4 | slow | fwd | 260.3, 1839.0 | 3.56, -0.26 | 16.2 | 22.1 | MATCH (559181) 2015 BX518 V 21.7 |  |
| S36 1-4 | slow | fwd | 299.4, 1042.2 | 4.68, -0.05 | 15.4 | 21.8 | MATCH (523771) 2014 XP40 V 21.6 |  |
| S36 1-4 | slow | fwd | 1555.1, 2025.2 | 5.16, 0.18 | 9.7 | 22.0 | MATCH (535992) 2015 BF519 V 22.0 |  |
| S36 1-4 | slow | fwd | 1829.0, 1722.1 | 3.85, -0.12 | 9.0 | 22.4 | MATCH 2014 XW40 V 22.0 |  |
| S36 1-4 | slow | fwd | 540.9, 354.4 | 5.15, 0.57 | 7.9 | 22.4 | MATCH (523755) 2014 WZ508 V 22.2 |  |
| S36 1-4 | slow | fwd | 831.7, 1707.7 | 3.78, 0.31 | 7.7 | 22.8 | MATCH (535993) 2015 BG519 V 22.4 |  |
| S34 1-3 | fast | fwd | 1074.7, 8.7 | 17.85, -2.42 | 9.1 | 20.8 | nothing known | ARTEFACT: CCD edge, smear, low weight |
| S34 1-3 | fast | fwd | 1343.0, 1127.7 | 6.42, 0.01 | 8.5 | 22.7 | NEAR 2026 EH139 V 22.3; REPORTED GCT0147 V 22.9 | Probably 2026 EH139 (short arc; NEAR in place, speed and V). Session fable-followup tied this object to an S7 1-3 peak by a joint orbit |
| S34 1-3 | fast | fwd | 569.0, 247.2 | 10.51, -0.51 | 8.1 | 22.7 | MATCH 2021 CP5 V 22.5 |  |
| S34 1-3 | fast | fwd | 286.4, 1828.9 | 15.25, -2.0 | 8.1 | 22.6 | nothing known | OPEN, weak: point-like and steady, but z 8.1 at 15.4 px/day, where the Fable review finds that most forward peaks of this strength are made by crossing asteroids. No follow-up unless more evidence |
| S34 1-3 | fast | fwd | 101.7, 1446.0 | 10.5, -2.07 | 7.5 | 22.4 | nothing known | Probably residue: blotchy, one part carries much of it, z at the threshold |
| S34 1-3 | fast | rev | 220.5, 17.4 | -16.13, 3.69 | 7.6 | 21.8 | nothing known |  |
| S34 1-3 | slow | fwd | 1602.1, 1601.4 | 3.73, -0.19 | 12.7 | 22.3 | NEAR 2026 ES136 V 21.9; WEAK 2016 AF402 V 23.9; WEAK 2016 EP398 V 23.9; WEAK 2017 BO239 V 23.2; WEAK 2026 EC124 V 24.0; WEAK 2015 BL641 V 23.6; WEAK 2015 BQ646 V 23.3 | Probably 2026 ES136 (NEAR; short arc). Session fable-followup tied this object to an S7 1-3 peak by a joint orbit |
| S34 1-3 | slow | fwd | 1087.6, 1508.6 | 3.33, 0.17 | 12.3 | 22.4 | MATCH (670857) 2014 BD70 V 22.0 |  |
| S34 1-3 | slow | fwd | 1413.4, 861.0 | 4.11, 0.04 | 10.9 | 22.3 | MATCH (672947) 2014 YD50 V 21.8 |  |
| S34 1-3 | slow | fwd | 1133.3, 641.7 | 4.63, 0.23 | 8.5 | 22.7 | WEAK 2026 DU90 V 22.7; WEAK 2026 GZ20 V 22.0; WEAK 2026 GN24 V 22.9 | REAL AND ALREADY KNOWN: 2026 GZ20. Worker M fitted 11 MPC places and this track with one orbit |
| S34 1-3 | slow | fwd | 1099.2, 1942.0 | 3.8, -0.1 | 7.7 | 23.0 | MATCH 2026 AV33 V 22.6 |  |
| S34 1-3 | slow | fwd | 1343.2, 1127.5 | 6.44, 0.01 | 7.6 | 22.6 | NEAR 2026 EH139 V 22.3; REPORTED GCT0147 V 22.9 | Same as the fast peak: probably 2026 EH139 |
| S34 1-4 | fast | fwd | 667.0, 423.2 | 14.4, 3.64 | 7.5 | 22.0 | nothing known | ARTEFACT: horizontal smear, uneven growth, z at the threshold |
| S34 1-4 | slow | fwd | 1145.5, 1993.6 | 3.56, 0.2 | 10.0 | 22.5 | WEAK 2026 ES136 V 21.9 | REAL AND ALREADY KNOWN: TESS TNO-8 (Han et al. 2026), same object as S7 1-4 slow (335.8, 1813.4). Identified by sessions E and F. My link: chi2 0.4 for 3, r 42.4 au |
| S34 1-4 | slow | fwd | 1666.9, 1962.4 | 3.42, 0.24 | 8.2 | 22.6 | WEAK 2026 EE126 V 23.9; WEAK 2026 EO130 V 23.7; REPORTED GCT0385 V 23.4 | LINKED with S7 1-4 slow (783.8, 1741.8): chi2 0.1 for 3, a 47.0, e 0.05, i 30.9. This is object A5 of the lead's list, confirmed from the ground by session fable-followup (a 47.59, e 0.064, i 30.86) |
| S37 1-4 | fast | fwd | 911.3, 83.5 | 7.62, -1.55 | 36.1 | 20.8 | MATCH (523770) 2014 XO40 V 20.4 |  |
| S37 1-4 | fast | fwd | 1300.8, 1171.2 | 12.47, 3.05 | 20.8 | 21.6 | MATCH (566442) 2018 EZ1 V 21.5 |  |
| S37 1-4 | fast | fwd | 275.5, 258.4 | 17.64, 3.52 | 16.7 | 21.7 | MATCH (585899) 2020 HM98 V 21.6 |  |
| S37 1-4 | fast | fwd | 463.6, 645.0 | 12.6, -0.03 | 8.1 | 21.3 | nothing known | ARTEFACT: two peaks on one row strip, low weight, light and dark blobs in the parts |
| S37 1-4 | fast | fwd | 477.3, 645.8 | 10.53, 0.07 | 7.8 | 21.8 | nothing known | ARTEFACT: two peaks on one row strip, low weight, light and dark blobs in the parts |
| S37 1-4 | fast | fwd | 944.4, 1089.3 | 16.1, -1.33 | 7.5 | 22.3 | CROSS (639) Latona V 13.1 | Crossed by asteroid (639) Latona, V 13.1; z at the threshold: not followed |
| S37 1-4 | slow | fwd | 499.1, 1155.4 | 3.66, -0.19 | 20.3 | 21.6 | MATCH (671087) 2014 FY71 V 21.3 |  |
| S37 1-4 | slow | fwd | 746.0, 1914.8 | 3.14, 0.18 | 15.9 | 22.2 | MATCH (523693) 2014 FT71 V 21.7 |  |
| S37 1-4 | slow | fwd | 684.4, 1513.2 | 4.09, 0.07 | 11.1 | 22.4 | MATCH 2015 BL518 V 22.2 |  |
| S37 1-4 | slow | fwd | 265.2, 1684.8 | 3.85, 0.19 | 10.0 | 22.7 | MATCH 2026 HP17 V 22.3 |  |
| S37 1-4 | slow | fwd | 490.0, 318.8 | 5.11, -0.13 | 9.1 | 22.4 | MATCH (532027) 2013 EH154 V 22.3 |  |
| S37 1-4 | slow | fwd | 1519.2, 1331.5 | 3.99, -0.17 | 8.4 | 21.4 | WEAK 2014 FJ70 V 23.8; WEAK 2014 FC71 V 23.1; WEAK 2026 DW91 V 23.2; WEAK 2026 DB92 V 23.7; WEAK 2026 EA131 V 23.8; WEAK 2026 GG22 V 23.6; WEAK 2026 GN22 V 23.4; WEAK 2026 GP22 V 23.5 | ARTEFACT: star residue, one bin of S/N 14, low weight |
| S37 1-4 | slow | fwd | 938.0, 121.9 | 3.81, 0.34 | 8.7 | 22.5 | MATCH (535994) 2015 BH519 V 22.2 |  |
| S37 1-4 | slow | fwd | 1999.1, 1102.7 | 3.53, -0.14 | 8.6 | 22.2 | MATCH (471288) 2011 GM27 V 21.6 |  |
| S37 1-4 | slow | fwd | 644.6, 798.8 | 3.44, -0.1 | 8.3 | 22.7 | MATCH (472232) 2014 FW71 V 22.3 |  |
| S37 1-4 | slow | fwd | 1840.1, 1796.2 | 2.35, -0.27 | 7.6 | 22.6 | WEAK 2026 DN89 V 23.0; WEAK 2026 JD12 V 22.3 | ARTEFACT: ring-shaped star residue beside a bright star |
| S37 1-4 | slow | rev | 385.9, 1936.7 | -3.65, -0.57 | 8.6 | 20.5 | CROSS (174) Phaedra V 11.9 |  |
| S3 1-1 | fast | fwd | 828.7, 1432.8 | -9.94, 2.08 | 15.4 | 22.0 | REPORTED GCT0088 V 21.5 | REAL AND ALREADY KNOWN: Centaur GCT0088, found blind a second time. It lies in the box written at 12:53 UTC for the S30 1-3 peak; both links give a 24.18, e 0.489, i 29.21 from TESS alone (chi2 0.6 for 3) |
| S3 1-1 | fast | fwd | 1085.3, 811.1 | -6.56, -1.71 | 7.8 | 21.8 | CROSS (387) Aquitania V 11.1 | ARTEFACT: residue, low weight, bright asteroid (387) Aquitania crosses |
| S3 1-1 | fast | rev | 659.7, 550.4 | 15.42, 6.48 | 7.8 | 22.7 | nothing known |  |
| S3 1-1 | slow | fwd | 1763.3, 411.2 | -3.99, -0.03 | 28.0 | 21.3 | MATCH (523736) 2014 QA442 V 20.7 |  |
| S3 1-1 | slow | fwd | 2022.9, 1983.5 | -3.75, 0.23 | 11.7 | 22.3 | REPORTED GCT0028 V 22.7 | CONFIRMED FROM THE GROUND: DECam, 9 nights (2015 to 2020) pass rules written before looking. a 66.21, e 0.469, i 22.7, q 35.2, r 36.7 au. A second AI session measured all 20 images again with its own code and agrees. No match in the lists searched on 24 December 2026. See results/followup/s0003_1_1_2023_1984_ground.md and _review.md |
| S3 1-1 | slow | fwd | 1311.0, 1565.8 | -3.64, -0.25 | 8.2 | 22.7 | REPORTED 2026 GJ131 V 23.1; REPORTED GCT0128 V 23.2 | OPEN, doubtful: one faint DECam source on two nights of Sept 2018 moves as TESS asks (one image passes strictly, looks double), but S30 1-1 shows nothing in the box where all its orbits fall and z near 8 was expected |
| S23 1-1 | fast | fwd | 216.3, 555.6 | 10.81, -2.0 | 7.8 | 21.9 | nothing known | ARTEFACT: star residue, signal only at the two ends |
| S23 1-1 | fast | rev | 487.2, 1555.4 | -11.07, 1.61 | 7.5 | 22.6 | nothing known |  |
| S23 1-1 | slow | fwd | 1694.5, 330.0 | 2.64, -0.01 | 8.1 | 22.5 | nothing known | ARTEFACT: star residue beside a bright pair |
| S21 1-1 | fast | fwd | 51.2, 1509.7 | 8.13, 0.25 | 18.6 | 21.5 | MATCH (523753) 2014 WV508 V 21.4 |  |
| S21 1-1 | fast | fwd | 1140.9, 1163.2 | 6.24, 0.36 | 9.5 | 22.5 | MATCH (666802) 2010 UU110 V 22.2 |  |
| S21 1-1 | fast | fwd | 781.8, 287.3 | 14.79, -6.36 | 8.0 | 22.6 | nothing known | OPEN, weak: z 8.0 at 16.1 px/day, bright patch in the first part; the asteroid warning applies. No follow-up |
| S21 1-1 | slow | fwd | 1018.6, 1198.0 | 3.83, 0.17 | 30.3 | 21.1 | MATCH (315530) 2008 AP129 V 20.8 |  |
| S21 1-1 | slow | fwd | 785.7, 1056.7 | 3.44, 0.12 | 25.9 | 21.5 | MATCH (495603) 2015 AM281 V 21.2 |  |
| S21 1-1 | slow | fwd | 1333.9, 1213.3 | 4.65, -0.06 | 10.7 | 22.4 | nothing known | CONFIRMED FROM THE GROUND: Bok images; ZTF sums. A second AI session finds it on five clean nights (2016 to 2018), two of them in images not tested before. a 39.42, e 0.271, i 22.4, q 28.7, r 30.5 au. No catalogued orbit fits, but others measured it: MPC isolated tracklet C1M26KP of 24 February 2026. See results/followup/s0021_1334_1213_ground.md and _review.md |
| S21 1-1 | slow | fwd | 1141.0, 1163.1 | 6.25, 0.35 | 9.2 | 22.3 | MATCH (666802) 2010 UU110 V 22.2 |  |
| S21 1-1 | slow | fwd | 2033.0, 738.7 | 3.8, -0.45 | 8.0 | 22.4 | MATCH (535230) 2014 YH50 V 22.3 |  |
| S21 1-1 | slow | fwd | 1537.1, 617.1 | 3.88, -0.14 | 7.6 | 22.7 | nothing known | Weak (z 7.6). NOT found in S48 1-2, which holds 90% of its orbits; expected z there about 7 to 8 |
| S4 1-2 | fast | fwd | 252.4, 2003.2 | -14.28, -4.29 | 8.0 | 22.7 | CROSS (20320) Eloypena V 16.8 | OPEN, weak: z 8.0 at 14.9 px/day; the asteroid warning applies and (20320) Eloypena, V 16.8, crosses. No follow-up |
| S4 1-2 | fast | fwd | 708.1, 189.7 | -15.55, -5.12 | 7.6 | 22.7 | nothing known | OPEN, weak: z 7.6 at 16.4 px/day; the asteroid warning applies. No follow-up |
| S4 1-2 | slow | fwd | 505.2, 851.0 | -3.78, 0.02 | 42.0 | 20.6 | MATCH (120348) 2004 TY364 V 20.3 |  |
| S4 1-2 | slow | fwd | 114.2, 1649.1 | -4.2, -0.04 | 13.5 | 22.2 | MATCH (472262) 2014 QN441 V 22.0 |  |
| S4 1-2 | slow | fwd | 344.5, 1457.3 | -3.83, -0.33 | 12.2 | 22.3 | MATCH (437360) 2013 TV158 V 22.1 |  |
| S4 1-2 | slow | fwd | 1526.1, 671.0 | -4.03, 0.05 | 9.7 | 22.5 | MATCH 2017 OG69 V 21.8 |  |
| S48 1-2 | fast | fwd | 1976.8, 1036.2 | 15.42, -1.34 | 10.2 | 20.9 | CROSS (292) Ludovica V 13.9 | ARTEFACT: smear at the CCD edge, low weight, asteroid (292) Ludovica crosses |
| S48 1-2 | fast | fwd | 1267.9, 1875.4 | 6.94, -0.5 | 9.8 | 22.4 | MATCH (636872) 2014 YX49 V 22.1 |  |
| S48 1-2 | slow | fwd | 1792.0, 775.0 | 4.24, -0.47 | 14.7 | 21.8 | MATCH (523774) 2014 XV40 V 21.6 |  |
| S48 1-2 | slow | fwd | 569.6, 2000.1 | 3.61, -0.28 | 12.5 | 22.4 | MATCH (530955) 2011 YN79 V 22.1 |  |
| S48 1-2 | slow | fwd | 614.2, 404.6 | 3.77, -0.43 | 9.8 | 22.5 | MATCH (535230) 2014 YH50 V 22.3 |  |
| S48 1-2 | slow | fwd | 629.7, 1664.7 | 3.86, -0.09 | 8.7 | 22.7 | REPORTED NSC0004 V 22.3; REPORTED GCT0389 V 23.5 | OPEN. Compact, steady. NSC0004 is excluded by its elements. ZTF is too shallow in that season (no test). S21 1-1 holds 86% of its orbits and shows no peak of z 6.5 or more that links, which counts mildly against it. See results/followup/s0048_630_1665_ground.md |
| S36 1-1 | slow | fwd | 1578.3, 530.0 | -3.5, 0.03 | 23.7 | 21.6 | MATCH (673087) 2015 AJ281 V 21.2 |  |
| S36 1-1 | slow | fwd | 1629.4, 275.4 | -3.91, -0.26 | 8.9 | 22.5 | MATCH 2014 FA70 V 21.9 |  |
| S34 1-2 | fast | fwd | 1929.7, 1923.0 | -12.23, -2.15 | 42.3 | 20.7 | MATCH (511130) 2013 WV107 V 20.3 |  |
| S34 1-2 | slow | fwd | 1183.7, 1276.7 | -4.03, 0.21 | 15.5 | 22.1 | MATCH (692479) 2014 WY535 V 21.8 |  |
| S34 1-2 | slow | fwd | 1010.7, 1772.5 | -4.09, 0.2 | 13.2 | 22.4 | MATCH 2026 AW33 V 21.7 |  |
| S34 1-2 | slow | fwd | 710.5, 1761.4 | -3.94, 0.09 | 12.2 | 22.5 | MATCH 2012 UE185 V 22.1 |  |
| S34 1-2 | slow | fwd | 1602.7, 1693.7 | -3.57, -0.03 | 8.6 | 22.7 | MATCH (544977) 2014 WZ535 V 22.5 |  |
| S34 1-2 | slow | fwd | 653.3, 1672.7 | -3.91, 0.33 | 8.5 | 22.9 | NEAR 2026 EN130 V 22.1; WEAK 2026 EJ122 V 23.7; WEAK 2026 EB123 V 24.0; WEAK 2026 EC130 V 24.0; WEAK 2015 DS248 V 23.8; REPORTED GCT0610 V 23.7 | Probably 2026 EN130: 12 px from its predicted place, same speed and direction, 39-day arc |
| S34 1-2 | slow | rev | 1854.1, 1016.0 | 3.05, 0.09 | 7.6 | 22.9 | nothing known |  |
| S34 1-1 | fast | fwd | 1034.2, 968.6 | -5.68, -0.53 | 7.8 | 22.8 | MATCH 2026 AS33 V 22.5 |  |
| S34 1-1 | slow | fwd | 828.9, 1784.1 | -3.87, -0.12 | 10.2 | 22.3 | WEAK 2016 EE391 V 23.5; WEAK 2025 YX24 V 23.3; WEAK 2026 EW138 V 23.7; REPORTED GCT0202 V 23.4; REPORTED GCT0349 V 21.7 | REAL AND ALREADY KNOWN: GCT0349 (Cerati, SkyDex; listed as submitted to the MPC). Links with S7 1-1 slow (1428.3, 1933.5) z 16.7: chi2 1.5 for 3; a 57.7, e 0.354, i 21.95, node 239.7, perihelion 231.7 against 58.6, 0.364, 21.93, 239.5, 230.0 in the list |
| S34 1-1 | slow | rev | 456.4, 626.7 | 2.66, -0.12 | 7.9 | 22.6 | nothing known |  |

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
| S4 1-4 | fast | 452P/Sheppard-Jewitt | 21.6 | 17.2 | 1171, 244 | no |
| S4 1-4 | slow | (309239) 2007 RW10 | 21.6 | 5.4 | 2025, 1456 | no |
| S4 1-4 | slow | (504555) 2008 SO266 | 21.7 | 4.2 | 511, 1812 | 17.2 |
| S4 1-4 | slow | (669235) 2012 TC324 | 22.0 | 4.2 | 254, 704 | 10.3 |
| S4 1-4 | slow | (883538) 2016 SE56 | 22.1 | 4.5 | 1432, 1874 | 8.9 |
| S4 1-4 | slow | (534073) 2014 QL441 | 22.2 | 3.9 | 137, 2026 | 9.8 |
| S4 1-4 | slow | 2014 QC442 | 22.4 | 3.7 | 1662, 24 | no |
| S4 1-3 | fast | (250162) 2002 TY57 | 18.6 | 15.2 | 258, 1301 | no |
| S4 1-3 | fast | (332685) 2009 HH36 | 20.9 | 13.3 | 931, 1156 | 23.5 |
| S4 1-3 | fast | (418993) 2009 MS9 | 21.5 | 11.5 | 968, 1050 | 17.6 |
| S4 1-3 | slow | (47171) Lempo | 19.8 | 4.7 | 1715, 239 | 49.1 |
| S4 1-3 | slow | (55637) Uni | 19.9 | 3.8 | 1048, 184 | 46.7 |
| S4 1-3 | slow | (144897) 2004 UX10 | 20.3 | 3.8 | 1249, 636 | 36.4 |
| S4 1-3 | slow | (523618) 2007 RT15 | 21.9 | 4.6 | 352, 300 | 8.7 |
| S4 1-3 | slow | (26308) 1998 SM165 | 21.9 | 3.7 | 1324, 542 | 11.2 |
| S4 1-3 | slow | (145474) 2005 SA278 | 21.9 | 3.9 | 944, 1399 | 12.6 |
| S4 1-3 | slow | (613490) 2006 RJ103 | 22.2 | 4.9 | 883, 408 | 7.0 |
| S4 1-3 | slow | (525729) 2005 RQ43 | 22.4 | 4.0 | 188, 86 | 7.5 |
| S4 1-3 | slow | (674546) 2015 PF312 | 22.4 | 3.5 | 1564, 1807 | 7.7 |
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
| S30 1-3 | fast | 2020 RC3 | 20.0 | 17.1 | 21, 1512 | no |
| S30 1-3 | fast | C/2014 OG392 (PANSTARRS) | 20.8 | 12.8 | 19, 512 | no |
| S30 1-3 | fast | 450P/LONEOS | 22.1 | 14.6 | 1955, 912 | no |
| S30 1-3 | fast | 2019 TG3 | 22.2 | 10.9 | 1851, 776 | no |
| S30 1-3 | slow | (136199) Eris | 18.6 | 1.7 | 409, 1049 | 53.0 |
| S30 1-3 | slow | (303775) 2005 QU182 | 21.1 | 2.8 | 918, 1112 | 18.5 |
| S30 1-3 | slow | (523735) 2014 QX441 | 21.2 | 3.9 | 1650, 1246 | 14.2 |
| S30 1-3 | slow | (523640) 2010 RO64 | 21.4 | 3.7 | 320, 866 | 12.9 |
| S30 1-3 | slow | (834635) 2010 RN64 | 21.5 | 3.6 | 1043, 1689 | 9.5 |
| S30 1-3 | slow | 2014 TB86 | 22.4 | 4.0 | 169, 518 | no |
| S10 1-4 | fast | (523770) 2014 XO40 | 20.8 | 7.4 | 1584, 1023 | 30.7 |
| S10 1-4 | fast | (748122) 2013 FN28 | 21.5 | 6.4 | 95, 534 | 14.4 |
| S10 1-4 | fast | (558168) 2014 XQ40 | 21.7 | 6.6 | 431, 1447 | 14.2 |
| S10 1-4 | fast | 2015 BE568 | 22.3 | 6.7 | 1776, 1066 | no |
| S10 1-4 | slow | (316179) 2010 EN65 | 21.5 | 5.6 | 2024, 1652 | no |
| S10 1-4 | slow | (471288) 2011 GM27 | 21.7 | 3.4 | 1270, 1128 | 10.8 |
| S10 1-4 | slow | (523693) 2014 FT71 | 21.7 | 3.1 | 12, 1763 | no |
| S10 1-4 | slow | (471150) 2010 FC49 | 21.8 | 4.0 | 1442, 229 | 8.6 |
| S10 1-4 | slow | (523787) 2015 DV224 | 22.0 | 5.5 | 1714, 1041 | 11.3 |
| S10 1-4 | slow | 2026 FM34 | 22.1 | 4.2 | 1481, 1226 | no |
| S10 1-4 | slow | 2015 BL518 | 22.2 | 4.1 | 284, 1424 | 9.8 |
| S10 1-4 | slow | (560552) 2015 GO50 | 22.2 | 3.7 | 1033, 1910 | 7.9 |
| S10 1-4 | slow | (472232) 2014 FW71 | 22.3 | 3.5 | 1, 870 | no |
| S10 1-4 | slow | 2026 EK127 | 22.3 | 4.2 | 1256, 348 | no |
| S10 1-4 | slow | 2026 ER137 | 22.4 | 3.8 | 1279, 1884 | no |
| S10 1-4 | slow | 2026 EK124 | 22.4 | 4.2 | 719, 459 | no |
| S10 1-4 | slow | 2010 EQ65 | 22.4 | 3.7 | 354, 1852 | 8.4 |
| S10 1-4 | slow | (532027) 2013 EH154 | 22.4 | 5.0 | 232, 368 | 7.6 |
| S10 1-4 | slow | 2026 EM122 | 22.4 | 3.8 | 762, 141 | no |
| S10 1-4 | slow | 2026 FL37 | 22.4 | 3.6 | 679, 1148 | no |
| S10 1-4 | slow | 2026 DO69 | 22.5 | 3.5 | 619, 1447 | no |
| S21 1-3 | fast | (136204) 2003 WL7 | 20.9 | 8.2 | 1786, 610 | 16.0 |
| S21 1-3 | fast | (636872) 2014 YX49 | 21.9 | 7.2 | 898, 1900 | 12.2 |
| S21 1-3 | fast | C/2021 C5 (PANSTARRS) | 22.2 | 16.9 | 1596, 1634 | no |
| S21 1-3 | slow | (523757) 2014 WH509 | 21.4 | 3.5 | 674, 1526 | 14.2 |
| S21 1-3 | slow | (523758) 2014 WJ509 | 21.6 | 3.8 | 1252, 911 | 13.6 |
| S21 1-3 | slow | (469421) 2001 XD255 | 21.6 | 3.9 | 1328, 330 | 10.9 |
| S21 1-3 | slow | 2011 BN170 | 22.2 | 4.0 | 914, 583 | 7.7 |
| S21 1-3 | slow | (558224) 2014 YC50 | 22.3 | 3.8 | 1976, 1521 | 8.0 |
| S21 1-3 | slow | (535231) 2014 YJ50 | 22.4 | 4.2 | 1531, 106 | 7.4 |
| S21 1-3 | slow | (688708) 2012 WD37 | 22.4 | 4.1 | 1132, 1749 | 7.0 |
| S29 1-4 | fast | 2013 QQ95 | 20.8 | 5.8 | 384, 1050 | no |
| S29 1-4 | fast | (542889) 2013 MY11 | 22.3 | 5.7 | 1900, 1207 | no |
| S29 1-4 | fast | 2012 RQ22 | 22.4 | 7.8 | 171, 29 | no |
| S29 1-4 | slow | (175113) 2004 PF115 | 20.7 | 3.5 | 732, 1313 | 35.2 |
| S29 1-4 | slow | 2013 QQ95 | 20.8 | 5.8 | 384, 1050 | no |
| S29 1-4 | slow | (523723) 2014 MY69 | 21.9 | 3.6 | 1038, 96 | 6.8 |
| S29 1-4 | slow | (523726) 2014 MJ70 | 22.0 | 3.6 | 1681, 1436 | 6.2 |
| S29 1-4 | slow | (542889) 2013 MY11 | 22.3 | 5.7 | 1900, 1207 | no |
| S29 1-4 | slow | (469333) 2000 PE30 | 22.3 | 3.6 | 1875, 592 | no |
| S29 1-4 | slow | (533704) 2014 MZ69 | 22.4 | 3.4 | 20, 298 | no |
| S29 1-4 | slow | (661333) 2004 PY117 | 22.4 | 4.2 | 21, 1550 | no |
| S29 1-4 | slow | 2025 NG552 | 22.5 | 3.7 | 1414, 818 | no |
| S30 1-4 | fast | (729680) 2011 LZ5 | 18.2 | 17.9 | 1319, 18 | no |
| S30 1-4 | fast | (599879) 2011 AG18 | 21.4 | 18.3 | 1221, 2047 | no |
| S30 1-4 | fast | (606988) 2020 RR5 | 21.6 | 9.8 | 1489, 984 | 15.5 |
| S30 1-4 | fast | 2020 RP11 | 21.6 | 18.2 | 1175, 1678 | 14.8 |
| S30 1-4 | fast | 450P/LONEOS | 22.1 | 14.0 | 49, 917 | no |
| S30 1-4 | fast | 2021 TK223 | 22.4 | 16.3 | 721, 24 | 7.1 |
| S30 1-4 | slow | (305543) 2008 QY40 | 21.1 | 3.8 | 232, 1417 | 22.0 |
| S30 1-4 | slow | (653589) 2014 QW441 | 21.1 | 3.8 | 1626, 1039 | 15.0 |
| S30 1-4 | slow | (523639) 2010 RE64 | 21.4 | 3.0 | 1937, 1200 | 15.7 |
| S30 1-4 | slow | (523617) 2007 PS45 | 21.6 | 3.5 | 631, 1984 | 17.0 |
| S30 1-4 | slow | (469372) 2001 QF298 | 21.7 | 3.5 | 850, 710 | 9.7 |
| S30 1-4 | slow | 2022 QY7 | 22.4 | 4.2 | 1463, 1789 | no |
| S28 1-4 | fast | 2010 LN68 | 20.1 | 10.4 | 1112, 913 | no |
| S28 1-4 | fast | 2026 SE12 | 21.6 | 9.4 | 1220, 2044 | no |
| S28 1-4 | fast | 2020 PG3 | 22.2 | 11.4 | 1928, 270 | no |
| S28 1-4 | slow | 2010 PU75 | 21.5 | 3.7 | 89, 378 | 11.8 |
| S28 1-4 | slow | (523674) 2013 MA12 | 21.8 | 3.5 | 470, 650 | 7.2 |
| S28 1-4 | slow | 2025 NA550 | 22.2 | 3.6 | 640, 1035 | no |
| S28 1-4 | slow | 2025 OT342 | 22.3 | 3.2 | 182, 209 | no |
| S28 1-4 | slow | 2025 NQ190 | 22.4 | 3.5 | 588, 405 | no |
| S36 1-4 | fast | (543377) 2014 BF70 | 20.9 | 8.8 | 625, 581 | 29.0 |
| S36 1-4 | fast | (523740) 2014 TV85 | 21.1 | 9.0 | 1853, 1291 | 23.4 |
| S36 1-4 | fast | C/2013 X1 (PANSTARRS) | 21.7 | 13.3 | 30, 1339 | no |
| S36 1-4 | fast | (523754) 2014 WX508 | 22.3 | 9.7 | 1369, 1170 | no |
| S36 1-4 | fast | (559177) 2015 BF518 | 22.3 | 7.5 | 138, 953 | 9.4 |
| S36 1-4 | slow | (523771) 2014 XP40 | 21.6 | 4.7 | 299, 1041 | 15.4 |
| S36 1-4 | slow | (559181) 2015 BX518 | 21.7 | 3.6 | 260, 1838 | 16.2 |
| S36 1-4 | slow | (470523) 2008 CS190 | 22.0 | 4.3 | 2016, 16 | no |
| S36 1-4 | slow | (535992) 2015 BF519 | 22.1 | 5.2 | 1554, 2024 | 9.7 |
| S36 1-4 | slow | 2014 XW40 | 22.1 | 3.9 | 1828, 1721 | 9.0 |
| S36 1-4 | slow | (523755) 2014 WZ508 | 22.3 | 5.2 | 540, 353 | 7.9 |
| S36 1-4 | slow | 2026 FY35 | 22.3 | 3.0 | 563, 1078 | no |
| S36 1-4 | slow | (535169) 2014 XX40 | 22.4 | 4.4 | 9, 404 | no |
| S36 1-4 | slow | (535993) 2015 BG519 | 22.5 | 3.8 | 831, 1707 | 7.7 |
| S36 1-4 | slow | 2026 EC122 | 22.5 | 3.5 | 789, 624 | no |
| S34 1-3 | fast | C/2006 S3 (LONEOS) | 21.9 | 11.4 | 25, 1544 | no |
| S34 1-3 | fast | 2026 EH139 | 22.3 | 6.5 | 1349, 1127 | no |
| S34 1-3 | fast | 2021 CP5 | 22.5 | 10.5 | 570, 245 | 8.1 |
| S34 1-3 | slow | 2026 ES136 | 21.7 | 3.8 | 1606, 1602 | 12.7 |
| S34 1-3 | slow | 2026 GZ20 | 21.7 | 5.0 | 1264, 614 | no |
| S34 1-3 | slow | (672947) 2014 YD50 | 21.9 | 4.1 | 1413, 860 | 10.9 |
| S34 1-3 | slow | 2026 GV23 | 21.9 | 3.4 | 731, 854 | no |
| S34 1-3 | slow | (670857) 2014 BD70 | 22.0 | 3.3 | 1088, 1508 | 12.3 |
| S34 1-3 | slow | 2026 GV20 | 22.1 | 4.0 | 1714, 943 | no |
| S34 1-3 | slow | 2026 EK137 | 22.1 | 3.0 | 799, 52 | no |
| S34 1-3 | slow | 2026 GZ23 | 22.3 | 3.1 | 1261, 784 | no |
| S34 1-3 | slow | 2026 EK133 | 22.4 | 3.8 | 669, 1061 | no |
| S34 1-3 | slow | 2015 BG568 | 22.4 | 4.0 | 327, 1914 | 7.5 |
| S34 1-4 | slow | (208996) Achlys | 20.2 | 3.4 | 20, 971 | 17.5 |
| S34 1-4 | slow | 2021 CK46 | 22.0 | 3.8 | 2044, 31 | no |
| S37 1-4 | fast | (523770) 2014 XO40 | 20.4 | 7.8 | 910, 82 | 36.1 |
| S37 1-4 | fast | (566442) 2018 EZ1 | 21.5 | 12.8 | 1298, 1168 | 20.8 |
| S37 1-4 | fast | (585899) 2020 HM98 | 21.6 | 18.0 | 274, 257 | 16.7 |
| S37 1-4 | fast | 2015 BE568 | 22.5 | 6.5 | 1341, 379 | no |
| S37 1-4 | slow | (671087) 2014 FY71 | 21.3 | 3.7 | 498, 1154 | 20.3 |
| S37 1-4 | slow | (523693) 2014 FT71 | 21.7 | 3.1 | 746, 1914 | 15.9 |
| S37 1-4 | slow | (471288) 2011 GM27 | 21.7 | 3.5 | 1998, 1102 | 8.6 |
| S37 1-4 | slow | 2026 FM34 | 22.1 | 4.2 | 1880, 1483 | no |
| S37 1-4 | slow | 2026 HP17 | 22.1 | 3.9 | 266, 1684 | 10.0 |
| S37 1-4 | slow | (523787) 2015 DV224 | 22.2 | 5.6 | 2001, 547 | no |
| S37 1-4 | slow | 2015 BL518 | 22.2 | 4.1 | 684, 1512 | 11.1 |
| S37 1-4 | slow | (535994) 2015 BH519 | 22.2 | 3.8 | 937, 122 | 8.7 |
| S37 1-4 | slow | (560552) 2015 GO50 | 22.3 | 3.8 | 1599, 1931 | 7.1 |
| S37 1-4 | slow | (472232) 2014 FW71 | 22.3 | 3.5 | 644, 798 | 8.3 |
| S37 1-4 | slow | (532027) 2013 EH154 | 22.4 | 5.1 | 490, 318 | 9.1 |
| S37 1-4 | slow | 2026 FL37 | 22.4 | 3.7 | 1106, 1201 | no |
| S37 1-4 | slow | 2026 ER137 | 22.4 | 3.9 | 1745, 1959 | no |
| S37 1-4 | slow | 2026 DO69 | 22.5 | 3.6 | 1276, 1392 | no |
| S3 1-1 | fast | 2018 OO | 21.3 | 10.1 | 391, 829 | no |
| S3 1-1 | slow | (523736) 2014 QA442 | 20.7 | 4.0 | 1763, 413 | 28.0 |
| S3 1-1 | slow | 2014 XY40 | 22.3 | 2.8 | 2023, 792 | 6.7 |
| S23 1-1 | fast | (388945) 2008 TZ3 | 18.5 | 12.7 | 1327, 698 | no |
| S23 1-1 | fast | (433873) 2015 BQ311 | 21.6 | 14.7 | 2018, 618 | no |
| S23 1-1 | fast | 2023 JX34 | 22.4 | 10.7 | 1326, 1488 | 7.4 |
| S23 1-1 | slow | 2026 FZ36 | 21.4 | 5.1 | 1409, 1134 | no |
| S23 1-1 | slow | 2014 HO211 | 22.2 | 4.1 | 188, 717 | 6.3 |
| S21 1-1 | fast | (523753) 2014 WV508 | 21.3 | 8.3 | 82, 1512 | 18.6 |
| S21 1-1 | fast | (666802) 2010 UU110 | 22.2 | 6.2 | 1141, 1164 | 9.5 |
| S21 1-1 | fast | C/2023 U1 (Fuls) | 22.4 | 15.8 | 1985, 463 | no |
| S21 1-1 | slow | (315530) 2008 AP129 | 20.8 | 3.8 | 1019, 1199 | 30.3 |
| S21 1-1 | slow | (495603) 2015 AM281 | 21.2 | 3.4 | 786, 1057 | 25.9 |
| S21 1-1 | slow | (666802) 2010 UU110 | 22.2 | 6.2 | 1141, 1164 | 9.2 |
| S21 1-1 | slow | (535230) 2014 YH50 | 22.3 | 3.8 | 2014, 741 | 8.0 |
| S4 1-2 | fast | 2005 WF56 | 19.5 | 15.7 | 2046, 2043 | no |
| S4 1-2 | slow | (120348) 2004 TY364 | 20.3 | 3.8 | 504, 852 | 42.0 |
| S4 1-2 | slow | 2017 OG69 | 21.8 | 4.0 | 1525, 672 | 9.7 |
| S4 1-2 | slow | (472262) 2014 QN441 | 22.0 | 4.2 | 114, 1650 | 13.5 |
| S4 1-2 | slow | (437360) 2013 TV158 | 22.1 | 3.8 | 344, 1458 | 12.2 |
| S48 1-2 | fast | 2022 AS1 | 20.1 | 7.8 | 1409, 1521 | no |
| S48 1-2 | fast | (636872) 2014 YX49 | 22.1 | 7.0 | 1267, 1877 | 9.8 |
| S48 1-2 | slow | (523774) 2014 XV40 | 21.6 | 4.3 | 1791, 776 | 14.7 |
| S48 1-2 | slow | (530955) 2011 YN79 | 22.1 | 3.6 | 569, 2001 | 12.5 |
| S48 1-2 | slow | (535230) 2014 YH50 | 22.3 | 3.8 | 614, 406 | 9.8 |
| S36 1-1 | fast | 2011 GN27 | 20.9 | 10.4 | 616, 1027 | no |
| S36 1-1 | slow | (673087) 2015 AJ281 | 21.2 | 3.5 | 1579, 531 | 23.7 |
| S36 1-1 | slow | 2024 GF30 | 21.8 | 4.2 | 1281, 917 | no |
| S36 1-1 | slow | 2014 FA70 | 21.8 | 3.9 | 1630, 277 | 8.9 |
| S36 1-1 | slow | 2026 FA36 | 22.4 | 3.6 | 1034, 1891 | 7.0 |
| S34 1-2 | fast | (511130) 2013 WV107 | 20.3 | 12.5 | 1911, 1922 | 42.3 |
| S34 1-2 | slow | 2026 AW33 | 21.7 | 4.1 | 1010, 1773 | 13.2 |
| S34 1-2 | slow | (692479) 2014 WY535 | 21.8 | 4.0 | 1184, 1278 | 15.5 |
| S34 1-2 | slow | 2026 EK122 | 22.1 | 4.1 | 987, 425 | 6.1 |
| S34 1-2 | slow | 2026 EN130 | 22.1 | 3.9 | 645, 1665 | no |
| S34 1-2 | slow | 2012 UE185 | 22.1 | 3.9 | 710, 1762 | 12.2 |
| S34 1-2 | slow | 2026 EC176 | 22.2 | 5.5 | 192, 949 | no |
