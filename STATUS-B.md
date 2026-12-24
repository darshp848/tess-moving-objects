# STATUS, survey worker B (24 Dec 2026)

Updated 14:10 UTC. Go-ahead read at 10:19. Known-object check passed, part B is running first to last.

**For the lead, 11:40 UTC: Sector 2 camera 1 CCD 3, x 1545.5, y 1356.0, vx 15.60, vy -0.77, delta 6.38, z 28.7.** Matches no known object so far, shows the parallax of TESS's orbit, and **a ZTF stack of the same weeks shows an extended source with the same motion, like a comet with a tail** (picture: `results/part-b/s0002_1_3_x1545_ztf.png`). Linked candidate, taken over by the lead. Details and open checks: `results/part-b/s0002_1_3_peak_x1545.md`.

**S17 1-3 slow, x 955.9, y 1606.6, z 8.6, V about 22.2 (handed to `fable-followup`, 12:20 UTC).** ZTF test with a rule written beforehand passed (S/N 7.3). ZTF images outside the first window then show it at the predicted places: S/N 8.9, against at most 4.2 at 300 shifted places. 23.5 au from the Sun, i about 39 deg, a about 32 au. No match in the MPC file or at JPL. **Worker D: please check your list of recent reports.** Record: `results/followup/s0017_1_3_955_1606.md`.

**S17 1-4 fast, x 1315.5, y 548.4, vx -16.52, vy -0.21, z 8.7, V about 22.2 (12:55 UTC, offered to `fable-followup`).** ZTF S/N 17.6 at 3" from the TESS place. Images 13 to 25 and 25 to 45 days away, not used in the fit, give 9.3 (shifted places at most 6.0) and 6.5 (at most 3.4). About 5.1 au from the Sun, i 7.5 deg, e about 0.8 to 0.9. The orbit holds for 85 days. In images 46 to 68 days earlier the object is not seen, fainter than expected, so the exact elements are not settled. No match at MPC or JPL. **Worker D: please check your list of recent reports.** Record: `results/followup/s0017_1_4_1315_548.md`.

**S28 1-3 fast, two clean peaks with no known object (13:20 UTC; for F, G and K):**
- **x 1479.7, y 1957.5, vx 8.52, vy 2.61, z 14.9, V about 22.1**, RA 333.0246, Dec -29.4734 (August 2020).
- **x 194.3, y 1343.6, vx 17.85, vy 0.36, z 12.2, V about 21.9**, RA 338.8377, Dec -23.2746.
No ZTF image exists for the first and one for the second. The Legacy Surveys DR10 list and CADC have no optical image near the date for the first. A second TESS sector is the way: orbit clouds are saved, see `results/followup/s0028_1_3_orbits.json`.

- S2 1-3 slow, x 1622.7, z 8.0: not seen in ZTF, where 21 of 24 injected sources of r 22.2 are. Probably chance.
- S9 1-3 fast, x 1667.5, y 1818.4, z 8.4: clean picture. ZTF test pending with a longer image list.
- Commit in use: `35ee0c5` up to S9 1-3, `0af6b87` from the next field on (only the slow-range segment test changed).
- Check on S19 1-2 at commit `35ee0c5`: Bienor z 47.4, 2006 UX184 (V 22.0) z 9.9, unexplained peak x 848, y 803 z 9.1. No reversed peak at 7.5. Counts at 6.5, forward and reversed: 55 and 34 (6 to 18 px/day), 13 and 10 (1 to 6 px/day).
- Driver: `tools/b/run_part.py`. Claims in `CLAIMS-B.csv`, results in `results/part-b/`.
- Side work: ground-archive lookup and ZTF stack for TESS peaks in `tools/b/` (tests in its README). ZTF did not decide the S19 1-1 peak, see `results/part-b/gate_peak_ztf.md`.
- Hosts: astroarchive.noirlab.edu resets connections, IRSA metadata search and Data Lab TAP time out. Other open routes are used.

## Results so far
10 fields done. Counts are forward:reversed at z 6.5 / 7 / 7.5. Depth is the S/N of V = 20.5 injections in five speed bins, slow to fast.

| Field | 6 to 18 px/day | Depth | 1 to 6 px/day | Depth |
|---|---|---|---|---|
| s0002_1_3 | 44:21 / 15:3 / 7:1 | 29 33 38 40 43 | 6:1 / 3:1 / 3:1 | 15 20 29 35 42 |
| s0003_1_4 | 17:5 / 4:2 / 2:1 | 26 29 32 35 37 | 6:0 / 5:0 / 4:0 | 14 20 24 30 33 |
| s0008_1_3 | 31:18 / 7:1 / 1:0 | 26 29 32 35 38 | 6:1 / 4:0 / 3:0 | 14 19 27 33 34 |
| s0008_1_4 | 40:17 / 9:3 / 5:1 | 25 27 31 35 36 | 12:2 / 7:0 / 6:0 | 10 16 22 27 30 |
| s0009_1_3 | 40:19 / 10:2 / 5:1 | 28 30 34 37 40 | 10:0 / 5:0 / 3:0 | 17 23 30 36 41 |
| s0017_1_3 | 32:13 / 4:0 / 1:0 | 20 23 26 29 31 | 5:2 / 4:0 / 2:0 | 8 11 16 21 26 |
| s0017_1_4 | 19:15 / 3:1 / 2:0 | 20 22 25 28 30 | 3:0 / 2:0 / 1:0 | 9 11 16 22 27 |
| s0021_1_4 | 32:18 / 6:3 / 2:0 | 27 29 32 35 37 | 4:2 / 2:0 / 2:0 | 13 18 24 29 32 |
| s0023_1_3 | 43:44 / 5:2 / 1:0 | 27 28 32 35 37 | 4:5 / 1:0 / 1:0 | 12 17 24 28 34 |
| s0028_1_3 | 35:15 / 11:1 / 3:0 | 24 28 32 36 38 | 1:2 / 1:0 / 1:0 | 10 15 21 26 32 |

