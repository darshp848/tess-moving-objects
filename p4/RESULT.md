# P4 (A36): careful places, more nights

**First version, 25 December 2026, 06:30 UTC. The review and the check against known objects are still running.**
AI programs (Claude) did all of this. **No astronomer has checked it.** Nothing was sent to anyone.

**Answer so far: the places are good and the arc is 24 years long. All rules that can be tested now are passed. "Ready for a last check" waits for the known-object check.**
- **Places.** Two programs that share no code measured the images again, the second one blind. They agree to 0.01 arcsec in all six images of the old list that can be measured, also in the two where the older programs differed by 0.2 arcsec.
- **More nights.** P4 is in images of 3 September 2000 (Sloan survey, SDSS), 11 September 2001 (Canada-France-Hawaii Telescope), 19 September 2001 (Sloan) and 11 August 2016 (Dark Energy Camera). Each place was written and pushed before the image was opened. The misses were 0.1, 0.9, 0.1 and 0.1 arcsec.
- **Count: 13 positions on 9 nights, three telescopes, 2000 to 2024.** Needed were 5 on 4 nights.
- **Known?** In no list read so far. But a team (Cheng, Li and Yang) searched the archive of the DECaLS survey, which holds most of the images of 2015 to 2017, for distant objects. They may have it (`known/KNOWN.md`).
- **The older count stays in the record:** of six images that the two programs of `survey-p` share, four agreed and two did not. The new measurement replaces it, as the task says.

## Positions that count
Place of the second program, larger error of the two, in arcsec. "Minus orbit": east and north.

| Middle, UTC | Station | Image, band | RA | Dec | Error | S/N, first and second | Second minus first | Minus orbit | |
|---|---|---|---|---|---|---|---|---|---|
| 2000-09-03 05:49:39 | 645 | sdss-1659-2-158-r, r | 328.685876 | -8.543150 | 0.09, 0.08 | 7.6, 7.6 | -0.012, -0.001 | +0.04, -0.07 | new year, place written before; 1 of 1,000 moved regions |
| 2000-09-03 05:54:26 | 645 | sdss-1659-2-158-g, g | 328.685773 | -8.543080 | 0.12, 0.12 | 6.7, 7.4 | +0.017, -0.011 | -0.10, +0.25 | 0.27 arcsec off the orbit; 0 of 1,000 moved regions |
| 2001-09-11 09:33:26 | T14 | cfht-602494, R | 329.366396 | -7.578175 | 0.02, 0.02 | 28.3, 27.2 | +0.007, -0.005 | -0.01, -0.01 | new year, place written before; 1 of 1,000 moved regions |
| 2001-09-19 06:01:31 | 645 | sdss-2576-5-52-r, r | 329.227625 | -7.619779 | 0.10, 0.10 | 7.3, 7.7 | -0.005, -0.033 | +0.04, +0.03 | place written before; 0 of 1,000 moved regions |
| 2001-09-19 06:02:43 | 645 | sdss-2576-5-52-i, i | 329.227662 | -7.619750 | 0.14, 0.14 | 5.3, 5.2 | +0.000, -0.008 | +0.23, +0.15 | weakest one, at the S/N limit; 1 of 1,000 moved regions |
| 2015-10-29 00:53:18 | W84 | decam-488158-N1, z | 339.791117 | +5.900575 | 0.09, 0.11 | 6.8, 7.2 | +0.003, +0.003 | -0.03, -0.01 | passes the shape rule only as written, barely; the first program as run rejected it |
| 2016-08-11 05:43:50 | W84 | decam-562820-N10, g | 341.865640 | +7.354826 | 0.06, 0.06 | 17.0, 17.9 | +0.001, -0.004 | +0.04, +0.00 | new night, place written before |
| 2017-07-21 05:42:20 | W84 | decam-660462-N26, r | 342.977941 | +8.331224 | 0.06, 0.05 | 15.8, 15.9 | -0.003, +0.008 | +0.01, -0.02 |  |
| 2017-07-21 05:44:38 | W84 | decam-660463-N26, g | 342.977917 | +8.331236 | 0.05, 0.05 | 19.0, 19.7 | -0.005, -0.002 | +0.00, +0.02 |  |
| 2017-07-25 06:49:34 | W84 | decam-661964-N27, r | 342.922162 | +8.332480 | 0.05, 0.05 | 14.6, 14.3 | -0.005, +0.005 | -0.00, -0.02 | fixed brighter source 3.4 arcsec away |
| 2017-07-25 06:58:48 | W84 | decam-661967-N27, g | 342.922067 | +8.332473 | 0.06, 0.06 | 17.8, 16.9 | -0.000, +0.001 | -0.01, -0.04 | fixed star 3.7 arcsec away; same night as 661964 |
| 2017-08-21 04:20:01 | W84 | decam-669945-S28, r | 342.470973 | +8.273675 | 0.12, 0.08 | 11.5, 10.4 | +0.001, +0.010 | -0.15, +0.15 |  |
| 2024-08-26 06:28:56 | W84 | decam-1321786-S11, i | 347.943396 | +14.822669 | 0.08, 0.08 | 10.1, 10.0 | -0.007, -0.001 | +0.02, -0.02 | second program: S/N 3.9 on another night 1.4 arcsec away |

## Orbit
From these positions alone: no TESS, no sums of images. Heliocentric, ecliptic J2000. Errors are 1 sigma and formal.

