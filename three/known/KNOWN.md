# Are A33, A34 and A35 already known? Result of the strict check

25 December 2026, session three-1. Lists read from 02:35 to 02:42 UTC that day. AI programs (Claude) did this. **No astronomer has checked it.** Nothing was sent to anyone. "Not in the lists named" means only: not found in the files named below, on this date. **Any of these objects may still be known to others.**

## Verdict
| Object | Verdict | How strong |
|---|---|---|
| **A33** | not in the lists named | strong from 1965 to 2026. The older, looser orbit gives the same answer |
| **A34** | not in the lists named | strong from 2000 to 2026, **if the September 2018 images belong to A34** (see `../pred/A34.md`). Weaker before 2000. Without those images the check is weak outside 2020 to 2022 |
| **A35** | not in the lists named | strong from 1950 to 2026 |

None of the three came out as a known object, so there is no `ALERT.md`.

The rules are those of `identity/RULES.md` (branch `identity-3`) with the additions in `../RULES.md`, written before any comparison. We carry our orbits to the dates of the others and compare **positions**. A bad orbit in a list cannot hide a match that way.

## Two orbits of ours
- **Main numbers:** `ours1.json`, after job 2: images alone, A33 12 positions from 2017 to 2019, A34 10 from 2018 to 2021, A35 17 from 2013 to 2024.
- **First orbit:** `ours0.json`, 11, 6 and 11 positions. For A34 it hangs on 8 days of images and the loose TESS track.

## Numbers with the main orbit
Kept = tracklets inside 30 arcsec + 5 S and with a motion like ours. S is three times the error of our place. One tracklet is one name on one night. In brackets: the average of 200 copies of our path, moved by 0.2 to 3 degrees.

| | Isolated tracklets | Unnumbered objects | Comets | Newer places of distant objects | OrbitSift, Giorgi, SkyDex, circulars and confirmation pages | Orbit screens: Center, JPL, Giorgi |
|---|---|---|---|---|---|---|
| A33 | 0 (0.00) | 0 (0.04) | 0 (0.01) | 0 (0.01) | 0, 0, 0, 0 (0.00) | 1 (0.14), 0, 0 |
| A34 | 1 (0.29) | 4 (4.53) | 2 (0.73) | 0 (0.04) | 0, 0, 0, 0 (0.01 or less) | 1 (1.23), 0, 0 |
| A35 | 0 (0.00) | 0 (0.01) | 0 (0.01) | 0 (0.00) | 0, 0, 0, 0 (0.01 or less) | 0 (0.06), 0 (0.02), 0 |

**The 7 kept for A34 have joint fits: same 0, different 6, not decided 1.**
- CEAALP2 (station G96, 8 March 2026, 3 positions): 218 arcsec from our place, 1 sigma is 20. One orbit misses it by 78 arcsec.
- Comets 10P (kept in 1972) and 244P (kept in 2024): their orbits are 123 and 59 degrees from A34 at the dates of our images.
- Four asteroid designations with 1 to 5 positions of 1950, 1954 (two) and 1967. The fits miss them by over 2,900 arcsec. By the letter of the rules 1967 EB1 (5 positions in 4 days) is "not decided", because no fit converged. Two things speak against it: it moved 23 arcsec an hour where A34 moved 9, and A34 was then near magnitude 27, far below what plates of that time show.

**The orbits kept at one date only** are other objects. (472235) Zhulong for A33: its other nights are up to 172 degrees away. 2009 UK192 for A34: up to 137 degrees away.

