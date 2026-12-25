# A33, A34 and A35: known to others? More years?

**First version**, 25 December 2026, session three-1. AI programs (Claude) did all of this. **No astronomer has checked it.** Nothing was sent to anyone. The review is still running.

| Object | Known? | Arc now | State |
|---|---|---|---|
| **A33** | not in the lists named (first screen; the final one is running) | 20 February 2017 to 7 March 2019, 8 nights (before: October 2018 to March 2019) | **missing: a firmer night before October 2018.** The year 2017 hangs on one image |
| **A34** | not decided yet (check with the new orbit is running) | 5 September 2018 to 7 February 2021, 6 nights (before: 8 days) | meets the counting rules; waits for the check and the review |
| **A35** | not in the lists named (first screen; the final one is running) | 19 September 2013 to 4 September 2024, 14 nights (before: 2019 to 2024) | meets the counting rules; waits for the check and the review |

"Not in the lists named" means only: not found in the files named in `known/KNOWN.md`, on this date. Any of these objects may still be known to others.

## What is new
**A35: five more years.**
- 1 September 2016, Dark Energy Camera, raw VR frame: S/N 47 at 0.5 arcsec from the place written down before (1 sigma 0.36). On 2 and 5 September it is there too, but beside or on fixed sources, so these two do not count.
- 20 November 2018, VST (first other telescope): three images, S/N 5.7, 5.7 and 5.1, within 0.17 arcsec.
- 19 September 2013 (S/N 5.4) and 8 August 2014 (S/N 5.2 in one of eleven short frames; most of the others show light of S/N 3 to 5 at the same place).

**A34: 2.4 years instead of 8 days.**
- September 2018: S/N 6.7 (5 September), 7.4 (7 September), 7.5 and 8.0 (11 September). The first search for them **failed its own rule:** 16 of 120 moved regions also held a chain of three nights. A new test, written down and pushed first, passed: on 31 August 2018 there is S/N 3.1 at the predicted place, as high as in 0.25 percent of other places.
- The orbit through the images alone now also fits the TESS track of 2020 (0.8 in chi-square for 18 numbers). But TESS had helped to choose the chain, so this is not independent.

**A33: 20 months earlier, with one image.**
- 20 February 2017: S/N 10.3, 0.7 sigma from the predicted line. Alone it **did not pass**, because 4.5 percent of moved regions hold such a source. Together with a sum of three images of 1 August 2014 (S/N 6.6 at 0.6 arcsec from the place that the 2017 source predicts; 1 of 300 moved regions as high) it counts by the rule written before. That is at the limit.

## Doubts
- **A33:** the fit has a chance of 0.007, because of one weak old image (26 January 2019, 03:56 UTC, S/N 5.5, off by 3.2 sigma). It was not dropped.
- **A34:** without TESS, each of its two groups of nights could be moved by more than 15 arcsec and one orbit would still fit (`splits.py`). On 9 September 2018 a source fits too, but a faint fixed object is there, so it was taken out. A sum for 22 August 2017 has its highest value 0.6 arcsec from the place but only S/N 4.5; it failed its test.
- **A35:** the images of 2013 and 2014 are at their depth limit.
- Position errors of the new images come from planted copies.
- Clocks: known asteroids in the frames of 2013, 2014 and 2016 agree with the header times to about 10 seconds. Not checked: VST 2018 and February 2017.

## Coma
Extra light in a ring of 1.5 to 3 star widths, in parts of the object's own light. **A33: -0.02 +- 0.12** (4 images; 3-sigma limit 0.36). **A34: -0.12 +- 0.22** (2 images; 3-sigma limit 0.65). No coma seen. The limit for A34 is weak.

## Orbits

From the positions that two programs share, images alone. Heliocentric, ecliptic J2000. Errors are 1 sigma and formal.

| | A33 | A34 | A35 |
|---|---|---|---|
| Positions, nights | 12, 8 | 10, 6 | 16, 14 |
| First, last | 2017-02-20, 2019-03-07 | 2018-09-05, 2021-02-07 | 2013-09-19, 2024-09-04 |
| Epoch (JD TDB) | 2458508.5 | 2459244.5 | 2460128.5 |
| a (au) | 15.2552 +- 0.0003 | 15.6885 +- 0.004 | 43.9869 +- 0.001 |
| e | 0.58287 +- 8e-06 | 0.67596 +- 8e-05 | 0.37295 +- 2e-05 |
| i (deg) | 20.2738 +- 8e-06 | 18.9580 +- 2e-05 | 19.4165 +- 1e-05 |
| q (au) | 6.3634 +- 8e-06 | 5.0837 +- 9e-05 | 27.5819 +- 0.0001 |
| node (deg) | 229.7551 | 143.3177 | 91.4686 |
| perihelion direction (deg) | 234.2548 | 269.9649 | 248.9428 |
| mean anomaly (deg) | 8.8738 | 2.3785 | 0.4647 |
| distance from the Sun (au) | 6.935 | 5.170 | 27.583 |
| chi-square, degrees of freedom, chance | 36.1, 18, 0.007 | 22.9, 14, 0.062 | 29.5, 26, 0.290 |
| largest residual (sigma) | 3.17 | 1.97 | 2.87 |
| rms per axis (arcsec) | 0.130 | 0.095 | 0.085 |
| largest difference between two orbit programs (arcsec) | 0.0013 | 0.0007 | 0.0002 |
| place on 1 February 2027 | 231.40359 -18.53783, 2.47 arcsec | 179.28617 +11.06611, 21.73 arcsec | 358.51345 -21.02268, 0.09 arcsec |

