# STATUS, survey worker J
Updated 14:44 UTC, 24 Dec 2026.

- Fields: part A of `FIELDS.csv`, last to first inside each group (partner H runs first to last). Claims in `CLAIMS-J.csv`.
- Pipeline: `search/` at commit `0af6b87`, in its own worktree, nothing changed. Runner: `tools/j/run.py`.
- **Check field S19 1-2, fast range: identical to the lead's `results/part-gates/s0019_1_2.json`**: all counts, the depth, and all 55 forward and 34 reversed peaks that pass the cuts at z >= 6.5 (12:52 UTC). Slow range: also identical (13 and 11 peaks), 12:55 UTC.
- All peaks are one-sector peaks. Follow-up is left to sessions F, G and the lead, the known-object check to session K. The column "Picture" is my own look at the picture and is not a verdict.
- S27 1-3: the first try stopped when a request for TESS's position was reset (start of the search, after load and cleaning had finished). The second try went on from the finished steps with the same command.

## Fields
Counts are forward/reversed at z 6.5, 7.0 and **7.5** after cuts. Depth is the median S/N of injections at V = 20.5. Known objects: V < 22, or found at z 7 or more.

| Field | Fast counts | Known, fast | Depth | Slow counts | Known, slow | Depth |
|---|---|---|---|---|---|---|
| 0012_1_4 | 26/20, 4/1, **2/0** | (471155) 2010 GF65 V 20.9 z 14.4 | 21 | 5/4, 4/1, **4/0** | (47932) 2000 GN171 V 20.9 z 15.0; (471155) 2010 GF65 V 20.9 z 13.0; 2013 JW63 V 21.5 z 6.8; 2002 GN32 V 21.5 not found; (523706) 2014 HF200 V 21.5 z 8.4 | 14 |
| 0019_1_3 | 20/18, 5/3, **4/0** | (503273) 2015 PN291 V 20.0 not found; (523746) 2014 UT114 V 20.7 z 31.5; (248835) 2006 SX368 V 21.6 z 9.2; (679995) 2022 YM7 V 22.2 z 7.8 | 30 | 8/1, 4/0, **4/0** | (470443) 2007 XV50 V 21.4 z 13.9; 2018 PO175 V 22.0 z 10.7 | 21 |
| 0039_1_3 | 24/27, 3/4, **1/0** | (440904) 2006 VA V 18.5 not found; (875354) 2003 HM57 V 20.1 z 12.0; 2021 LN8 V 20.3 not found; (463663) 2014 HY123 V 21.6 not found | 14 | 8/6, 2/2, **1/0** | (28978) Ixion V 19.4 not found; 2010 KZ39 V 20.7 z 15.5 | 10 |
| 0031_1_3 | 19/6, 5/0, **2/0** | (866819) 2015 TP237 V 18.6 not found; 2019 UH12 V 20.2 z 39.4 | 33 | 14/0, 9/0, **8/0** | (47171) Lempo V 19.8 z 45.7; (55637) Uni V 19.9 z 35.2; (144897) 2004 UX10 V 20.4 z 35.0; (341520) Mors-Somnus V 21.4 z 12.7; (145474) 2005 SA278 V 21.9 z 11.1; (523618) 2007 RT15 V 21.9 z 9.0; (26308) 1998 SM165 V 22.0 z 13.9; (613490) 2006 RJ103 V 22.2 z 8.4 | 25 |
| 0027_1_3 | 40/13, 9/0, **5/0** | 2020 KY7 V 20.2 not found; 2020 OM92 V 20.9 not found; 2024 OZ14 V 21.1 z 18.2; (120061) 2003 CO1 V 21.9 z 8.9; 2022 OU15 V 21.9 not found | 29 | 3/0, 1/0, **1/0** | (671593) 2014 NT86 V 21.4 z 13.1; 2025 MR351 V 22.0 not found | 19 |
| 0012_1_1 | 39/45, 4/5, **0/0** | C/2014 W2 (PANSTARRS) V 21.8 not found | 18 | 7/5, 2/1, **0/0** | 2011 HP83 V 20.7 not found; 2011 HO60 V 21.9 not found | 10 |
| 0018_1_1 | 52/49, 8/9, **1/1** | (860375) 2014 AD17 V 20.0 not found; 2020 VF1 V 20.2 z 40.9 | 25 | 3/3, 1/0, **0/0** | none | 17 |

Total fast, 7 fields, forward/reversed: z 6.5 220/178, z 7.0 38/22, z 7.5 15/1.

Total slow, 7 fields, forward/reversed: z 6.5 48/19, z 7.0 23/4, z 7.5 18/0.

## Peaks at z >= 7.5 with no match in `search/known.py`, and all reversed peaks

