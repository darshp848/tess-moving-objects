# Round 4: A13 and A5 on Mt Lemmon nights

Rule written 18:41:54 UTC, 2026-12-24, before any pixel of these nights was opened by me. I have not read the first measurement's values. I did see the
orbit files with their "source" texts and the tables of predicted places. The Gaia catalogue (no image) was read for the places before the choice.

## Nights, chosen without looking at any image or result
From the tables of predicted places I drop follow-up fields (names with "u"), nights with fewer than 3 images, and nights whose field has no second night.
Of the rest I take the first night of every group of 3 (A13, 38 usable nights) or of every group of 4 (A5, 55 usable nights). **New against round 3:** if a Gaia star
covers the place (star rule below), the next night of the group is taken instead. Order of the run: every other one first, then the rest.
- A13 (13): 2020-01-19 n40042, 2020-11-28 n40043, 2021-01-31 n40042, 2021-03-31 n40042, 2021-11-04 n38045, 2022-01-21 n40043, 2022-11-25 n38046, 2023-10-21 n38047, 2024-03-31 n38046, 2024-10-26 n38048, 2025-01-21 n38047, 2025-04-16 n38047, 2026-03-07 n38048
- A13 passed over because of a star: none
- A5 (13): 2019-12-21 n05053, 2020-02-16 n05052, 2020-11-25 n03053, 2021-02-07 n03053, 2022-02-07 n03053, 2022-04-14 n03053, 2022-12-19 n03054, 2024-01-14 n01055, 2024-10-31 n01055, 2025-02-04 n01055, 2025-03-25 n01055, 2025-12-12 n01056, 2026-03-19 n01055
- A5 passed over because of a star: 2022-01-25, 2023-04-17, 2023-11-06, 2023-11-07, 2023-12-06, 2025-02-01, 2026-03-12

