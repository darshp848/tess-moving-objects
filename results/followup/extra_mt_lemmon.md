# More objects in the Mt Lemmon survey images

Session A, 24 December 2026, 19:09 UTC. An extra outside the task of this session: time was left, no other session uses this archive, and the advice of 17:55 UTC on `lead` asked for it. Made by AI agents; no astronomer has reviewed it. **A second code, on part of the nights, sees A11, A14, A13 and A5. For A4 it finds light at the place, but less than its rule asks. A21 was measured with one code only.** Nothing was sent to anyone.

Images: Catalina Sky Survey, 1.5 m telescope G96 (and a few of the 1.0 m telescope I52 beside it) on Mt Lemmon, no filter, mostly four images of 30 s a night, from the public CATCH service of the NASA Planetary Data System. Program, tests on known objects and doubts: `ARCHIVE-HUNT.md`. Rules and places were pushed before the pixels they apply to (`results/archive/RULES.txt`, from "EXTRA", 17:57 UTC, on; places `results/archive/a*_css_places*.csv`). No start orbit holds a Catalina image.

| Object | Nights measured (counted) | S/N of the sum (expected) | Share of the expected light | Nights with positive light | Shifted sets as high; the same without places on bright sources, and the highest | Nights that pass alone |
|---|---|---|---|---|---|---|
| A14 | 44 (42) | 22.9 (24.1) | 0.95 ± 0.04 | 41 of 42 | 0 of 1000; 0, highest 3.2 | 8: 2021-01-14, 2021-11-03, 2021-11-13, 2022-02-20, 2023-02-10, 2023-04-10, 2026-02-25, 2026-05-10 |
| A11 | 52 (43) | 30.6 (26.1) | 1.17 ± 0.04 | 43 of 43 | 1 of 1000; 0, highest 3.4 | 16: 2020-01-20, 2021-01-12, 2021-09-15, 2021-10-17, 2021-11-05, 2021-11-28, 2022-01-04, 2022-12-16, 2023-11-03, 2023-12-03, 2023-12-13, 2024-09-05, 2024-09-08, 2024-09-27, 2024-09-30, 2024-10-26 |
| A13 | 40 (36) | 17.2 (19.5) | 0.88 ± 0.05 | 36 of 36 | 0 of 1000; 0, highest 3.0 | 3: 2020-12-19, 2021-02-15, 2024-03-12 |
| A4 | 53 (42) | 13.0 (15.9) | 0.81 ± 0.06 | 38 of 42 | 3 of 1000; 0, highest 3.3 | 1: 2023-02-28 |
| A5 | 57 (45) | 26.9 (25.4) | 1.06 ± 0.04 | 45 of 45 | 1 of 1000; 0, highest 3.7 | 13: 2020-01-27, 2020-02-01, 2020-02-16, 2020-10-16, 2020-11-16, 2021-12-02, 2022-11-19, 2023-02-12, 2024-04-12, 2025-02-20, 2025-03-25, 2025-12-16, 2026-03-12 |
| A21 | 3 (1) | 1.3 (3.9) | 0.33 ± 0.25 | 1 of 1 | 46 of 700 | 0 |

## A14 (S20 1-2 fast, 737.8, 731.7), a Centaur by its orbit
Start orbit: `n1_orbit.json` of branch `lead` (CFHT 2009, BASS 2018, ZTF 2018 to 2024). It gives all places.

- **Sum at the exact predicted places, no search:** 42 nights, S/N **22.9** where 24.1 is expected; 0.95 ± 0.04 of the expected light; positive on 41 of 42 nights.
- The nights that do not pass alone: 34 nights, S/N **17.4** where 19.5 is expected; 0.89 ± 0.05 of the expected light; positive on 33 of 34 nights.
- 44 nights measured, 2 not counted in the sum (a star or fixed light at the place). **8 nights pass alone.**
- The highest shifted set, 22.5, comes from one night (2026-05-10) on which that shifted place is on a bright source; without that night it gives 0.0.
- **Independent check** (an agent with its own code, a rule written before its pixels, and nights chosen without knowing these results; `results/archive/check_css/ROUND3.md`): S/N 12.4 from 10 nights (13.4 expected), positive on 10 of 10, none of 20,000 shifted sets as high (highest 6.3). The predicted motion inside the nights fits better than none by about 4.6 sigma (this test was added after the sums). One single night reaches 5 there, 2021-11-13 (5.1). It reached 11 of 15 planned nights.
- The orbit gives every place from 2020 to 2026 and was not changed.
- Shifted sets: none of 1000 as high, highest 22.5. Without the 5 places where a single night holds more than 15 sigma, so a bright source (after the fact): none as high, highest 3.2.
- The orbit with the passing nights added: a 26.8283 ± 0.0007 au (before 26.8281 ± 0.0014); chi2 of the new places 24.3 for 16 numbers. Errors from the fit alone.

