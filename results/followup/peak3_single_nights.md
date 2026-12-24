# Peak 3 (S23 1-2): nights that show it alone, outside DECam and CFHT

Session A, 24 December 2026. The measurements were made by AI agents; no astronomer has reviewed them. The owner sent the 11 DECam positions of this object to the Minor Planet Center on 24 December 2026, no answer yet. **The six nights on this page were not sent.** The full report with all checks and failures is `results/archive/peak3/RESULTS.md`. This page holds the positions.

**Added in the evening:** (1) Four single 30 s images of the Bok 2.3 m telescope of 23 March 2025 show it, S/N 10 to 12 each, moving as predicted. (2) 49 usable Mt Lemmon nights of 2020 to 2026, added at the places predicted before, give S/N 27.8 where 24.9 is expected; all 49 are positive and 11 pass alone. (3) So **19 nights outside DECam and CFHT** show it alone: 6 below, 11 from Mt Lemmon, 2 from Bok. The Bok nights pass only with a change of the rule that was made after their first reading. The arc now ends on 31 May 2026.

**Result: six nights pass a rule that was pushed before any pixel was read: SDSS 2004-12-15 and five Pan-STARRS nights from 2010 to 2014.** One orbit fits them and the 11 DECam positions (chi2 19.7; the DECam positions alone give 12.8; 12 numbers were added). The arc now runs from December 2004 to April 2024.

![nights](../archive/peak3/peak3_nights.png)

## Table 1. Nights that pass
Positions are ICRS, tied to Gaia DR3 moved to the date. Errors are 1 sigma (RA x cos Dec, Dec). For a stack the place holds at the weighted middle time.

