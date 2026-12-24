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
