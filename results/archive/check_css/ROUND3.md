# Round 3: A11 and A14 on Mt Lemmon nights

Rule written 18:27:30 UTC, 2026-12-24, before any pixel of these nights was opened. I have not read the first measurement's values. I did see the
file names, the orbit files (the "source" text of the A11 start orbit says: ZTF 2019 to 2022 only) and the tables of predicted places.

## Nights, chosen without looking at any image or result
From the tables of predicted places I drop follow-up fields (names with "u"), nights with fewer than 3 images, and nights whose field has no second night
(nothing to subtract). Of the rest I take every third night for A11 (16) and every second for A14 (15; every third would give only 10).
Order of the run: first every other one of these, then the rest, so that an early stop leaves a fair part of the list.
- A11: 2019-12-17 n32014, 2020-08-28 n34016, 2020-11-22 n32015, 2021-09-03 n34017, 2021-10-27 n34016, 2022-01-04 n32016, 2022-10-20 n34017, 2022-11-26 n34017, 2023-02-13 n34017, 2023-11-02 n34018, 2023-12-13 n34018, 2024-09-27 n34019, 2024-10-26 n34019, 2025-01-21 n34018, 2025-11-11 n34020, 2026-02-13 n34019
- A14: 2020-09-16 n45039, 2020-10-19 n45039, 2021-11-13 n45043, 2022-04-08 n45041, 2023-02-01 n43047, 2023-04-10 n43046, 2023-11-02 n38054, 2024-02-17 n40051, 2024-04-15 n40050, 2024-12-10 n36058, 2025-02-25 n36057, 2025-04-18 n36056, 2025-05-10 n36056, 2025-12-17 n32063, 2026-02-15 n32063

## Rule
- Places: computed for the header time of every image from the orbit files (A11: start orbit to 2022, step 2 for 2023, step 3 from 2024), with the integrator of the repository (`eph.py`, not mine).
- Images tied to Gaia, star shape, zero point, subtraction and noise as in `METHOD.md`, first round (Mt Lemmon settings). Reference: the 3 nearest other nights of the field with the object at least 25" away.
- S/N = flux at the exact place divided by the scatter (16 to 84 percent) of the fluxes at the shifted places (6" grid, 20" to 100" away, star rule as before). No search, no circle.
- Sum: brightness as a share of the expected one, weighted with the expected S/N of each night. **Main sum: nights whose place obeys the star rule** (Gaia star not closer than 4", 8", 20", 40" for G below 21, 18, 15, 13).
  The catalogue decides this, not the result. Second sum: all nights read.
- Shifted sets: 20000, each with one shifted place at random from every night. Shifted places on bright moving sources or residues that are not in Gaia are handled in three ways, all reported:
  A (main) they stay in; B places with |S/N| above 5 are removed; C they stay in, but every night is capped at S/N 5, for the object as well. A and C treat the object and the shifted places alike; B favours the object.
- An object counts as seen if the main sum has S/N of at least 5, no more than 1 in 1000 sets of kind A is as high, and the share agrees with 1 within 2 sigma. If only the share fails, I say so.
- Single nights: S/N at the place, and which reach 5.
- Times: header time against `jd_mid`, and against the sidereal time in the header.
