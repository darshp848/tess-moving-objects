# P4 (A36): whose images, and is it on anybody's list?

25 December 2026, lists read from 05:44 to 06:55 UTC. Work of an AI program; no astronomer has checked it. Only public pages were read. Nothing was sent to anyone.
"Read" = it stands in the source. "Inferred" = our conclusion. "Not listed" means only: not in the files named here, on this date.

**Result. No list and no listed orbit that we could read holds P4. But other teams searched for distant objects in the images, or in the detections from the images, that hold P4. Any of them may have it and not have published it:**
1. **Cheng, Li and Yang searched the archive images of DECaLS for distant moving objects** (read, S1; ApJL 2026, the paper on 2017 OF201). Seven of the 13 accepted images of P4 are DECaLS images (program 2014B-0404). The authors call 2017 OF201 the most interesting object of their search "so far". They describe the survey as lying between declination -15 and +32; P4 was at +5.9 to +8.3 (inferred: inside). **The paper does not list the exposures they used**, nor say how much of the sky they searched, nor how many others they found. We found no list of others.
2. **Six detections of P4, on four nights, are rows of a public catalogue**, the NOIRLab Source Catalog DR2: 11 August 2016 g, 21 July 2017 r and g, 25 July 2017 r and g, 21 August 2017 r (our own look-up, S2; 0.02 to 0.24 arcsec from our place). At least three groups linked this catalogue for distant objects:
   - **OrbitSift** (G. Cerati, S3). It published an object, GCT0068, from **the same exposure as P4 on 25 July 2017** (661964), 1.0 deg from P4 on the sky. P4 is not in its public list.
   - **F. M. Giorgi** (S4). An earlier paper searched the DECam part north of declination +3 (read in S3, version 4). P4 was at +5 to +8 then. The new list holds the same object, as NSC0286. P4 is not in it.
   - **Asteroid Institute, THOR** (S5). Over 27,500 candidates, "10s" of them beyond Neptune. Not yet sent to the Minor Planet Center when the page was written. We found no public list, so P4 could not be compared.

So P4 is not a listed object, and there is no `ALERT.md`. It would be wrong to say that nobody has seen it.

## Orbit used
Our own fit to the 11 positions that stood in `../positions.json` at 06:27 UTC (2000 to 2024, images alone): chi-square 8.3 for 16. It gave the same place as `../orbits.json` of that time to 0.01 arcsec on every night. Two more SDSS places were added later (13 positions, seen at 06:45 UTC). They move P4 by at most 0.02 arcsec on the nights and by 1.2 arcsec in 1960, so nothing was run again. At JD 2457955.5: a 41.35 au, e 0.090, tilt 31.06, node 321.81. This is the same orbit as the older `P4r3` (a 41.62, e 0.081 at JD 2460571.5): around the Sun alone these numbers change with the date. The places of the two differ by at most 0.12 arcsec from 2015 on, about 2.3 in 2001 and 18 in 1960. The comparisons were made with `P4r3` first and then again with the new orbit. The answers are the same.
Error of our place, 3 sigma, formal: 16 arcsec in 1960, 3.5 in 1980, 1.1 in 1990, 0.2 in 2000 to 2010, 0.4 in 2026.

