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

# Results

Written 18:37 UTC, 2026-12-24. Stopped by the clock; the nights not reached are listed below.

| object, nights | nights | S/N of the sum | expected S/N | share of the expected light | positive nights | shifted sets as high, highest: A all kept | B bright ones removed | C capped at 5 (object S/N) |
|---|---|---|---|---|---|---|---|---|
| a11, main: star rule kept | 6 | 12.3 | 11.0 | 1.12 ± 0.09 | 6 | 0 of 20000, 9.3 | 0, 4.9 | 0, 4.7 (10.8) |
| a11, all nights read | 7 | 13.4 | 12.0 | 1.11 ± 0.08 | 7 | 0 of 20000, 7.9 | 0, 5.0 | 0, 5.3 (11.9) |
| a14, main: star rule kept | 10 | 12.4 | 13.4 | 0.93 ± 0.07 | 10 | 0 of 20000, 6.3 | 0, 4.6 | 0, 4.7 (12.3) |
| a14, all nights read | 11 | 12.4 | 13.5 | 0.92 ± 0.07 | 11 | 0 of 20000, 6.0 | 0, 4.7 | 0, 4.8 (12.3) |

## Single nights

| object, night | S/N | expected | share | four images | shifted places as high | star rule | nearest Gaia star | seeing | reaches 5 |
|---|---|---|---|---|---|---|---|---|---|
| a11 2020-08-28 | 5.2 | 4.8 | 1.08 ± 0.21 | 1.4, 1.5, 0.6, 0.7 | 0 of 713 | broken | G 14.4 at 11.9" | 2.5" | yes |
| a11 2020-11-22 | 4.4 | 3.5 | 1.26 ± 0.28 | 1.2, 1.4, 0.9, 1.5 | 0 of 743 | kept | G 19.5 at 14.3" | 2.2" | no |
| a11 2021-09-03 | 4.3 | 4.2 | 1.01 ± 0.24 | 1.1, 1.1, 0.9, 0.9 | 1 of 674 | kept | G 19.2 at 21.0" | 2.2" | no |
| a11 2022-01-04 | 5.7 | 4.7 | 1.21 ± 0.21 | 0.6, 1.3, 1.7, 1.2 | 0 of 743 | kept | G 20.3 at 15.7" | 2.3" | yes |
| a11 2023-02-13 | 2.8 | 4.0 | 0.70 ± 0.25 | 0.9, 0.6, 0.5, 0.8 | 3 of 801 | kept | G 19.0 at 41.2" | 2.5" | no |
| a11 2023-12-13 | 6.2 | 5.9 | 1.06 ± 0.17 | 1.1, 0.6, 1.3, 1.1 | 1 of 739 | kept | G 19.0 at 18.1" | 2.1" | yes |
| a11 2024-10-26 | 6.3 | 4.3 | 1.48 ± 0.23 | 1.7, 1.0, 1.2, 2.0 | 0 of 781 | kept | G 18.4 at 11.8" | 2.4" | yes |
| a14 2020-09-16 | 4.4 | 3.9 | 1.12 ± 0.26 | 0.7, 1.3, 1.6, 0.8 | 0 of 643 | kept | G 18.2 at 9.7" | 2.8" | no |
| a14 2020-10-19 | 4.6 | 5.3 | 0.87 ± 0.19 | 0.8, 0.7, 1.3, 0.8 | 1 of 746 | kept | G 17.3 at 27.5" | 2.2" | no |
| a14 2021-11-13 | 5.1 | 6.7 | 0.76 ± 0.15 | 0.8, 0.7, 0.8, 0.8 | 1 of 805 | kept | G 20.5 at 32.2" | 2.0" | yes |
| a14 2022-04-08 | 3.6 | 3.7 | 0.97 ± 0.27 | 1.6, 0.6, 1.4, 0.1 | 0 of 723 | kept | G 20.5 at 24.4" | 2.9" | no |
| a14 2023-02-01 | 3.4 | 3.5 | 0.99 ± 0.29 | 0.6, 0.7, 1.0, 1.5 | 2 of 830 | kept | G 20.1 at 43.4" | 2.5" | no |
| a14 2023-04-10 | 4.6 | 4.7 | 0.98 ± 0.21 | 0.5, 0.9, 1.1, 1.3 | 0 of 689 | kept | G 20.8 at 29.1" | 2.4" | no |
| a14 2023-11-02 | 1.1 | 2.4 | 0.45 ± 0.41 | 0.1, 0.1, 0.6, 0.9 | 105 of 788 | kept | G 19.8 at 22.9" | 2.8" | no |
| a14 2024-02-17 | 4.3 | 3.3 | 1.31 ± 0.31 | 2.0, 0.9, 0.7, 1.6 | 3 of 830 | kept | G 21.0 at 30.1" | 2.3" | no |
| a14 2024-04-15 | 0.5 | 1.7 | 0.29 ± 0.60 | -1.9, -1.5, 0.8, 0.6 | 251 of 825 | broken | G 16.8 at 7.5" | 2.9" | no |
| a14 2025-02-25 | 5.0 | 4.8 | 1.03 ± 0.21 | 0.9, 0.9, 1.1, 1.2 | 5 of 811 | kept | G 20.7 at 33.1" | 2.5" | no |
| a14 2025-05-10 | 1.7 | 1.9 | 0.86 ± 0.52 | 2.4, 0.8, -0.8, 1.3 | 50 of 807 | kept | G 20.6 at 85.8" | 2.6" | no |

