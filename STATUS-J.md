# STATUS, survey worker J
Updated 13:10 UTC, 24 Dec 2026.

- Fields: part A of `FIELDS.csv`, last to first inside each group (partner H runs first to last). Claims in `CLAIMS-J.csv`.
- Pipeline: `search/` at commit `0af6b87`, in its own worktree, nothing changed. Runner: `tools/j/run.py`.
- **Check field S19 1-2, fast range: identical to the lead's `results/part-gates/s0019_1_2.json`**: all counts, the depth, and all 55 forward and 34 reversed peaks that pass the cuts at z >= 6.5 (12:52 UTC). Slow range: also identical (13 and 11 peaks), 12:55 UTC.
- All peaks are one-sector peaks. Follow-up is left to sessions F, G and the lead, the known-object check to session K. The column "Picture" is my own look at the picture and is not a verdict.

## Fields
Counts are forward/reversed at z 6.5, 7.0 and **7.5** after cuts. Depth is the median S/N of injections at V = 20.5. Known objects: V < 22, or found at z 7 or more.

| Field | Fast counts | Known, fast | Depth | Slow counts | Known, slow | Depth |
|---|---|---|---|---|---|---|
| 0012_1_4 | 26/20, 4/1, **2/0** | (471155) 2010 GF65 V 20.9 z 14.4 | 21 | 5/4, 4/1, **4/0** | (47932) 2000 GN171 V 20.9 z 15.0; (471155) 2010 GF65 V 20.9 z 13.0; 2013 JW63 V 21.5 z 6.8; 2002 GN32 V 21.5 not found; (523706) 2014 HF200 V 21.5 z 8.4 | 14 |

Total fast, 1 fields, forward/reversed: z 6.5 26/20, z 7.0 4/1, z 7.5 2/0.

Total slow, 1 fields, forward/reversed: z 6.5 5/4, z 7.0 4/1, z 7.5 4/0.

## Peaks at z >= 7.5 with no match in `search/known.py`, and all reversed peaks

| Field | Range | Search | x | y | BTJD | vx | vy | Delta au | z | V | shape | Known (search/known.py) | Picture |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0012_1_4 | fast | fwd | 529.3 | 703.4 | 1639.32 | 9.73 | 3.60 | 13.8 | 9.8 | 21.6 | 0.93 | - |  |
| 0012_1_4 | slow | fwd | 917.3 | 1765.0 | 1639.32 | 4.61 | -0.18 | 33.1 | 8.7 | 22.0 | 0.90 | - |  |

## Peaks at z >= 7.5 matched to a known object by `search/known.py`

| Field | Range | Search | x | y | BTJD | vx | vy | Delta au | z | V | shape | Known (search/known.py) | Picture |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0012_1_4 | fast | fwd | 755.9 | 1094.7 | 1639.32 | 5.69 | 0.06 | 22.6 | 14.4 | 21.6 | 0.70 | (471155) 2010 GF65 V 20.9, 0.1 px |  |
| 0012_1_4 | slow | fwd | 1336.5 | 228.2 | 1639.32 | 4.86 | 0.09 | 30.0 | 15.0 | 21.1 | 0.85 | (47932) 2000 GN171 V 20.9, 0.1 px |  |
| 0012_1_4 | slow | fwd | 756.0 | 1094.7 | 1639.32 | 5.69 | 0.07 | 22.4 | 13.0 | 21.3 | 0.80 | (471155) 2010 GF65 V 20.9, 0.2 px |  |
| 0012_1_4 | slow | fwd | 1665.6 | 148.8 | 1639.32 | 3.93 | 0.01 | 35.7 | 8.4 | 21.7 | 0.87 | (523706) 2014 HF200 V 21.5, 0.2 px |  |
