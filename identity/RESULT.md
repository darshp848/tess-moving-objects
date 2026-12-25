# Are our objects already known? Result of the strict check

25 December 2026, session identity-3. Lists read from 00:13 to 00:47 UTC that day. Made by AI programs (Claude); **no astronomer has checked it.** Nothing was sent to anyone. "Not in the lists named" means only: not found in the files named below, on this date. **Any of these objects may still be known to others.**

## Verdict
| Object | Verdict | How strong |
|---|---|---|
| **A19** | not in the lists named | strong, with one doubt: the orbit hangs on its first and last night. Tried again without either: still no match |
| **A24** | not in the lists named | strong |
| **A27** | not in the lists named | strong |
| **A32** | not in the lists named | strong |
| A2 | not in the lists named | strong |
| A5 | not in the lists named | strong |
| A13 | not in the lists named | strong |
| A1 | not in the lists named | strong |
| A14 | no match found | **weaker:** its place is uncertain by minutes of arc outside 2009 to 2018. 19 tracklets (18 names) lie inside the wide limits, about as many as by chance (21). None fits. By the letter of the rules two tracklets with only 2 positions (s093db, s093ff) are "not decided"; the fit misses them by over 300 arcsec |
| A11 | no match found | **weak:** before about 2010 its place is uncertain by many minutes to degrees. 187 tracklets (62 names) lie inside the limits, about as many as by chance (168). None fits. By the letter of the rules 14 asteroid designations of 1982 to 1987 with 1 or 2 positions are "not decided"; the fits miss by over 700 arcsec |

No reported object turned out to be a known one, so there is no `ALERT.md`.

## Why this check is stricter
An object seen for a few days has a poor orbit, and that orbit points to the wrong place years later. So we carried our orbits to the dates of the others. We compared with their **positions**, not with their orbits. A bad orbit in a list cannot hide a match that way. Rules: `RULES.md`, pushed at 00:14 UTC, before any comparison. Two dated entries came later (00:29 and 00:49 UTC). No limit was changed.

## Numbers
Kept = inside 30 arcsec + 5 S and with a motion like ours. S is three times the error of our place. In brackets: the average for 100 copies of our path, moved by 0.2 to 3 degrees.

| | Isolated tracklets | Unnumbered objects | Comets | OrbitSift, Giorgi, SkyDex, circulars, confirmation pages | Orbit screens (three files) |
|---|---|---|---|---|---|
| A19 | 0 (0.00) | 0 (0.01) | 0 (0.04) | 0 | 0 |
| A24 | 0 (0.00) | 0 (0.03) | 0 (0.00) | 0 | 0 |
| A27 | 0 (0.00) | 0 (0.05) | 0 (0.00) | 0 | 0 |
| A32 | 0 (0.00) | 0 (0.00) | 0 (0.00) | 0 | 0 |
| A2 | 0 (0.01) | 0 (0.06) | 0 (0.01) | 0 | 0 |
| A5 | 0 (0.01) | 0 (0.01) | 0 (0.01) | 0 | 0 |
| A13 | 0 (0.01) | 0 (0.09) | 0 (0.03) | 0 | 0 |
| A1 | 0 (0.00) | 0 (0.01) | 0 (0.01) | 0 | 0 |
| A14 | 8 (5.9) | 10 (13.8) | 1 (1.7) | 0 | 0 |
| A11 | 7 (8.5) | 59 (51.4) | 117 (108) | 0 | 4 (3.1) |

These count tracklets, not objects. One tracklet is one name on one night.
- **Joint fits.** All 80 pairs of A14 and A11 fail: SAME 0. For 13 of A11 our program did not converge at some stage. These are Halley's comet, two other comets and ten asteroids, which are too near the Sun for it. They were first "not decided". A clause added after that look calls them different, because their own other nights lie far from A11. The second program agrees for the 12 it was given: their orbits miss A11 at our dates by at least 12 degrees. The kept night of each name was also fitted alone (137 fits): none passes. The nearest is A11 with one night of asteroid 2022 UA6, off by 3 arcsec and 6 sigma. That asteroid moves 390 arcsec an hour, A11 moves 3.
- **The 4 orbits kept for A11** are Jupiter Trojans, kept only at their last date. Their places in 2014 and 2018: `results/a11_four.txt`. They are at least 15 degrees from A11 there.

**Nearest misses,** fitted with the observations the Center gives out today (20 pairs, all different, `results/nearest.json`):

| Ours | Listed distant object | Nearest and farthest distance at its own dates (deg) |
|---|---|---|
| A19 | 2014 EG301 | 0.28 to 0.71 |
| A24 | 2014 SR403 | 0.35 to 14.6 |
| A27 | 2014 SM363 | 1.6 to 3.2 |
| A32 | 2026 GP133 | 0.36 to 1.7 |
| A32 | 2026 GA21 | 1.05 to 1.20 |
| A13 | 2026 DM87, with a similar orbit (a 79, e 0.60, i 19.5) | 58.7 to 59.2 |

The limits for these are about 0.01 degree. **A19 and comets:** no comet or asteroid of the lists has an orbit plane within 1.5 degrees of A19's and a similar smallest distance from the Sun.

