# A36: whose images, and is it on anybody's list?

25 December 2026, lists read from 06:58 to 07:34 UTC. Work of an AI program; no astronomer has checked it. Nothing was sent to anyone. "Read" = in the source; "inferred" = ours.

**Result: no match in the lists read on this date. But other teams searched the same survey, or detections from these images, and have unpublished objects. One may be A36.**

This continues `p4/known/KNOWN.md` (branch `p4-1`). Orbit: our fit to `TMOA36.psv`.

## Other teams
| Team | Public today | A36 |
|---|---|---|
| Cheng, Li, Yang (DECaLS search; arXiv 2505.15806, version 2) | Only 2017 OF201. A later paper on the method is announced (read). We found neither it nor a list, nor a count of others | cannot be compared |
| OrbitSift, G. Cerati (arXiv 2611.14330, version 6 of 22 December) | 11,014 positions. Those of 110 objects are held back; some more objects are left out of every count (read) | no position within 3 arcmin; nearest GCT0068, 34 arcmin |
| The same, version 4 (7 December) | tilt of 476 objects, size and shape of 427, then including held-back ones | **none fits.** The five with a similar tilt have sizes of 52 to 151 au |
| F. M. Giorgi (Zenodo 25157200, 23 December) | 32,224 positions, 2,230 rows of orbits | none |
| Asteroid Institute, THOR on the NOIRLab catalogue | A page: over 27,500 candidates, "10s" beyond Neptune, not yet sent in (read). No list | cannot be compared |
| Han and others (TESS, arXiv 2611.18452, version 1) | 11 objects and 8 candidates, orbits without node | none; nearest in size is TNO-4 (41.47 au, e 0.018, tilt 22.7) |
| OpenRSI (Hugging Face, 4 December) | 510 candidates, 346 Rubin bodies | none by orbit; 4 candidates have no size listed |
| SkyDex (commit e015f78) | 73,529 positions, 6,470 orbits, our own entries left out | none |
| LiDO survey (arXiv 2610.19865) | table, no node | none |

- OrbitSift: 39 of its catalogue numbers up to GCT0612 have neither a position nor an orbit in the files we read. Some were withdrawn or renamed. By its stated rule A36 is not a rare orbit (inferred), but 17 objects are held back for other reasons.
- Other public TESS and DECam searches: we looked through 13 GitHub repositories and 7 Zenodo records (Walton, Sharma, Stasiulis and others) for this orbit and the exposure numbers. Nothing fits. Two DECam projects on GitHub say that they keep candidates or positions back; we saw no count.

## Listed objects at the 8 nights
Center's file (24 December): 1,603,986 orbits, comets apart. Distances in arcsec; motion in arcsec an hour, east and north.

| Night | A36 moves | SkyBoT, nearest | JPL, all asteroids within 3.3 arcmin | JPL, distant within 1 deg |
|---|---|---|---|---|
| 2000-09-03 | -2.9, -0.8 | 2016 XA, 461 | no answer | 2015 OW213, 3292; 2016 SD106, 3381 |
| 2001-09-11 | -2.8, -0.8 | **2005 UN165, 73**; -33.1, -15.0 | no answer | 2016 SD106, 2551 |
| 2001-09-19 | -2.6, -0.8 | 2025 MJ82, 260; -23.3, -18.0 | no answer | 2016 SD106, 2667 |
| 2016-08-11 | -2.7, -0.5 | 2017 XV38, 354 | none | none |
| 2017-07-21 | -2.0, 0.1 | 2002 UD79, 465 | none | none |
| 2017-07-25 | -2.2, 0.0 | 2009 WB261, 452 | none | none |
| 2017-08-21 | -2.8, -0.6 | **2003 WY134, 149**; -27.5, -5.6 | 2003 WY134, 149 | none |
| 2024-08-26 | -2.8, -0.6 | 2016 YL18, 341 | none | none |

- **Two bodies lie within 3 arcmin by SkyBoT. Both move 10 to 13 times faster than A36.** Our own computation also puts 2025 MJ82 at 71 arcsec; JPL Horizons gives 493. With 12 days of data of 2025, its place in 2001 is worth little.
- **New since the last check:** JPL answered for 11 August 2016.
- For the three oldest nights we asked Horizons for each of the 29 bodies that SkyBoT lists within 15 arcmin. None is nearer than 73 arcsec.
- Comets within 1 deg, JPL, all 8 nights: P/2020 A4 (56 and 57 arcmin, July 2017) and C/2022 D2 (58 arcmin, August 2017). Both move differently.
- Circulars 2026-Y01 to Y119 and the confirmation pages (21 names): no position within 2 deg.

**Orbits.** No orbit in the Center's files (all, daily, distant, unusual, near-Earth, comets) is near A36 in size, shape, tilt and node together. Limits: 3 percent, 0.05, 0.5 deg, 1.5 deg. Seven share size, shape and tilt, but their nodes differ by 14 deg or more.

## Isolated tracklets (Center's file of 25 December, 06:27 UTC; 8,868,802 positions)
Two within 3 arcmin of the path in all years: P11zEqQ (2 October 2022, 109 arcsec) and P22pBdU (4 September 2026, 166 arcsec). Their motions are off by 25 and 29 arcsec an hour, so neither fits. Moved paths give 0.74 by chance.

## Controls
- Eris: found by JPL and SkyBoT on 8 of 8 nights.
- Asteroid 81298: found by SkyBoT on 6 of 6 nights with an answer. Our own computation misses it by up to 154 arcsec, so it is weak for near bodies.
- JPL, all asteroids: the nearest listed asteroid came back on 5 of 5 nights that were answered.
- Planted: 60 of 60 tracklets; 20 of 20 rows in each of four position lists; one orbit in each orbit list.

## Not reached, not checked
- JPL for all asteroids on the three nights of 2000 and 2001.
- Anything these teams have not published.
- Giorgi's first paper (browser check). Objects by D. Jimenez Alba that OrbitSift cites: no list found.
- Not repeated today: the Center's positions of unnumbered objects (file of 3 June 2026) and circulars before mid-December; see `KNOWN.md`.
- Bodies with poor listed orbits can be degrees off.

Numbers: `known.json`. Scripts: `code/known/`, with `p4/known/code/` of branch `p4-1`.
