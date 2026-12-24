# STATUS, survey worker C (24 Dec 2026)

Updated 10:50 UTC. **Part C is running**, code commit 35ee0c5, order of `FIELDS.csv`.

Known-object check on S19 1-2 passed: fast range identical to the lead's result, all saved peaks the same.
Linking tool: `tools/c/README.md`.

## Fields
Counts after cuts at z >= 6.5 / 7 / 7.5. Depth is the median S/N of V 20.5 injections.

| Field | Range | Forward | Reversed | Depth | Flag |
|---|---|---|---|---|---|
| S22 1-3 | fast | 24 / 4 / 0 | 25 / 3 / 1 | 28.9 |  |
| S22 1-3 | slow | 4 / 2 / 1 | 7 / 3 / 1 | 20.78 |  |
| S3 1-3 | fast | not finished | | | |
| S3 1-3 | slow | not finished | | | |

- Sum, fast: forward 24 / 4 / 0, reversed 25 / 3 / 1
- Sum, slow: forward 4 / 2 / 1, reversed 7 / 3 / 1

## Peaks at z >= 7.5
Also in `results/part-c/peaks_7p5.csv` with sky position, time and distance. One sector only: these are peaks.
Known objects: worker D's tool, rebuilt here from MPC orbits, JPL comets and MPC isolated tracklets. Its extra list of recently reported objects without a designation is not included here.

| Field | Range | Direction | x, y | vx, vy | z | V | Known object | Note |
|---|---|---|---|---|---|---|---|---|
| S22 1-3 | fast | rev | 1532.8, 591.9 | 11.08, 1.17 | 7.7 | 22.7 | nothing known |  |
| S22 1-3 | slow | fwd | 1919.8, 370.0 | -3.63, -0.0 | 8.9 | 22.3 | MATCH (553893) 2012 BW154 V 21.6; WEAK 2015 FU561 V 23.1; WEAK 2025 MM66 V 23.9; WEAK 2026 DH65 V 23.8; WEAK 2026 DC69 V 22.8; WEAK 2026 DS88 V 24.0; WEAK 2026 GG25 V 23.1; WEAK 2000 CN104 V 23.2 |  |
| S22 1-3 | slow | rev | 1593.9, 1175.0 | 2.11, 0.07 | 8.4 | 20.8 | nothing known |  |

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