## Rule (as in round 3; additions are marked)
- Places: for the header time of every image from the orbit files (A13: one orbit; A5: start orbit to March 2021, DECam orbit from July 2021), with `eph.py` of the repository (not mine). No Mt Lemmon night is in these orbits.
- Images tied to Gaia, star shape, zero point, subtraction and noise as in `METHOD.md`, first round. Reference: the 3 nearest other nights of the field with the object at least 25" away.
- S/N = flux at the exact place divided by the scatter (16 to 84 percent) of the fluxes at the shifted places (6" grid, 20" to 100" away, star rule). No search, no circle.
- Sum: brightness as a share of the expected one, weighted with the expected S/N. Main sum: nights that obey the star rule (Gaia star not closer than 4", 8", 20", 40" for G below 21, 18, 15, 13). Second sum: all nights read. A5 also for each orbit alone.
- Shifted sets: 20000, one shifted place from every night; A (main) all places stay in; B places with |S/N| above 5 removed; C every night capped at 5, for the object as well.
- Seen if the main sum has S/N of at least 5, no more than 1 in 1000 sets of kind A is as high, and the share agrees with 1 within 2 sigma. If only the share fails, I say so.
- **New: motion inside the night is part of the rule.** The same nights are summed with the path in the night run at -1, 0, 0.5, 1, 1.5 and 2 times the predicted rate, around the same middle place. Size of a difference: square root of (S/N squared at rate 1 minus S/N squared at the other rate).
  Motion counts as confirmed if rate 1 beats both the still path and the reversed path by at least 3. The size that a real source of the expected brightness would give is computed with the star shape and written beside it; if that is below 3, the test is too weak and I say so instead of calling it failed.
- **New: implants** of the expected brightness, moving like the object, 130" to 250" away, put into the images before the subtraction, in every night. Mean share recovered should be 0.9 to 1.1.
- **New: control night.** The same sky place in the nearest other night of the field, when the object is elsewhere, with the remaining nights as reference. The sum of these should agree with 0 within 3 sigma.
- Single nights: S/N at the place, and which reach 5. Times: header time against `jd_mid` and against the sidereal time in the header.
- Nights that fail in the code or lack images are listed and count as not read, never as a miss or a hit.

# Results

Measured 18:42 to 18:47 UTC. All 13 nights of each object were read; none failed in the code, none was lost to a star. 
**Both objects are seen by the rule, except that motion inside the night is not confirmed against a still path (test too weak, see below).**

| Sum | nights | S/N | expected | share of the light | positive | A: sets as high (highest) | B | C (object, highest) |
|---|---|---|---|---|---|---|---|---|
| A13, main: star rule kept | 13 | **11.7** | 12.6 | 0.93 ± 0.08 | 13 of 13 | 0 of 20000 (10.5) | 0 (4.1) | 0 (11.1, 4.3) |
| A5, main: star rule kept | 13 | **13.0** | 13.9 | 0.94 ± 0.07 | 13 of 13 | 0 of 20000 (3.6) | 0 (4.5) | 0 (12.2, 5.5) |
| A5, start orbit, to March 2021 | 4 | **8.9** | 9.6 | 0.93 ± 0.10 | 4 of 4 | 0 of 20000 (3.9) | 0 (3.9) | 0 (7.7, 4.4) |
| A5, DECam orbit, from July 2021 | 9 | **9.5** | 10.1 | 0.95 ± 0.10 | 9 of 9 | 0 of 20000 (3.7) | 0 (4.2) | 0 (9.5, 3.8) |

| Path in the night, times the predicted rate | -1 | 0 | 0.5 | 1 | 1.5 | 2 | against still (a real source would give) | against reversed (a real source would give) |
|---|---|---|---|---|---|---|---|---|
| A13 | 10.7 | 11.4 | 11.6 | 11.7 | 11.7 | 11.6 | 2.8 (2.5) | 4.6 (4.5) |
| A5 | 11.8 | 12.7 | 13.0 | 13.0 | 13.0 | 12.9 | 2.9 (2.9) | 5.5 (5.5) |

| Night | S/N | expected | share | four images | shifted places as high | implants, mean share | control night, S/N |
|---|---|---|---|---|---|---|---|
| A13 2020-01-19 | 3.1 | 4.5 | 0.70 ± 0.22 | 0.4, 0.3, 0.9, 1.1 | 16 of 561 | 0.95 ± 0.04 (25) | 2021-01-31: -0.0 |
| A13 2020-11-28 | 1.5 | 1.7 | 0.86 ± 0.58 | 1.1, 1.5, -0.1, 1.0 | 41 of 801 | 1.00 ± 0.11 (24) | 2020-12-19: -1.6 |
| A13 2021-01-31 | 2.5 | 2.4 | 1.08 ± 0.42 | 0.4, 0.9, 2.3, 0.7 | 4 of 768 | 1.06 ± 0.07 (25) | 2021-02-15: -1.5 |
| A13 2021-03-31 | 2.2 | 4.3 | 0.51 ± 0.23 | 0.0, 0.1, 1.6, 0.6 | 8 of 812 | 1.00 ± 0.04 (25) | 2021-04-14: 0.4 |
| A13 2021-11-04 | 5.8 | 4.8 | 1.23 ± 0.21 | 1.3, 1.3, 1.3, 1.1 | 2 of 816 | 1.02 ± 0.04 (25) | 2021-10-24: -0.1 |
| A13 2022-01-21 | 6.4 | 3.0 | 2.12 ± 0.33 | 1.9, 2.0, 2.0, 2.5 | 0 of 819 | 1.07 ± 0.07 (25) | 2022-02-07: 0.1 |
| A13 2022-11-25 | 1.5 | 2.8 | 0.54 ± 0.36 | 0.8, 0.7, 0.7, 0.1 | 41 of 785 | 0.93 ± 0.08 (25) | 2024-02-17: 0.7 |
| A13 2023-10-21 | 2.6 | 3.5 | 0.75 ± 0.29 | 0.3, 1.2, 1.2, 0.2 | 0 of 771 | 1.07 ± 0.06 (25) | 2025-01-21: -0.3 |
| A13 2024-03-31 | 4.0 | 3.9 | 1.03 ± 0.25 | 1.6, 0.5, 1.2, 0.9 | 0 of 783 | 0.95 ± 0.04 (25) | 2024-03-12: -0.4 |
| A13 2024-10-26 | 3.5 | 4.4 | 0.79 ± 0.23 | 0.5, 0.8, 1.0, 0.9 | 3 of 788 | 1.00 ± 0.04 (25) | 2024-10-13: 0.5 |
| A13 2025-01-21 | 3.8 | 3.9 | 0.98 ± 0.26 | 1.1, 1.5, 1.4, -0.3 | 0 of 796 | 1.04 ± 0.06 (25) | 2025-02-24: 0.8 |
| A13 2025-04-16 | 3.3 | 1.9 | 1.68 ± 0.52 | 1.3, 3.6, 1.8, 1.3 | 4 of 801 | 0.89 ± 0.09 (24) | 2025-03-19: 1.2 |
| A13 2026-03-07 | 1.3 | 2.6 | 0.48 ± 0.38 | -0.3, 0.8, 1.0, 0.7 | 74 of 776 | 1.08 ± 0.05 (25) | 2026-03-25: -1.0 |
| A5 2019-12-21 | 3.8 | 4.0 | 0.95 ± 0.25 | 1.3, 0.8, 1.0, 0.6 | 0 of 673 | 0.97 ± 0.04 (25) | 2020-01-07: 0.0 |
| A5 2020-02-16 | 6.8 | 6.4 | 1.06 ± 0.16 | 1.1, 0.7, 1.5, 1.0 | 0 of 663 | 1.02 ± 0.04 (25) | 2020-02-01: -0.4 |
| A5 2020-11-25 | 0.9 | 2.6 | 0.33 ± 0.39 | 0.7, 0.8, 0.1, -0.3 | 103 of 510 | 1.16 ± 0.11 (25) | 2020-11-16: 1.1 |
| A5 2021-02-07 | 4.6 | 5.4 | 0.86 ± 0.19 | 1.1, 0.7, 0.9, 0.7 | 0 of 690 | 1.02 ± 0.03 (25) | 2021-01-22: -1.1 |
| A5 2022-02-07 | 2.9 | 3.0 | 0.95 ± 0.33 | 0.9, 1.0, 1.2, 0.7 | 1 of 582 | 1.03 ± 0.05 (25) | 2022-01-25: 0.6 |
| A5 2022-04-14 | 0.3 | 2.3 | 0.14 ± 0.44 | -1.4, 0.9, 0.7, 0.4 | 278 of 705 | 1.00 ± 0.08 (25) | 2022-03-04: 2.7 |
| A5 2022-12-19 | 4.8 | 2.8 | 1.68 ± 0.35 | 1.3, 1.5, 2.3, 2.1 | 0 of 723 | 0.85 ± 0.07 (24) | 2022-12-01: -0.5 |
| A5 2024-01-14 | 1.8 | 2.5 | 0.73 ± 0.40 | 0.4, 0.6, 1.6, 0.4 | 16 of 665 | 1.01 ± 0.10 (25) | 2023-12-06: -0.6 |
| A5 2024-10-31 | 3.1 | 4.3 | 0.72 ± 0.23 | 0.6, 1.5, 0.1, 0.8 | 0 of 610 | 0.95 ± 0.04 (25) | 2024-10-06: 0.6 |
| A5 2025-02-04 | 2.6 | 3.1 | 0.84 ± 0.32 | 0.8, 1.1, 1.5, 0.1 | 9 of 612 | 0.99 ± 0.07 (24) | 2025-02-06: -0.7 |
| A5 2025-03-25 | 4.8 | 4.8 | 1.01 ± 0.21 | 1.3, 0.5, 1.3, 0.9 | 0 of 532 | 1.03 ± 0.05 (24) | 2025-04-09: -0.7 |
| A5 2025-12-12 | 4.0 | 3.2 | 1.23 ± 0.31 | 1.6, 0.6, 1.4, 1.4 | 1 of 709 | 1.01 ± 0.07 (25) | 2025-12-01: 0.8 |
| A5 2026-03-19 | 3.3 | 3.4 | 0.97 ± 0.30 | -0.6, 1.3, 1.3, 1.8 | 1 of 587 | 0.89 ± 0.06 (25) | 2026-03-12: 1.0 |

## Conditions of the rule
- S/N of at least 5: A13 11.7, A5 13.0. Passed. No shifted set of 20000 is as high in any of the three ways. Passed.
- Share of the light: A13 0.93 ± 0.08, A5 0.94 ± 0.07, both within 1 sigma of 1. Passed. Both A5 orbits pass alone (0.93 ± 0.10 and 0.95 ± 0.10).
- Motion inside the night: rate 1 beats the reversed path by 4.6 (A13) and 5.5 (A5). Passed. It beats a still path by only 2.8 and 2.9, below the 3 of the rule.
  A real source of the expected brightness would give 2.5 and 2.9, so by the rule this test is **too weak**, not failed. Motion inside the night is **not confirmed** against a still source. What speaks against a still source is the control nights below.
- Implants: mean share 1.01 ± 0.02 (A13, 323) and 1.00 ± 0.02 (A5, 322). Passed. Single nights run from 0.85 to 1.16.
- Control nights (same sky place, object elsewhere): sum S/N -0.5 (A13) and 0.4 (A5), share -0.04 ± 0.08 and 0.03 ± 0.08. Passed. One of 26 is at 2.7 (A5 place of 2022-04-14, on 2022-03-04).
- Single nights at 5 or more: A13 2021-11-04 (5.8) and 2022-01-21 (6.4); A5 2020-02-16 (6.8). All other nights are below 5 and prove nothing alone.
- Times: header time equals `jd_mid` in all nights; sidereal time in the header agrees to 15 to 17 s, the same in all nights.

## Places checked with a second integrator (`place2.py`, `round4_places_check.json`)
Own Runge-Kutta of 4th order with fixed steps, planets and Earth from the analytic series in astropy instead of the DE440 file, own masses, own observer place and light time.
Largest difference to `eph.py` over all 26 nights: 0.005". Half the step changes nothing (below 0.000001").
My first version of this check showed differences up to 193". That was an error in my check (nights after the epoch were extrapolated from the first night), not in `eph.py`; it is noted in the code.
This check covers the way from orbit to place. It does not test the orbits themselves; the pictures do.