## Not measured

- a11 2019-12-17: a star of G 15.4 covers the place, no measurement
- a11 2021-10-27: a star of G 13.0 covers the place, no measurement
- a11 2022-10-20: a star of G 12.7 covers the place, no measurement
- a11 2025-11-11: a star of G 13.2 covers the place, no measurement
- a11, planned but not reached: 2022-11-26 n34017, 2023-11-02 n34018, 2024-09-27 n34019, 2025-01-21 n34018, 2026-02-13 n34019
- a14 2026-02-15: too few images: 3 of the night, 0 reference
- a14, planned but not reached: 2024-12-10 n36058, 2025-04-18 n36056, 2025-12-17 n32063

## Does the light move inside the night? (added after the sums, not in the rule)
- a14, 8 nights: S/N 7.3, 9.7, 10.6, 10.8, 10.3, 9.5 for the motion inside the night times -1, 0, 0.5, 1, 1.5, 2.
- a11, 6 nights: S/N 11.2, 12.1, 12.3, 12.3, 12.0, 11.5 for the motion inside the night times -1, 0, 0.5, 1, 1.5, 2.

## Doubts and what was not checked
- Both objects meet the rule. The sums rest on part of the planned nights (A11 6 of 16 in the main sum, A14 10 of 15): the clock and server errors stopped the run, not the results. Four A11 nights could not be
  measured at all because a bright star covers the place.
- A14 on 2025-02-25 has S/N 4.97, shown as 5.0; it does not reach 5. A14 is not seen on 2023-11-02 and 2024-04-15, where little was expected.
- A11 on 2024-10-26 is brighter than expected (1.48 ± 0.23, 2.1 sigma). A11 on 2023-02-13 and A14 on 2021-11-13 are a little faint (1.2 and 1.6 sigma).
- A few shifted places hold bright sources; they raise the highest shifted sets of kind A to 9.3 (A11) and 6.3 (A14). No set is as high as the objects in any of the three ways.
- The motion inside the night was added after the sums. For A14 the predicted motion beats standing still by about 4.6 sigma. For A11, which moves about 1" in a night,
  it does so by only 1.8 sigma; the reversed motion is worse by about 5 sigma.
- The places come from `eph.py`, the same integrator as in the first measurement; I did not check it with another program. They agree with the tables within 0.03", except 0.08" on A11 2020-11-22, which has 3 images.
- Header time and `jd_mid` agree to 0.1 s on every night; the header sidereal time agrees to 17 s, so no day is wrong.
- Not checked: whether any of these images went into the step 2 and step 3 orbits of A11 (if so, the later A11 nights are not independent of the orbit), known asteroids at the places, implanted sources in these
  fields (the code passed that test in rounds 1 and 2), the same place in other nights, small pictures of single nights.