## Lists
| List | State | Size | Used for |
|---|---|---|---|
| Minor Planet Center, orbit file and daily update | 24 December 2026, 12:48 UTC | 1,635,114 orbits; screened: 26,177 distant ones and 210,783 others with a short arc or a poor orbit | orbits |
| Same, two comet files | read 25 December | 5,667 orbits | orbits |
| Same, isolated tracklets of all years | 24 December 2026, 23:27 UTC | 8,868,502 positions, 2,502,057 tracklets. None of our own reports was in it yet | positions |
| Same, observations of unnumbered objects | file of 3 June 2026, **last observation April 2026** | 25,786,318 positions | positions |
| Same, observations of comets | file of 11 September 2026, **last observation April 2026** | 1,553,546 positions | positions |
| Same, service of today, distant objects not covered by the file | read 25 December | 553 objects within 10 degrees of ours, 16,479 positions | positions |
| JPL database, distant objects and all comets | read 25 December | 30,213 orbits | orbits, first and last dates |
| OrbitSift version 6 (arXiv 2611.14330) | 22 December 2026 | 557 names, 11,014 positions | positions |
| Giorgi (Zenodo 25157200), S1, S4, S5 | record changed 23 December 2026 | 2,201 names, 32,224 positions; 2,194 orbits | both |
| SkyDex, public repository | 24 December 2026, 23:59 UTC | 4,708 names, 43,904 positions; 2,896 orbit rows | both |
| Circulars (MPEC) | up to Y119, 24 December 2026 | 211 circulars, 25,720 positions; 939 orbit rows | positions, planes |
| Confirmation pages | 25 December 2026 | 23 objects, 212 positions | positions |
| Han et al. 2026, and the rare classes in the OrbitSift paper | - | 47 rows with a, e, i only | sizes and tilts: nothing fits |

More on each list: `LISTS.md`.

## Known answers
- **All matches of `IDENTITY-2.md` come out again** (`known/KNOWN-1.md`): 2026 ES136, EH139, GV20 and DB72 SAME; 2025 NA550 and 2026 ER137 not decided, as before; the tracklets of A6, A7 and A12 found.
- **Eight known distant objects treated like ours,** one of them a comet, two on orbits tilted over 90 degrees. The orbit was made from 8 to 12 of their positions, over about 1 to 2 years. Six gave back every other tracklet (98 of 98). Comet C/2014 UN271 gave 175 of 181: some short, coarse tracklets just fail the motion limit. 2005 BW49 gave 3 of 7: at the other dates the error of its place was over 1 degree.
- **Planted positions:** the reviewer hid 80 false tracklets of A19, A24, A27 and A32 among real lines. All 80 were found.

## Second program and review
- A second session wrote its own program (`second/SECOND.md`). It has the same ten orbits, and the same answer for all ten. It also looked for wrong dates and for slow objects within 5 arcmin of the eight strong ones: none.
- A reviewer on the Fable model (`REVIEW.md`): **"holds with limits".** It found no error that could hide a match for A19, A24, A27 or A32. Its points were taken up: A19 without its end nights (32 more pairs, all different), A14 and A11 with single nights alone, a misread old format repaired, dates of the files corrected.
- **The error region of A14 in our rules is too small,** says the second program: errors shared by a whole night make it 5 to 8 times larger than the formal one, not 3. It ran a wider search of its own; nothing fits there either.

## Doubts and what was not checked
1. **A19:** if the night of 12 March 2018 or 1 February 2020 were not this object, its place would move by up to 120 arcsec in 2026 and 370 in 1970, more than the limit. The search without each night covers that case. For A24, A27, A32, A2, A5, A13 and A1 no single night matters that much (`results/leave_out.json`). **A11** without its 2014 or one of its 2018 nights has no usable place in other years.
2. **Positions of numbered objects were not read** (a file of 9 GB). They were compared by their orbits only, the distant ones at their last observing date and JPL's also at the first and middle date. Numbered or well observed objects of the inner solar system were left out; they cannot be ours by distance.
3. Distant objects observed after April 2026 were compared by position only where their own orbit comes within 10 degrees of ours. The other new ones were compared by orbit.
4. An object with a designation, observed after April 2026 and without an orbit in any list, would not be seen here.
5. Lists that their authors hold back: most rare OrbitSift objects (about 108), two Centaurs closed until June 2027. 330 GCT objects on SkyDex have no positions there. Positions inside program code on SkyDex were not read.
6. Only one of the newest comet telegrams (CBET 5797) was read. Positions before 1950 were not used.
7. All sessions here are AI programs of one family and may share blind spots.

## Found on the way
- **A fault in the programs of `identity-2`:** for some orbits the start time was moved to a whole day in a wrong way. The old "no tracklet" for **A8 and A10** was therefore not valid (error about 140 arcsec in 2025, limit 30). It was repeated with the repaired program: still none. A6 and A7 keep their matches. A8 and A10 were not compared again with designated objects.
- JPL lists 2026 RY158 (11 days of observations) at the same places as comet C/2014 UN271. It has nothing to do with our objects. The Center's service gave no observations for it, so this was not followed up.

## Repeat it
`code/`: `obs80.py` and `pub80.py` (lists), `ours.py` (orbits), `screen_pos.py`, `screen_orb.py`, `planes.py` (screens), `pairs.py`, `nearest.py` (fits), `known_test.py`, `leave_out.py`, `new_obs.py`. Numbers: `results/` and `data/ours.json`.