Totals, forward:reversed. 6 to 18 px/day: 333:185 at 6.5, 74:18 at 7, 29:4 at 7.5, 20:3 at 8. 1 to 6 px/day: 57:15 at 6.5, 34:1 at 7, 26:1 at 7.5, 23:1 at 8.

### Results so far
11 fields done. Counts are forward:reversed at z 6.5 / 7 / 7.5. Depth is the S/N of V = 20.5 injections in five speed bins, slow to fast.

| Field | 6 to 18 px/day | Depth | 1 to 6 px/day | Depth |
|---|---|---|---|---|
| s0002_1_3 | 44:21 / 15:3 / 7:1 | 29 33 38 40 43 | 6:1 / 3:1 / 3:1 | 15 20 29 35 42 |
| s0003_1_4 | 17:5 / 4:2 / 2:1 | 26 29 32 35 37 | 6:0 / 5:0 / 4:0 | 14 20 24 30 33 |
| s0008_1_3 | 31:18 / 7:1 / 1:0 | 26 29 32 35 38 | 6:1 / 4:0 / 3:0 | 14 19 27 33 34 |
| s0008_1_4 | 40:17 / 9:3 / 5:1 | 25 27 31 35 36 | 12:2 / 7:0 / 6:0 | 10 16 22 27 30 |
| s0009_1_3 | 40:19 / 10:2 / 5:1 | 28 30 34 37 40 | 10:0 / 5:0 / 3:0 | 17 23 30 36 41 |
| s0017_1_3 | 32:13 / 4:0 / 1:0 | 20 23 26 29 31 | 5:2 / 4:0 / 2:0 | 8 11 16 21 26 |
| s0017_1_4 | 19:15 / 3:1 / 2:0 | 20 22 25 28 30 | 3:0 / 2:0 / 1:0 | 9 11 16 22 27 |
| s0021_1_4 | 32:18 / 6:3 / 2:0 | 27 29 32 35 37 | 4:2 / 2:0 / 2:0 | 13 18 24 29 32 |
| s0023_1_3 | 43:44 / 5:2 / 1:0 | 27 28 32 35 37 | 4:5 / 1:0 / 1:0 | 12 17 24 28 34 |
| s0028_1_3 | 35:15 / 11:1 / 3:0 | 24 28 32 36 38 | 1:2 / 1:0 / 1:0 | 10 15 21 26 32 |
| s0035_1_4 | 43:11 / 9:0 / 3:0 | 27 30 34 37 40 | 7:2 / 7:0 / 6:0 | 12 20 26 33 36 |

Totals, forward:reversed. 6 to 18 px/day: 376:196 at 6.5, 83:18 at 7, 32:4 at 7.5, 23:3 at 8. 1 to 6 px/day: 64:17 at 6.5, 41:1 at 7, 32:1 at 7.5, 27:1 at 8.

### Results so far
12 fields done. Counts are forward:reversed at z 6.5 / 7 / 7.5. Depth is the S/N of V = 20.5 injections in five speed bins, slow to fast.

| Field | 6 to 18 px/day | Depth | 1 to 6 px/day | Depth |
|---|---|---|---|---|
| s0002_1_3 | 44:21 / 15:3 / 7:1 | 29 33 38 40 43 | 6:1 / 3:1 / 3:1 | 15 20 29 35 42 |
| s0003_1_4 | 17:5 / 4:2 / 2:1 | 26 29 32 35 37 | 6:0 / 5:0 / 4:0 | 14 20 24 30 33 |
| s0008_1_3 | 31:18 / 7:1 / 1:0 | 26 29 32 35 38 | 6:1 / 4:0 / 3:0 | 14 19 27 33 34 |
| s0008_1_4 | 40:17 / 9:3 / 5:1 | 25 27 31 35 36 | 12:2 / 7:0 / 6:0 | 10 16 22 27 30 |
| s0009_1_3 | 40:19 / 10:2 / 5:1 | 28 30 34 37 40 | 10:0 / 5:0 / 3:0 | 17 23 30 36 41 |
| s0017_1_3 | 32:13 / 4:0 / 1:0 | 20 23 26 29 31 | 5:2 / 4:0 / 2:0 | 8 11 16 21 26 |
| s0017_1_4 | 19:15 / 3:1 / 2:0 | 20 22 25 28 30 | 3:0 / 2:0 / 1:0 | 9 11 16 22 27 |
| s0021_1_4 | 32:18 / 6:3 / 2:0 | 27 29 32 35 37 | 4:2 / 2:0 / 2:0 | 13 18 24 29 32 |
| s0023_1_3 | 43:44 / 5:2 / 1:0 | 27 28 32 35 37 | 4:5 / 1:0 / 1:0 | 12 17 24 28 34 |
| s0028_1_3 | 35:15 / 11:1 / 3:0 | 24 28 32 36 38 | 1:2 / 1:0 / 1:0 | 10 15 21 26 32 |
| s0031_1_4 | 23:9 / 7:1 / 0:0 | 24 28 31 34 37 | 4:0 / 4:0 / 2:0 | 13 17 24 33 36 |
| s0035_1_4 | 43:11 / 9:0 / 3:0 | 27 30 34 37 40 | 7:2 / 7:0 / 6:0 | 12 20 26 33 36 |

Totals, forward:reversed. 6 to 18 px/day: 399:205 at 6.5, 90:19 at 7, 32:4 at 7.5, 23:3 at 8. 1 to 6 px/day: 68:17 at 6.5, 45:1 at 7, 34:1 at 7.5, 29:1 at 8.

### Results so far
13 fields done. Counts are forward:reversed at z 6.5 / 7 / 7.5. Depth is the S/N of V = 20.5 injections in five speed bins, slow to fast.

