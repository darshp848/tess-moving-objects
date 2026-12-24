# Known-asteroid control of the peak 3 images

24 December 2026, 14:39 UTC. Rule: `asteroid_control_rule.md`, pushed 14:33:35 UTC, before any image was opened. Numbers: `asteroid_control.json`. Code: `code/asteroid_control/`. Nothing was sent to anyone.

**Answer.** The times, the site and the two codes hold up. In 10 of the 11 images known asteroids lie where JPL puts them, and the time error is under 5 seconds. For the first exposure of 2021-06-01 there is **no decision**: only three faint asteroids fall on its chips, and the time error is +10.8 +- 6.7 s. That is neither a pass nor a fail. An error of 5 s would move peak 3 by about 0.005"; its position errors are 0.025" to 0.11".

## Result by the rule
| Check | Result | Limit | |
|---|---|---|---|
| Median offset E, N (52 measurements of 43 asteroids) | -0.005", +0.007" | 0.05" | pass |
| chi2 of all offsets | 122 for 104 numbers, p 0.11 | p above 0.01 | pass |
| Robust scatter of offset/error | 0.97 | 0.6 to 1.5 | pass |
| Images | 10 pass, 1 no decision, none fails | | |
| Negative control | clear in all 11 | above 5 s and 3 errors | pass |
| Places for the centre of the Earth | off by 1.4" to 6.9" (Makemake, far away: 0.14") | far off | pass |

## Per image
Time error: plus means the true middle was later than our time. "Shifted" is the negative control: the same against JPL places half an exposure later.

| Image (middle, UTC) | Asteroids | Time error (s) | Verdict | Shift put in (s) | Shifted, measured again (found) | Shifted, by arithmetic, all asteroids |
|---|---|---|---|---|---|---|
| 2017-03-16 07:00:53 z | 5 | -1.1 +- 1.1 | **pass** | -97.5 | -104.0 +- 16.0 (1) | -98.6 +- 1.1 |
| 2017-03-29 05:12:05 g | 5 | +3.5 +- 0.9 | **pass** | -54.0 | -50.5 +- 0.9 (4) | -50.5 +- 0.9 |
| 2017-03-29 05:13:50 r | 5 | -1.3 +- 0.8 | **pass** | -23.0 | -24.3 +- 0.8 (5) | -24.3 +- 0.8 |
| 2017-05-22 01:31:06 g | 3 | -1.3 +- 1.6 | **pass** | -69.5 | -71.8 +- 2.0 (2) | -70.8 +- 1.6 |
| 2018-02-14 08:04:36 r | 7 | +2.3 +- 1.4 | **pass** | -30.5 | -28.3 +- 1.4 (7) | -28.2 +- 1.4 |
| 2018-03-14 06:26:55 r | 3 | -1.6 +- 1.8 | **pass** | -29.0 | -30.6 +- 1.8 (3) | -30.6 +- 1.8 |
| 2018-03-14 06:29:06 g | 4 | +4.2 +- 1.6 | **pass** | -73.0 | -68.6 +- 2.3 (3) | -68.8 +- 1.6 |
| 2021-02-20 09:02:53 i | 4 | +2.6 +- 1.5 | **pass** | -37.5 | -34.9 +- 1.5 (4) | -34.9 +- 1.5 |
| 2021-06-01 01:03:52 i | 3 | +10.8 +- 6.7 | **no decision** | -95.0 | -84.1 +- 6.7 (3) | -84.2 +- 6.7 |
| 2021-06-01 01:07:32 i | 6 | +1.2 +- 1.5 | **pass** | -95.0 | -93.0 +- 1.6 (5) | -93.8 +- 1.5 |
| 2024-04-01 04:17:06 i | 7 | +1.7 +- 0.7 | **pass** | -45.0 | -43.4 +- 0.7 (7) | -43.3 +- 0.7 |

In the long exposures some asteroids are more than 3 pixels from the shifted place, so the codes find nothing there. That is itself a clear failure of the shifted time. The rule did not say how to count it, so the last column gives plain arithmetic for all asteroids. It was added after the result.

## What does not fit perfectly
- **The errors in the table are somewhat too small.** The 11 time errors scatter more than they should (chi2 33 for 10). About 2 s of extra scatter per image explains it. With 2 s added to every error, the ten passes still pass.
- **2017-03-29, g against r.** The same five asteroids in two exposures 105 s apart, so JPL's errors cancel: r minus g is -5.1 +- 1.0 s. In g they lie 0.036" west of the JPL places. I do not know why. The colour of the asteroids does not explain it: that effect runs almost north-south here. Uneven cloud during the exposure could, but I did not test it. A place shift and a time shift cannot be told apart, because all these asteroids move alike. For peak 3 it means at most 0.04" in an image whose error is 0.108".
- **2018-03-14, r then g:** g minus r is +2.8 +- 0.9 s from three asteroids. Same remark.
- **A small common shift.** All images together give +1.1 +- 0.7 s with the extra scatter. That is not significant. It would move peak 3 by about 0.001".
- Largest single miss: 2002 NR12 in the g image of 2017-03-29, 0.051" W, 3.9 errors.

Nothing was corrected.

## What this covers and what it does not
- Covered: header time, exposure length, reading of the middle of the exposure, site, Gaia star fit, both codes, on other chips of the same exposures.
- **No asteroid is on the chip of peak 3 itself in any image.** The clock is shared; the star fit of that one chip is not tested here.
- The first exposure of 2021-06-01 rests on V 21.8 to 22.1 asteroids. The second, 3.7 minutes later with the same camera, passes. By itself the first image only says that the time error is probably between -3 and +24 s (two errors); 24 s would move peak 3 by about 0.02".
- The site is tested to a few hundred kilometres. W84 and 807 cannot be told apart.
- The asteroids are brighter than peak 3 in most images, trailed, and less red. Errors for faint sources were tested with added copies (60 per asteroid), not with the asteroids.
- Not tested: the six older nights (SDSS, Pan-STARRS) and the image of 2025-06-01.
- JPL's errors are taken as given. The same asteroid in two exposures of one night shares its JPL error, so the pairs are not fully independent.
- For the 2021 images I had a hint before opening them: four asteroids are in the DR10 catalogue at the JPL place (see the rule).

## Thrown out
Before pixels: 29 of 83 asteroid-image pairs with a JPL place, for a catalogued neighbour or a JPL error above 0.1". After pixels, two:
- Makemake, 2017-05-22: neither code found it. JPL's place is at x = 2034 on that chip, where the usable area ends (19 good columns to its left, none to its right). A chip edge, not an offset.
- 2006 BS46, 2018-03-14 r: flagged pixels in the trail. It would have given +4.9 +- 2.9 s.

## Per asteroid
Offsets are measured minus JPL, in arcsec. Errors include JPL's. A - B is code A minus code B.

| Image | Asteroid | Chip | V | S/N | Trail | RA, Dec offset | Error | A - B | Along, across motion | Time error (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| 170316_070319 | 184075 2004 GU20 | S16 | 19.4 | 81 | 1.85 | +0.014, -0.010 | 0.029, 0.025 | +0.004, -0.016 | -0.017, -0.000 | -1.8 +- 2.9 |
| 170316_070319 | 136472 Makemake | S18 | 17.0 | 348 | 0.14 | +0.004, -0.002 | 0.011, 0.011 | +0.001, +0.004 | -0.005, -0.000 | -6.5 +- 16.0 |
| 170316_070319 | 108276 2001 HU57 | S22 | 18.2 | 220 | 1.84 | +0.008, +0.007 | 0.012, 0.012 | +0.025, -0.010 | -0.005, -0.010 | -0.5 +- 1.3 |
| 170316_070319 | 334603 2002 TG312 | S27 | 20.5 | 34 | 1.76 | +0.020, -0.009 | 0.047, 0.041 | +0.030, +0.004 | -0.022, +0.005 | -2.4 +- 5.2 |
| 170316_070319 | 363557 2003 WQ139 | S8 | 21.5 | 17 | 1.48 | +0.059, -0.011 | 0.045, 0.046 | +0.025, +0.001 | -0.058, -0.015 | -7.6 +- 5.9 |
| 170329_051349 | 2012 KZ6 | N19 | 21.3 | 26 | 1.73 | -0.060, +0.085 | 0.057, 0.063 | -0.002, +0.008 | +0.048, -0.093 | +3.0 +- 3.6 |
| 170329_051349 | 169633 2002 HQ12 | N9 | 19.6 | 92 | 1.15 | -0.015, +0.031 | 0.029, 0.029 | -0.003, -0.004 | +0.026, -0.022 | +2.5 +- 2.7 |
| 170329_051349 | 73444 2002 NR12 | S14 | 19.2 | 126 | 0.89 | -0.051, -0.000 | 0.013, 0.018 | -0.001, +0.010 | +0.043, +0.026 | +5.3 +- 1.8 |
| 170329_051349 | 267866 2003 WM103 | S20 | 19.9 | 74 | 0.92 | -0.016, +0.008 | 0.013, 0.019 | -0.006, +0.001 | +0.017, -0.005 | +2.0 +- 1.5 |
| 170329_051349 | 94179 2001 AZ34 | S4 | 19.5 | 94 | 0.96 | -0.045, +0.001 | 0.014, 0.018 | -0.001, +0.017 | +0.038, +0.025 | +4.3 +- 1.8 |
| 170329_051504 | 2012 KZ6 | N19 | 21.3 | 29 | 0.74 | +0.042, +0.065 | 0.057, 0.058 | -0.002, +0.004 | -0.051, -0.058 | -3.2 +- 3.5 |
| 170329_051504 | 169633 2002 HQ12 | N9 | 19.6 | 98 | 0.49 | +0.015, -0.003 | 0.028, 0.026 | +0.006, -0.005 | -0.015, -0.004 | -1.4 +- 2.6 |
| 170329_051504 | 73444 2002 NR12 | S14 | 19.2 | 117 | 0.38 | -0.010, -0.025 | 0.012, 0.012 | -0.003, +0.003 | -0.004, +0.027 | -0.5 +- 1.4 |
| 170329_051504 | 267866 2003 WM103 | S20 | 19.9 | 69 | 0.39 | +0.008, -0.006 | 0.013, 0.013 | +0.008, +0.009 | -0.008, +0.005 | -1.0 +- 1.6 |
| 170329_051504 | 94179 2001 AZ34 | S4 | 19.5 | 88 | 0.41 | -0.000, -0.034 | 0.013, 0.014 | +0.003, -0.008 | -0.020, +0.028 | -2.2 +- 1.5 |
| 170522_013310 | 261603 2005 XX67 | N19 | 20.8 | 55 | 1.67 | -0.015, +0.000 | 0.029, 0.030 | -0.009, -0.037 | +0.006, -0.014 | +0.5 +- 2.5 |
| 170522_013310 | 492117 2013 LJ2 | N2 | 21.3 | 26 | 0.79 | -0.024, +0.052 | 0.048, 0.055 | +0.000, -0.002 | -0.046, -0.035 | -8.1 +- 9.7 |
| 170522_013310 | 136472 Makemake | S21 | 17.1 | | | not found: chip edge | | | | |
| 170522_013310 | 180605 2004 FC92 | S9 | 18.5 | 200 | 1.21 | +0.017, +0.016 | 0.013, 0.018 | -0.006, +0.002 | -0.019, +0.014 | -2.2 +- 2.0 |
| 180214_080406 | 794669 2007 AF12 | N18 | 21.7 | 29 | 0.66 | +0.075, -0.002 | 0.050, 0.044 | -0.004, -0.004 | -0.024, -0.071 | -2.2 +- 4.1 |
| 180214_080406 | 217489 2006 FP43 | N2 | 19.1 | 137 | 0.38 | -0.017, -0.003 | 0.011, 0.012 | +0.003, +0.012 | +0.016, +0.007 | +2.6 +- 1.8 |
| 180214_080406 | 765294 2013 TV232 | N2 | 22.2 | 17 | 0.23 | +0.061, -0.039 | 0.059, 0.077 | +0.002, +0.011 | -0.072, -0.007 | -19.1 +- 17.6 |
| 180214_080406 | 837309 2013 GE156 | N21 | 21.8 | 28 | 0.35 | -0.053, -0.046 | 0.063, 0.070 | +0.002, -0.010 | +0.024, +0.066 | +4.1 +- 11.1 |
| 180214_080406 | 447364 2006 AG20 | S11 | 20.9 | 46 | 0.40 | +0.017, +0.019 | 0.035, 0.034 | +0.007, +0.003 | +0.014, -0.021 | +2.1 +- 5.2 |
| 180214_080406 | 48254 2001 UE83 | S13 | 20.3 | 64 | 0.22 | +0.015, +0.037 | 0.014, 0.015 | +0.009, -0.003 | +0.017, -0.037 | +4.7 +- 4.1 |
| 180214_080406 | 2019 GZ173 | S6 | 22.2 | 14 | 0.26 | +0.054, +0.110 | 0.067, 0.054 | +0.002, -0.000 | +0.083, -0.090 | +19.1 +- 12.9 |
| 180314_062626 | 405803 2006 BS46 | N1 | 20.3 | 55 | 0.61 | -0.030, +0.043 | 0.035, 0.029 | -0.001, +0.002 | +0.052, +0.004 | +4.9 +- 2.9 (thrown out: flagged pixels) |
| 180314_062626 | 585421 2018 LL6 | N19 | 20.2 | 61 | 0.90 | -0.022, +0.013 | 0.041, 0.033 | -0.002, -0.008 | +0.019, +0.017 | +1.2 +- 2.2 |
| 180314_062626 | 363299 2002 LN6 | N23 | 19.9 | 83 | 0.47 | +0.063, -0.009 | 0.034, 0.030 | +0.010, +0.005 | -0.055, -0.032 | -6.8 +- 4.0 |
| 180314_062626 | 488431 2016 XW21 | N26 | 21.0 | 19 | 0.45 | +0.049, -0.057 | 0.044, 0.042 | +0.007, +0.002 | -0.072, +0.020 | -9.3 +- 5.6 |
| 180314_062753 | 405803 2006 BS46 | N1 | 20.3 | 57 | 1.54 | -0.044, +0.093 | 0.034, 0.033 | +0.003, -0.003 | +0.103, -0.010 | +9.7 +- 3.1 |
| 180314_062753 | 585421 2018 LL6 | N19 | 20.2 | 61 | 2.26 | -0.027, +0.057 | 0.043, 0.035 | -0.011, -0.001 | +0.062, +0.007 | +4.0 +- 2.3 |
| 180314_062753 | 363299 2002 LN6 | N23 | 19.9 | 80 | 1.18 | +0.065, +0.002 | 0.034, 0.033 | -0.001, -0.026 | -0.049, -0.042 | -6.1 +- 4.2 |
| 180314_062753 | 488431 2016 XW21 | N26 | 21.0 | 21 | 1.13 | -0.036, +0.033 | 0.048, 0.044 | -0.005, +0.008 | +0.048, -0.007 | +6.2 +- 6.1 |
| 210220_090216 | 79347 Medlov | N20 | 19.8 | 113 | 0.44 | -0.016, +0.007 | 0.013, 0.012 | +0.003, +0.006 | +0.014, +0.012 | +2.4 +- 2.1 |
| 210220_090216 | 548492 2010 MO134 | N29 | 21.1 | 47 | 0.38 | -0.005, +0.027 | 0.032, 0.033 | +0.003, -0.006 | +0.020, -0.019 | +3.9 +- 6.4 |
| 210220_090216 | 302950 2003 UJ11 | S27 | 20.4 | 53 | 0.47 | -0.016, +0.011 | 0.015, 0.015 | +0.004, -0.004 | +0.019, +0.003 | +3.1 +- 2.5 |
| 210220_090216 | 306063 2010 GG67 | S29 | 20.5 | 60 | 0.45 | +0.013, +0.022 | 0.033, 0.037 | -0.001, +0.014 | +0.002, -0.025 | +0.3 +- 5.7 |
| 210601_010217 | 770910 2016 CT253 | N24 | 21.9 | 20 | 1.37 | -0.026, -0.074 | 0.049, 0.060 | -0.007, -0.019 | +0.078, -0.012 | +10.8 +- 8.2 |
| 210601_010217 | 834566 2010 PK35 | S1 | 21.8 | 16 | 0.61 | -0.002, -0.068 | 0.081, 0.082 | +0.016, -0.016 | +0.068, -0.002 | +21.2 +- 25.5 |
| 210601_010217 | 513196 2005 QS115 | S31 | 22.1 | 15 | 0.85 | -0.056, -0.036 | 0.057, 0.057 | -0.016, +0.011 | +0.036, -0.056 | +8.2 +- 12.9 |
| 210601_010557 | 808732 2018 QF12 | N22 | 22.5 | 9 | 0.66 | -0.099, +0.019 | 0.098, 0.082 | +0.035, +0.019 | +0.031, -0.095 | +9.0 +- 24.9 |
| 210601_010557 | 770910 2016 CT253 | N4 | 21.9 | 19 | 1.37 | -0.027, -0.031 | 0.060, 0.060 | +0.000, -0.008 | +0.036, -0.021 | +4.9 +- 8.3 |
| 210601_010557 | 15960 Hluboka | N5 | 17.9 | 359 | 1.27 | -0.007, -0.009 | 0.011, 0.011 | +0.005, -0.005 | +0.011, -0.004 | +1.6 +- 1.7 |
| 210601_010557 | 541221 2011 CA5 | S13 | 22.4 | 11 | 0.80 | +0.014, +0.107 | 0.100, 0.078 | +0.005, +0.011 | -0.104, -0.028 | -24.6 +- 19.2 |
| 210601_010557 | 522233 2016 AG268 | S17 | 21.2 | 39 | 1.43 | +0.032, +0.015 | 0.039, 0.033 | -0.033, -0.012 | -0.021, +0.029 | -2.8 +- 4.3 |
| 210601_010557 | 562697 2016 AC173 | S24 | 21.2 | 38 | 1.08 | +0.018, -0.028 | 0.036, 0.033 | -0.003, +0.002 | +0.024, +0.023 | +4.2 +- 5.7 |
| 240401_041621 | 694063 2015 PC165 | N15 | 21.8 | 18 | 0.77 | -0.099, +0.017 | 0.071, 0.056 | -0.001, -0.004 | +0.091, +0.042 | +10.7 +- 7.8 |
| 240401_041621 | 2011 FM29 | N18 | 20.4 | 44 | 0.84 | -0.018, +0.023 | 0.047, 0.046 | -0.002, -0.014 | +0.029, -0.004 | +3.1 +- 5.0 |
| 240401_041621 | 187615 2007 AG16 | N2 | 19.6 | 105 | 0.77 | -0.002, +0.041 | 0.040, 0.031 | +0.004, -0.001 | +0.023, -0.033 | +2.8 +- 4.4 |
| 240401_041621 | 54457 2000 NC24 | N6 | 17.1 | 463 | 0.90 | -0.004, +0.019 | 0.011, 0.011 | -0.013, +0.015 | +0.015, -0.012 | +1.5 +- 1.1 |
| 240401_041621 | 120713 1997 QO2 | S15 | 19.9 | 67 | 1.08 | -0.003, +0.013 | 0.017, 0.014 | +0.000, +0.009 | +0.012, -0.007 | +1.0 +- 1.3 |
| 240401_041621 | 690686 2014 KX77 | S18 | 20.5 | 61 | 0.82 | -0.012, +0.004 | 0.044, 0.037 | -0.004, -0.012 | +0.011, +0.005 | +1.3 +- 4.5 |
| 240401_041621 | 88141 2000 WE174 | S4 | 18.8 | 178 | 0.77 | -0.021, +0.015 | 0.016, 0.016 | -0.030, +0.033 | +0.025, -0.008 | +2.9 +- 1.9 |

## How the middle of the trail was taken
Code A uses a symmetric Gaussian window widened by the trail length. Code B fits the star shape of the chip smeared along the JPL motion and centred on its middle. Copies with the same trail, added at blank places, come back with a median shift of at most 0.021" (faint ones) and mostly far less. Both codes agree to 0.045" or better on every asteroid.
