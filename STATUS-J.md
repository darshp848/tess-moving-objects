# STATUS, survey worker J
Updated 13:44 UTC, 24 Dec 2026.

- Fields: part A of `FIELDS.csv`, last to first inside each group (partner H runs first to last). Claims in `CLAIMS-J.csv`.
- Pipeline: `search/` at commit `0af6b87`, in its own worktree, nothing changed. Runner: `tools/j/run.py`.
- **Check field S19 1-2, fast range: identical to the lead's `results/part-gates/s0019_1_2.json`**: all counts, the depth, and all 55 forward and 34 reversed peaks that pass the cuts at z >= 6.5 (12:52 UTC). Slow range: also identical (13 and 11 peaks), 12:55 UTC.
- All peaks are one-sector peaks. Follow-up is left to sessions F, G and the lead, the known-object check to session K. The column "Picture" is my own look at the picture and is not a verdict.

## Fields
Counts are forward/reversed at z 6.5, 7.0 and **7.5** after cuts. Depth is the median S/N of injections at V = 20.5. Known objects: V < 22, or found at z 7 or more.

| Field | Fast counts | Known, fast | Depth | Slow counts | Known, slow | Depth |
|---|---|---|---|---|---|---|
| 0012_1_4 | 26/20, 4/1, **2/0** | (471155) 2010 GF65 V 20.9 z 14.4 | 21 | 5/4, 4/1, **4/0** | (47932) 2000 GN171 V 20.9 z 15.0; (471155) 2010 GF65 V 20.9 z 13.0; 2013 JW63 V 21.5 z 6.8; 2002 GN32 V 21.5 not found; (523706) 2014 HF200 V 21.5 z 8.4 | 14 |
| 0019_1_3 | 20/18, 5/3, **4/0** | (503273) 2015 PN291 V 20.0 not found; (523746) 2014 UT114 V 20.7 z 31.5; (248835) 2006 SX368 V 21.6 z 9.2; (679995) 2022 YM7 V 22.2 z 7.8 | 30 | 8/1, 4/0, **4/0** | (470443) 2007 XV50 V 21.4 z 13.9; 2018 PO175 V 22.0 z 10.7 | 21 |
| 0039_1_3 | 24/27, 3/4, **1/0** | (440904) 2006 VA V 18.5 not found; (875354) 2003 HM57 V 20.1 z 12.0; 2021 LN8 V 20.3 not found; (463663) 2014 HY123 V 21.6 not found | 14 | 8/6, 2/2, **1/0** | (28978) Ixion V 19.4 not found; 2010 KZ39 V 20.7 z 15.5 | 10 |

Total fast, 3 fields, forward/reversed: z 6.5 70/65, z 7.0 12/8, z 7.5 7/0.

Total slow, 3 fields, forward/reversed: z 6.5 21/11, z 7.0 10/3, z 7.5 9/0.

## Peaks at z >= 7.5 with no match in `search/known.py`, and all reversed peaks

| Field | Range | Search | x | y | BTJD | vx | vy | Delta au | z | V | shape | Known (search/known.py) | List of session K | Picture |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0012_1_4 | fast | fwd | 529.3 | 703.4 | 1639.32 | 9.73 | 3.60 | 13.8 | 9.8 | 21.6 | 0.93 | - | not yet | Clean point source, odd and even bins agree, growth in both orbits with a pause in the middle; weak in part 1 and 4 of 6 |
| 0012_1_4 | slow | fwd | 917.3 | 1765.0 | 1639.32 | 4.61 | -0.18 | 33.1 | 8.7 | 22.0 | 0.90 | - | not yet | Clean point source, odd and even bins agree, growth in both orbits |
| 0019_1_3 | fast | fwd | 435.3 | 644.9 | 1828.63 | -15.86 | -0.39 | 8.4 | 8.9 | 21.2 | 0.87 | - | not yet | Smeared along the motion, most of the signal from two of six parts: probably residue of a bright asteroid or star |
| 0019_1_3 | slow | fwd | 53.1 | 262.4 | 1828.64 | -3.29 | -0.08 | 64.6 | 10.3 | 22.0 | 0.85 | - | not yet | Point source in most parts, odd and even bins agree, steady growth with a gap in the middle; path crosses a star and starts near x 10 |

## Peaks at z >= 7.5 matched to a known object by `search/known.py`

| Field | Range | Search | x | y | BTJD | vx | vy | Delta au | z | V | shape | Known (search/known.py) | List of session K | Picture |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0012_1_4 | fast | fwd | 755.9 | 1094.7 | 1639.32 | 5.69 | 0.06 | 22.6 | 14.4 | 21.6 | 0.70 | (471155) 2010 GF65 V 20.9, 0.1 px | not yet |  |
| 0012_1_4 | slow | fwd | 1336.5 | 228.2 | 1639.32 | 4.86 | 0.09 | 30.0 | 15.0 | 21.1 | 0.85 | (47932) 2000 GN171 V 20.9, 0.1 px | not yet |  |
| 0012_1_4 | slow | fwd | 756.0 | 1094.7 | 1639.32 | 5.69 | 0.07 | 22.4 | 13.0 | 21.3 | 0.80 | (471155) 2010 GF65 V 20.9, 0.2 px | not yet |  |
| 0012_1_4 | slow | fwd | 1665.6 | 148.8 | 1639.32 | 3.93 | 0.01 | 35.7 | 8.4 | 21.7 | 0.87 | (523706) 2014 HF200 V 21.5, 0.2 px | not yet |  |
| 0019_1_3 | fast | fwd | 1419.9 | 1553.3 | 1828.63 | -8.02 | -0.47 | 16.2 | 31.5 | 21.2 | 0.91 | (523746) 2014 UT114 V 20.7, 0.1 px | not yet |  |
| 0019_1_3 | fast | fwd | 1699.0 | 2044.2 | 1828.63 | -8.77 | -1.60 | 12.9 | 9.2 | 22.2 | 0.92 | (248835) 2006 SX368 V 21.6, 0.5 px | not yet |  |
| 0019_1_3 | fast | fwd | 45.6 | 728.0 | 1828.63 | -10.56 | 0.75 | 12.0 | 7.8 | 22.3 | 0.86 | (679995) 2022 YM7 V 22.2, 0.1 px | not yet |  |
| 0019_1_3 | slow | fwd | 1942.7 | 712.1 | 1828.64 | -3.26 | 0.19 | 42.4 | 13.9 | 21.8 | 0.78 | (470443) 2007 XV50 V 21.4, 0.1 px | not yet |  |
| 0019_1_3 | slow | fwd | 1387.9 | 1997.0 | 1828.64 | -3.66 | -0.09 | 36.3 | 10.7 | 22.4 | 0.70 | 2018 PO175 V 22.0, 0.1 px | not yet |  |
| 0019_1_3 | slow | fwd | 1456.4 | 1119.8 | 1828.64 | -4.54 | 0.35 | 32.8 | 7.5 | 22.6 | 0.87 | (681280) 2004 VV130 V 22.6, 0.1 px | not yet |  |
| 0039_1_3 | fast | fwd | 172.2 | 961.9 | 2375.75 | 8.33 | 0.48 | 13.6 | 12.0 | 20.7 | 0.70 | (875354) 2003 HM57 V 20.1, 0.0 px | not yet |  |
| 0039_1_3 | slow | fwd | 1988.2 | 1193.5 | 2375.78 | 3.16 | 0.22 | 41.1 | 15.5 | 21.4 | 0.73 | 2010 KZ39 V 20.7, 0.1 px | not yet |  |