## Rules for a report (`tasks/mpc-final.md`)

| Rule | A33 | A34 | A35 |
|---|---|---|---|
| both programs fit (chance at least 0.001, nothing over 3.5 sigma) | yes | yes | yes |
| places of the programs within 0.1 arcsec at every time | yes | yes | yes |
| splits.py raises no flag | yes | yes | yes |
| every orbit within 3 sigma farther than 5 au at the positions | yes | yes | yes |
| at least 5 positions, 4 nights, over a year or more | yes | yes | yes |
| no known object or isolated tracklet matched | check not finished | check not finished | check not finished |

## Positions

"Second" is the second program minus the first, east and north, in arcsec. New ones of this session are marked.

**A33**

| Middle, UTC | Telescope | Band | RA | Dec | Error | S/N | Mag | Second | Both agree | |
|---|---|---|---|---|---|---|---|---|---|---|
| 2017-02-20 02:48:47 | Blanco DECam | VR | 80.917520 | +9.041654 | 0.10 | 10.3 | 22.04 | -0.03, +0.01 | yes | **new** |
| 2018-10-16 08:42:40 | Blanco DECam | r | 140.005678 | -4.386595 | 0.07 | 9.4 | 22.93 | +0.00, -0.00 | yes |  |
| 2018-11-05 08:29:25 | Blanco DECam | z | 141.902193 | -5.917860 | 0.06 | 8.6 | 22.42 | +0.01, +0.02 | yes |  |
| 2018-11-13 07:48:11 | Blanco DECam | g | 142.438568 | -6.497133 | 0.15 | 6.7 | 23.36 | -0.05, -0.03 | yes |  |
| 2018-11-13 07:51:45 | Blanco DECam | r | 142.438726 | -6.497294 | 0.16 | 7.1 | 22.59 | -0.06, -0.01 | yes |  |
| 2018-11-14 07:39:42 | Blanco DECam | r | 142.495827 | -6.567346 | 0.10 | 7.9 | 22.96 | +0.10, -0.01 | yes |  |
| 2019-01-26 02:51:27 | Blanco DECam | r | 140.892634 | -9.245416 | 0.07 | 11.5 | 22.01 | +0.03, -0.02 | yes |  |
| 2019-01-26 03:48:14 | Blanco DECam | z | 140.889281 | -9.245126 | 0.07 | 8.8 | 21.48 | +0.04, +0.05 | yes |  |
| 2019-01-26 03:56:28 | Blanco DECam | z | 140.888911 | -9.245098 | 0.12 | 5.5 | 21.91 | -0.14, +0.08 | yes |  |
| 2019-01-26 06:57:20 | Blanco DECam | z | 140.878026 | -9.243913 | 0.05 | 12.5 | 21.98 | -0.02, +0.03 | yes |  |
| 2019-01-27 02:36:43 | Blanco DECam | r | 140.809831 | -9.236109 | 0.04 | 20.1 | 22.11 | +0.01, +0.00 | yes |  |
| 2019-03-07 02:04:03 | Blanco DECam | g | 137.637455 | -7.969934 | 0.05 | 16.7 | 22.94 | +0.02, -0.01 | yes |  |

**A34**

| Middle, UTC | Telescope | Band | RA | Dec | Error | S/N | Mag | Second | Both agree | |
|---|---|---|---|---|---|---|---|---|---|---|
| 2018-09-05 05:04:10 | Blanco DECam | g | 350.823253 | -13.465600 | 0.10 | 6.7 | 23.71 | +0.01, -0.01 | yes | **new** |
| 2018-09-07 03:25:21 | Blanco DECam | r | 350.661465 | -13.584770 | 0.09 | 7.4 | 23.07 | +0.00, -0.01 | yes | **new** |
| 2018-09-11 02:52:13 | Blanco DECam | r | 350.323608 | -13.826097 | 0.07 | 7.5 | 23.21 | -0.00, +0.00 | yes | **new** |
| 2018-09-11 02:55:43 | Blanco DECam | r | 350.323364 | -13.826300 | 0.07 | 8.0 | 23.28 | +0.01, +0.01 | yes | **new** |
| 2021-01-30 02:30:27 | Blanco DECam | z | 61.737833 | +0.803875 | 0.07 | 5.9 | 22.48 | +0.05, +0.00 | yes |  |
| 2021-01-31 01:16:21 | Blanco DECam | g | 61.767737 | +0.878291 | 0.10 | 6.4 | 23.1 | +0.12, -0.02 | yes |  |
| 2021-01-31 02:01:17 | Blanco DECam | i | 61.768704 | +0.880717 | 0.04 | 11.9 | 22.63 | +0.02, -0.00 | yes |  |
| 2021-01-31 02:37:30 | Blanco DECam | z | 61.769458 | +0.882706 | 0.07 | 6.9 | 22.52 | +0.07, -0.09 | yes |  |
| 2021-02-07 01:29:15 | Blanco DECam | r | 62.073013 | +1.442717 | 0.06 | 10.7 | 22.6 | -0.00, -0.01 | yes |  |
| 2021-02-07 02:19:45 | Blanco DECam | g | 62.074878 | +1.445572 | 0.09 | 6.4 | 23.14 | -0.03, +0.01 | yes |  |