| Field | Range | Search | x | y | BTJD | vx | vy | Delta au | z | V | shape | Known (search/known.py) | List of session K | Picture |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0012_1_4 | fast | fwd | 529.3 | 703.4 | 1639.32 | 9.73 | 3.60 | 13.8 | 9.8 | 21.6 | 0.93 | - | not yet | Clean point source, odd and even bins agree, growth in both orbits with a pause in the middle; weak in part 1 and 4 of 6 |
| 0012_1_4 | slow | fwd | 917.3 | 1765.0 | 1639.32 | 4.61 | -0.18 | 33.1 | 8.7 | 22.0 | 0.90 | - | not yet | Clean point source, odd and even bins agree, growth in both orbits |
| 0019_1_3 | fast | fwd | 435.3 | 644.9 | 1828.63 | -15.86 | -0.39 | 8.4 | 8.9 | 21.2 | 0.87 | - | not yet | Smeared along the motion, most of the signal from two of six parts: probably residue of a bright asteroid or star |
| 0019_1_3 | slow | fwd | 53.1 | 262.4 | 1828.64 | -3.29 | -0.08 | 64.6 | 10.3 | 22.0 | 0.85 | - | not yet | Point source in most parts, odd and even bins agree, steady growth with a gap in the middle; path crosses a star and starts near x 10 |
| 0031_1_3 | fast | fwd | 197.8 | 1107.4 | 2157.24 | 13.40 | 3.63 | 15.4 | 8.1 | 21.4 | 0.83 | - | not yet | Broad and stretched along the motion, wider than a star, most signal from the first half: probably residue of bright asteroids |
| 0027_1_3 | fast | fwd | 2034.9 | 755.9 | 2048.46 | 7.73 | -0.28 | 18.3 | 9.1 | 19.7 | 0.88 | - | not yet | Residue: almost all of the signal in one step at BTJD 2042 beside a bright streak at the CCD edge |
| 0027_1_3 | fast | fwd | 848.9 | 1077.4 | 2048.46 | 17.80 | 1.01 | 4.6 | 7.7 | 22.4 | 0.90 | - | not yet | Stretched along the motion with dark patches beside it in parts 3 and 4: probably residue of bright asteroids or stars |
| 0027_1_3 | fast | fwd | 1533.4 | 1954.9 | 2048.46 | 12.07 | -4.37 | 8.5 | 7.6 | 22.9 | 0.92 | - | not yet | Small point source, weak in single parts, steady growth; close to the threshold |
| 0018_1_1 | fast | rev | 123.3 | 1587.3 | 1802.85 | -13.39 | 2.27 | 6.6 | 7.6 | 20.4 | 0.81 | - | - |  |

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
| 0031_1_3 | fast | fwd | 1168.6 | 731.3 | 2157.24 | 14.93 | -6.49 | 8.8 | 39.4 | 20.6 | 0.98 | 2019 UH12 V 20.2, 0.2 px | not yet |  |
| 0031_1_3 | slow | fwd | 1559.0 | 164.0 | 2157.27 | 4.69 | -0.09 | 27.5 | 45.7 | 20.0 | 0.93 | (47171) Lempo V 19.8, 0.1 px | not yet |  |
| 0031_1_3 | slow | fwd | 1255.6 | 350.5 | 2157.27 | 3.76 | 0.24 | 40.7 | 35.2 | 20.3 | 0.89 | (55637) Uni V 19.9, 0.1 px | not yet |  |
| 0031_1_3 | slow | fwd | 1411.6 | 654.6 | 2157.27 | 3.77 | 0.04 | 35.3 | 35.0 | 20.7 | 0.90 | (144897) 2004 UX10 V 20.4, 0.1 px | not yet |  |
| 0031_1_3 | slow | fwd | 1532.7 | 626.6 | 2157.27 | 3.58 | 0.13 | 37.6 | 13.9 | 22.0 | 0.81 | (26308) 1998 SM165 V 22.0, 0.2 px | not yet |  |
| 0031_1_3 | slow | fwd | 581.2 | 116.1 | 2157.27 | 5.10 | 0.32 | 28.9 | 12.7 | 21.6 | 0.83 | (341520) Mors-Somnus V 21.4, 0.1 px | not yet |  |
| 0031_1_3 | slow | fwd | 903.0 | 1511.8 | 2157.27 | 3.92 | 0.18 | 51.7 | 11.1 | 22.3 | 0.93 | (145474) 2005 SA278 V 21.9, 0.3 px | not yet |  |
| 0031_1_3 | slow | fwd | 297.8 | 149.0 | 2157.27 | 4.65 | -0.09 | 29.2 | 9.0 | 22.0 | 0.95 | (523618) 2007 RT15 V 21.9, 0.2 px | not yet |  |
| 0031_1_3 | slow | fwd | 785.6 | 375.7 | 2157.27 | 4.96 | 0.00 | 26.8 | 8.4 | 22.5 | 0.93 | (613490) 2006 RJ103 V 22.2, 0.1 px | not yet |  |
| 0027_1_3 | fast | fwd | 1032.8 | 565.8 | 2048.46 | 9.12 | 0.19 | 13.4 | 18.2 | 21.6 | 0.90 | 2024 OZ14 V 21.1, 0.2 px | not yet |  |
| 0027_1_3 | fast | fwd | 1008.8 | 1531.6 | 2048.46 | 7.33 | 0.53 | 18.1 | 8.9 | 22.6 | 0.78 | (120061) 2003 CO1 V 21.9, 0.1 px | not yet |  |
| 0027_1_3 | slow | fwd | 2006.5 | 371.2 | 2048.48 | 4.10 | -0.08 | 32.0 | 13.1 | 21.8 | 0.83 | (671593) 2014 NT86 V 21.4, 0.4 px | not yet |  |
| 0018_1_1 | fast | fwd | 1314.6 | 1686.1 | 1802.85 | 13.51 | 4.61 | 9.3 | 40.9 | 20.6 | 0.98 | 2020 VF1 V 20.2, 0.1 px | not yet |  |
