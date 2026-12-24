# Source in Sector 2 camera 1 CCD 3 (x 1545.45, y 1356.01)

24 December 2026, about 14:40 UTC. Private. Nothing was submitted or sent to anyone.

**Status: linked candidate** (changed 18:35 UTC; it said "confirmed from the ground" before). No single night shows it, and with one night left out none of its three ground sums holds (`SAFEGUARDS.md` on `safeguards`; an equally bright planted source fails too, so the sums are too shallow rather than shown to be false). One orbit fits TESS Sectors 2, 43 and 44 and ZTF images of 2018, 2020 and 2021. The ZTF tests of 2020 and 2021 and the Sector 44 test had rules and predicted places written first. No catalog or list checked below holds this object. That does not show that nobody has found it.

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
| 13 | DECam October 2019 | - | - | not run: images do not cover the place |
| 14 | VST g, June 2013, 38 x 39 s | 4.3 | 7.0 (21) | no decision |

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

**Rule 13 was not run: the images do not cover the place.** The two DECam images of 8 and 9 October 2019 point 2.8 and 1.5 deg away. I took the names from the list made for the first, TESS-only orbit and gave them new coordinates without checking the pointings.

## Not checked or not possible
- SkyBoT and the NOIRLab archive reset the connection. The MPC checker page opens, but I did not query it. Embargoed lists and very recent MPECs.
- **Images worth getting** are in the table below.
- TESS S42 (almost at rest there), S70, S71. ZTF after 2021. CFHT u or CaHK 2025.
- The orbit and tests were made by one worker's code. The independent review was not read.

## Deep single-night images that hold the place
From the CADC list of 2009 to 2025 with the final orbit. The list checks footprints with a place that can be 60" off; I checked the pointing only for INT and VST. S/N is a rough estimate for one night, for r 22.5 (fainter before 2016, when it was farther) as a point, and spread to 5" width.

| Image | UTC | Place (RA, Dec) | 1 sigma (") | Point | 5" wide | Pixels |
|---|---|---|---|---|---|---|
| HSC r2, 3 x 150 s | 2020-11-19 11:22 to 11:43 | 26.62796, +4.19482 | 2.3 x 0.7 | over 100 | 20 to 30 | need an account |
| HSC i2, 200 s | 2020-10-18 14:39 | 29.43746, +4.70813 | 1.7 x 0.7 | about 70 | 10 | same |
| HSC g, 150 s | 2020-12-11 10:45 | 25.40636, +4.24276 | 2.6 x 0.7 | about 80 | 10 | same |
| HSC z, 7 x 200 s | 2020-12-08 and 12-09 | 25.52331, +4.21197; 25.48810, +4.21998 | 2.6 x 0.7 | about 60 | 10 | same |
| HSC r2, 250 and 200 s | 2022-10-29 09:38, 14:44 | 67.24736, +23.92954; 67.23066, +23.93020 | 5.5 x 1.3 | over 100 | 20 | same |
| INT WFC r, 7 x 71 s | 2019-10-23 01:12 to 01:24 | 9.56688, -7.43075 | 1.4 x 0.5 | 15 to 20 | 3 to 4 | data request form, not sent; the place is 3.5' east and 8.8' south of the pointing, chip not checked |
| DECam r, 4 x 75 s | 2014-06-30 07:42 | 272.83125, -31.88306 | 31 x 1.6 | about 10 | 2 | 2 of 4 reachable; bulge field, no template, not tried |
| DECam r, 2 x 150 s and 4 x 75 s | 2013-05-05 07:28 | 260.32536, -28.10813 | 42 x 1.5 | about 10 | 2 | not reachable |
| VST g, 38 x 39 s | 2013-06-10 04:59 to 07:08 | 257.29941, -28.31060 | 45 x 1.5 | 4 (measured) | - | **done: no decision** (rule 14) |

**Rule 14, VST 2013: no decision.** Best S/N 4.3 where 6.0 was asked; controls reach 7.0. Only 33% of the region was on the chip. Injected sources are found at the limit down to g 23.5, and g about 24 is expected. This says nothing for or against the orbit.

Pan-STARRS1 (about 100 warps, 2009 to 2014, 30 to 50 s) and VISTA (4 s in K) are too shallow.

Picture: `s2peak.png`. Code: `code/s2peak/` (paths point to the scratch folder).
