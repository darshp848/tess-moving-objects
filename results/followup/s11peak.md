# S11 cam1 ccd4 peak (x 973.4, y 1831.6)

24 December 2026, about 15:15 UTC. Private. Nothing was submitted or sent to anyone.

**Status: linked candidate. Not confirmed from the ground.** Two TESS sectors hold strong moving signals that fit one object on a backward, nearly parabolic orbit; bound or not is open. The images of 23 May 2018 show a source at a place the orbit allows, and it moves as the orbit says. One ground night, 23 May 2018, now passes a rule that was pushed before the pixels were opened (rule 13, three i frames). The test on a second night, 13 July 2018 (rule 12c), gives no decision: the frames are too shallow. Two such nights are needed for "confirmed from the ground".

No list checked below holds this object. That does not show that nobody has found it.

## Orbit
Heliocentric, J2000 ecliptic, epoch JD 2458610.24 TDB, no limit on e. Fitted to measured positions, each with 0.15 px added to its error (0.3 px in the last row).

| Data | chi2 / numbers | e | q (au) | i (deg) | node | peri |
|---|---|---|---|---|---|---|
| 15 TESS positions | 7.4 / 30 | 1.003 +- 0.006 | 16.70 +- 0.03 | 151.40 | 70.33 | 189.0 +- 0.4 |
| + mean place of 23 May 2018 | 8.6 / 32 | 0.998 +- 0.004 | 16.74 +- 0.01 | 151.41 | 70.33 | 189.41 +- 0.06 |
| same, 0.3 px | 3.3 / 32 | 0.998 +- 0.006 | 16.74 +- 0.02 | 151.41 | 70.33 | 189.4 +- 0.1 |

With TESS alone and 0.3 px, e is 1.002 +- 0.009. The Sun distance in May 2019 was 17.5 au, growing; nearest the Sun about December 2015. The second row stands only if the May source is the object. State vector and all positions: `s11peak_orbit.json`.
An earlier fit used two places from February 2019. They did not pass their test and are out. `s11peak_orbit_rule12.json` keeps that orbit only because rules 9 and 12 name it.

