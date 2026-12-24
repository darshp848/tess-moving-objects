# STATUS, survey worker D
11:16 UTC, 24 Dec 2026. Survey running.

- Pipeline commit: `35ee0c5` for S13 1-4, `0af6b87` from S6 1-3 on, in its own worktree. System Python 3.13; nothing in `search/` changed.
- **Check field S19 1-2: same as the lead's `results/part-gates/s0019_1_2.json`** in all counts, depth and peak positions.
- Fields: `CLAIMS-D.csv`, `results/part-d/`. All peaks with z >= 7.5: `results/part-d/peaks.csv`.
- Every peak goes through `tools/d/field_check.py` (known objects, recent reports, MPC tracklets).

## Peaks worth the lead's attention
| Field | x, y | vx, vy | delta | z | What |
|---|---|---|---|---|---|
| S6 1-3 slow | 101.5, 665.3 | 3.10, -0.04 | 47.4 | 8.0 | Blind peak that agrees with DP2-U001, a report from the SkyDex list without a designation (orbit 2013 to 2026, a 47.5 au): 0.2 px from its predicted place, same speed, direction and brightness. Not our find. A useful check of the slow range at V about 22 |
| S6 1-3 fast | 1056.3, 1391.0 | 16.20, 5.23 | 7.1 | 7.5 | Matches nothing known. At the threshold, so probably chance |

Known objects found blind: C/2014 F3 (S13 1-4, z 25.8), Centaur 2002 KY14 (S6 1-3, z 28.7).
