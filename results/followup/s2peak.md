# Source in Sector 2 camera 1 CCD 3 (x 1545.45, y 1356.01)

24 December 2026, about 14:40 UTC. Private. Nothing was submitted or sent to anyone.

**Status: confirmed from the ground.** One orbit fits TESS Sectors 2, 43 and 44 and ZTF images of 2018, 2020 and 2021. The ZTF tests of 2020 and 2021 and the Sector 44 test had rules and predicted places written first. No catalog or list checked below holds this object. That does not show that nobody has found it.

**Not settled:** what it looks like. TESS sees about one magnitude more light than ZTF. I do not call it a comet.

## Orbit
Heliocentric, J2000 ecliptic, epoch JD 2458367.776 TDB. chi2 13.8 for 62 numbers, so the errors given to the points are too large rather than too small. Errors below are formal.

| a (au) | e | i (deg) | q (au) | node (deg) | peri (deg) | r in Sept 2018 (au) |
|---|---|---|---|---|---|---|
| 8.796 +- 0.002 | 0.1770 +- 0.0001 | 12.445 | 7.239 | 56.645 | 308.49 +- 0.01 | 7.30 |

State and data: `s2peak_orbit.json`. Without the CFHT place: a 8.797 +- 0.003.
Prediction from Earth's centre: 2026-12-25.0 UTC RA 134.331, Dec +30.396 (1 sigma 50" x 1.4"). 2027-01-15.0 RA 132.745, Dec +31.078.

## Positions used
| Data | UTC (mid) | RA | Dec | Error per axis | S/N |
|---|---|---|---|---|---|
| TESS S2 (track of 9 points) | 2018-09-06.3 | 353.2637 | -17.7512 | 8" per point | 28.7 |
| ZTF, 54 images | 2018-09-06.3 | 353.2587 | -17.7491 | 3" | 7.7 to 9.2 |
| CFHT r, 4 x 60 s | 2019-08-11.568 | 14.79760 | -5.38365 | 0.5" | blended, see below |
| ZTF, first half of 2020 | 2020-08-06.41 | 32.7200 | 5.8340 | 2" | 5.7 |
| ZTF, second half of 2020 | 2020-10-21.16 | 29.1996 | 4.6503 | 2" | 6.0 |
| ZTF, first half of 2021 | 2021-09-18.98 | 50.4938 | 15.8233 | 2" | 3.6 |
| TESS S43 (6 points) | 2021-10-05 | 49.97 | 15.79 | 8" per point | 7.9 |
| TESS S44 (8 points) | 2021-10-26 | 48.01 | 15.53 | 8" per point | 12.5 |
| ZTF, second half of 2021 | 2021-11-08.86 | 46.7987 | 15.3527 | 2" | 6.7 |

TESS places are seen from TESS. ZTF places are stacks of tens of images on many nights, not single measurements, and **are not usable for a report to the Minor Planet Center**. Full numbers with times are in the JSON file.

## Tests in order
Rules with times: `s2peak_rules.txt`. "Controls" are the same search at shifted places.

| Rule | Data | S/N | Controls, largest | Result |
|---|---|---|---|---|
| 1 | ZTF, 16 days either side of mid-S2 | 7.7 | 4.9 (48) | pass; best place at the edge of the search grid |
| 2 | ZTF Jul-Aug 2018 / Sep-Oct 2018 | 2.8 / 1.9 | 4.2 / 3.6 | **fail**; my regions were too small |
| 3 | TESS S43, all allowed orbits | 7.9 | 4.9 forward, 4.3 reversed, 4.9 shifted (5 of 6 sets) | pass, **second form of the rule** |
| 4 | Shape in TESS S2 pixels | - | 4 known points | pass by the letter; 1.9 sigma against zero |
| 5 | TESS S44 at the predicted place | 12.5 | 3.0 (50), reversed 2.1 | **pass** |
| 6 | CFHT 2019, star-like source | none | - | **fail** |
| 7 | CFHT 2019, streak | none | halos of bright stars | **fail** |
| 8 | ZTF 2018 outside September | 4.6 | 6.2 | **fail** |
| 8 | ZTF Nov 2018 to 2019 | 2.5 | 4.3 | **fail**; spoiled by one blank image |
| 8 | ZTF Aug-Dec 2021, 67 images | 6.7 | 3.5 (48) | **pass** |
| 9 | "Stretched along the motion", ZTF 2021 | 7.6 against 6.3 for a point | - | **fail** (2 more was asked) |
| 10 | ZTF Nov 2018 to 2019 / CFHT, round filter | 4.1 / star halo | 4.0 / 19 | **fail** |
| 11 | ZTF Jul-Dec 2020, 100 images | 8.2 | 4.4 (48) | **pass**, see below |
| 12 | ZTF Jun-Dec 2019, better orbit | 4.4 | 3.3 (48) | **fail** by 0.1 |