| Middle (UTC) | Station | RA (deg) | Dec (deg) | Error (") | S/N (expected) | Offset E, N (") | G |
|---|---|---|---|---|---|---|---|
| 2021-01-14 06:38:49 | G96 | 116.33432 | +48.13037 | 0.28 | 6.7 (5.5) | +0.02, -0.35 | 21.7 |
| 2021-11-03 10:44:30 | G96 | 129.87533 | +44.56386 | 0.31 | 5.7 (5.9) | +0.50, +0.03 | 22.1 |
| 2021-11-13 10:56:49 | G96 | 130.00111 | +44.81824 | 0.30 | 5.3 (6.5) | +0.45, +0.20 | 22.3 |
| 2022-02-20 05:06:08 | G96 | 125.23518 | +46.50586 | 0.29 | 6.2 (4.7) | +0.19, +0.28 | 21.7 |
| 2023-02-10 06:57:05 | G96 | 136.17732 | +44.00172 | 0.35 | 5.6 (3.6) | -0.82, +0.02 | 21.6 |
| 2023-04-10 04:26:08 | G96 | 133.70511 | +43.29001 | 0.34 | 5.1 (4.9) | +0.00, -0.39 | 22.1 |
| 2026-02-25 05:24:40 | G96 | 159.08237 | +33.26728 | 0.33 | 6.3 (4.3) | +0.47, +0.20 | 21.9 |
| 2026-05-10 04:27:55 | G96 | 156.49929 | +32.65548 | 0.35 | 5.0 (3.8) | +0.00, +1.00 | 22.2 |

All nights, S/N at the exact place / expected ("star": not counted, a star or fixed light there): 2020-01-18 star, 2020-09-16 4.8/4.1, 2020-10-05 3.2/3.2, 2020-10-19 4.5/5.4, 2020-11-21 5.1/5.3, 2021-01-14 6.4/5.5, 2021-03-04 3.4/5.0, 2021-11-03 5.4/5.9, 2021-11-13 4.9/6.5, 2022-01-11 3.4/3.3, 2022-02-20 6.0/4.7, 2022-03-25 4.1/5.9, 2022-04-08 2.5/3.2, 2022-04-21 5.5/4.5, 2022-06-04 0.7/1.8, 2022-11-25 3.7/3.5, 2023-02-01 4.4/3.5, 2023-02-10 5.4/3.6, 2023-04-10 4.9/4.9, 2023-04-24 2.4/4.6, 2023-11-02 1.4/2.6, 2023-12-18 3.2/4.1, 2024-02-17 3.6/3.4, 2024-03-11 4.2/2.8, 2024-04-15 2.5/1.8, 2024-04-26 2.1/2.2, 2024-11-12 1.4/3.8, 2024-12-10 4.6/4.0, 2025-01-21 4.3/2.1, 2025-02-25 2.6/3.9, 2025-03-20 2.5/2.8, 2025-04-18 3.3/2.8, 2025-05-01 0.8/1.9, 2025-05-10 1.3/1.8, 2025-11-04 1.2/2.1, 2025-12-17 star, 2026-01-21 2.2/1.4, 2026-01-30 2.1/2.1, 2026-02-15 0.6/1.7, 2026-02-15 -1.0/1.4, 2026-02-25 6.0/4.3, 2026-03-18 0.5/1.1, 2026-04-17 3.4/2.5, 2026-05-10 4.1/3.8.

## A11 (S18 1-3 slow, 867.1, 1973.5)
Start orbit: `s0018_867_1974_ztf.json` of branch `survey-e` (ZTF, July 2019 to March 2022). It gives the places to December 2022. Later places come from steps (change 5 of the rule): the orbit is fitted again to the nights already read, the next places are pushed, then the next nights are read.