**A35**

| Middle, UTC | Telescope | Band | RA | Dec | Error | S/N | Mag | Second | Both agree | |
|---|---|---|---|---|---|---|---|---|---|---|
| 2013-09-19 02:23:35 | Blanco DECam | r | 316.971803 | -30.304518 | 0.09 | 5.4 | 21.89 | +0.01, -0.01 | yes | **new** |
| 2014-08-08 05:30:43 | Blanco DECam | r | 321.386581 | -29.876479 | 0.09 | 5.2 | 21.82 | -0.00, +0.02 | yes | **new** |
| 2016-09-01 02:05:05 | Blanco DECam | VR | 327.296571 | -29.501556 | 0.02 | 46.8 | 22.3 | +0.00, +0.00 | yes | **new** |
| 2018-11-20 01:56:31 | VST OmegaCAM | i | 332.757487 | -28.481718 | 0.07 | 5.7 | 22.07 | +0.02, -0.04 | yes | **new** |
| 2018-11-20 02:01:15 | VST OmegaCAM | i | 332.757524 | -28.481706 | 0.06 | 5.7 | 22.25 | -0.01, +0.09 | yes | **new** |
| 2018-11-20 02:05:59 | VST OmegaCAM | i | 332.757529 | -28.481616 | 0.07 | 5.1 | 22.33 | -0.02, +0.01 | yes | **new** |
| 2019-06-03 10:02:51 | Blanco DECam | g | 338.800814 | -26.772858 | 0.08 | 8.5 | 23.41 | -0.02, -0.02 | yes |  |
| 2019-10-01 02:14:18 | Blanco DECam | i | 336.481380 | -28.178521 | 0.08 | 9.6 | 22.35 | +0.01, -0.04 | yes |  |
| 2020-11-07 03:14:06 | Blanco DECam | g | 339.175491 | -27.443430 | 0.10 | 7.5 | 23.42 | -0.15, +0.02 | no |  |
| 2020-11-19 01:26:52 | Blanco DECam | g | 339.156627 | -27.330865 | 0.07 | 9.9 | 22.99 | -0.07, -0.01 | yes |  |
| 2023-07-03 09:56:57 | Blanco DECam | z | 351.372424 | -23.952928 | 0.11 | 5.4 | 22.31 | -0.08, +0.01 | yes |  |
| 2023-07-13 10:21:32 | Blanco DECam | r | 351.303641 | -24.096151 | 0.07 | 10.7 | 22.53 | +0.01, -0.01 | yes |  |
| 2023-07-17 09:37:04 | Blanco DECam | r | 351.261102 | -24.156087 | 0.06 | 13.2 | 22.4 | -0.01, -0.01 | yes |  |
| 2023-07-30 07:31:56 | Blanco DECam | z | 351.067301 | -24.358012 | 0.06 | 9.2 | 22.08 | -0.00, +0.01 | yes |  |
| 2023-07-31 06:41:26 | Blanco DECam | z | 351.049716 | -24.373323 | 0.05 | 8.8 | 22.19 | -0.01, +0.00 | yes |  |
| 2024-08-24 09:21:21 | Blanco DECam | i | 353.607330 | -23.796845 | 0.12 | 7.0 | 22.14 | +0.05, -0.02 | yes |  |
| 2024-09-04 02:57:35 | Blanco DECam | r | 353.319031 | -23.945244 | 0.08 | 9.7 | 22.61 | +0.03, +0.03 | yes |  |

## Images that did not help
- **CFHT, 18 July 2014, A33:** stars trailed, too shallow (S/N 1 expected). **Subaru HSC, 18 July 2015, A33:** four images of 40 s that should show it well (HSCA035270XX, 035282XX, 035294XX, 035306XX). The pixels need an account. **These would help A33 most.**
- ZTF, SDSS and SkyMapper are too shallow for all three. ZTF's image service also refused us. Pan-STARRS single images are too shallow; no sum was made. NOIRLab's archive refuses this machine; its Data Lab gives raw frames, and its list seems to end in early 2020.
- All predictions, tests and failures: `pred/A33.md`, `pred/A34.md`, `pred/A35.md`. Second measurement: `second/SECOND.md`. Rules: `RULES.md`.
