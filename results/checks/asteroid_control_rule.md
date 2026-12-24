# Rule for the known-asteroid control of peak 3

Written 2026-12-24 14:33 UTC, before any asteroid was looked at. No image of these chips had been opened in this session. One request to test the viewer fetched chip N20 of the 2024 image and threw it away unread.

**Question.** Do the header times, the site (W84) and the two measuring codes used for peak 3 put known asteroids where JPL says they were?

## Asteroids
- Source: IMCCE SkyBoT, 2.1 degrees around the object, for each of the 11 exposures at mid-exposure from W84. V 17 to 21.5, SkyBoT error under 1.5".
- The sky is thin here (ecliptic latitude about 28 deg). No exposure has an asteroid on the chip of the object, so all chips of the same exposure are used. All chips share one clock.
- For the five images that matter most (2018-02-14, 2021-02-20, 2021-06-01 twice, 2024-04-01) the list goes on to SkyBoT V 22.5. In the first 2021-06-01 exposure none of the 24 asteroids brighter than V 21.5 falls on a chip; only fainter ones do.
- Which chip: exposure list of the Legacy Surveys viewer; for the first 2021-06-01 image and 2024, where that list has gaps, chip centres from the viewer's pages.
- Places: JPL Horizons, station W84, ICRF astrometric, at the middle of the exposure and half an exposure before and after. The table is below and is fixed.

## Measuring
- Codes A and B of peak 3 (`results/followup/code/peak3_final/`), called unchanged for the star fit: cubic plate (A), header distortion plus linear fit (B), Gaia DR3. The result is the plain mean of A and B, as for peak 3.
- Colour set to that of an asteroid: BP-RP 0.85, g-r 0.58, with 0.2 mag doubt.
- Trail. A: Gaussian window widened by the trail length L (variance + L^2/12); the window is symmetric, so it settles on the middle of an even trail. B: star shape of the chip smeared along the JPL motion over the exposure and centred on its middle, then fitted. The middle of the trail stands for the middle of the exposure if the sky was equally clear throughout.
- Error per axis: scatter of 60 trailed copies added at blank places of the same chip and measured by both codes (mean of A and B), star fit, 0.2 mag of colour, 0.01" for the rest. The JPL error is added for the comparison.
- Code: `code/asteroid_control/meas.py`, pushed with this rule.

