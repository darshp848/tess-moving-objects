# STATUS, survey worker B (24 Dec 2026)

Updated 11:05 UTC. Go-ahead read at 10:19. Known-object check passed, part B is running first to last.

- Check on S19 1-2 at commit `35ee0c5`: Bienor z 47.4, 2006 UX184 (V 22.0) z 9.9, unexplained peak x 848, y 803 z 9.1. No reversed peak at 7.5. Counts at 6.5, forward and reversed: 55 and 34 (6 to 18 px/day), 13 and 10 (1 to 6 px/day).
- Driver: `tools/b/run_part.py`. Claims in `CLAIMS-B.csv`, results in `results/part-b/`.
- Side work: ground-archive lookup and ZTF stack for TESS peaks in `tools/b/` (tests in its README). ZTF did not decide the S19 1-1 peak, see `results/part-b/gate_peak_ztf.md`.
- Hosts: astroarchive.noirlab.edu resets connections, IRSA metadata search and Data Lab TAP time out. Other open routes are used.

## Results so far
1 fields done. Counts are forward:reversed at z 6.5 / 7 / 7.5. Depth is the S/N of V = 20.5 injections in five speed bins, slow to fast.

| Field | 6 to 18 px/day | Depth | 1 to 6 px/day | Depth |
|---|---|---|---|---|
| s0023_1_3 | 43:44 / 5:2 / 1:0 | 27 28 32 35 37 | 4:5 / 1:0 / 1:0 | 12 17 24 28 34 |

Totals, forward:reversed. 6 to 18 px/day: 43:44 at 6.5, 5:2 at 7, 1:0 at 7.5, 1:0 at 8. 1 to 6 px/day: 4:5 at 6.5, 1:0 at 7, 1:0 at 7.5, 1:0 at 8.

### Results so far
2 fields done. Counts are forward:reversed at z 6.5 / 7 / 7.5. Depth is the S/N of V = 20.5 injections in five speed bins, slow to fast.

| Field | 6 to 18 px/day | Depth | 1 to 6 px/day | Depth |
|---|---|---|---|---|
| s0003_1_4 | 17:5 / 4:2 / 2:1 | 26 29 32 35 37 | 6:0 / 5:0 / 4:0 | 14 20 24 30 33 |
| s0023_1_3 | 43:44 / 5:2 / 1:0 | 27 28 32 35 37 | 4:5 / 1:0 / 1:0 | 12 17 24 28 34 |

Totals, forward:reversed. 6 to 18 px/day: 60:49 at 6.5, 9:4 at 7, 3:1 at 7.5, 2:0 at 8. 1 to 6 px/day: 10:5 at 6.5, 6:0 at 7, 5:0 at 7.5, 5:0 at 8.

### Peaks at z 7.5 or more, after cuts
| Field | Range | Direction | z | x | y | vx | vy | delta | V | RA, Dec mid-sector | Known-object check | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| s0003_1_4 | fast | fwd | 32.9 | 580.4 | 1806.8 | 12.24 | 2.12 | 8.9 | 19.6 | 12.9032 -12.1371 | MATCH C/2012 LP26 (Palomar) V 20.4 |  |
| s0003_1_4 | fast | fwd | 7.9 | 106.6 | 1261.7 | 17.77 | 4.82 | 5.7 | 22.3 | 14.2381 -8.1137 | CROSS (55015) 2001 QQ31 V 16.8 |  |
| s0003_1_4 | fast | rev | 8.0 | 203.6 | 6.7 | -10.28 | 2.74 | 10.2 | 21.0 | 10.9600 -1.8007 | CROSS (1472) Muonio V 13.5 |  |
| s0003_1_4 | slow | fwd | 23.3 | 347.8 | 1657.9 | 3.80 | -0.36 | 42.5 | 21.5 | 13.8370 -10.8007 | MATCH (305543) 2008 QY40 V 21.1; CROSS (39314) Moritakumi V 16.0 |  |
| s0003_1_4 | slow | fwd | 15.5 | 643.6 | 1891.7 | 3.54 | 0.09 | 36.4 | 21.9 | 12.7515 -12.7397 | MATCH (523617) 2007 PS45 V 21.6; WEAK 2022 QU62 V 23.3; WEAK 2025 VL39 V 23.6 |  |
| s0003_1_4 | slow | fwd | 12.3 | 1598.9 | 788.8 | 3.81 | 0.25 | 35.6 | 21.9 | 5.2637 -8.9350 | MATCH (653589) 2014 QW441 V 21.1; WEAK 2000 QK226 V 23.6 |  |
| s0003_1_4 | slow | fwd | 12.1 | 1759.5 | 1229.5 | 2.95 | -0.12 | 50.1 | 21.9 | 5.3026 -11.6031 | MATCH (523639) 2010 RE64 V 21.5; WEAK 2025 VH39 V 23.6; WEAK 2006 QV180 V 23.1 |  |
| s0023_1_3 | fast | fwd | 11.4 | 709.4 | 1328.3 | -10.81 | 2.82 | 10.1 | 19.2 | 189.0992 +10.6143 | MATCH C/2014 B1 (Schwartz) V 17.9 |  |
| s0023_1_3 | slow | fwd | 10.1 | 440.9 | 1451.4 | -3.78 | 0.11 | 49.9 | 22.2 | 187.9260 +11.8387 | MATCH (493480) 2014 YZ49 V 21.3 |  |

### Known objects in the speed range on the CCD
| Field | Range | Object | V | px/day | r (au) | z found |
|---|---|---|---|---|---|---|
| s0023_1_3 | fast | C/2014 B1 (Schwartz) | 17.9 | 11.2 | 10.9 | 11.4 |
| s0003_1_4 | fast | C/2012 LP26 (Palomar) | 20.4 | 12.4 | 9.9 | 32.9 |
| s0023_1_3 | fast | C/2022 JK5 (PANSTARRS) | 20.9 | 15.0 | 9.5 | no |
| s0003_1_4 | slow | (305543) 2008 QY40 | 21.1 | 3.8 | 36.9 | 23.3 |
| s0003_1_4 | slow | (653589) 2014 QW441 | 21.1 | 3.8 | 39.7 | 12.3 |
| s0023_1_3 | slow | (493480) 2014 YZ49 | 21.3 | 3.8 | 39.5 | 10.1 |
| s0003_1_4 | slow | (523639) 2010 RE64 | 21.5 | 2.9 | 51.9 | 12.1 |
| s0003_1_4 | slow | (523617) 2007 PS45 | 21.6 | 3.5 | 40.4 | 15.5 |
| s0003_1_4 | slow | (469372) 2001 QF298 | 21.7 | 3.5 | 43.5 | 7.4 |
| s0023_1_3 | slow | 2026 DW92 | 22.4 | 4.2 | 36.3 | no |
| s0003_1_4 | slow | 2022 QY7 | 22.4 | 4.2 | 35.2 | no |
| s0003_1_4 | slow | 2006 QW180 | 22.5 | 4.7 | 31.2 | no |
