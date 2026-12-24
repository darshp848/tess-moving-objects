# STATUS, survey worker B (24 Dec 2026)

Updated 10:52 UTC. Go-ahead read at 10:19. Known-object check passed, part B is running first to last.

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

### Peaks at z 7.5 or more, after cuts
| Field | Range | Direction | z | x | y | vx | vy | delta | V | RA, Dec mid-sector | Known-object check | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| s0023_1_3 | fast | fwd | 11.4 | 709.4 | 1328.3 | -10.81 | 2.82 | 10.1 | 19.2 | 189.0992 +10.6143 | MATCH C/2014 B1 (Schwartz) V 17.9 |  |
| s0023_1_3 | slow | fwd | 10.1 | 440.9 | 1451.4 | -3.78 | 0.11 | 49.9 | 22.2 | 187.9260 +11.8387 | MATCH (493480) 2014 YZ49 V 21.3 |  |

### Known objects in the speed range on the CCD
| Field | Range | Object | V | px/day | r (au) | z found |
|---|---|---|---|---|---|---|
| s0023_1_3 | fast | C/2014 B1 (Schwartz) | 17.9 | 11.2 | 10.9 | 11.4 |
| s0023_1_3 | fast | C/2022 JK5 (PANSTARRS) | 20.9 | 15.0 | 9.5 | no |
| s0023_1_3 | slow | (493480) 2014 YZ49 | 21.3 | 3.8 | 39.5 | 10.1 |
| s0023_1_3 | slow | 2026 DW92 | 22.4 | 4.2 | 36.3 | no |