| | |
|---|---|
| Positions, nights | 13, 9 |
| First, last | 2000-09-03, 2024-08-26 |
| Epoch (JD TDB) | 2457956.5 |
| a (au) | 41.3463 +- 0.002 |
| e | 0.08951 +- 2e-05 |
| i (deg) | 31.0618 +- 3e-05 |
| q (au) | 37.6455 +- 0.003 |
| node, perihelion direction, mean anomaly (deg) | 321.8122, 253.3761, 127.2907 |
| distance from the Sun at the epoch (au) | 43.782 |
| chi-square, degrees of freedom, chance | 17.1, 20, 0.64 |
| largest residual (sigma); rms per axis (arcsec) | 2.02; 0.090 |
| largest difference between the two orbit programs (arcsec) | 1e-05 |
| place on 1 February 2027, from the Earth's center | 348.85177 +15.82673, 1 sigma 0.13 arcsec |

## Rules
From `tasks/mpc-final.md` and `tasks/mpc-final-2.md`, unchanged.

| Rule | |
|---|---|
| splits.py fits (chance at least 0.001, nothing over 3.5 sigma) | yes |
| layup fits (same limits) | yes |
| places of the programs within 0.1 arcsec at every time | yes |
| splits.py raises no flag | yes |
| every orbit within 3 sigma farther than 5 au at the positions | yes |
| at least 5 positions, 4 nights, over a year or more | yes |
| no known object or isolated tracklet matched | check not finished |
| no error in the file check | yes |
| no group of nights movable by more than 10 arcsec | yes |

| Group of nights | Could shift (3 sigma), arcsec; limit 10 | Chi-square rises after a shift of 10 arcsec by; needed 9 |
|---|---|---|
| 2000-09-03 to 2000-09-03 | 0.23 | 17,089 |
| 2001-09-11 to 2001-09-19 | 0.21 | 21,175 |
| 2015-10-29 to 2015-10-29 | 0.61 | 2,331 |
| 2016-08-11 to 2016-08-11 | 0.20 | 23,289 |
| 2017-07-21 to 2017-08-21 | 0.21 | 20,997 |
| 2024-08-26 to 2024-08-26 | 1.48 | 408 |

| Night left out | Miss, arcsec | Error of the prediction from the other nights |
|---|---|---|
| 2000-09-03 645 | 0.10 | 0.03 |
| 2001-09-11 T14 | 0.07 | 0.05 |
| 2001-09-19 645 | 0.17 | 0.02 |
| 2015-10-29 W84 | 0.14 | 0.18 |
| 2016-08-11 W84 | 0.05 | 0.03 |
| 2017-07-21 W84 | 0.01 | 0.03 |
| 2017-07-25 W84 | 0.05 | 0.03 |
| 2017-08-21 W84 | 0.23 | 0.03 |
| 2024-08-26 W84 | 0.07 | 0.49 |

## Doubts
1. **Twice my first program did not do what the written rule says, and I saw it only after the numbers** (`JOB1.md`). Run exactly as it was, it rejects 29 October 2015 (axis ratio) and 25 July 2017 r (light of a neighbour 3.4 arcsec away). Both pass the rule as written, the first barely. **Without both, 11 positions on 8 nights are left and all rules still pass** (chance 0.42, largest possible shift of a group 1.6 arcsec).
2. **11 September 2001, B image:** the source is there in both programs and moved by 0.16 arcsec in 198 seconds, as P4 should. But my program finds it 1.6 mag brighter than expected in B, over the limit of 1.0, so it does not count. The zero point in B was rough. A better one from Pan-STARRS stars, made afterwards (`code/bzero.py`), gives B 22.4 +- 0.3, 0.8 mag brighter than expected. The image stays out.
3. **21 August 2017** lies 0.23 arcsec off the orbit in both programs (1.9 sigma). The seeing was poor.
4. **Chance in the Sloan frames:** the second program accepted a source in 2 control regions there. These regions are 25 arcsec wide, and P4's search region is 1.5 arcsec wide. In my program at most 1 of 1,000 moved regions held a passing source. The Sloan g frame of 2000 and the i frame of 2001 lie 0.27 and 0.28 arcsec off the orbit (2.0 and 1.8 sigma or less). They count, because both programs accept them.
5. **Not independent:** both programs use the same pixels and the same star catalogue, and Claude models wrote both.
6. **TESS Sector 56 did not pass** in `survey-p`. It was not tried again. TESS and Mt Lemmon are not in this fit.

## Measured, but not counted

| Image | First program | Second program |
|---|---|---|
| c4d_150829_014247_ori-N28 | not measurable: raw test frame far out of focus, sky 23,000 electrons in 30 s, no stars tied | nothing within 1.5 arcsec |
| c4d_150829_014344_ori-N27 | not measurable: raw test frame far out of focus, sky 23,000 electrons in 30 s, no stars tied | nothing within 1.5 arcsec |
| cfht-602495 | S/N 22.4, -0.02, +0.02 from the orbit, rejected | S/N 22.6, -0.02, +0.03 from the orbit, accepted |
| decam-562813-N10 | S/N 4.4, -0.25, -0.21 from the orbit, rejected | S/N 4.6, -0.24, -0.22 from the orbit, rejected |
| decam-670328-N26 | no fit | S/N 17.2, -0.00, -0.06 from the orbit, accepted |
| decam-670328-N27 | no fit | nothing within 1.5 arcsec |
| sdss-1659-2-158-i | S/N 6.9, +0.06, +0.08 from the orbit, accepted | S/N 7.1, +0.04, +0.08 from the orbit, rejected |
| sdss-2576-5-52-g | S/N 5.5, +0.05, -0.07 from the orbit, rejected | S/N 5.7, +0.14, -0.11 from the orbit, rejected |

## Images looked for
`pred/step1.md` and `pred/step2.md` list what was found, what holds P4 and what was not opened. No public image from 2002 to 2014 that could show P4 at S/N 5 was found: CFHT MegaCam of 2008 misses it by 63 arcsec, and the Sloan frame of 2008 has it at the edge. Pan-STARRS would give S/N 2 to 3.5 per image.