## After the rule: pictures (`pic4.py`, `round4_pictures.png`, `round4_pictures.json`)
The images were subtracted again without implants and summed along the predicted path. The peak lies 0.25" from the predicted place for both objects (0.25" is the step of the grid).
Highest value more than 6" away, within 20": 2.8 (A13) and 3.1 (A5). The shares are the same as with implants.

## Doubts
- A13 2022-01-21 is twice as bright as expected (2.12 ± 0.33, all four images 1.9 to 2.5). The scatter between the A13 nights is larger than the noise allows (chi squared 24.9 for 12, chance 1.6 percent). Without this night, a choice made after looking: S/N 10.5, share 0.86 ± 0.08.
  With the scatter included the A13 error is nearer 0.11. The control night there is empty (S/N 0.1). The cause is not known.
- SkyBoT names no known object within 250" on the three nights with a share above 1.6 (A13 2022-01-21 and 2025-04-16, A5 2022-12-19). The other 23 nights were not asked. My first request run gave "no answer" because of an error in my code.
- A13: the highest shifted set (10.5) comes close to the object because of one shifted place with S/N 24.9 on 2021-03-31, a source I did not identify. In a run of 200000 sets, made after the rule, the highest was 12.2, above the object. With that place removed (B) or capped (C) the highest are 4.1 and 4.3.
- A5 2022-04-14 (S/N 0.3, expected 2.3) and 2020-11-25 (0.9, expected 2.6) show next to nothing. Both are within 2 sigma of the expected light.
- That no Mt Lemmon night is in the orbits is taken from the text in the orbit files; I did not check it. The expected brightness is also taken from the task.
- Both measurements use the same public images, the same orbits and the same image server. The codes are separate, the data are not.
- Not done: the nights not chosen (25 of 38 for A13, 42 of 55 for A5), reversed tracks across nights, colours, any search for a better orbit.