## TESS
**Positions, one per part of each sector** (J2000, error about 2 to 5" from the peak shape, from the TESS place):

| BTJD | S/N | RA | Dec | | BTJD | S/N | RA | Dec |
|---|---|---|---|---|---|---|---|---|
| 1600.914 | 6.9 | 212.0929 | -30.2705 | | 2310.818 | 6.4 | 198.0551 | -30.6995 |
| 1603.555 | 7.5 | 211.8665 | -30.2203 | | 2313.172 | 8.2 | 197.8654 | -30.6562 |
| 1606.256 | 11.8 | 211.6307 | -30.1687 | | 2315.526 | 8.3 | 197.6782 | -30.6079 |
| 1608.652 | 10.2 | 211.4181 | -30.1215 | | 2317.880 | 9.0 | 197.4840 | -30.5596 |
| 1617.235 | 8.2 | 210.6981 | -29.9322 | | 2323.130 | 7.5 | 197.0688 | -30.4341 |
| 1619.902 | 10.8 | 210.4781 | -29.8710 | | 2325.818 | 8.9 | 196.8610 | -30.3713 |
| 1622.568 | 10.9 | 210.2581 | -29.8098 | | 2328.505 | 10.3 | 196.6528 | -30.3048 |
| | | | | | 2331.234 | 7.7 | 196.4382 | -30.2362 |

Three more parts were too weak to measure (S/N 3.9, 2.5, 3.2). Each position was searched within 1.7 px of the joint path.

- **Own load of the raw frames:** z 25.5 (survey 27.0). Separate method without the survey's cleaning: S/N 9.8, and 12.2 without scattered-light days. One of its five time pieces (1615.0 to 1619.4) shows nothing; the matched filter does show the object there.
- **Backward, from Sector 11 alone.** The speed does not decide it, the shape of the path does. chi2 for 14 numbers: 3.7 at 16 au from TESS (backward), 45 at 12 au and 230 at 9 au (forward, misfits up to 2 px). Both spacecraft orbits agree. Control 2013 AZ60, same field: forward, 10.7 au (JPL 11.3).
- **Sector 37** cam1 ccd2, two years later, rule 4 pushed before the result: blind search, z 23.4 at x 375.5, y 1525.5, velocity -12.2, -1.0 px/day, inside the box and speed range. Highest reversed peak in the same tiles 7.0. It lies near the edge of the box.
- **Third epoch (corrected 16:50 UTC).** S9 to 13, 36 to 39, 63 to 66 and 90 to 94 were asked at first; the review found that Sectors 100 and 101 (2026) also hold the orbit. Joint test there: S/N 5.1, 0 of 400, V about 23.1, `s11_third_sector.md`.
- **Not an electronic copy.** In Sector 11 the source crosses from one output to the next (column 1024): S/N 18.3 before and 17.8 after, on one path. A copy would jump or turn there. Copied and mirrored columns of the other outputs, same rows, both sectors: at most 2.7. No known mover slower than 20 px/day on those rows; the brightest asteroids on the chips (V 13.2 and 14.3) are elsewhere and move at 32 to 39 px/day.
- **Width.** 2.50 +- 0.25 by 2.04 +- 0.10 px; 2013 AZ60 1.91 +- 0.16 by 1.56 +- 0.13. Wider, but with one comparison only.

## Ground
A = light in units of what TESS sees (V 20.8, solar colours).

**Point source: not there.** Rule 1 failed on DECam 15 and 27 February 2019 and VST 13 and 18 March 2019, also in the small region of the joint orbit. Control: 34 of 36 known asteroids with V below 21.9 are in the VST lists.

**Spread-out source.** This idea came after those misses.

*23 May 2018, DECam, nine frames in 18 minutes:*

| Frame | Band | MJD middle | RA | Dec | Error E, N (") | S/N |
|---|---|---|---|---|---|---|
| 044748 | z | 58261.20032 | 218.24415 | -29.08669 | 0.33, 0.30 | 5.5 |
| 044935 | z | 58261.20156 | 218.24436 | -29.08661 | 0.23, 0.23 | 6.3 |
| 045122 | z | 58261.20280 | 218.24400 | -29.08671 | 0.36, 0.37 | 4.2 |
| 045832 | r | 58261.20768 | 218.24361 | -29.08668 | 0.23, 0.25 | 7.9 |
| 050003 | r | 58261.20874 | 218.24368 | -29.08660 | 0.24, 0.21 | 7.2 |
| 050134 | r | 58261.20979 | 218.24342 | -29.08663 | 0.21, 0.26 | 7.1 |
| 050305 | g | 58261.21078 | 218.24361 | -29.08643 | 0.36, 0.39 | 4.7 |
| 050426 | g | 58261.21172 | 218.24327 | -29.08652 | 0.32, 0.29 | 5.1 |
| 050547 | g | 58261.21265 | 218.24339 | -29.08648 | 0.44, 0.41 | 4.8 |

- **Moving or fixed?** chi2 for 18 numbers: moving with the orbit 21.2, fixed source 149.7, reversed 552.6. Measured motion -11.1 +- 1.0, +1.7 +- 1.0"/h; orbit -11.2, +3.0.
- **Reference taken off.** 18 frames of 2014, 2017 and April to 2 May 2018, no May 23 data: nothing at the place (g -0.04 +- 0.02, r 0.00 +- 0.01, z -0.02 +- 0.03; the source has A 0.2 to 0.3). S/N 18.2 after subtraction; 456 shifted places reach 4.7. This number does not include the search over the region.
- **Honest chance number for rule 8.** All four sets and both widths on 1,000 shifted copies: smallest p 0.015, and 8% of the shifted trials do as well. **So rule 8 is not passed** (rule 13 below is a separate test on new frames). My first value, p 0.00997, came from 300 copies. Bright stars fill the tail of these controls. The motion was not part of the rule.
- **Shape.** A 0.11 as a point, 0.45 at FWHM 5", 0.73 at 10".
- With the orbit from TESS alone the place is 1.1 sigma from the prediction, in a region 128" x 10".

*All sets of rule 8:*

| Set | FWHM 5": S/N, A, p | FWHM 10": S/N, A, p |
|---|---|---|
| A, 1 and 2 March 2021 | 8.9, 0.57, 0.04 | 10.2, 1.68, 0.02 (bright star 10" away) |
| B, 23 May 2018 | 13.6, 0.45, 0.015 | 9.6, 0.73, 0.14 |
| C, 6 and 7 April 2017 | 5.3, 0.28, 0.21 | 4.4, 0.75, 0.26 |
| D, 2 February 2020 | 6.1, 0.53, 0.04 | 6.2, 1.23, 0.05 |

*Rule 9 (FWHM 3", wider masks), nights outside the fit, expected A 0.27:*

| Night | S/N, expected | p | Verdict |
|---|---|---|---|
| 18 March 2019 VST g | 4.7, 4.8 | 0.003 | passes, but the frame had been measured before |
| 24 August 2016 | 2.1, 7.6 | 0.86 | **miss** |
| 7 April 2017 | 6.2, 11.6 | 0.02 | does not pass |
| 2 February 2020 | 3.7, 5.9 | 0.07 | does not pass |
| 1 and 2 March 2021 | 3.5, 7.0 and 4.5, 4.7 | 0.21, 0.06 | do not pass |
| 25 July 2021 | 2.6, 4.1 | 0.24 | does not pass |
| 13 March, 15 July, 14 Aug 2019; 22, 25 Aug 2016; 6 April 2017 | 2.4 to 4.7 | 0.02 to 0.6 | expected below 4, do not count |

One pass in 13 nights at the lowest possible p happens by chance in about 4% of such sets. VST 17 March 2019, raw frames (rule 12b): S/N 2.9, expected 3.1, p 0.09, does not count. The 2016 miss is not explained; the true region is larger than the one searched.

**February 2019 places** (S/N 5.9 and 5.7 in smoothed maps, listed before Sector 37 was loaded): not accepted, and not in the orbit. The orbit from TESS and May 2018 puts the object 1.4" and 1.6" from them along a line 35" long, but 27 February is 2.4" off across it (2.7 sigma).

**Control:** 2014 UN271 is found on 3 of 3 frames within 0.4". C/2019 E3 could not be measured. No control yet with a wide and faint source.

**Order in time.** Rules 4 and 12 were pushed before their pixels were opened. Rules 5 to 8 were pushed together with their results; that they came first cannot be proven from git. The 5" profile was chosen after the February and March misses, the 3" profile after May 2018, the wider masks after March 2021.

## Tests with rules pushed first (24 December, rules in b775213 at 15:07:42 UTC)
| Test | Opened | Result | Verdict |
|---|---|---|---|
| Rule 12c: 13 July 2018, two raw r frames of 30 s | 15:07:50 | expected S/N 1.1, needed 4 | **no decision** |
| Rule 13a: 23 May 2018, three i frames of 78 s | 15:09:45 | S/N 13.7, expected 11.1; p 0.0005; A 0.33 +- 0.02, per frame 0.36, 0.34, 0.28 | **passes** |

- **July.** Calibration is valid, but the stars give only about 17% of the light per second that they give in May, so cloud is likely. I had guessed an expected S/N of 6; that was wrong. The code printed S/N 13.1 (p 0.06), which comes from the mag 18.8 star 8" away: A is 0.5 in one frame and 5.8 in the other. This says nothing for or against the object.
- **May, i.** The place is empty in three i frames of other dates (mean A 0.003 +- 0.024). Injected sources of A 0.27 were found in 95% of tries.
- **What the May pass means.** The source is real, it is there in a third band, and it moves. It is the same night and field as before, and the place tested came from that night's own z, r and g frames. So it is not a second night and does not test the orbit over years.
- **Motion, i, z and r together** (archive versions, nine frames): chi2 for 18 numbers 18.5 with the orbit, 124.8 fixed, 423.6 reversed. The archive and Legacy versions of z and r agree within 0.1".
- **Is it the TESS object?** With TESS alone it lies 1.1 sigma from the prediction, in a region 128" x 10", and moves as predicted. If there were as many as 30 unknown objects per square degree with this motion, one would fall in that region by chance in about 0.3% of cases. This is a rough estimate with an assumed density.

## Known-object checks
- JPL by position, asteroids and comets, 0.4 deg, seven dates April 2017 to December 2026: nothing near with this motion.
- JPL (4,099) and MPC comet orbits: none with this plane and q; largest q in the MPC files 14.1 au.
- MPCORB: 165 orbits with i above 100 deg, only 2021 UL19 within 8 deg in plane (q 1.9 au). Worker D's supplement: that one and A/2025 O4, both different.
- 69,319 distant orbits near the Sector 11 place: none. Six incomplete orbits cross it, all forward.
- MPC isolated tracklets within 60 days of May 2019: none within 300".
- Planets: Jupiter 46 deg away, others farther, so no moon.

## Not checked
A second ground night deep enough for a decision: none found in the public lists so far. ZTF: no difference images here. Tracklets in 2018 and 2021. Pan-STARRS1 2010 to 2014 and SkyMapper 2017 and 2018 (not opened). SkyBoT, embargoed lists, MPEC texts. Colours: solar assumed. The independent review was not read.

Picture: `s11peak.png`. Rules and results in order: `s11peak_rules.txt`. Scripts: `code/s11/`.
