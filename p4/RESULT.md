# P4 (A36): ready for a last check

25 December 2026, session p4-1. AI programs (Claude) did all of this. **No astronomer has checked it.** Nothing was sent to anyone.

**Ready for a last check.** P4 passes every rule of `tasks/mpc-final.md` and the group rule. "Ready" is about places, orbit and lists. Whether to report it is the owner's decision.

- **Places: good to about 0.05 to 0.15 arcsec.** Two programs that share no code measured the images again, the second one blind. In the six old images that can be measured they agree to 0.01 arcsec. That includes the two where the older programs differed by about 0.2. The blind program accepted P4 in all six and nothing in ten control regions.
- **More nights: the arc is now 24 years instead of 9.** P4 is in images of 3 September 2000 (Sloan survey, SDSS), 11 September 2001 (Canada-France-Hawaii Telescope), 19 September 2001 (Sloan) and 11 August 2016 (Dark Energy Camera). Each place was pushed before the image was opened. The sources lay 0.1, 0.9, 0.1 and 0.1 arcsec from it.
- **Count: 13 positions on 9 nights, three telescopes.** Needed were 5 on 4. **A more careful set has 11 on 8 nights and passes as well.** It leaves out the two positions the reviewer would drop. I would use that set for a report. (Chosen after the numbers were known; both sets pass.)
- **Known? In no list we could read. But others may have it.** Cheng, Li and Yang searched the archive images of the DECaLS survey for distant objects, and 7 of the 13 positions come from that survey. Six detections of P4 are also rows of a public catalogue, the NOIRLab Source Catalog. At least three groups searched it for moving objects: OrbitSift, Giorgi, and the Asteroid Institute. We do not know what they hold back. Evidence: `known/KNOWN.md`.
- **Review:** a Fable session measured the images with its own code and could not break the claim (`REVIEW.md`). Its places agree within 0.06 arcsec. It keeps the words "linked candidate".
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
| no known object or isolated tracklet matched | yes |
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

## The same rules without doubtful positions

| Set | Positions, nights | Chi-square, free, chance | Largest residual, sigma | Largest shift of a group, arcsec (limit 10) | Group rule |
|---|---|---|---|---|---|
| all | 13, 9 | 17.1, 20, 0.64 | 2.02 | 1.48 | passes |
| careful set: without 29 October 2015 and the Sloan i frame | 11, 8 | 13.1, 16, 0.67 | 2.05 | 1.55 | passes |
| without 29 October 2015 | 12, 8 | 16.6, 18, 0.55 | 2.01 | 1.55 | passes |
| without the two that my program as run rejected | 11, 8 | 16.5, 16, 0.42 | 2.01 | 1.59 | passes |
| without these two and the Sloan i frame | 10, 8 | 12.9, 14, 0.53 | 2.05 | 1.57 | passes |
| without the Sloan survey | 9, 7 | 7.1, 12, 0.85 | 1.95 | 9.05 | passes |
| without 29 October 2015 and the Sloan survey | 8, 6 | 7.0, 10, 0.72 | 1.88 | 10.67 | **fails** |

**What carries the group rule are the Sloan positions of S/N 7 to 8.** Without them it passes by a hair (9.05 arcsec, limit 10). Without them and 29 October 2015 it fails (10.7).

## Doubts
1. **Twice my first program did not do what the written rule says, and I saw it only after the numbers** (`JOB1.md`). As it ran, it rejects 29 October 2015 (long shape) and 25 July 2017 r (light of a neighbour 3.4 arcsec away). I count both by the rule as written. The reviewer accepts the second and not the first: long shape, S/N 6 to 7, and a single Pan-STARRS detection within 0.1 arcsec of the place.
2. **Sloan i frame of 19 September 2001:** S/N 5.3 and 5.2 in the two programs, but the reviewer's detection finds nothing there, and its light at the place gives 4.3 to 5.0. The reviewer would leave it out.
3. **B image of 11 September 2001:** the source is there and moved 0.16 arcsec in 198 seconds, as P4 should. My program finds it 1.6 mag brighter than expected, over the limit of 1.0, so it does not count. A better zero point, made afterwards, leaves 0.8 mag. Not explained. The brightness in the g images also differs, by 0.3 mag in my program and 0.6 in the reviewer's.
4. **An asteroid was near in 2001.** (363977) lay 73 arcsec from P4's place and moves 13 times faster. The reviewer finds it in the same two images, 0.1 arcsec from its listed place. So it is not our source, and the camera's clock is right to about 6 seconds.
5. **21 August 2017** lies 0.2 arcsec off the orbit in all three measurements (under 2 sigma). The Sloan g frame of 2000 and i frame of 2001 are off by about 0.3 (2 sigma or less).
6. **Chance in the Sloan frames:** the blind program also accepted a source in two control regions there. These are 25 arcsec in radius, and P4's search region was 1.5. In my program at most 1 of 1,000 moved regions held a passing source.
7. **Time of the Sloan frames:** it is not certain which moment the header means. That is at most 54 seconds, or 0.04 arcsec.
8. **Not independent:** all programs use the same pixels and the same star catalogue, and Claude models wrote all of them.
9. **2024 rests on one image.** TESS Sector 56 did not pass in `survey-p` and was not tried again. TESS and Mt Lemmon are not in this fit.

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
- `pred/step1.md` and `pred/step2.md` list what was found, what holds P4, and what was not opened.
- Between 2001 and 2015 no usable public image was found that shows P4 at S/N 5. CFHT MegaCam of August 2008 misses it by 63 arcsec. The Sloan frame of October 2008 has it at the very edge. Pan-STARRS would give S/N 2 to 3.5 per image.
- From 2018 on, only the image of 26 August 2024 was found. The NOIRLab archive list did not answer for these years, so newer DECam images may exist.
- **Not searched:** ZTF (too shallow for P4), Subaru beyond the list of the Canadian archive (its archives ask for a login).

## Limits of the known-object check
JPL gave no answer for asteroids of all kinds on 3 September 2000, 11 and 19 September 2001 and 29 October 2015. SkyBoT and our own computation answered for these nights. For 11 September 2001 JPL Horizons gave the place of the one asteroid nearby. The tables of the two Sloan searches for moving objects could not be read. P4 moves too slowly for both. The comparisons used the orbit of 11 positions, which differs from the final one by 0.02 arcsec at most.

## What a last check should do
1. Decide which set to use. I suggest the 11 positions without 29 October 2015 and the Sloan i frame.
2. Let a model of another family measure the images, as planned for A35.
3. If it is ever reported: say that the DECaLS images were searched by others before.

## Files
`positions.json`, `orbits.json`, `variants.json` (the sets above), `left_out.json`, `filecheck.json` (times, places, errors, stations of all 13 lines: no fault), `first*.json` and `second/` (the two programs; keys of the blind lists), `REVIEW.md`, `known/`. `RULES.md` holds the rules, pushed before any image was opened.