## Whose images
| Exposure | Program | Title, PI, purpose | Searched for distant objects? |
|---|---|---|---|
| 488158 z (2015), 562813 z and 562820 g (11 Aug 2016), 660462 r, 660463 g, 661964 r, 661967 g, 669945 r, 670328 r (2017) | 2014B-0404 (read, S6) | "The DECam Legacy Survey of the SDSS Equatorial Sky", PI D. Schlegel (read, S7): DECaLS, pictures of the sky outside the Milky Way in g, r and z (read, S8) | By the program itself: no search found. **By others: yes, Cheng and others (S1); OrbitSift, Giorgi and THOR through the catalogue** |
| 1321786 i (26 Aug 2024) | 2019A-0305 (read, S6) | "DECam Local Volume Exploration Survey" (DELVE), PI A. Drlica-Wagner (read, S7): faint satellite galaxies (read, S9) | By the team: none found. OrbitSift made its own catalogue from 149,421 exposures of 2020 to 2026, "near the ecliptic" (read, S3). P4 was 18 deg from the ecliptic. Whether this exposure was used is not known: no object of its public list is on it |
| run 1659 (3 Sept 2000) and run 2576 (19 Sept 2001) | Sloan Digital Sky Survey (SDSS), station 645 | a survey of the whole northern sky outside the Milky Way (our words) | **Yes, for asteroids; P4 could not get into those lists.** See below |
| 602494 R and 602495 B (CFHT, 11 Sept 2001) | 01BC29 (read, S10) | "A fundamental Plane Peculiar Velocity Survey of Rich Clusters within 200 h-1 Mpc", PI M. Hudson; field Abell 2399 (read, S10): galaxy clusters | none found. Nothing here says that others searched them |
| two r exposures of 30 s, 29 Aug 2015, 01:41 (named by the caller, not accepted so far) | 2013A-9999 (read, S10) | PI Walker; fields named "HMap20150706". Inferred: a test of the camera, not a survey. No title found | nothing found |

- **SDSS.** The team's Moving Object Catalog, version 4, covers both runs: 1659 and 2576 stand in its list of runs (read, S12). But it takes only objects that move faster than 0.05 deg a day (7.5 arcsec an hour) and are brighter than r 21.5 (read, S12). P4 moved 3.0 and 2.7 arcsec an hour, 0.02 deg a day, and has r about 22.1 to 22.4. So it is outside on both counts (inferred). A second search of all SDSS runs (Sergeyev and Carry 2021, S13) has the same lower limit of motion and goes to r 22.2; P4 is outside by its motion (inferred). It does name objects beyond Neptune. We could not look into the two tables themselves: one host refused the file, the other had no connection.
- **SDSS positions at the Center** (unnumbered objects): 504 positions on 3 September 2000 and 283 on 19 September 2001. The nearest to P4 are asteroids 24 to 26 arcmin away.
- **CFHT 2001:** the program looked at galaxy clusters to measure their motions. The Center's file of unnumbered objects has no position from this telescope for 11 September 2001.
- **What DECaLS searches could see.** The table of S2 lists 21 DECam exposures from August 2014 to November 2017 whose center was within 1.15 deg of P4 (`more_nights.json` has the 15 that are not among the first seven). On many of them P4 falls beside a chip. Cheng and others say they linked images that lie months to years apart (read). They had 10 detections of 2017 OF201. They give r 22.6 for that object; P4 has r 22.2 to 22.4 (`../positions.json`). So P4 is bright enough for such a search (inferred). 2017 OF201 itself was 44 to 47 deg from P4.
- **What OrbitSift asks for.** Its search over several years needs detections on seven nights, six in a later pass, and its search inside one season needs four (read). P4 has rows on four nights in this catalogue, three of them in 2017. So it could fall through there (inferred). It also holds back the positions of 110 objects (read, its file README). P4 could be one of them; we cannot tell.
- **Positions that reached the Minor Planet Center from these images** (unnumbered objects, station W84). The asteroid 2017 OC194 was measured on all four exposures of 21 and 25 July 2017, 1.6 deg from P4, at the very middle of each exposure. Two objects beyond Neptune found with Subaru have DECam positions from the nights of P4 but from other fields: 2016 PY295 (11 August 2016) and 2017 MP42 (21 July and 22 August 2017). So somebody measures moving objects in images of these nights. The file does not say who, and we do not guess. No W84 position lies nearer to P4 than 1.6 deg on any of the nights.

## Listed objects at the nights
Limit 3 arcmin. Motion in arcsec an hour, east and north. "Distant" = a over 25 au or more than 6 au from the Sun.

