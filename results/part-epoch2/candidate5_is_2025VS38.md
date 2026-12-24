# MIT Candidate-5 is very probably 2025 VS38

Worker J, 24 December 2026. Rule pushed 18:00 UTC (`vs38_rule.md`, commit 0688f6b), test run after it (`tools/j/vs38.py`). All three parts pass.

| Part of the rule | Result |
|---|---|
| (1) Three-sector TESS orbit (S2 2018, S29 2020, S69 2023), fitted without 2025 VS38, carried to 20 November 2025 | JPL's place is 24 arcsec east and 5 arcsec north of the centre: 1.2 sigma along the cloud (sigma 20.5 arcsec), 0.2 sigma across it (sigma 7.2). **Pass** |
| (2) One orbit for the three TESS tracks and three places of 2025 VS38 (15, 20, 26 November 2025) | chi-square 5.4 for 13, probability 0.97: a 44.8, e 0.18, i 24.05, q 36.9 au. **Pass** |
| (3) Other distant objects | Of 10,455 TNOs and Centaurs at JPL with full elements, placed by two-body motion, only 2025 VS38 lies in that region, and none other within 1 degree. **Pass** |

Before the test the planes already agreed: JPL i 24, node 54.2; TESS i 24.05, node 54.05.
**Why other checks missed it:** JPL's orbit rests on 14 observations over 11 days (quality code 9) and has a 68, e 0.59. That puts the object 0.3 to 1 degree from its true place in 2018 to 2023. `search/known.py` and session K gave it only as a weak entry or not at all.
**What it means:** the object Han et al. list as Candidate-5, without ground confirmation, was seen from the ground in November 2025 and has a designation. So the TESS signal is real. The credit for the TESS find belongs to Han et al., and the designation to whoever reported 2025 VS38.
**Limits:**
- That our S2 + S29 object is Candidate-5 rests on inclination, distances and CCDs; the paper prints no position.
- In the test of the rule I used JPL's ephemeris inside its own arc in place of the 14 observations, with 3 arcsec errors (the original ones follow below). It is seen from TESS, not from the Earth's centre as the rule said; this only suits the fitting code.
- I did not look at who else may have noticed this. Nothing was sent to anyone.

## With the original observations, 18:04 UTC (`tools/j/vs38_obs.py`)
The Minor Planet Center's public service lists 14 positions of 2025 VS38, all from station X05 (Rubin Observatory), 15 to 26 November 2025, magnitude i about 22.0 to 22.3, r 22.3 to 22.8, g 23.0. One orbit for these 14 and the three TESS tracks:

| Error given to each ground position | chi-square / degrees of freedom | a | e | i | q |
|---|---|---|---|---|---|
| 0.3 arcsec | 6.1 / 35 | 44.87 | 0.178 | 24.047 | 36.90 |
| 0.08 arcsec | 13.0 / 35 | 44.90 | 0.178 | 24.048 | 36.90 |

This step was not in the rule; it replaces the first limit's use of JPL's ephemeris. The observer was placed at the Earth's centre, at most 0.25 arcsec off. The 11 days of ground positions alone leave a and e nearly free. With TESS the arc is 7.2 years.
