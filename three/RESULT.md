# A33, A34 and A35: known to others? More years?

25 December 2026, session three-1. AI programs (Claude) did all of this. **No astronomer has checked it.** Nothing was sent to anyone.

| Object | Known? | Arc now | State |
|---|---|---|---|
| **A35** | not in the lists named (strong, 1950 to 2026) | 19 September 2013 to 4 September 2024, 14 nights that two programs share. Before: 2019 to 2024 | **ready for a last check** |
| **A34** | not in the lists named (strong for 2000 to 2026 only if the 2018 images belong to it; weak otherwise) | 5 September 2018 to 7 February 2021, 6 nights, **if the link holds**. Safe: 30 January to 7 February 2021 | **not ready.** Likely linked, but the link failed the tests written for it. Missing: one clear image on another date |
| **A33** | not in the lists named (strong, 1965 to 2026) | Safe: 16 October 2018 to 7 March 2019, 7 nights, as before. One likely image of 20 February 2017 | **not ready.** Missing: a second clear night before October 2018 or after March 2019 |

"Not in the lists named" means only: not found in the files named in `known/KNOWN.md`, on this date. Any of these objects may still be known to others. None matched, so there is no `ALERT.md`.

## Job 1: known objects
Same programs, limits and lists as `identity-3`, read again on 25 December. Positions were compared at the dates of the others.
- **A33 and A35:** no tracklet kept in any list. One listed orbit was kept at one date for A33; it is another object.
- **A34:** 7 tracklets kept, about as many as by chance (5.6). Six are different. By the letter one stays "not decided": 1967 EB1, 5 positions in 4 days, which moved 23 arcsec an hour where A34 moved 9. With the first, loose orbit nothing fitted either.
- **Comets for A34:** only P/2011 JB15 has a similar plane and closest distance, and it is another object. The older leads (C/2017 U5, P10BNBg, C1E1T35, P10Cxvv) are ruled out if the 2018 images belong to A34.
- **Error of our place** (1 sigma): A33 1.2 arcsec in 2014, 2.3 in 2026. A34 4.6 in 2017 and 21 in 2026, with 2018 included; without it 1,800 in 2026. A35 under 0.2 since 2010.
- Weak points: A34 before 2000, and no test around 1959. Positions of numbered objects were not read; they were compared by orbit. Nobody has reviewed this part.

## Job 2: what is new
**A35, every new night predicted and pushed first.**
- 1 September 2016 (Dark Energy Camera, raw VR frame): S/N 47, 0.5 arcsec from the place (1 sigma 0.36). It is there on 2 and 5 September too, beside or on fixed sources; these two do not count, but lie on the orbit when the neighbours are taken out.
- 20 November 2018 (VST, a second telescope): S/N 5.7, 5.7 and 5.1, within 0.17 arcsec.
- 8 August 2014: S/N 5.2 in the one short frame that passes all rules. The reviewer finds a peak in 8 of 11 frames, on average within 0.05 arcsec of the orbit. The frame that counts is the one farthest off (0.26 arcsec).
- 19 September 2013: S/N 5.4 in one frame, at its depth limit.
- **Without 2013 and 2014** it still has 14 positions on 12 nights, 2016 to 2024, and the fit is better (chance 0.73).

**A34, September 2018.** Sources of S/N 6.7 (5 September), 7.4 (7 September), 7.5 and 8.0 (11 September) lie on one orbit with 2021, and nothing is there on other nights.
- The search failed its own rule: 16 of 120 moved regions also gave a chain (limit 1 in 100).
- I then wrote a new test. On 31 August 2018 there is S/N 3.1 at the place, as high as in 0.25 percent of other places. The reviewer's own version gives 2.3 percent. A sum for 22 August 2017 failed its limit (S/N 4.5; 5 was needed), though it peaks 0.6 arcsec from the place.
- A second count, from the pair of 11 September, also failed as written (20 of 400).
- **Both counts had a flaw:** the real chain, moved with everything else, counted itself. With its sources taken out, 0 of 120 moved regions give a three-night chain. That is after the fact, so it does not change the verdict.
- The good fit is no proof. Shifting all 2018 times by a minute changes nothing in it.

**A33, 20 February 2017.** One source, S/N 10.3, 0.7 sigma from the predicted place along the line. It is not a fixed star: an image of December 2017 that goes 2.5 magnitudes deeper shows nothing there.
- It failed its test: 4.5 percent of moved regions hold such a source (limit 1 percent).
- With it a sum of three images of 1 August 2014 gives S/N 6.6 at 0.6 arcsec from the predicted place; 1 of 300 moved regions is as high. That met its written limit, just. The reviewer does not accept a sum in place of a second night, and I follow that.
- The fit has a chance of 0.007 with it and 0.0097 without. `arcs/RULES.md` asks for 0.01. The cause is a weak old image (26 January 2019, 03:56 UTC, off by 3.2 sigma). Without that image the chance is 0.16. It was not dropped.

## Job 3: what could be reported?
- **A35: 16 positions on 14 nights** pass all rules of `tasks/mpc-final.md`. One more (7 November 2020) misses the limit between the programs by 0.005 arcsec and is left out. Before any report: decide on the frame of 8 August 2014.
- **A34 and A33** meet the numbers in the table of rules below only with 2018 and 2017 counted. As these links are not established, neither should be reported.
- **Coma:** none seen. Extra light in a ring of 1.5 to 3 star widths, in parts of the object's own light: A33 +0.06 +- 0.11 (5 images, 3-sigma limit 0.40), A34 -0.12 +- 0.22 (2 images, limit 0.65), A35 -0.09 +- 0.14 (5 images, limit 0.41). The limit for A34 is weak.
- **Clocks:** known asteroids in the frames of 2013, 2014 and 2016 agree with the header times to about 10 seconds. In four VST frames of 20 November 2018 three asteroids agree to 7 seconds (`results/clock_vst.json`; checked after the review). A35 moves under 0.02 arcsec in that time. Not checked: February 2017 (A33).

## Review
A reviewer on the Fable model measured 37 images before it saw any result, then tried to break the work (`REVIEW.md`). Shared positions agree, and its own orbit program gives the same orbits. It holds A35, and does not hold A34 and A33 as I had them in the first version; the states above follow it. It also says that the error of A34 on 5 September 2018 is too small (0.10 arcsec; about 0.2 fits better).
**One slip in timing:** a chip of 9 September 2018 was saved 29 seconds before my change to test 2 for A34 was pushed.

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
| no known object or isolated tracklet matched | yes | yes | yes |
| every night in the arc is established by the rules written before | **no** | **no** | yes |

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

## What would help most
- **A33:** Subaru HSC, 18 July 2015, four images of 40 s (HSCA035270XX, 035282XX, 035294XX, 035306XX), r about 23.0. The pixels need an account.
- **A34:** any image to r 23 or deeper from autumn 2019 or 2020. The Dark Energy Camera image of 23 October 2020 has the place in a gap, 5 arcsec from the chip.

## Not done, and images that did not help
- ZTF: its image service refused us, so no sum was made. Single images are too shallow, as are SDSS and SkyMapper. Pan-STARRS single images are too shallow for A33 and A35; no sum was made.
- CFHT, 18 July 2014 (A33): the stars are trailed, S/N 1 expected.
- NOIRLab's archive resets our connections. Its Data Lab gives raw frames, but its list has gaps before mid-2017 and ends early in 2020. Later images outside the Legacy Surveys were not seen.
- All predictions and failures: `pred/`. Second measurement: `second/SECOND.md`. Rules: `RULES.md`.