- **Rule 3.** The first form gave S/N 24 at another place: a bright body crossing the paths. Known asteroids had not been masked. I added the mask and a limit per time part after seeing that. So S43 alone is weak; S44, predicted from it to about one pixel, is the clean test. Five of five injected V 21.7 sources reached 8.8 to 9.9 in S43.
- **Rule 11.** The first run gave 5.1 against 4.8. Six of 106 images were blank-filled and carried nearly all the weight. They were dropped by their impossible depth, not by their effect on the result. Both halves of 2020 then give 5.9 and 6.1.

## The CFHT question
I first reported "no compact source to r 24.5" on 11 August 2019. **That was wrong.**
- Control: seven known asteroids, V 20.0 to 22.4, were found within 0.8" of the prediction in every frame that covers them, by the same route. Time, WCS and light time are right.
- With the ZTF 2020 and 2021 places the prediction moved by 15", to 2.9" from a fixed star of r 22.37. Rule 6 left out everything within 1.5" of a catalog star and used the poorer orbit.
- A fit of that star plus one more source gives the star r 22.3 to 22.4 in all four frames, as cataloged. The second source is r 22.0 to 23.0 (each +- 0.4 to 0.5), 1.3" from the prediction (1 sigma 1.1" x 2.9"), and not in the Legacy catalog, whose images reach deeper.
- This was found by looking, without a rule. It supports the orbit; it is not a pass.

## The 12.5" question
No light-time or time-scale error was found. Four known objects of the same field, sent through my route and worker B's, land within about 6" of JPL at mid-sector. For the unknown the two routes agree to 2". In 2018 ZTF shows light spread over about 30", brightest at the trailing end, and its middle is about 2" from the TESS-only orbit. In 2021 ZTF again lies on the trailing side of the TESS track, by about 9". Why is open.

## Brightness
ZTF r at the orbit, for a round filter of the given sigma, as if the source were a point. Errors 0.15 to 0.3 mag for 3", up to 0.9 mag for 10".

| | 1.5" | 3" | 6" | 10" | TESS (V scale of the survey) |
|---|---|---|---|---|---|
| 2018 Aug-Sep | 23.1 | 22.3 | 21.4 | 20.9 | S2: 21.3 |
| 2019 Jun-Dec | 23.1 | 22.7 | 22.6 | 22.5 | - |
| 2020 Jul-Dec | 22.8 | 22.4 | 22.2 | 22.1 | - |
| 2021 Aug-Dec | 23.1 | 22.4 | 22.0 | 21.9 | S43: about 21.9 (CCD edge); S44: 21.27 +- 0.07 |

- The inner part is the same in all four years within the errors: r about 22.4 to 22.7.
- S44 was measured against V 21 sources injected beside it.
- TESS has 21" pixels. In 2021 it sees about 1 mag more than ZTF. Light spread over more than 10" would explain this. An unseen error in either scale is not excluded.
- 2018 looks wider than 2020. In 2020 the source is close to a point. This is a comparison after the fact, not a test.

## Known objects
| Check | Result |
|---|---|
| JPL sb_ident, asteroids, 2018-09-06 (0.15 deg) and 2021-10-24 (0.1 deg) | nothing with this motion |
| JPL sb_ident, comets, 2018-09-06 (8 deg) and 2021-10-24 (0.1 deg) | nothing with this place and motion |
| MPCORB of 23 December 2026 (1,297 orbits that can reach this distance), 3,531 JPL comets and fragments, 1,220 orbits of the recent-reports list; two-body places on 4 dates | nearest over all four dates is never closer than 16 deg |
| Same lists by elements | no orbit similar in a, e, plane |
| 6 recent reports without a place on the orbit | planes differ by 17 deg or more |
| MPC isolated tracklets, 8.9 million observations, those of 2010 to 2026 compared with the final orbit | none inside 60" plus 3 sigma |
| Planet moons | no planet near in 2018 (worker D's tool) |

**Next test.** Rule 13, for the DECam images of 8 and 9 October 2019, was written before any pixel was read: `s2peak_rules.txt`. Not yet run.

## Not checked or not possible
- SkyBoT and the NOIRLab archive reset the connection. The MPC checker page opens, but I did not query it. Embargoed lists and very recent MPECs.
- **Images worth getting** (exist, pixels not reachable from here); predicted places, 1 sigma about 0.5" x 1.2" for DECam and 0.7" x 2.5" for HSC:
  - DECam c4d_191008_042805 (i, 90 s): 10.87432, -7.13939. c4d_191009_030209 (i, 90 s): 10.78873, -7.16260.
  - HSC 2020-11-19 11:22 (r2, 150 s): 26.62801, +4.19483. 2020-12-11 10:44 (g, 150 s): 25.40639, +4.24275. 2020-10-18 14:37 (i2, 200 s): 29.43746, +4.70813.
- DECam 2013 and 2014 and Pan-STARRS1 2010 to 2015: known to exist, not tried; 1 sigma 30" to 40", crowded fields.
- TESS S42 (almost at rest there), S70, S71. ZTF after 2021. CFHT u or CaHK 2025.
- The orbit and tests were made by one worker's code. The independent review was not read.

Picture: `s2peak.png`. Code: `code/s2peak/` (paths point to the scratch folder).