## Thrown out
Before pixels ("Before pixels" column): JPL error above 0.1" (1 sigma, both axes together); a source of Legacy DR10 within 3" of the trail. One exception: a DR10 source at the JPL place seen only in the band of this image is the asteroid itself.
After pixels: S/N under 8 (code B); any flagged pixel within one FWHM of the trail; no centroid within 3 pixels (0.8") of the JPL place in either code. The last kind is listed by name, because a large offset would look like that. Nothing is thrown out for its offset.

## Pass or fail
Offsets are measured minus JPL. Along the motion, offset divided by speed is a time error: plus means the true middle was later than our time.
1. **All together:** the median offset is within 0.05" in RA and in Dec.
2. **Scatter:** chi2 of all offsets, errors as above, has p above 0.01, and the robust scatter of offset/error is between 0.6 and 1.5.
3. **Each image:** weighted mean time error dt with error s.
   - pass: |dt| at most 5 s and s at most 3 s
   - weak pass: |dt| at most 5 s and s between 3 and 5 s
   - fail: |dt| above 5 s and above 3 s-errors
   - no decision: anything else.
   The number of asteroids is given; an image with one asteroid is marked.
4. **Negative control:** everything is measured again starting from the JPL place half an exposure later and compared with it. An image passes this control if the time error then found is above 5 s and at least 3 errors from zero. If not, the test cannot see clock errors in that image.
5. **Site control:** the same offsets against JPL places for the centre of the Earth must be far off (arcseconds). This tests the site only roughly; W84 and 807 cannot be told apart.

Not corrected, whatever comes out: any offset is reported, not removed. A later change of this rule is a dated entry at the end.

**Seen before the pixels, and worth knowing.** The neighbour check also showed that DR10 has catalogued some of these asteroids as one-night sources: 2003 UJ11, 2005 QS115, 2016 AC173 and 2016 AG268 (2021 images) lie 0.00" to 0.06" from the JPL place in that catalogue. So for the 2021 images I already had a hint of the answer when this was pushed. The limits above were drafted before that check and were not changed after it.

## The list
54 to use, 11 exposures. "Neighbour" and "JPL error" are thrown out before pixels.

| Image | Asteroid | Chip | V | JPL RA (deg) | JPL Dec (deg) | JPL error E, N, 1 sigma (") | Motion ("/h) | Trail (") | Arc | Before pixels |
|---|---|---|---|---|---|---|---|---|---|---|
| 170316_070319 | 136472 Makemake | S18 | 17.0 | 194.7921034 | +25.2296605 | 0.001, 0.001 | 2.5 | 0.14 | 1955-2026 | use |
| 170316_070319 | 108276 2001 HU57 | S22 | 18.2 | 194.2925383 | +25.4424990 | 0.001, 0.001 | 34.0 | 1.84 | 1995-2025 | use |
| 170316_070319 | 184075 2004 GU20 | S16 | 19.4 | 194.2189258 | +25.2646629 | 0.023, 0.020 | 34.2 | 1.85 | 2003-2026 | use |
| 170316_070319 | 334603 2002 TG312 | S27 | 20.5 | 194.3350293 | +25.5413446 | 0.033, 0.035 | 32.5 | 1.76 | 2002-2025 | use |
| 170316_070319 | 363557 2003 WQ139 | S8 | 21.5 | 193.4288491 | +25.1360815 | 0.004, 0.001 | 27.4 | 1.48 | 2003-2025 | use |
| 170316_070319 | 328035 2007 LS4 | N10 | 20.3 | 193.9142938 | +24.5872334 | 0.032, 0.031 | 30.3 | 1.64 | 2004-2026 | neighbour |
| 170316_070319 | 561369 2015 TU18 | S28 | 20.4 | 194.8650526 | +25.5387999 | 0.035, 0.028 | 44.8 | 2.43 | 2004-2025 | neighbour |
| 170329_051349 | 73444 2002 NR12 | S14 | 19.2 | 192.8490953 | +25.3631653 | 0.001, 0.000 | 29.7 | 0.89 | 1998-2025 | use |
| 170329_051349 | 94179 2001 AZ34 | S4 | 19.5 | 193.7350304 | +25.1233154 | 0.002, 0.001 | 31.9 | 0.96 | 1997-2026 | use |
| 170329_051349 | 169633 2002 HQ12 | N9 | 19.6 | 193.2522808 | +24.7973249 | 0.024, 0.022 | 38.3 | 1.15 | 1995-2025 | use |
| 170329_051349 | 267866 2003 WM103 | S20 | 19.9 | 192.9610141 | +25.5547997 | 0.002, 0.001 | 30.8 | 0.92 | 1999-2025 | use |
| 170329_051349 | 2012 KZ6 | N19 | 21.3 | 194.6091747 | +24.4970066 | 0.052, 0.054 | 57.6 | 1.73 | 2012-2025 | use |
| 170329_051349 | 136472 Makemake | S19 | 17.0 | 194.5775524 | +25.3242590 | 0.001, 0.001 | 2.5 | 0.08 | 1955-2026 | neighbour |
| 170329_051349 | 675556 2015 XD262 | S5 | 20.0 | 194.1647276 | +24.9867295 | 0.055, 0.055 | 42.1 | 1.26 | 2004-2023 | neighbour |
| 170329_051349 | 626854 2007 YU76 | N29 | 20.8 | 193.4914814 | +24.0586139 | 0.050, 0.045 | 32.2 | 0.97 | 2004-2024 | neighbour |
| 170329_051349 | 492692 2014 PN54 | N13 | 21.1 | 194.5827629 | +24.7565473 | 0.035, 0.026 | 34.4 | 1.03 | 2010-2026 | neighbour |
| 170329_051504 | 73444 2002 NR12 | S14 | 19.2 | 192.8488653 | +25.3632880 | 0.001, 0.000 | 29.7 | 0.38 | 1998-2025 | use |
| 170329_051504 | 94179 2001 AZ34 | S4 | 19.5 | 193.7347944 | +25.1234626 | 0.002, 0.001 | 31.9 | 0.41 | 1997-2026 | use |
| 170329_051504 | 169633 2002 HQ12 | N9 | 19.6 | 193.2519708 | +24.7974583 | 0.024, 0.022 | 38.3 | 0.49 | 1995-2025 | use |
| 170329_051504 | 267866 2003 WM103 | S20 | 19.9 | 192.9607389 | +25.5548324 | 0.002, 0.001 | 30.8 | 0.39 | 1999-2025 | use |
| 170329_051504 | 2012 KZ6 | N19 | 21.3 | 194.6086654 | +24.4969425 | 0.052, 0.054 | 57.6 | 0.74 | 2012-2025 | use |
| 170329_051504 | 136472 Makemake | S19 | 17.0 | 194.5775313 | +25.3242667 | 0.001, 0.001 | 2.5 | 0.03 | 1955-2026 | neighbour |
| 170329_051504 | 675556 2015 XD262 | S5 | 20.0 | 194.1643566 | +24.9866660 | 0.055, 0.055 | 42.1 | 0.54 | 2004-2023 | neighbour |
| 170329_051504 | 626854 2007 YU76 | N29 | 20.8 | 193.4912165 | +24.0587139 | 0.050, 0.045 | 32.2 | 0.41 | 2004-2024 | neighbour |
| 170329_051504 | 492692 2014 PN54 | N13 | 21.1 | 194.5824993 | +24.7566911 | 0.035, 0.026 | 34.4 | 0.44 | 2010-2026 | neighbour |
| 170329_051504 | 708689 2012 HM66 | N25 | 21.6 | 193.0402611 | +24.2791282 | 0.041, 0.040 | 30.6 | 0.39 | 2002-2025 | neighbour |
| 170522_013310 | 136472 Makemake | S21 | 17.1 | 193.7483237 | +25.3987848 | 0.001, 0.001 | 1.7 | 0.06 | 1955-2026 | use |
| 170522_013310 | 180605 2004 FC92 | S9 | 18.5 | 193.3191572 | +25.1559780 | 0.001, 0.000 | 31.3 | 1.21 | 2000-2026 | use |
| 170522_013310 | 261603 2005 XX67 | N19 | 20.8 | 194.9251220 | +24.4163647 | 0.006, 0.003 | 43.3 | 1.67 | 2002-2025 | use |
| 170522_013310 | 492117 2013 LJ2 | N2 | 21.3 | 193.2286942 | +24.8642432 | 0.038, 0.035 | 20.5 | 0.79 | 2008-2026 | use |
| 180214_080406 | 217489 2006 FP43 | N2 | 19.1 | 195.9044597 | +23.6780966 | 0.002, 0.002 | 22.3 | 0.38 | 2002-2026 | use |
| 180214_080406 | 48254 2001 UE83 | S13 | 20.3 | 197.3939800 | +23.9531678 | 0.001, 0.001 | 13.0 | 0.22 | 1975-2026 | use |
| 180214_080406 | 447364 2006 AG20 | S11 | 20.9 | 196.8951329 | +23.9555486 | 0.032, 0.030 | 23.5 | 0.40 | 2004-2024 | use |
| 180214_080406 | 794669 2007 AF12 | N18 | 21.7 | 197.1238996 | +23.2641837 | 0.046, 0.039 | 39.1 | 0.66 | 2007-2025 | use |
| 180214_080406 | 837309 2013 GE156 | N21 | 21.8 | 196.5104858 | +23.1564313 | 0.060, 0.068 | 20.9 | 0.35 | 2006-2026 | use |
| 180214_080406 | 765294 2013 TV232 | N2 | 22.2 | 195.9038359 | +23.6037592 | 0.054, 0.067 | 13.6 | 0.23 | 2007-2025 | use |
| 180214_080406 | 2019 GZ173 | S6 | 22.2 | 197.2925992 | +23.8391153 | 0.055, 0.044 | 15.6 | 0.26 | 2015-2025 | use |
| 180214_080406 | 2013 AP210 | S31 | 21.9 | 197.1205191 | +24.5824816 | 0.106, 0.104 | 37.9 | 0.64 | 2004-2025 | JPL error |
| 180214_080406 | 2026 DC20 | N28 | 22.1 | 197.3282897 | +22.9702345 | 0.287, 0.096 | 62.5 | 1.06 | 2016-2026 | JPL error; neighbour |
| 180214_080406 | 2006 UW251 | S28 | 22.1 | 197.1051033 | +24.4751112 | 0.258, 0.331 | 22.0 | 0.37 | 2006-2026 | JPL error |
| 180314_062626 | 363299 2002 LN6 | N23 | 19.9 | 197.1799712 | +23.0664187 | 0.031, 0.026 | 29.2 | 0.47 | 2002-2025 | use |
| 180314_062626 | 585421 2018 LL6 | N19 | 20.2 | 197.9635771 | +23.1849800 | 0.039, 0.027 | 55.7 | 0.90 | 2005-2026 | use |
| 180314_062626 | 405803 2006 BS46 | N1 | 20.3 | 196.0585233 | +23.5454580 | 0.030, 0.024 | 38.1 | 0.61 | 2006-2024 | use |
| 180314_062626 | 488431 2016 XW21 | N26 | 21.0 | 196.7225701 | +22.9302814 | 0.029, 0.026 | 28.0 | 0.45 | 2009-2025 | use |
| 180314_062626 | 2016 NN94 | S4 | 20.5 | 197.0939876 | +23.7932882 | 0.094, 0.059 | 78.1 | 1.26 | 2016-2024 | JPL error |
| 180314_062626 | 894754 2018 FE39 | N8 | 21.4 | 196.2596941 | +23.4496672 | 0.100, 0.044 | 36.0 | 0.58 | 2012-2026 | JPL error |
| 180314_062626 | 2010 BC114 | N21 | 21.5 | 196.5466765 | +23.1344623 | 0.093, 0.125 | 37.4 | 0.60 | 2010-2024 | JPL error |
| 180314_062753 | 363299 2002 LN6 | N23 | 19.9 | 197.1797205 | +23.0666031 | 0.031, 0.026 | 29.2 | 1.18 | 2002-2025 | use |
| 180314_062753 | 585421 2018 LL6 | N19 | 20.2 | 197.9633748 | +23.1855116 | 0.039, 0.027 | 55.7 | 2.26 | 2005-2026 | use |
| 180314_062753 | 405803 2006 BS46 | N1 | 20.3 | 196.0583076 | +23.5457883 | 0.030, 0.024 | 38.1 | 1.54 | 2006-2024 | use |
| 180314_062753 | 488431 2016 XW21 | N26 | 21.0 | 196.7223166 | +22.9304404 | 0.029, 0.026 | 27.9 | 1.13 | 2009-2025 | use |
| 180314_062753 | 2016 NN94 | S4 | 20.5 | 197.0938243 | +23.7940628 | 0.094, 0.059 | 78.0 | 3.17 | 2016-2024 | JPL error |
| 180314_062753 | 894754 2018 FE39 | N8 | 21.4 | 196.2593946 | +23.4499052 | 0.100, 0.044 | 36.0 | 1.46 | 2012-2026 | JPL error |
| 180314_062753 | 2010 BC114 | N21 | 21.5 | 196.5462722 | +23.1345325 | 0.093, 0.125 | 37.4 | 1.52 | 2010-2024 | JPL error |
| 210220_090216 | 79347 Medlov | N20 | 19.8 | 200.3623126 | +22.1992305 | 0.005, 0.003 | 21.2 | 0.44 | 1996-2026 | use |
| 210220_090216 | 302950 2003 UJ11 | S27 | 20.4 | 201.2387955 | +23.5093769 | 0.005, 0.004 | 22.5 | 0.47 | 2003-2026 | use |
| 210220_090216 | 306063 2010 GG67 | S29 | 20.5 | 200.6761932 | +23.6490709 | 0.030, 0.034 | 21.6 | 0.45 | 2003-2026 | use |
| 210220_090216 | 548492 2010 MO134 | N29 | 21.1 | 200.6811246 | +21.8552810 | 0.028, 0.029 | 18.3 | 0.38 | 2010-2026 | use |
| 210220_090216 | 2015 CC31 | S27 | 22.1 | 200.9585759 | +23.5181897 | 0.106, 0.100 | 32.6 | 0.68 | 2015-2026 | JPL error; neighbour |
| 210220_090216 | 2019 VH11 | S21 | 22.1 | 200.5118596 | +23.3668548 | 0.134, 0.106 | 20.4 | 0.42 | 2019-2025 | JPL error |
| 210601_010217 | 834566 2010 PK35 | S1 | 21.8 | 197.4108754 | +23.1618502 | 0.064, 0.061 | 11.5 | 0.61 | 2009-2026 | use |
| 210601_010217 | 770910 2016 CT253 | N24 | 21.9 | 199.1074398 | +22.5242376 | 0.031, 0.028 | 25.9 | 1.37 | 2013-2025 | use |
| 210601_010217 | 513196 2005 QS115 | S31 | 22.1 | 198.7117827 | +24.0265017 | 0.029, 0.024 | 16.0 | 0.85 | 2005-2024 | use |
| 210601_010217 | 2010 XK43 | S18 | 22.3 | 198.7550821 | +23.4962082 | 0.108, 0.052 | 26.4 | 1.39 | 2006-2025 | JPL error |
| 210601_010217 | 2014 QX443 | S10 | 22.8 | 198.1293824 | +23.3853621 | 0.097, 0.102 | 16.2 | 0.86 | 2014-2026 | JPL error |
| 210601_010557 | 15960 Hluboka | N5 | 17.9 | 199.5527506 | +22.4677256 | 0.000, 0.000 | 24.1 | 1.27 | 1997-2026 | use |
| 210601_010557 | 562697 2016 AC173 | S24 | 21.2 | 199.6686977 | +23.1816336 | 0.022, 0.016 | 20.5 | 1.08 | 2003-2025 | use |
| 210601_010557 | 522233 2016 AG268 | S17 | 21.2 | 199.4450753 | +22.8914100 | 0.022, 0.019 | 27.1 | 1.43 | 2006-2025 | use |
| 210601_010557 | 770910 2016 CT253 | N4 | 21.9 | 199.1073513 | +22.5238051 | 0.031, 0.028 | 26.0 | 1.37 | 2013-2025 | use |
| 210601_010557 | 541221 2011 CA5 | S13 | 22.4 | 199.9288495 | +22.7542986 | 0.034, 0.025 | 15.2 | 0.80 | 2011-2025 | use |
| 210601_010557 | 808732 2018 QF12 | N22 | 22.5 | 199.0706080 | +21.9434407 | 0.045, 0.025 | 12.5 | 0.66 | 2014-2025 | use |
| 210601_010557 | 467901 2011 HN61 | N24 | 21.3 | 199.8050984 | +22.0487575 | 0.027, 0.028 | 44.8 | 2.36 | 2009-2026 | neighbour |
| 210601_010557 | 2010 XK43 | S29 | 22.3 | 198.7549020 | +23.4957919 | 0.108, 0.052 | 26.4 | 1.39 | 2006-2025 | JPL error |
| 240401_041621 | 54457 2000 NC24 | N6 | 17.1 | 205.0032869 | +21.3745514 | 0.002, 0.001 | 35.9 | 0.90 | 1999-2025 | use |
| 240401_041621 | 88141 2000 WE174 | S4 | 18.8 | 204.4185261 | +21.4265214 | 0.003, 0.002 | 30.9 | 0.77 | 2000-2025 | use |
| 240401_041621 | 187615 2007 AG16 | N2 | 19.6 | 203.8542545 | +21.2882404 | 0.036, 0.027 | 30.6 | 0.77 | 1995-2025 | use |
| 240401_041621 | 120713 1997 QO2 | S15 | 19.9 | 203.8600233 | +21.8615175 | 0.006, 0.001 | 43.1 | 1.08 | 1997-2025 | use |
| 240401_041621 | 2011 FM29 | N18 | 20.4 | 204.9481449 | +21.0344075 | 0.044, 0.042 | 33.5 | 0.84 | 2011-2025 | use |
| 240401_041621 | 690686 2014 KX77 | S18 | 20.5 | 204.7286762 | +21.8723706 | 0.041, 0.034 | 32.8 | 0.82 | 2008-2025 | use |
| 240401_041621 | 694063 2015 PC165 | N15 | 21.8 | 203.8645054 | +21.0161936 | 0.056, 0.039 | 30.7 | 0.77 | 2006-2025 | use |
| 240401_041621 | 2017 DZ34 | S28 | 21.1 | 205.0004912 | +22.1092126 | 0.240, 0.156 | 23.3 | 0.58 | 2010-2024 | JPL error; neighbour |
| 240401_041621 | 467628 2008 KK42 | N6 | 21.5 | 205.1546572 | +21.3237590 | 0.037, 0.027 | 35.1 | 0.88 | 1996-2025 | neighbour |
| 240401_041621 | 2008 KO35 | S17 | 21.6 | 204.6464392 | +21.8539506 | 0.078, 0.073 | 30.8 | 0.77 | 2008-2025 | JPL error |