**All orbits at the dates of our own images.** Our places there are good to about 0.1 arcsec. 1,676,000 orbits (the Center's whole file with numbered objects, all comets, JPL, Giorgi, SkyDex) were carried to one of our nights for each object. Rows can repeat an object. None lies within 60 arcsec, and none within 0.1 degree moves like ours.

| | Night | Nearest listed orbit, arcsec | Its motion differs by, arcsec an hour |
|---|---|---|---|
| A33 | 26 January 2019 | 2006 UL371, 1,264 (the entry of the comet C/2007 V7, 1,149, is worth nothing 11 years after its short arc) | 15 |
| A34 | 31 January 2021 | (218068) 2002 FX1, 770 | 4.5 |
| A35 | 19 November 2020 | (687962) 2012 DF97, 297 | 19 |

An orbit from a few days can be wrong by degrees at these dates. Those objects are covered by the screens of positions above.

## A34: the leads named before
| Lead | Its date | Distance from our place | 1 sigma of our place | Joint fit |
|---|---|---|---|---|
| P10BNBg (F51), 3 positions | 5 July 2017 | 5,119 arcsec | 2.8 arcsec | misses by 321 arcsec: different |
| C1E1T35 (V00), 3 positions | 25 March 2026 | 8,339 arcsec | 19 arcsec | misses by 30 arcsec, and our own places by 231 sigma: different |
| P10Cxvv (F51), 2 positions, the only one that passed with the first orbit | 17 August 2017 | 2,562 arcsec | 3.2 arcsec | misses by 64 arcsec: different |
| Comet C/2017 U5, 92 positions in 114 days | 2017 and 2018 | 85 to 100 degrees | - | different by its own positions |

**Comets.** Compared: 4,099 comets of JPL and 5,667 comet orbits of the Center, the lost ones (D/, X/) included. The rule asks for planes within 5 degrees and q within 0.5 au. **One comet passes: P/2011 JB15 (Spacewatch-Boattini),** q 5.02 au, planes 3.4 degrees apart. Its perihelion points 150 degrees away from that of A34. It was 10 degrees from A34 in January 2021, at twice the distance, and 13 degrees away at its own perihelion in 2012. So it is different. No comet comes within 1 degree at its perihelion, so none is "not decided".
- C/2017 U5 is not in that list: its plane is more than 5 degrees off, and q is 4.33 au against 5.08.
- Lost comets, or comets last seen before 1965, with a similar Tisserand value (2.75 within 0.1): D/1766 G1, D/1895 Q1 and D/1978 R1. They have q of 0.4 to 1.3 au and tilts of 3 to 8 degrees against 19. A34 has stayed over 8 au from Jupiter since 1949, so its orbit has not changed much in that time. They do not fit.
- 250 asteroids and Centaurs also pass the plane and q rule. Nearly all are Jupiter Trojans. The nearest is 13.8 degrees from A34 in January 2021.
- **A33:** no comet has a similar plane and q. 2013 UL10 and 2025 RY11 do, but they were 15 and 162 degrees away.

## Nearest misses
Fitted with the places the Center gives out today. All are different (27 pairs, `results/nearest.json`).

| Ours | Listed object | Nearest and farthest distance at its own dates, degrees |
|---|---|---|
| A33 | 2026 HC30 | 0.27 to 1.6 |
| A33 | 2014 FG71 | 0.28 to 178 |
| A33 | 2026 DJ71 | 0.61 to 1.1 |
| A34 | 2026 GG25 | 0.70 to 1.1 |
| A34 | 2026 DA67 | 2.8 to 3.6 |
| A35 | **2025 VE39** (8 days in November 2025) | 0.664 to 0.666 |
| A35 | 2025 VL47 | 1.40 |

2025 VE39 has a similar tilt and distance. It is another object: our place is good to 0.1 arcsec on its dates and misses it by 2,390.
**Planes and sizes without a date** (planes within 1.5 degrees, q within 20 percent): A35 has 2025 VE39, and 2022 HQ19 with its plane only 0.16 degrees off but a of 69 au against 44 and q of 31.2 against 27.6. A33 and A34 have only Jupiter Trojans. The 47 rows of Han et al. 2026 and of the rare classes of OrbitSift give no node. For A35 three rows come somewhat near in tilt and q: GCT0044, GCT0077 (both a 30 au) and TESS Candidate-1 (a 64 au, i 18.6, q 29). A35 has a 44.0, i 19.4, q 27.6, so none agrees.

## The first orbit, briefly
- **A33 and A35:** the same answer. A33 kept 2014 SE299 (an asteroid at 3.2 au), Zhulong and 2014 FG71, all different. A35 kept nothing.
- **A34:** 1,181 tracklets of 770 names inside the wide limits, where moved copies give 1,222 on average. No name fits. 36 stay "not decided" by the letter, because our program finds no orbit for such near objects. They are asteroids and comets with orbits of their own. 34 of these are at least 24 degrees from A34 at our images. The other two, 2014 HF315 and 2015 WE44, are listed today as asteroids at 2.2 au.
- **A34, wide screen:** the error region itself, bent as it is, at all dates. Kept, with the average of 100 moved copies: isolated tracklets 17 (22.5), unnumbered objects 211 (213.5), comets 162 (170.3), circulars 1 (0.3), all others 0. **No object fits.** 24 names (10 comets, 14 asteroids) are "not decided" by the letter, for the same reason as above.
- Of the 17 isolated tracklets one passed the looser fit of the wide program, P10Cxvv with 2 positions. Moved copies give 1.2 each. The main orbit rules it out. No tracklet with 3 or more positions passed, in the real list or in 100 copies. Six with 4 or 9 positions, five of them from station G96, failed by only 1 to 3 arcsec. Because true matches can fail closely (see known answers), they were tried again with the main orbit: 546 to 8,779 arcsec from our place, all different (`results/named_tracklets_A34.json`).
- An extra screen of 242,286 listed orbits against the wide region kept none (0.4 by chance).

## Size of the error region
1 sigma along the long axis, arcsec. In brackets: the limit of the position screen.

| Year | A33 | A34 | A35 | A34, first orbit |
|---|---|---|---|---|
| 1950 | 38 (601) | 367 (5,529) | 5.9 (119) | 7,774 |
| 1960 | 117 (1,792) | **3,861 (no test)** | 4.8 (102) | 70,729 |
| 1970 | 19 (309) | 253 (3,826) | 3.7 (85) | 5,805 |
| 1980 | 8.6 (159) | 106 (1,616) | 2.6 (69) | 3,500 |
| 1990 | 5.1 (106) | 60 (930) | 1.6 (54) | 2,910 |
| 2000 | 3.1 (77) | 36 (566) | 0.7 (41) | 2,634 |
| 2010 | 1.8 (57) | 18 (300) | 0.2 (33) | 2,390 |
| 2014 | 1.2 (48) | 11 (192) | 0.1 (31) | 2,204 |
| 2017 | 0.1 (32) | 4.6 (98) | 0.0 (30) | 1,855 |
| 2021 | 0.8 (43) | 0.3 (34) | 0.0 (31) | 3.6 |
| 2023 | 1.5 (52) | 10 (186) | 0.0 (31) | 1,053 |
| 2026 (end) | 2.3 (65) | 21 (342) | 0.1 (31) | 1,779 |

These are formal errors. The review of A14 found that errors shared by a night can make them 5 to 8 times larger. The limits allow 15 times.
**Where the check is weak:** A34 around 1959, when it last passed the Sun: no test at all. A34 before 2000: the limits are 10 minutes of arc and more, and at its distance then it was fainter than most surveys reach.

## Known answers
- **Known distant objects treated like ours:** 8 objects, one a comet, two on orbits tilted over 90 degrees. The orbit came from 8 to 12 of their positions in about 1 to 2 years. The position screen gave back 772 of 784 tracklets. 2005 BW49 lost 4 at dates where S is over 1 degree; the comet C/2014 UN271 lost 8 of 564.
- **Planted tracklets:** 40 for each object, hidden in the real list of isolated tracklets, at random dates from 1990 to 2026. The position screen found 120 of 120 with the main orbit. With the first orbit it found 80 of 80 for A33 and A35, but **6 of 40 for A34**; the wide screen found 40 of 40 for A34.
- **The joint fit is too strict for some true tracklets.** 19 of the 120 planted ones came out "different" with the main orbit, because the rms may grow by only 0.15 arcsec and the planted noise was 0.2. Their rms in the joint fit is 1.0 arcsec at most. The real kept ones miss by 78 arcsec or more, so no verdict here hangs on this limit.
- **Five known objects cut down to what we first had of A34:** 6 real positions within 8 days and a made track like that of TESS, loose by 10 arcsec, 57 days earlier. They are comets C/2020 H6 and 195P, and 2010 KG12, 2018 MO8 and 2022 GK11 (q 4.4 to 5.0 au). The wide screen gave back 1,152 of 1,160 tracklets at dates up to 31 years away.
- **Their joint fits:** three pass. **Two true matches fail:** C/2020 H6 and 2018 MO8 have a largest miss of 5.2 and 4.0 sigma among "our" six. I had assumed 0.2 arcsec for them, and they scatter more. The rms of all positions grew by only 0.03 arcsec or less. So a true match can fail this rule by a few sigma. Every pair of A33, A34 and A35 fails by far more (at least 25 sigma and 78 arcsec with the main orbit). Of 157 other names fitted for these five, none passes; 37 found no orbit.

## Lists
| List | State | Size |
|---|---|---|
| Minor Planet Center, orbits and daily update | 24 December 2026, 12:48 UTC | 1,635,114 orbits; in the orbit screen: 26,177 distant ones and 210,783 others with a short arc or a poor orbit |
| Same, two comet files | 25 December, 00:15 UTC | 5,667 orbits |
| Same, isolated tracklets of all years | 25 December, 02:27 UTC | 8,868,607 positions, 2,502,097 tracklets; none of our own reports in it |
| Same, observations of unnumbered objects | file of 3 June 2026, **last observation April 2026** | 25,786,318 positions |
| Same, observations of comets | file of 11 September 2026, **last observation April 2026** | 1,553,546 positions |
| Same, service of today: distant objects not covered by the file and within 10 degrees of ours | read 25 December | 559 objects, 14,424 positions |
| JPL database, distant objects and all comets | read 25 December | 30,213 orbits |
| OrbitSift version 6 (G. Cerati, arXiv 2611.14330), still the newest | 22 December 2026 | 557 names, 11,014 positions |
| Giorgi (Zenodo 25157200), S1, S4, S5 | changed 23 December 2026 | 2,201 names, 32,224 positions; 2,194 orbits |
| SkyDex, public repository | commit 7cc6ba7, 25 December, 02:35 UTC | 9,513 names with 70,068 positions (many are stars); 6,456 orbit rows; our own two entries left out |
| Circulars (MPEC), 1 November to Y119 | nothing newer existed | 900 circulars, 1,584 orbit blocks |
| Confirmation pages | 25 December, 02:36 UTC | 21 names, 233 positions. Together with the circulars 74,397 positions |

## Doubts and what was not checked
1. **A34 hangs on the September 2018 images.** The search that found them did not pass its own rule; a later prediction did. If they are something else, only the first-orbit result holds: no match, weak.
2. **A33:** the image of 20 February 2017 did not pass its own chance limit; it counts only together with a sum of images of 2014 (`../pred/A33.md`). Without the image of 20 February 2017 its place moves by up to 40 arcsec in 1970 and 16 in 2015, inside the limits. No other single night of the three objects matters more (`results/leave_out.json`).
3. Positions of numbered objects were not read (9 GB). They were compared by their orbits, and all of them at the dates of our images.
4. An object with a designation, seen only after April 2026 and without a listed orbit, would not be found. An inner-looking short orbit seen only after April 2026 was tested by its orbit, not by its places.
5. Lists that their authors hold back: about 110 OrbitSift objects have no public places. Some SkyDex objects have none either. Positions inside program code there were not read.
6. The telegrams of the Central Bureau were not read. Positions before 1950 were not used.
7. Our orbit program treats the inner planets as part of the Sun. That is good for distant objects and poor for near ones. This is why near asteroids end as "not decided" by the letter.
8. The older known answers of `identity-3` (A6, A7, A12 and the K objects) were not run again. No second program and no reviewer has looked at this part.
9. All sessions are AI programs of one family and may share blind spots.

## Changes made to the programs of `identity-3`
No limit was changed. The joint fit now also starts from the listed orbit. A fit that cannot follow their own places within 3 arcsec counts as "no convergence", not as "different"; the old program could call such a pair "different". `nearest.py` gave two names the same label when a name was asked for twice; mended here, and worth a look in `identity-3`. Joint fits of objects whose listed orbit is over 5 degrees from our images use fewer starts, to save time. Giorgi's orbits are now turned from his state vectors into the elements our program needs.

## Repeat it
`lists.sh WORK ours1.json` gets and prepares the lists. Then one command runs everything:
`run_all.sh ours1.json ../positions.json WORK OUT` (first orbit: `ours0.json`, `positions0.json`). A step that is done is not run again. `loose_run.sh`, `known_test.py`, `known_sum.py` and `named_tracklets.py` make the other tests. Numbers: `results/`, first orbit in `results/first_orbit/`.