| Field | 6 to 18 px/day | Depth | 1 to 6 px/day | Depth |
|---|---|---|---|---|
| s0002_1_3 | 44:21 / 15:3 / 7:1 | 29 33 38 40 43 | 6:1 / 3:1 / 3:1 | 15 20 29 35 42 |
| s0003_1_4 | 17:5 / 4:2 / 2:1 | 26 29 32 35 37 | 6:0 / 5:0 / 4:0 | 14 20 24 30 33 |
| s0008_1_3 | 31:18 / 7:1 / 1:0 | 26 29 32 35 38 | 6:1 / 4:0 / 3:0 | 14 19 27 33 34 |
| s0008_1_4 | 40:17 / 9:3 / 5:1 | 25 27 31 35 36 | 12:2 / 7:0 / 6:0 | 10 16 22 27 30 |
| s0009_1_3 | 40:19 / 10:2 / 5:1 | 28 30 34 37 40 | 10:0 / 5:0 / 3:0 | 17 23 30 36 41 |
| s0017_1_3 | 32:13 / 4:0 / 1:0 | 20 23 26 29 31 | 5:2 / 4:0 / 2:0 | 8 11 16 21 26 |
| s0017_1_4 | 19:15 / 3:1 / 2:0 | 20 22 25 28 30 | 3:0 / 2:0 / 1:0 | 9 11 16 22 27 |
| s0021_1_4 | 32:18 / 6:3 / 2:0 | 27 29 32 35 37 | 4:2 / 2:0 / 2:0 | 13 18 24 29 32 |
| s0023_1_3 | 43:44 / 5:2 / 1:0 | 27 28 32 35 37 | 4:5 / 1:0 / 1:0 | 12 17 24 28 34 |
| s0028_1_3 | 35:15 / 11:1 / 3:0 | 24 28 32 36 38 | 1:2 / 1:0 / 1:0 | 10 15 21 26 32 |
| s0031_1_4 | 23:9 / 7:1 / 0:0 | 24 28 31 34 37 | 4:0 / 4:0 / 2:0 | 13 17 24 33 36 |
| s0035_1_4 | 43:11 / 9:0 / 3:0 | 27 30 34 37 40 | 7:2 / 7:0 / 6:0 | 12 20 26 33 36 |
| s0036_1_3 | 28:13 / 4:1 / 1:0 | 30 31 35 39 41 | 7:0 / 3:0 / 3:0 | 14 23 29 37 41 |

Totals, forward:reversed. 6 to 18 px/day: 427:218 at 6.5, 94:20 at 7, 33:4 at 7.5, 24:3 at 8. 1 to 6 px/day: 75:17 at 6.5, 48:1 at 7, 37:1 at 7.5, 32:1 at 8.