- **Sum at the exact predicted places, no search:** 43 nights, S/N **30.6** where 26.1 is expected; 1.17 ± 0.04 of the expected light; positive on 43 of 43 nights.
- The nights that do not pass alone: 27 nights, S/N **18.5** where 17.1 is expected; 1.08 ± 0.06 of the expected light; positive on 27 of 27 nights.
- 52 nights measured, 9 not counted in the sum (a star or fixed light at the place). **16 nights pass alone.**
- The 11 nights of 2024 to 2026, at places from an orbit that holds none of them: S/N 15.8 where 13.0 is expected, positive on 11 of 11. The 20 nights from 2023 on, each at places made from earlier nights only: 21.1 (18.1 expected), 20 of 20. Both without the two-image set named below.
- **One set is too bright and is not trusted:** 2025-10-01, field with two images, S/N 7.8 where 2.0 is expected, peak 1.5" south. No rule excludes it, so it is in the sum above. Without it: 41 nights, S/N 30.1 (26.0 expected), 1.16 of the expected light.
- **Independent check** (an agent with its own code, a rule written before its pixels, and nights chosen without knowing these results; `results/archive/check_css/ROUND3.md`): S/N 12.3 from 6 nights (11.0 expected), positive on 6 of 6, none of 20,000 shifted sets as high (highest 9.3). Four single nights reach 5 there (2020-08-28, 2022-01-04, 2023-12-13, 2024-10-26). The motion inside a night is not shown (1.8 sigma). It reached 7 of 16 planned nights; four have a bright star at the place, five were stopped by the clock and by server errors.
- **The start orbit drifted, and the later nights follow the corrected one.** The offset to the east grew from 0.2" in 2021 to 0.8" at the end of 2022. The orbit fitted to the nights up to 2022 was pushed before the nights of 2023 were read, and the orbit fitted up to 2023 before those of 2024 to 2026. So the place that `survey-e` predicts is about 3.9" too far west in January 2026 and 5.7" in January 2027.
- Bok 2.3 m telescope, 23 January 2025, four images of 30 s through thin cloud: S/N 7.0, G 21.8, 0.09" east and 0.25" north of the place predicted from the nights up to 2023; single images 4.3, 0.7, 5.1, 4.2. **Not counted:** the peak had been seen in a wide look before this place was made, 15 of 1000 empty places do as well, and no other Bok night shows whether fixed light is there (the Pan-STARRS catalogue lists nothing within 4").
- Two nights come from the 1.0 m telescope I52 (2021-12-01 and 2021-12-12). Their list time was one day late. At the right date they give S/N 3.8 and 4.4.
- **Orbit from all of it** (`results/archive/a11_orbit_all.json`: 32 Mt Lemmon nights with S/N 3.5 or more, without the untrusted set, and three places of the ZTF orbit): a 54.334 ± 0.008 au, e 0.3551, tilt 16.885 deg, closest 35.040 au; chi2 60.1 for 70 numbers. The three clear Bok images, not in the fit, lie within 0.5" of it.
- **Where to point:** `results/archive/a11_finding_2027.csv`. On 1 January 2027, 0 h UTC: RA 03:28:42.7, Dec +35:08:08, r about 22.2, error 0.4" x 0.2", 136 deg from the Sun.
- 2025-11-11 gave a program error (a star of G 13 at the place). 2026-02-13 was read at 18:40 UTC and shows nothing: the stars are 7.5" wide.
- Shifted sets: 1 of 1000 as high, highest 49.6. Without the 9 places where a single night holds more than 15 sigma, so a bright source (after the fact): none as high, highest 3.4.
- Read at a time one day off by mistake (a wrong list date), so at a wrong place: 2021-12-02 S/N 0.4 (4.7 expected at the right place), 2021-12-13 S/N 2.7 (3.5 expected at the right place).

| Middle (UTC) | Station | RA (deg) | Dec (deg) | Error (") | S/N (expected) | Offset E, N (") | G |
|---|---|---|---|---|---|---|---|
| 2020-01-20 03:12:03 | G96 | 35.34521 | +31.80782 | 0.28 | 6.0 (4.7) | +0.20, -0.10 | 22.0 |
| 2021-01-12 02:19:05 | G96 | 37.61353 | +32.44480 | 0.39 | 5.2 (3.8) | +0.32, +0.26 | 21.9 |
| 2021-09-15 10:48:29 | G96 | 42.34420 | +33.74890 | 0.30 | 5.7 (5.0) | +0.13, +0.05 | 22.1 |
| 2021-10-17 07:33:28 | G96 | 41.71315 | +33.74178 | 0.33 | 5.2 (4.2) | +0.30, +0.41 | 21.9 |
| 2021-11-05 06:34:59 | G96 | 41.22180 | +33.64313 | 0.26 | 7.0 (5.9) | +0.34, +0.44 | 22.0 |
| 2021-11-28 04:23:16 | G96 | 40.63136 | +33.44930 | 0.25 | 8.5 (4.5) | +0.05, +0.41 | 21.5 |
| 2022-01-04 04:16:34 | G96 | 39.98086 | +33.06189 | 0.29 | 6.4 (4.8) | +0.44, +0.54 | 21.9 |
| 2022-12-16 02:46:24 | G96 | 42.63610 | +33.76158 | 0.33 | 5.8 (4.9) | +0.95, -0.01 | 22.0 |
| 2023-11-03 10:38:00 | G96 | 46.14360 | +34.56926 | 0.32 | 5.1 (4.8) | -0.09, -0.38 | 22.1 |
| 2023-12-03 05:00:47 | G96 | 45.35517 | +34.34367 | 0.27 | 7.8 (4.8) | +0.36, +0.28 | 21.6 |
| 2023-12-13 04:58:05 | G96 | 45.12355 | +34.24590 | 0.29 | 6.0 (5.4) | -0.20, +0.20 | 22.0 |
| 2024-09-05 09:52:40 | G96 | 49.68901 | +34.91855 | 0.32 | 5.4 (5.2) | +1.13, +0.49 | 22.2 |
| 2024-09-08 10:57:55 | G96 | 49.66938 | +34.93543 | 0.26 | 7.7 (6.1) | +0.35, +0.13 | 21.9 |
| 2024-09-27 08:23:29 | G96 | 49.44510 | +35.00594 | 0.30 | 6.6 (4.3) | +0.52, +0.07 | 21.7 |
| 2024-09-30 08:46:32 | G96 | 49.39365 | +35.01123 | 0.27 | 7.8 (5.5) | -0.07, -0.11 | 21.8 |
| 2024-10-26 06:43:23 | G96 | 48.81902 | +34.98590 | 0.28 | 7.0 (4.5) | +0.31, +0.20 | 21.7 |

All nights, S/N at the exact place / expected ("star": not counted, a star or fixed light there): 2019-12-17 star, 2020-01-03 4.7/3.8, 2020-01-20 6.0/4.7, 2020-08-28 star, 2020-09-18 2.6/2.6, 2020-09-29 4.2/3.3, 2020-10-28 4.2/2.1, 2020-11-22 4.1/2.1, 2020-12-17 3.9/4.7, 2021-01-12 5.0/3.8, 2021-01-14 3.8/3.0, 2021-09-03 4.1/4.5, 2021-09-15 5.7/5.0, 2021-10-17 5.1/4.2, 2021-10-27 star, 2021-11-05 6.4/5.9, 2021-11-28 8.3/4.5, 2021-12-01 3.8/4.6, 2021-12-12 4.4/3.6, 2022-01-04 5.6/4.8, 2022-01-30 4.7/4.5, 2022-10-07 2.9/3.9, 2022-10-20 star, 2022-11-05 star, 2022-11-12 3.0/2.6, 2022-11-26 star, 2022-11-27 star, 2022-12-16 4.8/4.9, 2023-02-02 3.1/2.5, 2023-02-13 3.3/4.3, 2023-09-24 4.8/5.1, 2023-10-22 4.4/3.8, 2023-11-02 3.8/3.2, 2023-11-03 4.9/4.8, 2023-11-22 3.3/3.0, 2023-12-03 7.5/4.8, 2023-12-13 5.9/5.4, 2024-09-05 4.4/5.2, 2024-09-08 7.5/6.1, 2024-09-27 6.1/4.3, 2024-09-30 7.8/5.5, 2024-10-14 2.0/2.5, 2024-10-26 6.8/4.5, 2024-11-13 3.3/2.1, 2024-11-20 star, 2025-01-21 2.2/3.1, 2025-10-01 3.1/2.7, 2025-10-01 7.8/2.0, 2025-10-24 2.7/2.7, 2025-12-08 star, 2026-01-30 2.3/1.7, 2026-02-13 0.1/0.1.

## A13 (S20 1-1 slow, 1120.4, 1823.7)
Orbit: `A13_orbit_final.json` of branch `identity-2` (single images of 2015 to 2017, ZTF, TESS). It gives all places.

- **Sum at the exact predicted places, no search:** 36 nights, S/N **17.2** where 19.5 is expected; 0.88 ± 0.05 of the expected light; positive on 36 of 36 nights.
- The nights that do not pass alone: 33 nights, S/N **14.9** where 18.0 is expected; 0.83 ± 0.06 of the expected light; positive on 33 of 33 nights.
- 40 nights measured, 4 not counted in the sum (a star or fixed light at the place). **3 nights pass alone.**
- Bok 2.3 m telescope, 24 February 2025: the place falls in the gap between the detectors. No data.
- The orbit gives every place from 2020 to 2026 and was not changed.
- **Independent check** (an agent with its own code, a rule written before its pixels, and nights chosen without knowing these results; `results/archive/check_css/ROUND4.md`): S/N 11.7 from 13 nights (12.6 expected), positive on 13 of 13, none of 20,000 shifted sets as high (highest 10.5, one bright source on one night; in 200,000 sets the highest is 12.2, above the object). Nights at 5 or more there: 2021-11-04 (5.8) and 2022-01-21 (6.4). 2022-01-21 is twice as bright as expected (2.12 ± 0.33), cause unknown; without it S/N 10.5. The motion inside the night beats standing still by 2.8 sigma, under the limit of 3 set before; a real source of this brightness would give 2.5, so that test is too weak. The same sky on other nights gives S/N -0.5.
- Shifted sets: none of 1000 as high, highest 11.7. Without the 27 places where a single night holds more than 15 sigma, so a bright source (after the fact): none as high, highest 3.0.
- Not measured: 2021-11-04 (fewer than 4 images of other nights), 2023-02-10 (fewer than 4 images of other nights).

| Middle (UTC) | Station | RA (deg) | Dec (deg) | Error (") | S/N (expected) | Offset E, N (") | G |
|---|---|---|---|---|---|---|---|
| 2020-12-19 08:40:45 | G96 | 120.84060 | +40.38000 | 0.30 | 6.2 (4.4) | +0.83, -0.56 | 22.0 |
| 2021-02-15 06:05:54 | G96 | 119.25497 | +40.61999 | 0.32 | 5.8 (4.2) | -0.22, +0.43 | 22.1 |
| 2024-03-12 05:22:21 | G96 | 126.03415 | +39.30006 | 0.33 | 5.1 (4.3) | -0.29, +0.34 | 22.1 |

All nights, S/N at the exact place / expected ("star": not counted, a star or fixed light there): 2020-01-19 2.0/3.4, 2020-03-26 2.1/2.7, 2020-09-05 1.3/1.4, 2020-10-05 1.1/2.3, 2020-10-22 star, 2020-11-28 1.5/1.9, 2020-12-19 5.1/4.4, 2021-01-03 2.5/2.7, 2021-01-31 1.3/2.0, 2021-02-15 5.5/4.2, 2021-03-05 2.9/4.0, 2021-03-31 2.4/4.2, 2021-04-14 3.1/2.9, 2021-10-24 0.3/1.7, 2021-11-17 3.7/2.2, 2021-12-04 3.2/2.9, 2022-01-21 star, 2022-01-30 0.5/1.4, 2022-02-07 3.2/2.9, 2022-03-26 3.3/3.1, 2022-11-25 1.6/2.5, 2023-04-13 star, 2023-10-21 2.9/3.4, 2024-02-17 4.3/3.5, 2024-03-12 4.9/4.3, 2024-03-31 3.4/3.9, 2024-05-26 1.7/2.9, 2024-10-13 3.9/3.8, 2024-10-26 3.3/3.9, 2024-11-12 3.8/4.6, 2024-12-10 1.1/3.4, 2025-01-21 3.7/3.8, 2025-02-24 3.5/3.6, 2025-03-19 star, 2025-04-16 3.3/1.7, 2025-10-24 1.4/3.5, 2026-01-21 3.0/3.4, 2026-02-10 3.3/3.8, 2026-03-07 0.7/2.6, 2026-03-25 3.3/3.8.

## A4 (S7 1-3 slow, 1666.0, 1976.8)
Orbit: `p1_their.json` of branch `lead` (DECam places, 2015 to January 2024). It gives all places.

- **Sum at the exact predicted places, no search:** 42 nights, S/N **13.0** where 15.9 is expected; 0.81 ± 0.06 of the expected light; positive on 38 of 42 nights.
- The nights that do not pass alone: 41 nights, S/N **12.4** where 15.7 is expected; 0.79 ± 0.06 of the expected light; positive on 37 of 41 nights.
- 53 nights measured, 11 not counted in the sum (a star or fixed light at the place). **1 night passes alone.**
- **The second code does not confirm it fully, see below. Take the light at the place as likely, not as shown beyond doubt.**
- The light is lower than expected (0.81 ± 0.06) and differs from night to night by more than the noise allows (chi2 70.4 for 41, chance 0.3%). The first night, 2020-01-07, lies on the edge of the image and is far too bright (S/N 4.8, 1.3 expected); without it S/N 12.6, 0.79 of the light, chi2 56.3 for 40. If the object is about 0.2 mag fainter than r 22.45 in these images, the sum fits.
- Before 2023: 18 nights, S/N 10.0 (11.8 expected). From 2023 on: 24 nights, S/N 8.2 (10.7 expected).
- **Independent check** (an agent with its own code, a rule written before its pixels, and nights chosen without knowing these results; `results/archive/check_css/ROUND5.md`): S/N 5.8 from 12 nights where 8.4 is expected, positive on 11 of 12. **It fails the rule of that check:** the share of the light is 0.68 ± 0.12, outside its limit of 2 sigma, and the motion inside the night is not shown (2.8 over the reversed path, limit 3). 1 of 20,000 shifted sets is as high (none without bright sources). Its peak lies 0.3" from the predicted place. The same sky on other nights gives S/N -0.2. No known object within 58" on its 12 nights (SkyBoT).
- Bok, 2026-01-13, four images: S/N 4.5, 66 of 1000 empty places as good, no other Bok night to compare. It shows nothing either way.
- Shifted sets: 3 of 1000 as high, highest 164.3. Without the 9 places where a single night holds more than 15 sigma, so a bright source (after the fact): none as high, highest 3.3.

| Middle (UTC) | Station | RA (deg) | Dec (deg) | Error (") | S/N (expected) | Offset E, N (") | G |
|---|---|---|---|---|---|---|---|
| 2023-02-28 03:02:13 | G96 | 125.85467 | +0.89726 | 0.35 | 5.1 (2.5) | +0.59, +0.34 | 21.7 |

All nights, S/N at the exact place / expected ("star": not counted, a star or fixed light there): 2020-01-07 4.8/1.3, 2020-01-27 star, 2020-02-01 3.7/3.4, 2020-02-16 1.1/4.0, 2020-02-27 star, 2020-04-23 star, 2020-10-17 2.6/3.0, 2020-11-16 4.2/3.0, 2020-11-25 1.7/1.9, 2020-12-07 -0.0/1.6, 2020-12-21 3.3/3.1, 2021-01-12 star, 2021-02-07 star, 2021-03-21 2.9/2.8, 2021-11-10 star, 2021-12-03 2.6/3.6, 2022-01-08 star, 2022-01-25 3.5/2.8, 2022-02-04 0.6/2.4, 2022-03-03 3.3/2.6, 2022-04-04 2.1/3.1, 2022-04-14 2.3/1.5, 2022-10-28 -0.1/2.3, 2022-11-19 2.6/3.2, 2022-12-01 2.1/2.8, 2023-01-14 2.1/2.1, 2023-02-28 4.7/2.5, 2023-04-17 1.2/2.4, 2023-11-07 star, 2023-12-06 3.3/2.8, 2024-01-14 2.5/2.0, 2024-02-05 1.5/2.2, 2024-03-02 star, 2024-04-20 star, 2024-05-18 1.8/1.3, 2024-11-01 1.5/0.8, 2024-12-01 0.9/2.6, 2024-12-14 0.3/0.8, 2024-12-26 0.8/2.7, 2025-02-01 1.2/0.8, 2025-02-04 2.4/2.2, 2025-02-06 2.4/2.1, 2025-02-20 1.8/2.9, 2025-03-25 1.9/2.5, 2025-10-30 0.8/2.3, 2025-12-02 2.8/2.2, 2025-12-12 2.2/1.8, 2026-01-16 -0.1/2.4, 2026-02-08 3.1/2.0, 2026-02-24 -0.9/2.5, 2026-03-12 2.2/2.5, 2026-03-19 0.4/2.0, 2026-04-19 star.

## A5 (S7 1-4 slow, 783.8, 1741.8)
Start orbit: `s0007_784_1742_ztf.json` of branch `survey-e` (ZTF, August 2018 to June 2021). It gives the places to June 2021; later places come from steps, as for A11.

- **Sum at the exact predicted places, no search:** 45 nights, S/N **26.9** where 25.4 is expected; 1.06 ± 0.04 of the expected light; positive on 45 of 45 nights.
- The nights that do not pass alone: 32 nights, S/N **18.5** where 19.1 is expected; 0.97 ± 0.05 of the expected light; positive on 32 of 32 nights.
- 57 nights measured, 12 not counted in the sum (a star or fixed light at the place). **13 nights pass alone.**
- The nights to March 2021 were read at the places of the ZTF orbit. For the later nights the orbit was fitted to five DECam places of 2015 to 2023 (branch `fable-followup`) and three places of the ZTF orbit, without any Mt Lemmon night, and pushed first.
- The 19 counted nights from November 2021 on, read at those places: S/N 17.4 where 17.2 is expected, positive on 19 of 19; highest shifted set 3.0 without places on bright sources.
- **Independent check** (an agent with its own code, a rule written before its pixels, and nights chosen without knowing these results; `results/archive/check_css/ROUND4.md`): S/N 13.0 from 13 nights (13.9 expected), positive on 13 of 13, none of 20,000 shifted sets as high (highest 3.6). Night at 5 or more there: 2020-02-16 (6.8). Nearly nothing on 2020-11-25 and 2022-04-14, both within 2 sigma of the expected light. The motion inside the night beats standing still by 2.9 sigma, just under the limit of 3 set before; a real source would give 2.9. The same sky on other nights gives S/N 0.4.
- All 57 nights are read, the last 18 after 18:40 UTC, at the same places and with the same rule. Before July 2021 (places of the ZTF orbit): 10 nights, S/N 14.8 (13.3 expected). From July 2021 on (places of the DECam orbit): 35 nights, S/N 22.4 (21.6 expected), positive on 35 of 35.
- Where to point: `results/archive/a5_finding_2027.csv`, from the orbit with the 13 passing nights added. On 1 January 2027, 0 h UTC: RA 08:07:44.8, Dec -00:18:35, r about 22.1, error 0.3" x 0.15" (from the fit alone).
- Shifted sets: 1 of 1000 as high, highest 140.7. Without the 9 places where a single night holds more than 15 sigma, so a bright source (after the fact): none as high, highest 3.7.
- The orbit with the passing nights added: a 47.6080 ± 0.0052 au (before 47.6161 ± 0.0171); chi2 of the new places 29.5 for 26 numbers. Errors from the fit alone.

| Middle (UTC) | Station | RA (deg) | Dec (deg) | Error (") | S/N (expected) | Offset E, N (") | G |
|---|---|---|---|---|---|---|---|
| 2020-01-27 05:28:30 | G96 | 114.53889 | +4.88912 | 0.35 | 5.7 (4.7) | -0.82, +0.39 | 21.9 |
| 2020-02-01 04:29:15 | G96 | 114.44636 | +4.90454 | 0.31 | 6.5 (4.3) | -0.68, -0.71 | 21.7 |
| 2020-02-16 05:21:27 | G96 | 114.18852 | +4.96416 | 0.30 | 6.2 (5.7) | -0.14, -0.02 | 22.0 |
| 2020-10-16 11:26:22 | G96 | 116.76191 | +4.46712 | 0.32 | 5.3 (4.0) | +0.11, +0.06 | 21.9 |
| 2020-11-16 10:57:39 | G96 | 116.67448 | +4.24766 | 0.28 | 6.4 (4.4) | -0.14, -0.45 | 21.7 |
| 2021-12-02 09:27:29 | G96 | 117.47955 | +3.44433 | 0.29 | 6.3 (5.3) | +0.32, -0.60 | 21.9 |
| 2022-11-19 10:16:15 | G96 | 118.59577 | +2.78041 | 0.33 | 5.3 (5.3) | -0.27, +0.01 | 22.1 |
| 2023-02-12 03:46:21 | G96 | 117.19120 | +2.75465 | 0.33 | 5.6 (4.2) | -0.20, +0.21 | 21.8 |
| 2024-04-12 03:39:02 | G96 | 117.63983 | +2.36018 | 0.28 | 6.6 (4.0) | +0.14, +0.20 | 21.6 |
| 2025-02-20 04:37:41 | G96 | 119.02164 | +1.32417 | 0.34 | 5.2 (4.5) | -0.64, -0.55 | 21.9 |
| 2025-03-25 03:55:38 | G96 | 118.65740 | +1.52579 | 0.33 | 5.2 (4.5) | -0.24, +0.28 | 22.0 |
| 2025-12-16 08:19:01 | G96 | 121.20638 | +0.45770 | 0.37 | 5.2 (5.2) | +0.06, -0.38 | 22.1 |
| 2026-03-12 03:49:31 | G96 | 119.74752 | +0.70552 | 0.30 | 5.8 (3.9) | -0.30, +0.31 | 21.7 |

All nights, S/N at the exact place / expected ("star": not counted, a star or fixed light there): 2019-12-21 4.5/4.8, 2020-01-07 2.9/2.1, 2020-01-27 5.2/4.7, 2020-02-01 5.7/4.3, 2020-02-16 6.2/5.7, 2020-10-16 5.3/4.0, 2020-10-29 2.8/2.8, 2020-11-16 6.1/4.4, 2020-11-25 star, 2020-12-20 star, 2021-01-11 2.4/3.4, 2021-01-22 star, 2021-02-07 4.6/4.9, 2021-03-21 star, 2021-11-10 4.5/4.3, 2021-12-02 5.6/5.3, 2022-01-08 4.3/5.0, 2022-01-25 5.4/4.6, 2022-02-07 4.2/2.9, 2022-03-03 star, 2022-03-04 1.1/1.2, 2022-04-14 0.2/2.3, 2022-10-28 4.5/4.7, 2022-11-19 5.2/5.3, 2022-12-01 5.0/5.8, 2022-12-19 4.9/2.8, 2023-01-14 star, 2023-02-12 5.5/4.2, 2023-02-28 star, 2023-04-17 2.9/2.6, 2023-11-06 star, 2023-11-07 star, 2023-12-06 star, 2024-01-14 1.1/2.2, 2024-04-12 6.5/4.0, 2024-09-30 2.8/3.7, 2024-10-06 2.9/3.5, 2024-10-31 3.0/3.8, 2024-11-29 2.5/3.0, 2024-12-14 1.1/1.9, 2024-12-26 3.8/3.0, 2025-02-01 1.8/2.2, 2025-02-04 2.5/2.8, 2025-02-06 4.4/2.6, 2025-02-20 4.7/4.5, 2025-03-25 5.0/4.5, 2025-04-09 2.4/1.8, 2025-10-30 3.1/3.1, 2025-12-01 3.1/2.7, 2025-12-12 3.9/3.2, 2025-12-16 5.0/5.2, 2026-01-16 1.6/3.2, 2026-02-08 2.9/3.0, 2026-02-24 3.3/3.2, 2026-03-12 5.6/3.9, 2026-03-19 star, 2026-04-18 3.5/2.4.

## A21 (S6 1-2 slow, 548.0, 1259.1)
Orbit: `s0006_548_1259_ztf.json` of branch `survey-e` (ZTF to 2021).

- **Sum at the exact predicted places, no search:** 1 nights, S/N **1.3** where 3.9 is expected; 0.33 ± 0.25 of the expected light; positive on 1 of 1 nights.
- The nights that do not pass alone: 1 nights, S/N **1.3** where 3.9 is expected; 0.33 ± 0.25 of the expected light; positive on 1 of 1 nights.
- 3 nights measured, 2 not counted in the sum (a star or fixed light at the place). **0 nights pass alone.**
- **Undecided.** Two of the three nights have a star at the place. The start orbit may be off by more than the search radius after 2021.

All nights, S/N at the exact place / expected ("star": not counted, a star or fixed light there): 2022-12-19 star, 2023-01-14 1.3/3.9, 2024-03-22 star.

## Doubts
- A21: one code, no independent check. A11, A14, A13, A5 and A4: a second code on 7, 11, 13, 13 and 12 nights (`results/archive/check_css/ROUND3.md` to `ROUND5.md`). It uses the same images and the same orbits. The step from orbit to place was checked with a second integrator for A13, A5 and A4 (0.005" apart).
- The position errors hold a floor of 0.2", set after the fact with the other objects.
- The images have no filter. G is compared with r from ZTF or DECam, so the share of the expected light can be off by 0.2 mag or more.
- With 30 to 50 nights an object, one or two single nights near S/N 5 can pass by a lucky fluctuation of real light. The sum is the test, not the single night.
- The step method uses the object's own earlier nights for the later places. The sum of the later nights is still a test without a search, but it is no longer independent of the earlier Mt Lemmon nights.
- Whether anyone else has measured these objects was not checked here; see `results/OBJECTS.md` on `lead`.
