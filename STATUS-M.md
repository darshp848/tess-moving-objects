# STATUS, survey worker M

Updated 13:13 UTC, 24 December 2026. Last field: s0005_1_2, done.

- Pipeline commit: `0af6b87` in its own worktree, nothing in `search/` changed. Fields: part B, from the middle of the free ones outwards (`tools/m/order.json`, written before any field was loaded).
- **Known-object check on Sector 19 camera 1 CCD 2 passed (12:55 UTC).** All counts, depths and all 113 passing peaks of z 6.5 and up are the same as in the lead's `results/part-gates/s0019_1_2.json` and `_slow.json`, to the last digit. Bienor z 47.4, 2006 UX184 z 9.9, the unexplained peak at (848, 803) z 9.1, no reversed peak at 7.5.
- Peaks are only listed here. Known-object checks: session K. Follow-up: F, G and the lead.

## Fields
Counts are forward:reversed after cuts at z of at least 6.5, 7, 7.5, 8. "Depth" is the S/N of planted V = 20.5 objects in five speed bins, slow to fast.

| Field | px/day | 6.5 | 7 | 7.5 | 8 | Depth | Noisy | min |
|---|---|---|---|---|---|---|---|---|
| s0005_1_2 | 6 to 18 | 78:31 | 10:3 | 2:0 | 2:0 | 31 35 41 44 48 |  | 11 |
| s0005_1_2 | 1 to 6 | 11:8 | 9:2 | 5:0 | 5:0 | 16 23 31 40 47 |  | 2 |

Total 6 to 18 px/day, 1 fields: 78:31 at 6.5, 10:3 at 7, 2:0 at 7.5, 2:0 at 8.
Total 1 to 6 px/day, 1 fields: 11:8 at 6.5, 9:2 at 7, 5:0 at 7.5, 5:0 at 8.

## All peaks with z of at least 7.5 after cuts
Position is at BTJD "time". The last column is the pipeline's own check against MPC orbits and JPL comets; the full check belongs to session K.

| Field | px/day | Way | x, y | time | vx, vy | delta | z | V | shape | segments | known |
|---|---|---|---|---|---|---|---|---|---|---|---|
| s0005_1_2 | 6 to 18 | fwd | 1342.6, 1496.9 | 1450.985 | -15.52, -0.39 | 7.5 | 14.4 | 18.6 | 0.92 | 8/8 | C/2011 KP36 (Spacewatch) |
| s0005_1_2 | 6 to 18 | fwd | 564.5, 497.1 | 1450.985 | -6.40, -0.20 | 19.8 | 24.5 | 21.7 | 0.86 | 8/8 | (600217) 2011 QY100 |
| s0005_1_2 | 1 to 6 | fwd | 861.4, 1579.3 | 1450.985 | -3.44, 0.16 | 39.7 | 55.4 | 20.3 | 0.91 | 8/8 | (229762) G!kun||'homdima |
| s0005_1_2 | 1 to 6 | fwd | 1719.2, 1164.6 | 1450.985 | -5.03, -0.02 | 28.0 | 27.7 | 21.3 | 0.94 | 8/8 | (523644) 2010 VX11 |
| s0005_1_2 | 1 to 6 | fwd | 564.5, 497.0 | 1450.985 | -6.40, -0.19 | 19.4 | 24.5 | 21.3 | 0.98 | 7/7 | (600217) 2011 QY100 |
| s0005_1_2 | 1 to 6 | fwd | 338.5, 1850.8 | 1450.985 | -3.37, 0.12 | 46.4 | 12.9 | 22.4 | 0.94 | 8/8 | (535020) 2014 WG509 |
| s0005_1_2 | 1 to 6 | fwd | 765.4, 1965.0 | 1450.985 | -4.04, -0.22 | 32.5 | 8.2 | 22.8 | 0.82 | 8/8 | (856771) 2011 VZ24 |