| Night, UTC | P4 moves | Center's file, all classes, our computation: nearest, its motion | SkyBoT: nearest | JPL, all asteroids in a box of +-3.3 arcmin | JPL, distant objects within 1 deg |
|---|---|---|---|---|---|
| 2000-09-03 05:49 (645) | -2.9, -0.8 | (194448) 2001 VA114, 574 arcsec; -31.9, -10.2 | 2016 XA, 461 | no answer | (2015 OW213) 3292, (2016 SD106) 3381 |
| 2001-09-11 09:33 and 09:36 (CFHT) | -2.8, -0.8 | **(363977) 2005 UN165**, 13 and 12 by our rough place, **73 and 71 by Horizons**; -33.1, -15.0: different | the same, 72 | no answer | (2016 SD106) 2551, (2015 VF164) 4078 |
| 2001-09-19 06:01 (645) | -2.6, -0.8 | **2025 MJ82**, 71; -23.2, -17.9: different | the same, 260 | no answer | (2016 SD106) 2667, (2015 VF164) 4083 |
| 2015-08-29 01:41 | -2.9, -0.8 | (355711) 2008 FD122, 664; -25.4, -14.7 | the same, 660 | no answer | none |
| 2015-10-29 00:53 | -1.4, -1.0 | 2019 JM104, 188; 1.7, -14.4 | the same, 188 | no answer | none |
| 2016-08-11 05:28 and 05:43 | -2.7, -0.5 | 2016 QB117, 320; -25.7, 22.6 | (540923), 354; 2016 QB117, 434 | none | no answer |
| 2017-07-21 05:42 and 05:44 | -2.0, 0.1 | 2021 GJ150, 302; -10.7, -1.6 | (641078), 465 | none | none |
| 2017-07-25 06:49 and 06:58 | -2.2, 0.0 | (499352), 455 and 452; -8.0, 21.4 | the same, 452 | none | none |
| 2017-08-21 04:20 | -2.8, -0.6 | **(164091) 2003 WY134, 150**; -27.5, -5.6: different | the same, 149 | 164091 (2003 WY134) 149 | none |
| 2017-08-22 04:01 | -2.8, -0.7 | 2025 MS435, 226; -32.5, 1.4 | 2025 FJ44, 264 | none | none |
| 2024-08-26 06:28 | -2.8, -0.6 | (738713) 2016 YL18, 342; -25.1, -12.8 | the same, 341 | none | none |

Numbers after names are arcsec from P4.

### The asteroid 2005 UN165 in the CFHT images of 11 September 2001
| Middle, UTC | Place by JPL Horizons for CFHT | From P4, east and north, arcsec | Distance |
|---|---|---|---|
| 09:33:26 | 329.38641, -7.57380 | +71.4, +15.8 | 73 arcsec |
| 09:36:44 | 329.38590, -7.57403 | +69.8, +15.0 | 71 arcsec |

It moves -33.1, -15.0 arcsec an hour, 13 times faster than P4. Between the two images it shifts by 2.0 arcsec, P4 by 0.16. SkyBoT gives 72 arcsec and the same motion. The 13 arcsec came from our own program, which is poor for near bodies (control 81298: off by 147 arcsec on that night). **The asteroid is not the source measured at P4's place.** It has magnitude 22.2 (SkyBoT) and could itself be in the images, 1.2 arcmin east-northeast of P4. We did not look.

