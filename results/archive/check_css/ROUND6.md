# Round 6: peak 3 (A1) on Mt Lemmon nights

Rule written 19:11:32 UTC, 2026-12-24, before any pixel of these nights was opened by me for this object.

What I knew before: my own second round measured four Mt Lemmon nights of peak 3 (S/N 5.5 to 7.4) and three Bok nights, named to me by the coordinator. The four Mt Lemmon nights are left out here.
Of the first measurement I have not read the nights or the sum. **But one line slipped through:** while looking for the brightness entry in `RULES.txt`, a text search printed the start of line 405, which holds the highest shifted-set values of
the first measurement for several objects; for peak 3 it reads "0 (7.5)". It says nothing about the S/N of the object. The choice of nights and the rule below do not use it.

## Nights, chosen without looking at any image or result
From the table of predicted places I drop follow-up fields (names with "u"), nights with fewer than 3 images, nights whose field has no second night, and the four nights measured before (60 of 67 Mt Lemmon nights stay).
The first night of every group of 4 is taken. **New: edge rule.** If the place is less than 150" from the image edge in any image of the night (column `edge_arcsec` of the image list), or if a Gaia star covers the place, the next night of the group is taken.
On the faulty night of round 5 (A4, 2020-01-07) this column reads -9" to 40", so the rule would have caught it.
- Nights (15), with the smallest edge distance: 2020-01-04 n23085 (416"), 2020-06-05 n23084 (2529"), 2021-01-14 n20086 (924"), 2021-06-01 n23084 (200"), 2022-02-15 n20087 (2090"), 2022-04-12 n23085 (184"), 2023-04-02 n20087 (2312"), 2023-05-27 n20087 (1554"), 2024-04-18 n20088 (516"), 2024-06-18 n20087 (2204"), 2025-02-11 n18090 (1022"), 2025-04-08 n20088 (1050"), 2025-06-01 n20088 (1421"), 2026-02-22 n18090 (1409"), 2026-04-12 n18090 (1162")
- Passed over because of a star: none. Because of the edge: none. 2024-03-20 was passed over because the image list has no images of that field under that date.
- The run is split into two processes; each takes every other night of the list, spread over all years.

## Rule (as in round 5)
- Places: for the header time of every image from `peak3_orbit.json` (11 DECam places; made before any Mt Lemmon or Bok image was read, by its description and the coordinator's word), with `eph.py`. Same check with my own integrator (`place2.py`).
- Expected brightness: G = r 22.4 scaled with distance (`RULES.txt`, entry on expected brightness), which is the column G_expected of the table (22.30 to 22.43 on these nights).
- Images, star shape, zero point, subtraction, noise, reference nights, S/N, star rule, sum and shifted sets (20000; A all places, main; B places above 5 removed; C capped at 5 for the object too) as in `ROUND4.md`.
- Seen if the sum at the exact places has S/N of at least 5, no more than 1 in 1000 sets of kind A is as high, and the share agrees with 1 within 2 sigma. If only the share fails, I say so.
- Motion inside the night: rate 1 must beat the still and the reversed path by at least 3. If a real source of the expected brightness would give less than 3, the test is too weak and I say so.
- Implants: mean share recovered 0.9 to 1.1. Control nights (same sky place, object elsewhere): sum within 3 sigma of 0.
- Early nights (to December 2022) and late nights (from January 2023) apart, each with its own sum and share.
- Place of the peak of the summed picture (no implants, 0.125" grid within 3", parabola): a shift from the predicted place, or between early and late, of more than 3 errors counts as a drift. The main sum stays at the exact predicted place.
- SkyBoT for all nights used, one request at a time, if time is left. A known object within 10" marks the night; the sum is then also given without it. No answer is written as no answer.
- Nights that fail in the code or lack images are listed as not read, never as a miss or a hit.

# Results

Measured 19:11 to 19:15 UTC. All 15 nights were read; none failed, none lies near an edge or a Gaia star.

**Peak 3 is seen by the rule on 15 nights that I had not measured before: S/N 11.7 (expected 11.4), share of the light 1.02 ± 0.09. Motion inside the night is not confirmed against a still path (test too weak); it is confirmed against the reversed path.**

| Sum | nights | S/N | expected | share of the light | positive | A: sets as high (highest) | B | C (object, highest) |
|---|---|---|---|---|---|---|---|---|
| Peak 3, main: star rule kept | 15 | **11.7** | 11.4 | 1.02 ± 0.09 | 15 of 15 | 0 of 20000 (4.3) | 0 (4.2) | 0 (11.4, 4.6) |
| Peak 3, early nights, to December 2022 | 6 | **8.7** | 8.6 | 1.02 ± 0.12 | 6 of 6 | 0 of 20000 (5.6) | 0 (4.0) | 0 (8.5, 4.5) |
| Peak 3, late nights, from January 2023 | 9 | **7.8** | 7.5 | 1.03 ± 0.13 | 9 of 9 | 0 of 20000 (4.5) | 0 (4.0) | 0 (7.7, 4.2) |

| Path in the night, times the predicted rate | -1 | 0 | 0.5 | 1 | 1.5 | 2 | against still (a real source would give) | against reversed (a real source would give) |
|---|---|---|---|---|---|---|---|---|
| Peak 3, main: star rule kept | 11.2 | 11.6 | 11.7 | 11.7 | 11.5 | 11.3 | 0.7 (2.2) | 3.2 (4.1) |
| Peak 3, early nights, to December 2022 | 8.6 | 8.8 | 8.8 | 8.7 | 8.6 | 8.4 | -1.2 (1.5) | 1.4 (2.9) |
| Peak 3, late nights, from January 2023 | 7.2 | 7.6 | 7.7 | 7.8 | 7.7 | 7.6 | 1.4 (1.5) | 2.9 (2.9) |

| Summed picture | nights | S/N at the predicted place | highest S/N within 3" | place of the peak, east | north | highest beyond 6", within 20" |
|---|---|---|---|---|---|---|
| all nights | 15 | 11.6 | 11.7 | +0.07" ± 0.15 | +0.13" ± 0.14 | 6.2 |
| early, to December 2022 | 6 | 8.7 | 8.7 | +0.02" ± 0.18 | +0.15" ± 0.20 | 9.0 |
| late, from January 2023 | 9 | 7.8 | 7.8 | +0.20" ± 0.26 | +0.11" ± 0.19 | 3.8 |

| Night | S/N | expected | share | four images | shifted places as high | implants, mean share | control night, S/N | nearest known object (SkyBoT) |
|---|---|---|---|---|---|---|---|---|
| 2020-01-04 | 5.4 | 4.7 | 1.14 ± 0.21 | 1.5, 0.7, 1.5, 0.9 | 0 of 833 | 0.98 ± 0.04 (25) | 2020-01-24: -0.8 | answered: nothing within 720 arcsec |
| 2020-06-05 | 1.6 | 1.3 | 1.29 ± 0.79 | 1.5, 1.2 | 43 of 824 | 1.18 ± 0.15 (25) | 2020-06-13: 0.5 | 2021 LN50, V 24.1, 688" |
| 2021-01-14 | 3.5 | 4.1 | 0.84 ± 0.24 | 0.9, 1.1, 0.6, 0.8 | 0 of 799 | 0.88 ± 0.04 (25) | 2020-12-26: 0.7 | 2010 KO118, V 23.0, 542" |
| 2021-06-01 | 4.6 | 4.8 | 0.97 ± 0.21 | 0.9, 1.4, 0.7, 0.9 | 2 of 823 | 1.04 ± 0.04 (25) | 2021-06-16: 0.7 | answered: nothing within 720 arcsec |
| 2022-02-15 | 2.7 | 2.5 | 1.06 ± 0.40 | 1.1, -1.1, 2.3, 2.2 | 7 of 822 | 0.95 ± 0.08 (25) | 2022-02-04: -0.6 | answered: nothing within 720 arcsec |
| 2022-04-12 | 2.0 | 1.7 | 1.21 ± 0.60 | 1.7, 1.9, 1.4, -0.0 | 35 of 831 | 1.30 ± 0.17 (22) | 2022-04-27: -0.1 | answered: nothing within 720 arcsec |
| 2023-04-02 | 1.1 | 1.5 | 0.74 ± 0.67 | -1.1, -0.3, 2.4, 2.0 | 105 of 823 | 0.93 ± 0.14 (25) | 2023-04-14: 1.1 | answered: nothing within 720 arcsec |
| 2023-05-27 | 3.0 | 3.9 | 0.78 ± 0.26 | 1.5, -0.0, 0.7, 1.0 | 3 of 827 | 0.93 ± 0.05 (25) | 2023-05-13: 1.2 | 2002 CE147, V 19.5, 590" |
| 2024-04-18 | 1.4 | 1.6 | 0.88 ± 0.64 | 1.2, 0.2, 0.2, 2.4 | 57 of 752 | 0.91 ± 0.14 (25) | 2024-03-19: -0.9 | 2022 XS9, V 21.5, 662" |
| 2024-06-18 | 3.0 | 2.6 | 1.17 ± 0.39 | 0.3, 1.8, 1.4, 1.2 | 2 of 811 | 0.95 ± 0.06 (25) | 2024-06-02: -0.5 | 2025 MD166, V 22.5, 568" |
| 2025-02-11 | 2.1 | 1.8 | 1.16 ± 0.56 | 2.9, -0.7, 2.3, -0.5 | 19 of 815 | 0.87 ± 0.09 (25) | 2025-02-05: -1.3 | 2020 JT15, V 22.1, 528" |
| 2025-04-08 | 2.6 | 2.2 | 1.18 ± 0.46 | 1.2, 1.1, 2.0, 0.5 | 8 of 756 | 1.07 ± 0.09 (24) | 2025-04-23: -1.0 | answered: nothing within 720 arcsec |
| 2025-06-01 | 1.2 | 2.7 | 0.46 ± 0.37 | 1.7, 0.0, -0.1, 0.5 | 98 of 788 | 0.88 ± 0.09 (25) | 2025-06-09: -0.1 | answered: nothing within 720 arcsec |
| 2026-02-22 | 2.8 | 2.3 | 1.24 ± 0.44 | 0.9, 1.0, 2.7, 0.8 | 4 of 817 | 1.02 ± 0.09 (25) | 2026-03-01: 0.4 | 2009 BK155, V 21.0, 232" |
| 2026-04-12 | 5.2 | 3.1 | 1.65 ± 0.32 | 1.9, 1.2, 2.4, 1.2 | 0 of 829 | 1.09 ± 0.07 (25) | 2026-04-24: -1.2 | 2011 QT104, V 22.5, 692" |

Correction to the list of nights above: 2024-03-20 was passed over because the table gives a date one day off; the image list has these four images under 2024-03-19. The next night of the group was taken. This was decided before any pixel.

## Conditions of the rule
- S/N of at least 5: 11.7. Passed. 15 of 15 nights are positive.
- Shifted sets: 0 of 20000 as high in all three ways. Passed. In a run of 1000000 sets of kind A, made after the rule, none was as high (highest 6.0).
- Share of the light: 1.02 ± 0.09. Passed. Early nights 1.02 ± 0.12, late nights 1.03 ± 0.13; each half passes S/N 5 alone (8.7 and 7.8).
- Motion inside the night: rate 1 beats the reversed path by 3.2 (a real source would give 4.1). Passed. It beats the still path by only 0.7 (a real source would give 2.2): by the rule **too weak**, not failed.
  In the early nights alone the still path is even a little higher than the predicted one (8.8 against 8.7). The difference between the two paths is about 1 sigma from what a moving source would give and about 1.2 sigma from what a still source would give, so this test does not decide.
- Control nights (same sky place, object elsewhere): S/N -0.4, share -0.03 ± 0.08; none of the 15 is further from 0 than S/N 1.3. Passed. This is what speaks against a still source.
- Implants: mean share 1.00 ± 0.02 (371). Passed. Single nights run from 0.87 to 1.30.
- Single nights at 5 or more: 2020-01-04 (5.4) and 2026-04-12 (5.2).
- Drift: the peak lies 0.07" ± 0.15 east and 0.13" ± 0.14 north of the predicted place; early 0.02" and 0.15", late 0.20" and 0.11", errors 0.2" to 0.3". No drift.
- Known objects: SkyBoT answered for all 15 nights, one request at a time. The nearest known object is 232" away (2009 BK155, 2026-02-22). No night is marked.
- Times: header time equals `jd_mid` in all nights; sidereal time agrees to 15 to 17 s as before. Places: my own integrator agrees with `eph.py` to 0.002" on all nights; the table of places agrees to 0.03".

## Doubts
- 2020-06-05: two of the four images are almost saturated by the bright sky (about 64000 counts) and were dropped by the code. The night has little weight (expected S/N 1.3).
- The summed picture shows a second source 17" from the object (13" east, 11" south), S/N 6.2 in all nights and 9.0 in the early nights. It comes from one night, 2021-06-01 (S/N 12.2).
  I looked at the single images after the sum: it does not move in 22 minutes and is there on other nights too, brighter on this night. So it is a fixed source of changing brightness, not in the Gaia table, and not a moving object. It is too far away to add light at the place of the object.
- One shifted place on 2022-04-12 has S/N 11.8 (not identified). It stays in the sets of kind A.
- 2026-04-12 is brighter than expected (1.65 ± 0.32, 2 sigma). The scatter between nights is within the noise (chi squared 9.0 for 14). Without this night: S/N 10.6, share 0.97 ± 0.09. Without both nights that reach 5: S/N 9.2, share 0.93 ± 0.10. Both are choices made after looking.
- Same public images, orbit and image server as the first measurement; only the code is separate. That the orbit was made before any Mt Lemmon or Bok image was read is taken from the coordinator and the note in the file.
- Not done: the other 45 usable nights, reversed tracks across nights, colours.