### Peaks at z 7.5 or more, after cuts
| Field | Range | Direction | z | x | y | vx | vy | delta | V | RA, Dec mid-sector | Known-object check | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| s0002_1_3 | fast | fwd | 25.8 | 171.4 | 420.4 | 15.97 | -7.18 | 6.8 | 21.0 | 358.0746 -9.7860 | MATCH (606653) 2018 RR2 V 20.8 |  |
| s0002_1_3 | fast | fwd | 28.7 | 1545.5 | 1356.0 | 15.60 | -0.77 | 6.4 | 21.3 | 353.2637 -17.7512 | nothing known | **strong, no known object**, see s0002_1_3_peak_x1545.md |
| s0002_1_3 | fast | fwd | 11.6 | 1826.3 | 156.5 | 16.82 | -0.67 | 7.1 | 21.6 | 348.7933 -12.2139 | NEAR P/2012 B1 (PANSTARRS) V 22.3 |  |
| s0002_1_3 | fast | fwd | 11.0 | 1475.3 | 531.9 | 14.54 | -1.64 | 7.3 | 21.9 | 351.5696 -13.3108 | MATCH 2018 PR175 V 21.7 |  |
| s0002_1_3 | fast | fwd | 13.9 | 1410.3 | 377.8 | 9.32 | 0.88 | 11.7 | 22.0 | 351.5446 -12.3812 | MATCH (606988) 2020 RR5 V 21.8 |  |
| s0002_1_3 | fast | fwd | 13.0 | 1067.7 | 126.5 | 11.55 | 1.30 | 9.9 | 22.1 | 352.7474 -10.3575 | MATCH 2019 TG3 V 21.9 |  |
| s0002_1_3 | fast | fwd | 7.8 | 1523.3 | 1264.9 | 8.02 | -1.80 | 23.4 | 22.9 | 353.1504 -17.2187 | MATCH 2012 RQ22 V 22.1 |  |
| s0002_1_3 | fast | rev | 8.1 | 914.3 | 1689.5 | -5.59 | 0.34 | 36.7 | 21.4 | 357.6234 -17.9240 | CROSS (237) Coelestina V 12.9 | reversed; asteroid (237), V 12.9, crosses |
| s0002_1_3 | slow | fwd | 15.9 | 717.6 | 1952.9 | 3.68 | 0.12 | 38.3 | 22.2 | 359.4142 -18.7816 | MATCH (686073) 2010 PT66 V 21.7 |  |
| s0002_1_3 | slow | fwd | 8.3 | 1365.9 | 492.3 | 3.71 | 0.33 | 35.7 | 22.6 | 352.0613 -12.8562 | MATCH 2011 OB60 V 22.6; WEAK 2025 MW348 V 22.0; WEAK 2025 NC552 V 24.0 |  |
| s0002_1_3 | slow | fwd | 8.0 | 1622.7 | 1511.5 | 6.36 | 0.27 | 23.0 | 22.7 | 353.2393 -18.7600 | nothing known | not seen in ZTF, where 21 of 24 injected r 22.2 sources are: results/followup/s0002_1_3_1622_1511.md |
| s0002_1_3 | slow | rev | 8.8 | 508.3 | 1752.4 | -4.82 | -0.36 | 42.7 | 19.8 | 359.9593 -17.2165 | CROSS (481) Emita V 12.2 | reversed; asteroid (481), V 12.2, crosses |
| s0003_1_4 | fast | fwd | 32.9 | 580.4 | 1806.8 | 12.24 | 2.12 | 8.9 | 19.6 | 12.9032 -12.1371 | MATCH C/2012 LP26 (Palomar) V 20.4 |  |
| s0003_1_4 | fast | fwd | 7.9 | 106.6 | 1261.7 | 17.77 | 4.82 | 5.7 | 22.3 | 14.2381 -8.1137 | CROSS (55015) 2001 QQ31 V 16.8 | artefact: single bins of S/N 5 to 12 where asteroid (55015), V 16.8, crosses; off the CCD for the first part |
| s0003_1_4 | fast | rev | 8.0 | 203.6 | 6.7 | -10.28 | 2.74 | 10.2 | 21.0 | 10.9600 -1.8007 | CROSS (1472) Muonio V 13.5 |  |
| s0003_1_4 | slow | fwd | 23.3 | 347.8 | 1657.9 | 3.80 | -0.36 | 42.5 | 21.5 | 13.8370 -10.8007 | MATCH (305543) 2008 QY40 V 21.1; CROSS (39314) Moritakumi V 16.0 |  |
| s0003_1_4 | slow | fwd | 15.5 | 643.6 | 1891.7 | 3.54 | 0.09 | 36.4 | 21.9 | 12.7515 -12.7397 | MATCH (523617) 2007 PS45 V 21.6; WEAK 2022 QU62 V 23.3; WEAK 2025 VL39 V 23.6 |  |
| s0003_1_4 | slow | fwd | 12.3 | 1598.9 | 788.8 | 3.81 | 0.25 | 35.6 | 21.9 | 5.2637 -8.9350 | MATCH (653589) 2014 QW441 V 21.1; WEAK 2000 QK226 V 23.6 |  |
| s0003_1_4 | slow | fwd | 12.1 | 1759.5 | 1229.5 | 2.95 | -0.12 | 50.1 | 21.9 | 5.3026 -11.6031 | MATCH (523639) 2010 RE64 V 21.5; WEAK 2025 VH39 V 23.6; WEAK 2006 QV180 V 23.1 |  |
| s0008_1_3 | fast | fwd | 23.3 | 816.6 | 1215.3 | 8.84 | 0.32 | 14.6 | 21.5 | 151.0779 -1.7385 | MATCH (523740) 2014 TV85 V 21.0 |  |
| s0008_1_3 | slow | fwd | 56.5 | 1243.1 | 1501.2 | 3.31 | 0.20 | 41.1 | 20.6 | 148.2456 -2.4961 | MATCH (55565) Aya V 20.0; WEAK 2015 DD249 V 23.3; WEAK 2016 EE391 V 23.7 |  |
| s0008_1_3 | slow | fwd | 14.3 | 869.5 | 1239.8 | 3.20 | 0.11 | 43.7 | 22.0 | 150.7502 -1.7718 | MATCH (523681) 2014 BV64 V 21.5; WEAK 2017 BO239 V 23.4; WEAK 2026 EO123 V 22.8 |  |
| s0008_1_3 | slow | fwd | 8.8 | 285.2 | 227.4 | 3.63 | 0.18 | 47.0 | 22.3 | 155.5052 +2.4930 | MATCH (535027) 2014 WY509 V 22.3; WEAK 2015 DK249 V 23.8; WEAK 2016 EW397 V 23.1 |  |
| s0008_1_4 | fast | fwd | 14.4 | 1313.3 | 704.8 | 15.05 | 6.43 | 9.3 | 21.8 | 137.5066 +6.0270 | MATCH (523798) 2017 CX33 V 21.5 |  |
| s0008_1_4 | fast | fwd | 8.1 | 1531.8 | 1059.8 | 16.90 | 0.33 | 10.6 | 22.1 | 135.6442 +4.5287 | nothing known | doubtful: stretched along the rows |
| s0008_1_4 | fast | fwd | 8.0 | 424.4 | 186.5 | 11.97 | -1.79 | 18.1 | 21.8 | 143.3212 +7.1529 | nothing known | artefact: dark and bright pairs beside bright stars; asteroid (236) near |
| s0008_1_4 | fast | fwd | 7.7 | 1084.8 | 247.3 | 16.41 | 7.52 | 5.2 | 22.4 | 139.6249 +8.0113 | nothing known | artefact: streak along the detector rows |
| s0008_1_4 | fast | fwd | 7.5 | 1018.3 | 1165.8 | 12.12 | 1.83 | 17.3 | 22.7 | 138.1989 +3.0412 | nothing known | fairly clean, at the threshold. Not seen in 60 ZTF images (S/N 5.0, empty regions 5.1), where injected r 22.2 sources reach 12 or more |
| s0008_1_4 | fast | rev | 9.6 | 418.4 | 183.1 | -9.16 | 1.37 | 23.3 | 20.0 | 143.3598 +7.1598 | CROSS (236) Honoria V 12.7 | reversed; asteroid (236), V 12.7, crosses |
| s0008_1_4 | slow | fwd | 18.1 | 186.7 | 67.3 | 3.28 | 0.01 | 62.0 | 21.6 | 144.8357 +7.3299 | MATCH (543354) 2014 AN55 V 21.0; WEAK 2026 DU90 V 22.8; WEAK 2026 EX130 V 22.8 |  |
| s0008_1_4 | slow | fwd | 14.0 | 787.1 | 1639.6 | 4.17 | 0.15 | 39.4 | 22.1 | 138.5351 +0.0252 | MATCH (523767) 2014 WH510 V 21.7; WEAK 2026 AV33 V 22.5; WEAK 2026 ES125 V 22.4 |  |
| s0008_1_4 | slow | fwd | 10.6 | 599.7 | 1661.5 | 3.41 | 0.03 | 44.1 | 22.5 | 139.5227 -0.4527 | MATCH (523763) 2014 WZ509 V 21.9; WEAK 2026 AV33 V 22.5; WEAK 2026 ES125 V 22.4 |  |
| s0008_1_4 | slow | fwd | 9.1 | 1114.1 | 920.9 | 3.72 | -0.22 | 36.5 | 22.3 | 138.1579 +4.5310 | MATCH (535021) 2014 WL509 V 22.0; WEAK 2016 EL398 V 24.0; WEAK 2016 EP398 V 24.0 |  |
| s0008_1_4 | slow | fwd | 8.8 | 1146.7 | 77.7 | 4.96 | 0.01 | 33.2 | 22.2 | 139.6191 +8.9799 | MATCH (666226) 2010 AV153 V 21.9; WEAK 2026 GV132 V 23.2; WEAK 2015 DL249 V 24.0 |  |
| s0008_1_4 | slow | fwd | 7.6 | 58.4 | 10.0 | 3.94 | 0.30 | 50.7 | 22.4 | 145.6377 +7.3857 | MATCH (646188) 2008 AQ118 V 21.9; WEAK 2025 YC25 V 22.8; WEAK 2025 YT27 V 23.1 |  |
| s0009_1_3 | fast | fwd | 9.1 | 767.2 | 1800.8 | 11.11 | -2.44 | 16.4 | 21.1 | 173.7640 -14.8562 | nothing known | artefact: smeared, S/N comes from the last two days |
| s0009_1_3 | fast | fwd | 8.4 | 1667.5 | 1818.4 | 9.14 | 2.18 | 15.0 | 22.8 | 168.7645 -12.9430 | nothing known | clean point source, steady growth. Follow-up: results/followup/s0009_1_3_1667_1818.md |
| s0009_1_3 | fast | fwd | 8.0 | 713.6 | 1812.1 | 13.02 | -2.87 | 15.8 | 21.0 | 174.0314 -15.0310 | nothing known | artefact: smeared, jumps late in the sector |
| s0009_1_3 | fast | fwd | 7.7 | 1678.0 | 843.3 | 14.74 | 1.80 | 11.7 | 21.5 | 170.9350 -7.6957 | CROSS (141) Lumen V 12.9 | artefact: smeared; asteroid (141), V 12.9, crosses |
| s0009_1_3 | fast | fwd | 7.7 | 154.6 | 688.1 | 17.01 | 4.14 | 4.6 | 22.4 | 179.2657 -10.2285 | nothing known | doubtful: a few bins of S/N 5 to 11 at the CCD edge; about 6 without them |
| s0009_1_3 | fast | rev | 9.3 | 1363.2 | 318.9 | -11.55 | -0.37 | 8.2 | 21.0 | 173.7284 -5.6722 | CROSS 60P/Tsuchinshan 2 V 15.6 | reversed; comet 60P crosses |
| s0009_1_3 | slow | fwd | 14.3 | 1656.4 | 2025.4 | 3.53 | -0.22 | 37.6 | 22.2 | 168.3353 -14.0878 | MATCH (559181) 2015 BX518 V 21.7; WEAK 2016 FZ59 V 23.9; WEAK 2026 BS17 V 23.8 |  |
| s0009_1_3 | slow | fwd | 11.9 | 568.2 | 557.1 | 4.26 | 0.06 | 47.2 | 22.2 | 177.3990 -8.6653 | MATCH (559178) 2015 BM518 V 21.9; WEAK 2016 FD59 V 23.1; WEAK 2026 DE93 V 23.8 |  |
| s0009_1_3 | slow | fwd | 8.0 | 1576.6 | 946.4 | 5.52 | -0.01 | 23.4 | 22.5 | 171.2535 -8.4723 | MATCH 2015 BH518 V 22.2; WEAK 2016 AG402 V 23.6; WEAK 2026 EY177 V 22.9 |  |
| s0017_1_3 | fast | fwd | 8.4 | 540.2 | 964.6 | -14.89 | -5.72 | 7.1 | 22.3 | 11.5481 +17.1916 | nothing known | artefact: smeared, S/N comes from the last days |
| s0017_1_3 | slow | fwd | 9.3 | 951.2 | 1199.8 | -4.62 | 0.03 | 31.6 | 22.1 | 13.1413 +19.3630 | MATCH (523652) 2011 LZ28 V 21.9 |  |
| s0017_1_3 | slow | fwd | 8.6 | 955.9 | 1606.6 | -6.19 | -1.11 | 24.1 | 22.2 | 12.0667 +21.4858 | WEAK 2026 WM7 V 21.2 | clean point source, steady growth. Follow-up: results/followup/s0017_1_3_955_1606.md |
| s0017_1_4 | fast | fwd | 8.7 | 1315.5 | 548.4 | -16.52 | -0.21 | 4.3 | 22.2 | 29.0229 +21.4449 | nothing known | clean point source. Follow-up: results/followup/s0017_1_4_1315_548.md |
| s0017_1_4 | fast | fwd | 7.6 | 566.3 | 386.7 | -13.31 | -1.00 | 10.7 | 21.1 | 25.1019 +19.0916 | nothing known | artefact: smeared along the rows |
| s0017_1_4 | slow | fwd | 8.2 | 915.5 | 1912.1 | -3.50 | 0.15 | 43.6 | 22.2 | 23.8505 +28.0388 | MATCH (523601) 2003 UY413 V 21.6 |  |
| s0021_1_4 | fast | fwd | 27.0 | 153.2 | 1617.9 | -17.70 | -5.25 | 6.5 | 21.1 | 143.9421 +30.3477 | MATCH (750120) 2014 RE12 V 21.0 |  |
| s0021_1_4 | fast | fwd | 8.6 | 62.0 | 840.5 | -14.40 | -3.64 | 9.4 | 21.8 | 141.6829 +26.2632 | NEAR C/2012 K8 (Lemmon) V 23.0 |  |
| s0021_1_4 | slow | fwd | 10.4 | 22.2 | 1984.1 | -3.61 | 0.32 | 37.4 | 22.3 | 143.9436 +32.6334 | MATCH (530955) 2011 YN79 V 22.1 |  |
| s0021_1_4 | slow | fwd | 10.2 | 645.4 | 633.6 | -3.33 | 0.25 | 43.2 | 22.3 | 144.7697 +24.0563 | MATCH (469306) 1999 CD158 V 21.9; WEAK 1997 CW29 V 22.8 |  |
| s0023_1_3 | fast | fwd | 11.4 | 709.4 | 1328.3 | -10.81 | 2.82 | 10.1 | 19.2 | 189.0992 +10.6143 | MATCH C/2014 B1 (Schwartz) V 17.9 |  |
| s0023_1_3 | slow | fwd | 10.1 | 440.9 | 1451.4 | -3.78 | 0.11 | 49.9 | 22.2 | 187.9260 +11.8387 | MATCH (493480) 2014 YZ49 V 21.3 |  |
| s0028_1_3 | fast | fwd | 14.9 | 1479.7 | 1957.5 | 8.52 | 2.61 | 14.2 | 22.1 | 333.0246 -29.4734 | nothing known | **clean point source, steady growth, no known object.** No ZTF or DECam (DR10) image of that place and time |
| s0028_1_3 | fast | fwd | 12.2 | 194.3 | 1343.6 | 17.85 | 0.36 | 6.0 | 21.9 | 338.8377 -23.2746 | nothing known | **clean point source, steady growth, no known object.** No ZTF or DECam (DR10) image of that place and time |
| s0028_1_3 | fast | fwd | 8.0 | 1772.7 | 1860.8 | 12.60 | 2.30 | 10.2 | 22.2 | 330.9499 -29.6043 | nothing known | artefact: jumps where bright residue passes |
| s0028_1_3 | slow | fwd | 10.9 | 1893.5 | 170.4 | 5.13 | 0.14 | 39.8 | 19.3 | 326.3752 -20.7987 | WEAK 2004 LZ32 V 22.4; WEAK 2025 MW350 V 23.0; WEAK 2025 MR351 V 21.9 | artefact: streak along the rows, star residue |
| s0031_1_4 | slow | fwd | 17.0 | 496.6 | 1924.8 | 4.20 | 0.09 | 47.9 | 21.9 | 41.8686 -1.6294 | MATCH (504555) 2008 SO266 V 21.7 |  |
| s0031_1_4 | slow | fwd | 11.7 | 222.0 | 711.2 | 4.21 | -0.05 | 32.6 | 22.1 | 41.3314 +5.5818 | MATCH (669235) 2012 TC324 V 22.0 |  |
| s0035_1_4 | fast | fwd | 15.1 | 483.2 | 361.2 | 18.23 | -2.40 | 4.2 | 21.7 | 149.7268 +3.8651 | NEAR P/2020 B4 (Sheppard) V 22.5 |  |
| s0035_1_4 | fast | fwd | 8.6 | 1286.7 | 1926.2 | 15.98 | 4.82 | 12.2 | 21.6 | 142.1081 -2.8466 | CROSS (445) Edna V 14.6 | artefact: smeared; asteroid (445), V 14.6, crosses |
| s0035_1_4 | fast | fwd | 8.2 | 1727.0 | 374.0 | 17.10 | -0.27 | 5.9 | 22.4 | 143.1145 +6.1498 | MATCH 2020 BF12 V 22.0 |  |
| s0035_1_4 | slow | fwd | 23.3 | 1113.1 | 120.3 | 3.37 | 0.01 | 61.3 | 21.4 | 146.8603 +6.3089 | MATCH (543354) 2014 AN55 V 20.9; WEAK 2026 AA27 V 22.8; WEAK 2026 EW131 V 23.2 |  |
| s0035_1_4 | slow | fwd | 12.3 | 1267.6 | 1805.8 | 4.15 | 0.17 | 32.0 | 22.1 | 142.4675 -2.2367 | MATCH (523767) 2014 WH510 V 21.7; WEAK 2016 EB369 V 23.9; WEAK 2026 EK138 V 22.8 |  |
| s0035_1_4 | slow | fwd | 10.1 | 894.7 | 242.3 | 3.91 | 0.26 | 44.1 | 22.4 | 147.7672 +5.2802 | MATCH (646188) 2008 AQ118 V 21.9; WEAK 2026 AA27 V 22.8; WEAK 2026 DX64 V 23.2 |  |
| s0035_1_4 | slow | fwd | 8.6 | 1609.6 | 155.2 | 5.00 | -0.06 | 33.6 | 22.2 | 144.1862 +7.0331 | MATCH (666226) 2010 AV153 V 22.0; WEAK 2026 DU90 V 22.8; WEAK 2026 EP138 V 23.4 |  |
| s0035_1_4 | slow | fwd | 7.9 | 1983.0 | 840.8 | 3.87 | -0.23 | 43.2 | 22.4 | 140.8033 +4.2395 | MATCH (535021) 2014 WL509 V 22.0; WEAK 2026 EZ138 V 22.7; WEAK 2026 GV23 V 22.0 |  |
| s0035_1_4 | slow | fwd | 7.6 | 242.9 | 1732.7 | 4.36 | 0.75 | 32.4 | 22.8 | 148.1815 -3.9762 | nothing known | fairly clean, at the threshold. Not seen in 71 ZTF images (S/N 4.0, empty regions 5.0), where all 24 injected r 22.3 sources are found |
| s0036_1_3 | fast | fwd | 12.9 | 767.4 | 1158.6 | 14.86 | 0.73 | 15.4 | 20.6 | 181.7554 -14.2769 | nothing known |  |
| s0036_1_3 | slow | fwd | 10.2 | 1227.6 | 534.1 | 4.16 | 0.00 | 31.4 | 22.3 | 180.6087 -9.9598 | MATCH (559178) 2015 BM518 V 21.9; WEAK 2016 FZ58 V 23.2; WEAK 2026 DW91 V 23.3 |  |
| s0036_1_3 | slow | fwd | 9.7 | 1514.8 | 608.9 | 4.01 | 0.10 | 35.7 | 22.5 | 178.9158 -9.6983 | MATCH (564160) 2016 FR59 V 22.3; WEAK 2026 DE93 V 23.8; WEAK 2026 EE122 V 23.6 |  |
| s0036_1_3 | slow | fwd | 8.1 | 1792.4 | 903.1 | 5.45 | -0.01 | 22.4 | 22.5 | 176.7631 -10.6033 | MATCH 2015 BH518 V 22.2 |  |