- **Three bodies come within 3 arcmin in one column or another, each on one night, and none fits.** All move 10 to 13 times faster than P4. 2025 MJ82 has 12 days of data of 2025, so its place in 2001 is worth nothing.
- **Distant objects within 1 deg, our computation: two, only on the nights of 2000 and 2001, and neither is P4.** 2016 SD106 (a 357 au, tilt 4.8), 43 to 56 arcmin away; at its own 57 measured places it is 8.9 to 18 deg from P4. 2015 OW213 (8 days of data, a 58, tilt 3.3), 55 arcmin on 3 September 2000; at its own places 12.5 deg. JPL's box also reaches 2015 VF164, 1.1 deg away in 2001; it is 61 deg or more from P4 at its own places. None on the nights from 2015 on: there the nearest are 2026 WY9 (a 9.5 au), 1.7 deg in August 2017, and 2015 NY53, 1.9 deg in 2024.
- 1,603,986 orbits were carried to each night. SkyBoT and our computation place short-arc objects differently: 2021 GJ150 (12 days of data) is not within 15 arcmin in SkyBoT.
- **Comets, JPL,** within 1 deg: P/2020 A4, 56 and 58 arcmin away on 21 and 25 July 2017, and C/2022 D2, 58 arcmin on 21 August 2017, both moving differently. No comet on 2000-09-03, 2001-09-11, 2001-09-19, 2015-08-29, 2015-10-29, 2016-08-11, 2024-08-26. No answer: 2017-08-22.
- **Orbits, each at its own dates:** 242,627 of the Center (distant ones, short arcs, comets), 30,213 of JPL, 2,194 of Giorgi. None within 0.2 deg of our place (chance: 0.04 or less). Nearest: 2023 OF4, 1.06 deg.
- **Similar planes** (within 1.5 deg, q within 20 percent): 2025 ME403 (a 91), 2026 DT92 (a 43.6, e 0.23), HSC0276 (e 0.56), HSC0704 (e 0.27), HSC1382 = 2015 OJ204 (e 0.13). None is P4. At their own measured places 2025 ME403 is 24 deg from P4, 2026 DT92 105 deg and 2015 OJ204 8 deg. The two others are among the Giorgi places below.

## Isolated tracklets (Center's file of 25 December 2026, 05:27 UTC; 8,868,802 positions)
- Within 3 arcmin of the path in all years: **two, and neither fits.** P11zEqQ (F51, 2 October 2022), 109 arcsec, motion off by 25 arcsec an hour. P22pBdU (F52, 4 September 2026), 166 arcsec, motion off by 29. P4 moves 3 arcsec an hour.
- Chance: 100 moved paths give 0.73 on average, and 0.13 with a motion like ours or no motion known.
- Within 7 days of each night: none within 3 arcmin. The nearest is an SDSS pair of 3 September 2000, s11330, 27 arcmin; from 2015 on P10CLhC, 58 arcmin, 24 August 2017.
- Control: 100 of 100 planted tracklets found.

## Positions of others
| List and state | Size | Within 30 arcsec and moving like P4 | Moved paths give |
|---|---|---|---|
| Unnumbered objects, Center (file of 3 June 2026, last entry April 2026) | 25,786,318 positions | 0 | 0.04 |
| Comets, Center (last entry April 2026) | 1,553,546 | 0 | 0.00 |
| Circulars from 1 November 2026 to Y119, and the confirmation pages of 25 December, 05:44 UTC (21 names) | 74,397 | 0 | 0.00 |
| OrbitSift, version 6 of 22 December 2026 (still the newest) | 11,014 | 0 | 0.00 |
| The same author on Rubin objects, version 1 of 28 November (only version) | 1,501 | 0 | 0.00 |
| Giorgi, Zenodo 25157200, changed 23 December | 32,224 | 0 | 0.00 |
| SkyDex, public repository, commit a0a98d9 of 25 December, 06:18 UTC | 73,143 | 0 | 0.00 |

- Nearest place in the OrbitSift, Giorgi and SkyDex lists: GCT0068 = NSC0286, 34 arcmin, October 2018; another orbit (a 50.6, tilt 19).
- **OpenRSI list** (Z. Huang and team, S11; changed 4 December 2026; not named in the first check of P4): 510 DECam candidates and 346 Rubin bodies. Predicted places for 20 November 2026 were compared for 494 and 309 of them. Nearest: C101, 6.4 deg. Nearest plane: C148, 3.4 deg away, a 55.6. **None is P4.** Sixteen and 37 bodies have no place there; none with a plane listed is near.
- SkyDex text: no line holds the P4 exposure numbers in connection with a moving object, and no line shows this orbit.
- Control: 20 of 20 planted rows came back in the OrbitSift, Giorgi and SkyDex lists. The other lists went through the same program without a planted test of their own.

