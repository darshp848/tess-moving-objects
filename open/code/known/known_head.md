# Known-object check of the 64 open signals

Written @TIME@ by a helper of session open-1. No astronomer has checked this work. Nothing was sent to anyone.

**Three of the 64 are objects listed by others: C9, C48 and C69.** For the other 61 no listed object was found in the lists below. That does not mean that nobody knows them.

## The three
| Signal | Object | Credit | Places used | Orbit minus track | Second TESS peak |
|---|---|---|---|---|---|
| C9, S12 1-4, z 8.7 | GCT0301 (a 39.9, e 0.27, i 16.8, r 29.4 au) | G. Cerati, OrbitSift, arXiv 2611.14330v6 | 16 DECam places, March 2013 to 8 June 2019 | at most 8" at the nine points, speed within 0.2"/day | none in the peak lists |
| C69, S44 1-3, z 14.7 | GCT0044 = 2026 WM7 (a 30.1, e 0.06, i 20.4, r 29.2 au) | J. Jongma and G. Cerati; MPC | 10 DECam places, 2014 to 2018 | at most 4" | S18 1-3 slow (630.5, 922.5), z 7.0, 4" away |
| C48, S29 1-1, z 8.6 | NSC0689 (a 59.4, e 0.42, i 38.0, r 37 au) | F. Giorgi, Zenodo 25157200 | published orbit, 8 detections on 6 nights, 2013 to 2019 | 12" at mid-sector | S2 1-1 slow (883.6, 863.8), z 7.3, 4" away |

The orbits were fitted without the TESS track. Three copies of each track moved by 0.5 deg fail (chi2 over 30,000). Brightness agrees: V about 21.8, 21.5 and 22.7 expected, 22.0, 21.9 and 22.7 in TESS. The older note "C48: no match in S2 1-1" (`OBJECTS.md`) does not hold. Doubts: Giorgi marks NSC0689 as weak after an audit; two TESS peaks on its orbit speak for it. The 8-day MPC arc of 2026 WM7 alone proves nothing (it also joins moved tracks); the places of 2014 to 2018 do. States of the three orbits for other dates: `known.json`, key `identified`.

## Lists, fetched 25 December 2026, 00:22 UTC
MPCORB, DAILY, Distant (1,603,986 orbits); JPL comets (4,099); MPC isolated tracklets (4,634,917 places, 1,239,437 tracklets, May 2018 to today); SkyDex commit 0c0a457c (8,330 tables); OrbitSift v6 (11,018 places, 548 names); Giorgi Table S1 (2,194 orbits with a state); Han et al. 2026 elements (the table of the known-object desk; the paper was not read again).

## What was done
1. Place, speed and direction at mid-sector, seen from TESS, of every distant orbit within 3 deg; all orbits, asteroids too, along the track (worker D's `known.py`). Short-arc orbits are also moved along themselves.
2. Joint orbit through the track (12 or 15" per point) and the observed places of others, planets included: one-opposition objects of MPCORB, OrbitSift, SkyDex, Giorgi. A fit counts if its chance is 0.01 or more, the orbit is bound, and the arc is 4 days or more (shorter arcs join almost any track).
3. Isolated tracklets within 75 days of mid-sector, inside the orbit cloud and with a fitting speed, then the joint fit.
4. For orbits without a published place: the whole curve against the track.

## Tests
- Eight peaks of this survey that are objects of others: seven come back by the joint fit (2025 MT437, 2026 EH139, 2026 GZ20, GCT0130, GCT0088, 2026 XB1 = GCT0204, 2026 ES136). The eighth, TNO-9, has no published place and cannot.
- Tracklets: a made TESS track of a real Subaru link (S010 of the SkyDex list) brings back its three real tracklets.
- A mistake was found and mended: the first run of the tracklet search had a wrong unit of speed, and my planted test had the same mistake. All tracklet numbers here are from the mended run.
- Tracks moved by 0.5 to 3 deg: @C@; numbers in `known.json`, key `moved_controls`. The joint fits were stopped by the time limit after about one moved copy for two thirds of the signals. For Giorgi's list only the three moved copies of C48 were tried.

## Not checked
OrbitSift objects whose places are held back (110; only their curve was compared); TESS objects of Han et al. without places (only distance and tilt, no agreement); tracklets outside 75 days, except for C17, C56 and C76; other private lists; moons of planets only within 6 deg. MPCORB orbits of two or more oppositions with poor orbits were moved along themselves; the extra joint fit for them was not finished (no result is used).

## One line per signal
"Joint fits tried" counts the objects that came near the orbit cloud. V is from TESS.
