# STATUS, survey worker J
Updated 12:53 UTC, 24 Dec 2026.

- Fields: part A of `FIELDS.csv`, last to first inside each group (partner H runs first to last). Claims in `CLAIMS-J.csv`.
- Pipeline: `search/` at commit `0af6b87`, in its own worktree, nothing changed. Runner: `tools/j/run.py`.
- **Check field S19 1-2, fast range: identical to the lead's `results/part-gates/s0019_1_2.json`**: all counts, the depth, and all 55 forward and 34 reversed peaks that pass the cuts at z >= 6.5 (12:52 UTC).
- All peaks are one-sector peaks. Follow-up is left to sessions F, G and the lead, the known-object check to session K. The column "Picture" is my own look at the picture and is not a verdict.

## Fields
Counts are forward/reversed at z 6.5, 7.0 and **7.5** after cuts. Depth is the median S/N of injections at V = 20.5. Known objects: V < 22, or found at z 7 or more.

| Field | Fast counts | Known, fast | Depth | Slow counts | Known, slow | Depth |
|---|---|---|---|---|---|---|


## Peaks at z >= 7.5 with no match in `search/known.py`, and all reversed peaks

| Field | Range | Search | x | y | BTJD | vx | vy | Delta au | z | V | shape | Known (search/known.py) | Picture |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


## Peaks at z >= 7.5 matched to a known object by `search/known.py`

| Field | Range | Search | x | y | BTJD | vx | vy | Delta au | z | V | shape | Known (search/known.py) | Picture |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