### Known objects in the speed range on the CCD
| Field | Range | Object | V | px/day | r (au) | z found |
|---|---|---|---|---|---|---|
| s0023_1_3 | fast | C/2014 B1 (Schwartz) | 17.9 | 11.2 | 10.9 | 11.4 |
| s0008_1_3 | fast | (371912) 2008 DG55 | 19.2 | 14.7 | 1.8 | no |
| s0008_1_3 | fast | 2008 EO100 | 19.6 | 11.8 | 1.5 | no |
| s0008_1_3 | slow | (55565) Aya | 20.0 | 3.3 | 45.4 | 56.5 |
| s0035_1_4 | fast | C/2014 R3 (PANSTARRS) | 20.3 | 15.6 | 12.4 | no |
| s0003_1_4 | fast | C/2012 LP26 (Palomar) | 20.4 | 12.4 | 9.9 | 32.9 |
| s0017_1_4 | fast | 2019 PP1 | 20.5 | 6.0 | 1.2 | no |
| s0017_1_4 | slow | 2019 PP1 | 20.5 | 6.0 | 1.2 | no |
| s0017_1_3 | fast | 2019 TL1 | 20.7 | 15.0 | 1.5 | no |
| s0002_1_3 | fast | (606653) 2018 RR2 | 20.8 | 17.6 | 7.9 | 25.8 |
| s0023_1_3 | fast | C/2022 JK5 (PANSTARRS) | 20.9 | 15.0 | 9.5 | no |
| s0008_1_3 | fast | C/2006 S3 (LONEOS) | 20.9 | 13.0 | 16.6 | no |
| s0008_1_4 | fast | C/2006 S3 (LONEOS) | 20.9 | 12.9 | 16.7 | no |
| s0035_1_4 | slow | (543354) 2014 AN55 | 21.0 | 3.4 | 45.7 | 23.3 |
| s0021_1_4 | fast | (750120) 2014 RE12 | 21.0 | 18.3 | 7.2 | 27.0 |
| s0008_1_4 | slow | (543354) 2014 AN55 | 21.0 | 3.3 | 46.4 | 18.1 |
| s0008_1_3 | fast | (523740) 2014 TV85 | 21.1 | 8.8 | 14.8 | 23.3 |
| s0003_1_4 | slow | (305543) 2008 QY40 | 21.1 | 3.8 | 36.9 | 23.3 |
| s0003_1_4 | slow | (653589) 2014 QW441 | 21.1 | 3.8 | 39.7 | 12.3 |
| s0023_1_3 | slow | (493480) 2014 YZ49 | 21.3 | 3.8 | 39.5 | 10.1 |
| s0017_1_4 | slow | 2026 WM7 | 21.4 | 5.5 | 25.3 | no |
| s0017_1_4 | slow | (836927) 2012 VR128 | 21.4 | 3.3 | 47.1 | 6.6 |
| s0017_1_3 | fast | 2019 RK1 | 21.4 | 13.0 | 1.5 | no |
| s0003_1_4 | slow | (523639) 2010 RE64 | 21.5 | 2.9 | 51.9 | 12.1 |
| s0008_1_3 | slow | (523681) 2014 BV64 | 21.5 | 3.2 | 47.4 | 14.3 |
| s0008_1_4 | fast | (523798) 2017 CX33 | 21.5 | 16.4 | 11.0 | 14.4 |
| s0003_1_4 | slow | (523617) 2007 PS45 | 21.6 | 3.5 | 40.4 | 15.5 |
| s0017_1_3 | slow | (19308) 1996 TO66 | 21.6 | 3.2 | 47.5 | 7.1 |
| s0017_1_4 | slow | (523601) 2003 UY413 | 21.6 | 3.5 | 41.9 | 8.2 |
| s0036_1_3 | slow | (316179) 2010 EN65 | 21.6 | 5.5 | 27.7 | no |
| s0002_1_3 | slow | (686073) 2010 PT66 | 21.7 | 3.7 | 38.3 | 15.9 |
| s0031_1_4 | slow | (309239) 2007 RW10 | 21.7 | 5.5 | 30.9 | no |
| s0008_1_4 | slow | (523767) 2014 WH510 | 21.7 | 4.2 | 33.4 | 14.0 |
| s0003_1_4 | slow | (469372) 2001 QF298 | 21.7 | 3.5 | 43.5 | 7.4 |
| s0009_1_3 | slow | (559181) 2015 BX518 | 21.7 | 3.5 | 41.7 | 14.3 |
| s0002_1_3 | fast | 2018 PR175 | 21.7 | 14.6 | 8.1 | 11.0 |
| s0036_1_3 | fast | C/2013 X1 (PANSTARRS) | 21.7 | 13.2 | 15.0 | no |
| s0031_1_4 | slow | (504555) 2008 SO266 | 21.8 | 4.2 | 34.1 | 17.0 |
| s0035_1_4 | slow | (523767) 2014 WH510 | 21.8 | 4.2 | 33.8 | 12.3 |
| s0002_1_3 | fast | (606988) 2020 RR5 | 21.9 | 9.4 | 13.6 | 13.9 |
| s0017_1_3 | slow | (523652) 2011 LZ28 | 21.9 | 4.6 | 29.8 | 9.3 |
| s0017_1_4 | fast | (762870) 2011 RS | 21.9 | 6.4 | 21.4 | no |
| s0021_1_4 | slow | (729174) 2011 BR163 | 21.9 | 3.7 | 38.5 | 9.3 |
| s0036_1_3 | slow | (559178) 2015 BM518 | 21.9 | 4.2 | 35.0 | 10.2 |
| s0002_1_3 | fast | 2019 TG3 | 21.9 | 11.6 | 10.2 | 13.0 |
| s0009_1_3 | slow | (559178) 2015 BM518 | 21.9 | 4.2 | 35.3 | 11.9 |
| s0021_1_4 | slow | (469306) 1999 CD158 | 21.9 | 3.3 | 46.4 | 10.2 |
| s0008_1_4 | slow | (523763) 2014 WZ509 | 21.9 | 3.4 | 44.0 | 10.6 |
| s0035_1_4 | slow | (523763) 2014 WZ509 | 21.9 | 3.5 | 43.9 | no |
| s0008_1_4 | slow | (646188) 2008 AQ118 | 22.0 | 3.9 | 38.9 | 7.6 |
| s0035_1_4 | slow | (646188) 2008 AQ118 | 22.0 | 3.9 | 38.9 | 10.1 |
| s0008_1_4 | slow | (666226) 2010 AV153 | 22.0 | 5.0 | 29.6 | 8.8 |
| s0031_1_4 | slow | (669235) 2012 TC324 | 22.0 | 4.2 | 34.0 | 11.7 |
| s0008_1_3 | slow | (531017) 2012 BA155 | 22.0 | 3.8 | 39.0 | no |
| s0009_1_3 | fast | C/2022 F1 (ATLAS) | 22.0 | 16.3 | 10.2 | no |
| s0035_1_4 | fast | 2020 BF12 | 22.0 | 17.1 | 6.8 | 8.2 |
| s0035_1_4 | slow | (666226) 2010 AV153 | 22.0 | 5.0 | 29.8 | 8.6 |
| s0002_1_3 | slow | 2025 NZ550 | 22.0 | 3.7 | 41.3 | no |
| s0017_1_4 | slow | (529780) 2010 MQ116 | 22.1 | 3.2 | 46.9 | no |
| s0028_1_3 | slow | (523725) 2014 MC70 | 22.1 | 3.6 | 39.6 | no |
| s0021_1_4 | slow | (530955) 2011 YN79 | 22.1 | 3.6 | 39.4 | 10.4 |
| s0002_1_3 | fast | 2012 RQ22 | 22.1 | 8.2 | 22.7 | 7.8 |
| s0017_1_3 | slow | (528381) 2008 ST291 | 22.1 | 2.5 | 61.4 | 6.4 |
| s0035_1_4 | slow | (535021) 2014 WL509 | 22.2 | 3.9 | 40.8 | 7.9 |
| s0008_1_4 | slow | (535021) 2014 WL509 | 22.2 | 3.7 | 41.1 | 9.1 |
| s0009_1_3 | slow | 2015 BH518 | 22.2 | 5.5 | 25.4 | 8.0 |
| s0028_1_3 | fast | 2015 DB198 | 22.2 | 16.6 | 8.0 | no |
| s0036_1_3 | slow | 2015 BH518 | 22.2 | 5.5 | 25.5 | 8.1 |
| s0031_1_4 | slow | (534073) 2014 QL441 | 22.3 | 3.9 | 37.2 | no |
| s0002_1_3 | fast | C/2021 S4 (Tsuchinshan) | 22.3 | 10.3 | 13.4 | no |
| s0021_1_4 | fast | (353222) 2009 YD7 | 22.3 | 8.6 | 16.5 | 7.1 |
| s0008_1_3 | fast | (523754) 2014 WX508 | 22.3 | 9.8 | 13.2 | 7.1 |
| s0008_1_3 | slow | (535027) 2014 WY509 | 22.3 | 3.6 | 43.8 | 8.8 |
| s0008_1_4 | slow | (668506) 2012 AZ25 | 22.3 | 3.2 | 48.0 | 7.2 |
| s0009_1_3 | slow | (564160) 2016 FR59 | 22.3 | 4.1 | 36.7 | no |
| s0009_1_3 | slow | 2026 FY35 | 22.3 | 3.0 | 50.1 | no |
| s0036_1_3 | slow | 2013 FH28 | 22.3 | 3.6 | 40.8 | no |
| s0028_1_3 | slow | 2025 NM548 | 22.3 | 3.7 | 37.6 | no |
| s0036_1_3 | slow | (564160) 2016 FR59 | 22.3 | 4.0 | 36.8 | 9.7 |
| s0009_1_3 | slow | 2013 FH28 | 22.3 | 3.7 | 41.0 | no |
| s0002_1_3 | fast | P/2012 B1 (PANSTARRS) | 22.4 | 16.8 | 8.2 | 11.6 |
| s0002_1_3 | slow | (533704) 2014 MZ69 | 22.4 | 3.6 | 41.8 | no |
| s0002_1_3 | slow | 2013 PX74 | 22.4 | 3.3 | 45.6 | no |
| s0023_1_3 | slow | 2026 DW92 | 22.4 | 4.2 | 36.3 | no |
| s0009_1_3 | slow | (535169) 2014 XX40 | 22.4 | 4.3 | 32.2 | no |
| s0003_1_4 | slow | 2022 QY7 | 22.4 | 4.2 | 35.2 | no |
| s0017_1_4 | slow | 2006 UP321 | 22.4 | 4.4 | 34.4 | no |
| s0028_1_3 | slow | 2025 NN548 | 22.4 | 3.7 | 40.3 | no |
| s0017_1_4 | slow | 2007 TW431 | 22.4 | 3.9 | 38.5 | no |
| s0028_1_3 | slow | 2025 MK352 | 22.5 | 3.5 | 42.5 | no |
| s0003_1_4 | slow | 2006 QW180 | 22.5 | 4.7 | 31.2 | no |
| s0017_1_4 | slow | 2012 TF324 | 22.5 | 3.8 | 38.9 | no |
