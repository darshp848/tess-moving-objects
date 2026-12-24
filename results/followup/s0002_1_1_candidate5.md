# S2 1-1 slow peaks and MIT Candidate-5 (worker B)

Written 15:22 UTC, **before Sector 29 camera 1 CCD 1 was loaded here.**

| Peak | z | x, y | vx, vy | V | Picture | Known objects (worker D's tool, no list of recent reports) |
|---|---|---|---|---|---|---|
| 1 | 8.6 | 430.0, 931.8 | -3.89, 0.13 | 22.6 | clean, steady growth | only a weak match with 2025 VS38 (V 22.9) |
| 2 | 7.9 | 582.6, 791.5 | -4.42, -0.15 | 22.8 | clean, steady growth | nothing |

Han et al. 2026 (arXiv 2611.18452) list Candidate-5 on this CCD in Sector 2 at 37.1 au from the Sun (36.2 au from TESS), and on Sector 29 camera 1 CCD 1 at 36.8 au, V 22.2. They give no position. Both peaks were found blind. For a circular orbit at 37.1 au I expect about 82"/day in Sector 2. Peak 1 moves 82"/day, peak 2 about 93"/day (about 33 au).

## Prediction for Sector 29
From `search/orbit.py`, all bound orbits that fit the one-sector track:

**s0002_1_1_slow_430_932**: r 38.0 to 47.1 au (68%)

| Field | Share of orbits | x | y | px/day |
|---|---|---|---|---|
| S28 1-2 | 0.29 | 1609 to 2029 | 954 to 1046 | 4.1 to 4.5 |
| S29 1-1 | 0.61 | 14 to 746 | 952 to 1003 | 4.0 to 4.5 |

**s0002_1_1_slow_583_792**: r 34.0 to 43.3 au (68%)

| Field | Share of orbits | x | y | px/day |
|---|---|---|---|---|
| S28 1-2 | 0.31 | 1650 to 2029 | 598 to 698 | 4.6 to 5.2 |
| S29 1-1 | 0.62 | 18 to 1049 | 595 to 665 | 4.5 to 5.2 |

**Rule.** The standard slow search runs unchanged on S29 1-1. A match is a forward peak at z >= 6.5 after cuts, inside a box widened by 15 px on every side, with a speed within 0.5 px/day of the range given. Then one orbit must fit both sectors (`search/joint.py`: fit acceptable, flux ratio within a factor 1.6). Chance: the same test with reversed peaks and with forward peaks shifted by 100 to 400 px. If one matches and the joint orbit gives r near 37 au in 2018 and 36.8 au in 2020, it is very probably Candidate-5, a confirmation of MIT's object and not a find of ours. A miss says little: at V 22.6 the search finds less than half.

## Result, 15:42 UTC: both peaks have a match in Sector 29
Linked with worker C's tool (`tools/c/link.py`, straight line per sector, Sun and giant planets, seen from TESS).

| | Sector 2 | Sector 29 match | In the box | Fit | r in 2018 | from TESS in 2018 | a, e, i |
|---|---|---|---|---|---|---|---|
| Peak 1 | z 8.6 | x 538.8, y 989.0, 3.94 px/day, z 7.7 | yes | chi2 2.0 for 3, p 0.57 | **37.14 +- 0.25 au** | **36.23 au** | 46.9, 0.30, 24.1 deg |
| Peak 2 | z 7.9 | x 962.8, y 653.5, 4.40 px/day, z 6.7 | yes | chi2 0.04 for 3, p 1.00 | 31.29 +- 0.20 au | 30.38 au | 55, 0.44, 26.9 deg |

No other Sector 29 peak links with either. Chance: all Sector 29 peaks (forward, and reversed turned round) moved to random places, 25,000 trials: 0.016 links expected for peak 1, 0.026 for peak 2. a and e are poorly known from two sectors.

**Peak 1 is very probably MIT Candidate-5** (Han et al. 2026: 37.1 au from the Sun and 36.2 from TESS in Sector 2, same two CCDs). It was found here blind in both sectors with other code. It is a confirmation of their object, not a find of ours.

**Peak 2 is a linked candidate**, with no match in worker D's tool (without the list of recent reports). The Sector 29 peak is below 7.5, so it needs a third look.