## Controls of the services
- **Eris** is found by JPL at its place on 11 of 11 nights (0.1 arcsec or less from Horizons) and by SkyBoT on 11 of 11 (0.2 arcsec or less). Our own computation misses it by 0.4 arcsec at most.
- **Asteroid 81298** is found by SkyBoT on the 5 nights with an answer (0.2 arcsec or less); no answer on 29 October 2015, not asked on the other five. Our own computation misses it by 0.7 to 45 arcsec from 2015 on and by 81 to 154 arcsec in 2000 and 2001: it treats the inner planets as part of the Sun. So a near asteroid can be off by some arcminutes in our column. SkyBoT and JPL do not have this limit.
- JPL's box for all asteroids returns 2003 WY134 on 21 August 2017, as the other two do, so the query works.

## Not reached, not checked
- JPL gave no answer, after several tries, to: all asteroids on 2000-09-03, 2001-09-11, 2001-09-19, 2015-08-29, 2015-10-29; distant objects on 2016-08-11. SkyBoT and our own computation answered for all of these. So on the two SDSS nights the statement "no asteroid within 30 arcsec" rests on SkyBoT (nearest 461 and 260 arcsec), not on JPL. For 29 October 2015 the first check (`survey-p/follow/P4known.md`) did get "nothing" from JPL.
- The tables of the SDSS Moving Object Catalog and of Sergeyev and Carry were not read (see above).
- The paper of Giorgi's first search (Preprints.org 202611.2314) could not be opened: the site asks for a browser check. What it covered is read in version 4 of S3. A news page about the OpenRSI list did the same; the list itself was read.
- astroarchive.noirlab.edu cut the connection (one try). Program numbers come from the Legacy Surveys viewer and the Canadian archive.
- Whether Cheng and others, the Asteroid Institute or OrbitSift (110 objects held back) have P4. Only they can say.
- Candidates that SkyDex or others list without a position or orbit. Telegrams of the Central Bureau. Positions of numbered objects (compared by their orbits). Unnumbered objects seen only after April 2026 and listed without an orbit.
- The TESS list of Han and others (arXiv 2611.18452), which prints no places, was compared in `survey-p/follow/P4known.md` and not again here.
- An object with a poor listed orbit can be degrees from its true place. The position lists cover this up to April 2026.
- Mt Lemmon's team (Catalina Sky Survey) searches its images for asteroids; P4's weak nights there were not looked at here.

## Sources
- S1 https://arxiv.org/abs/2505.15806 (version 2, 16 January 2026)
- S2 https://datalab.noirlab.edu/tap/sync , tables nsc_dr2.exposure and nsc_dr2.meas ; paper https://arxiv.org/abs/2011.08868
- S3 https://arxiv.org/abs/2611.14330 (versions 4 and 6, with files) ; https://arxiv.org/abs/2611.38833
- S4 https://zenodo.org/records/25157200
- S5 https://b612.ai/thor-nsc
- S6 https://www.legacysurvey.org/viewer/ (exposure and CCD pages)
- S7 https://noirlab.edu/science/observing-at-noirlab/proposals/time-allocation-committe-tac/tac-archive-2007-2021/2014b and 2019a
- S8 https://arxiv.org/abs/1804.08657 ; S9 https://arxiv.org/abs/2103.07476
- S10 https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync (caom2.Observation and caom2.Plane)
- S12 https://faculty.washington.edu/ivezic/sdssmoc/sdssmoc4.html and ADR4.runList there
- S13 https://arxiv.org/abs/2108.05749
- S11 https://huggingface.co/datasets/huangzs/decam-tno-candidates
- Minor Planet Center: .../iau/MPCORB/MPCORB.DAT.gz and DAILY.DAT (24 December 2026, 12:48 UTC), .../iau/ITF/itf.txt.gz, .../iau/ECS/MPCAT-OBS/UnnObs.txt.gz and CmtObs.txt.gz, .../mpec/K26/, .../iau/NEO/neocp.txt and pccp.txt at https://www.minorplanetcenter.net
- JPL https://ssd-api.jpl.nasa.gov/sb_ident.api , sbdb_query.api and Horizons ; SkyBoT https://ssp.imcce.fr/webservices/skybot/ ; SkyDex https://github.com/macrogrants/skydex

Code: `code/`. Numbers: `known.json`.