| Night | Middle (UTC) | Images | S/N | RA (deg) | Dec (deg) | Error (") | Magnitude | Station | Observed minus predicted E, N (") | After the joint fit E, N (") |
|---|---|---|---|---|---|---|---|---|---|---|
| 2004-12-15 | 11:03:32 | SDSS run 5071 camcol 1 field 413 (g, r, i) | 12.4 | 179.169585 | +28.934457 | 0.09, 0.09 | g 23.25 ± 0.19, r 22.43 ± 0.14, i 21.95 ± 0.14 | 645 | -0.50, +0.21 | -0.03, +0.02 |
| 2010-02-21 | 14:48:04 | PS1 r, 2 | 7.5 | 185.547004 | +27.814575 | 0.09, 0.08 | r 21.97 ± 0.14 | F51 | -0.20, +0.24 | +0.01, +0.12 |
| 2011-03-25 | 11:33:13 | PS1 r, 2 | 5.7 | 186.324568 | +27.701042 | 0.12, 0.09 | r 22.29 ± 0.19 | F51 | -0.07, +0.13 | +0.10, +0.03 |
| 2012-03-14 | 09:23:58 | PS1 g 2, r 2 | 8.9 | 187.903942 | +27.169005 | 0.07, 0.06 | r 22.07 ± 0.12 | F51 | -0.10, +0.07 | +0.03, -0.02 |
| 2012-04-01 | 11:44:59 | PS1 i 2, r 2 | 9.7 | 187.540964 | +27.311611 | 0.05, 0.06 | r 22.29 ± 0.19, i 21.71 ± 0.14 | F51 | -0.12, +0.08 | +0.01, -0.01 |
| 2014-05-05 | 06:38:53 | PS1 r, 6 | 8.1 | 189.662954 | +26.469901 | 0.08, 0.07 | r 22.44 ± 0.14 | F51 | -0.13, -0.01 | -0.06, -0.06 |

The error of the prediction itself was 0.50", 0.15" (E, N) in 2004 and 0.09", 0.05" in 2014.

PS1 image names (skycell.filter.MJD_seconds):
- 2010-02-21: 1890.092.wrp.r.55248_61216, _62081
- 2011-03-25: 1890.090.wrp.r.55645_47576, _48716
- 2012-03-14: 1891.076.wrp.g.56000_35983, _37617, 1891.076.wrp.r.56000_38829, _39969
- 2012-04-01: 1891.087.wrp.i.56018_47128, _48407, 1891.087.wrp.r.56018_49737, _50926
- 2014-05-05: 1891.063.wrp.r.56782_25917, _26448, _27212, _27757, _28528, _29846

## Table 2. Single images with S/N 5 or more

| Image | Middle (UTC) | S/N | RA (deg) | Dec (deg) | Error (") |
|---|---|---|---|---|---|
| PS1 r.55248_61216 | 2010-02-21 14:41:50.6 | 6.2 | 185.547119 | +27.814486 | 0.10, 0.09 |
| PS1 r.55248_62081 | 2010-02-21 14:54:18.0 | 5.1 | 185.546896 | +27.814657 | 0.12, 0.11 |
| PS1 r.56000_38829 | 2012-03-14 09:19:28.3 | 5.3 | 187.903941 | +27.168991 | 0.12, 0.11 |
| PS1 r.56000_39969 | 2012-03-14 09:35:53.2 | 7.8 | 187.903799 | +27.169078 | 0.08, 0.06 |
| PS1 i.56018_47128 | 2012-04-01 11:19:01.1 | 6.2 | 187.541370 | +27.311459 | 0.07, 0.09 |
| PS1 i.56018_48407 | 2012-04-01 11:37:26.1 | 6.2 | 187.541032 | +27.311613 | 0.08, 0.08 |
| PS1 r.56018_49737 | 2012-04-01 11:56:32.8 | 5.2 | 187.540804 | +27.311705 | 0.11, 0.10 |

## Subaru
Subaru images show the place and are deep enough (S/N about 25 in 2018, 15 in 2025), but they need an account. None was made. Exact frames: `results/archive/peak3/WANTED-subaru.md`.

## Other archives asked later the same day
- **Isaac Newton WFC:** nine R images of 90 s from 11 and 12 May 2014, but the place is 19.6' to 20.3' north of the centre of a field 34' wide. Just outside. Images of 17 February 2011 miss it in the same way.
- **Kiso Schmidt KWFC, 2013-02-11:** 13 i images of 300 s hold the place, with an expected S/N of about 1 each, so about 4 together. Pixels not asked for.
- **Subaru Suprime-Cam** (2000 to 2017): none. **Rubin alerts of 2026:** no data within 1 deg of the path.
- **OrbitSift** (Cerati 2026, arXiv 2611.14330): the nearest of 11,018 published positions is 0.20 deg away (GCT0319), so not this object.

## Where to point in 2027
`results/archive/peak3_finding_2027.csv`: place, motion, error, brightness, angle to sun and moon every 5 days (seen from Hawaii).

## Limits
- 2011-03-25 passes narrowly (width 0.61 of the stars; the limit is 0.60).
- SDSS is a catalogue entry tied again to Gaia. Its frames could not be fetched.
- Las Cumbres 2020-06-12 (S/N 3.9) and ESO WFI 2016-04-07 (S/N 4.8) stay below the limit.
- SkyBoT was asked again with a circle of 0.6 deg around each of the six nights (`peak3/skybot_wide.json`): the circles held 9, 6, 4, 7, 3 and 6 known objects, so the service did look. None is within 180". The nearest is 2015 MY43 (V 22.2), 194" away on 2014-05-05.

<!-- bok start -->
## Bok 2.3 m telescope: single images of 23 March 2025 show it (added 24 December 2026, evening)

![Bok images of 2025-03-23](../archive/peak3_bok_2025-03-23.png)

The Catalina Sky Survey also uses the Bok telescope on Kitt Peak (station V00, no filter, 30 s). The public archive holds four nights at this object's place.

**2025-03-23: the object stands at the predicted place in each of the four single images, S/N 10 to 12** (noise scaled to the scatter of 1000 empty places; none of the 4 x 1000 empty places is as high). The stack of four has S/N 20.0, -0.04" and +0.06" (E, N) from the place predicted by the orbit without Bok or Mt Lemmon.
- **It moves as predicted:** -2.46, +1.68 arcsec/h (E, N; ± 0.17), predicted -2.60, +1.55. For a source that stands still chi2 is 308, for the predicted motion 17, for 6 numbers and with the plain fit errors.
- **Nothing is there on two other Bok nights:** S/N -0.9, where a fixed source would give 20. The deep Pan-STARRS stacks show S/N 0.9 or less (a fixed source: 5 to 10).
- It has the width of a star. In the stack 7 of 1000 empty places reach S/N 5, none reaches 20 (highest 7.1).
- **The time is right:** three known asteroids (2025 EY9, 2010 GK62, 2021 JJ71; V 21.4 to 22.4) stand within 0.25" of their SkyBoT places in the first and the last image. The last one is fainter than the rule asks for. Header clock and sidereal time agree.
- **Second code:** an independent agent measured the night with its own program (`results/archive/check_css/CHECK.md`, second round): S/N 16.1 in the stack, 9.0 to 11.5 in the four single images, width 1.05 of the stars, chi2 11 for the predicted motion and 189 for none, nothing at the place on the two other nights. Its places agree with ours within 0.05". No known object is within 15'.
- **When the rule was written.** The first rule was pushed at 15:55 UTC and the place at 16:09, before the pixels. The first reading at 17:32 UTC gave S/N 18.7 and failed condition b (37 of 1000), because the rule did not remove fixed stars from the count in Bok images, and no asteroid of the brighter list was in the field. Change 4 (pushed 17:36 UTC, **after** that reading) uses the other Bok nights to find the fixed stars. With it the night passes. The S/N and the place hardly depend on the change, only the word "passes" does.

**2026-05-31** passes the changed rule as well: S/N 6.4, 0 of 1000 empty places, one asteroid of one in place. It is the newest night. **2026-01-14** has S/N 11.4 at the place and four asteroids of four in place, but fails condition b (25 of 1000; only four poorer images tell where fixed stars are). On **2025-03-21** the object is next to a bright star: not usable.

| Middle (UTC) | Images | RA (deg) | Dec (deg) | Error (") | S/N | G | Minus prediction E, N (") |
|---|---|---|---|---|---|---|---|
| 2025-03-23 10:39:15.1 | one image, 30 s | 205.451312 | +20.039496 | 0.12 | 11.6 | 21.9 | -0.05, +0.09 |
| 2025-03-23 10:50:41.0 | one image, 30 s | 205.451160 | +20.039514 | 0.11 | 11.9 | 21.8 | -0.07, -0.14 |
| 2025-03-23 10:58:45.2 | one image, 30 s | 205.451057 | +20.039651 | 0.12 | 10.0 | 22.1 | -0.07, +0.14 |
| 2025-03-23 11:06:50.0 | one image, 30 s | 205.450980 | +20.039695 | 0.12 | 10.7 | 22.0 | +0.02, +0.09 |
| 2025-03-23 10:53:52.8 | **4 images added** | 205.451127 | +20.039593 | 0.10 | **20.0** | 21.9 | -0.04, +0.06 |
| 2026-05-31 07:20:13.7 | one image, 30 s | 205.515372 | +19.632841 | 0.23 | 5.6 | 21.5 | -0.32, +0.12 |
| 2026-05-31 07:24:14.3 | **4 images added** | 205.515320 | +19.632798 | 0.21 | **6.4** | 22.0 | -0.36, +0.01 |

Errors are 1 sigma on each axis and hold a floor of 0.1", set after the fact from the scatter of the four images. Images: `v00.25mar23.v00_20250323_2a_n19192_01_0001` to `_0004`, `v00.26may31.v00_20260531_2a_n19192_01_0001` to `_0004`. The object is 0.4 mag brighter here than r 22.4 scaled to the date. The images have no filter and the colour of the object is not known, so this is not a measured change.
The orbit with these two nights and the 11 Mt Lemmon nights stays the same: a 45.6868 ± 0.0011 au, chi2 18.0 for 26 new numbers (`peak3_orbit_bok.json`). None of these positions was sent to anyone.
<!-- bok end -->

<!-- css start -->
## Mt Lemmon survey images, 2019 to 2026 (added 24 December 2026, evening)

Images of the Catalina Sky Survey (1.5 m telescope G96, no filter, four images of 30 s a night), from the public CATCH service of the NASA Planetary Data System. Rule and predicted places were pushed before the pixels (`results/archive/RULES.txt`, 15:55 UTC). Later changes stand there with their times and reasons. The program was first tested on five known distant objects (gate passed, `css_known.json`).

- **All usable Mt Lemmon nights, added at the exact predicted place, no search:** 49 nights, S/N **27.8** where 24.9 is expected, 1.12 ± 0.04 of the expected light, 49 of 49 positive; 0 of 691 shifted sets do as well, highest 7.5, scatter 1.00.
- With the 3 usable nights of the Bok 2.3 m and Spacewatch 0.9 m telescopes: 52 nights, S/N 35.6 where 30.1 is expected, 52 of 52 positive.
- **The Mt Lemmon nights that do not pass alone:** 38 nights, S/N **20.4** where 20.2 is expected, 1.01 ± 0.05 of the expected light, 38 of 38 positive; 0 of 691 shifted sets do as well, highest 9.8, scatter 1.03.
- The object was measured on 68 nights. 16 of them do not count: 10 time label not proven, 2 a star too close, 4 fixed light at the place.
- Not measured: 2022-06-06 (fewer than 4 images of other nights); 2023-05-13 (a star of G 9.2 stands 11" away, no usable pixel at the place); 2025-03-22 (fewer than 4 images of other nights).

**Nights that pass alone** (S/N 5 or more within the small search circle, and all other cuts):

| Middle (UTC) | Station | RA (deg) | Dec (deg) | Error (") | S/N (expected) | S/N at the exact place | Offset E, N (") | G | Single images, S/N | Empty places that reach 5 |
|---|---|---|---|---|---|---|---|---|---|---|
| 2020-01-04 12:47:28 | G96 | 199.32631 | +22.18796 | 0.32 | 5.7 (4.4) | 5.6 | +0.03, +0.33 | 22.1 | 4.8, 2.3, 4.3, 2.4 | 0 of 1000 |
| 2020-04-19 06:43:45 | G96 | 198.15029 | +23.30458 | 0.27 | 7.6 (4.2) | 7.2 | +0.47, -0.08 | 21.8 | 4.7, 6.2, 3.0, 4.0 | 0 of 1000 |
| 2020-05-18 06:42:06 | G96 | 197.63152 | +23.32425 | 0.26 | 7.0 (4.6) | 6.8 | +0.26, +0.11 | 21.9 | 3.0, 6.2, 4.2, 3.5 | 0 of 1000 |
| 2020-06-13 05:58:28 | G96 | 197.34320 | +23.17286 | 0.30 | 5.7 (4.1) | 5.6 | +0.20, -0.07 | 22.1 | 4.4, 3.6, 2.2, 1.8 | 0 of 1000 |
| 2020-12-23 13:09:33 | G96 | 200.54130 | +21.51657 | 0.36 | 5.1 (3.0) | 5.1 | +0.26, -0.07 | 21.8 | 4.8, 2.8, 1.3, 2.7 | 0 of 1000 |
| 2021-03-11 08:37:40 | G96 | 200.26712 | +22.39955 | 0.34 | 5.7 (4.8) | 5.2 | +0.27, -0.66 | 22.2 | 3.8, 4.0, 2.7, 1.9 | 1 of 1000 |
| 2021-04-05 08:03:00 | G96 | 199.79667 | +22.64117 | 0.26 | 6.8 (6.1) | 6.8 | +0.12, +0.01 | 22.2 | 4.2, 4.0, 4.4, 2.7 | 0 of 1000 |
| 2021-04-18 09:02:09 | G96 | 199.53266 | +22.72115 | 0.30 | 6.3 (4.6) | 5.8 | -0.14, +0.54 | 22.1 | 2.4, 2.6, 3.3, 6.1 | 0 of 1000 |
| 2021-06-01 05:45:36 | G96 | 198.79866 | +22.69617 | 0.31 | 5.0 (4.6) | 5.0 | +0.03, -0.19 | 22.3 | 3.0, 4.0, 2.5, 2.5 | 0 of 1000 |
| 2025-01-02 12:44:16 | G96 | 205.88856 | +19.13400 | 0.30 | 5.7 (3.7) | 5.7 | +0.10, -0.06 | 21.9 | 2.4, 5.1, 2.8, 3.4 | 0 of 1000 |
| 2026-04-12 07:53:44 | G96 | 206.41938 | +19.55350 | 0.39 | 5.3 (3.4) | 5.3 | +0.25, -0.08 | 21.8 | 2.9, 1.8, 3.8, 2.6 | 0 of 1000 |

All nights: S/N / expected S/N. Star: a star is too close or fixed light is there, not counted.

2020-01-04 5.6/4.4, 2020-01-24 4.5/4.0, 2020-03-22 3.2/1.8, 2020-04-19 7.2/4.2, 2020-04-28 5.0/4.7, 2020-05-18 6.8/4.6, 2020-06-05 1.4/1.3 (time not proven), 2020-06-13 5.6/4.1, 2020-12-23 5.1/3.0, 2020-12-26 4.0/4.1 (time not proven), 2021-01-14 2.8/4.1, 2021-02-18 2.4/2.8, 2021-03-11 5.2/4.8, 2021-04-05 6.8/6.1, 2021-04-18 5.8/4.6, 2021-05-05 5.9/5.1 (time not proven), 2021-06-01 5.0/4.6, 2021-06-16 2.2/3.2, 2022-01-05 6.3/3.5, 2022-02-04 4.2/3.7, 2022-02-15 2.3/2.4, 2022-02-27 6.3/3.7, 2022-03-15 2.4/2.0, 2022-03-28 1.8/2.9, 2022-04-12 2.3/1.9, 2022-04-27 2.9/3.6, 2022-05-18 1.6/2.9, 2022-06-10 3.3/2.7, 2023-04-02 1.5/1.3 (time not proven), 2023-04-14 4.3/4.5, 2023-04-27 4.8/3.6, 2023-05-27 2.7/4.0, 2023-06-21 star, 2024-02-19 4.5/3.6, 2024-02-20 2.2/2.8, 2024-03-19 4.0/3.3, 2024-04-17 3.4/2.8 (time not proven), 2024-04-18 1.7/1.5, 2024-05-15 4.3/3.6, 2024-06-02 3.4/3.9, 2024-06-18 2.9/2.2 (time not proven), 2025-01-02 5.7/3.7, 2025-01-24 star, 2025-02-05 3.3/3.7, 2025-02-11 1.9/1.5 (time not proven), 2025-02-21 3.1/3.7, 2025-03-01 4.5/4.2, 2025-03-21 Bok star, 2025-03-23 Bok 18.6/13.2, 2025-03-28 star, 2025-04-08 2.4/1.9, 2025-04-23 2.3/3.2, 2025-05-03 1.1/3.1, 2025-05-16 4.0/2.7, 2025-06-01 0.8/2.6 (time not proven), 2025-06-09 star (time not proven), 2025-06-17 4.5/3.3, 2025-06-30 2.9/2.5, 2026-01-14 Bok 11.3/9.4, 2026-02-22 3.0/2.2 (time not proven), 2026-03-01 0.6/0.8 (time not proven), 2026-03-16 star, 2026-03-27 3.6/2.7, 2026-04-12 5.3/3.4, 2026-04-24 1.9/3.4, 2026-05-12 3.1/3.6, 2026-05-30 1.5/2.3, 2026-05-31 Bok 5.9/4.4.

Errors hold the fit error and a floor of 0.2" (1 sigma, each axis). The floor was set after the fact: with it the scatter around the orbits is as expected for all three objects.

The archive list gives some months a time that is wrong by one day. The right time (header keyword MJD) was used, and proven with known asteroids (`RULES.txt`, changes 2 and 3 and the correction). On every Mt Lemmon and Bok night the time used equals the header time to 0.1 s, and the sidereal time in the header agrees (`css_header_clock.json`). So nights called "time not proven" most likely have the right time too; the rule asks for asteroids, so they are not counted.
<!-- css end -->
