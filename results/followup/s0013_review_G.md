# Outside review of p1 and p2 (S13 1-3 slow peaks), 24 December 2026

Reviewer session (Fable subagent). Private. Nothing was sent to anyone. Newest entry first. Code: `code_G/rev_*.py`. Work files: `/root/work/g_rev/` on the cloud machine.

## 1b. Forward test for p1 with my own orbit: places written before the pixels (14:06 UTC)
The p1 rule file says "then: list every other DECam exposure 2013 to 2024 on this orbit, write places here, test them". The file holds no such list and no result. I did it (`code_G/rev_fwd.py predict`): my six-position orbit of point 1, 26 nights on which DECam worked in this region, viewer asked for exposures holding the orbit's place. Four exposures of nights not in the fit hold it (one list request failed: layer ls-dr10 for 2017-08-08). Places fixed now, no pixel of them read by me at these places:

| Exposure | Mid MJD (UTC) | RA | Dec | 1 sigma (arcsec), PA |
|---|---|---|---|---|
| c4d_190603_044201 g 90 s | 58637.19637 | 293.883815 | -38.566207 | 0.15 x 0.07, 83 |
| c4d_190820_033640 z 84 s | 58715.15095 | 291.791954 | -38.893876 | 0.10 x 0.07, 84 |
| c4d_230617_064551 r 90 s | 60112.28236 | 304.483465 | -38.045157 | 0.55 x 0.22, 83 |
| c4d_240627_082155 z 90 s | 60488.34907 | 306.878790 | -37.842878 | 0.87 x 0.27, 82 |

What I know already: worker E's notes say June 3 has a source 0.6 arcsec from E's place in the wing of a bright star, August 20 has a fixed star 0.8 arcsec from the place (not usable), and 2023-06-17 passed for E (S/N 27). Nobody has written anything about 2024-06-27; that one is a new test. Rule: pass = highest peak of my S/N map inside the 3 sigma region (0.3 arcsec added per axis) has S/N >= 5 and a width of 0.7 to 1.3 of the stars, and the found place shows S/N < 3.5 on other nights. A 90 s z image with seeing under 1.3 arcsec and no source above S/N 3.5 at the place would count against p1 (it gave S/N 7.8 in the 2022 z image).

## 6. The link to TESS (14:02 UTC)
**Tested.** My ground-only orbits (point 1; no TESS data in them) were carried to the nine times of each TESS track in `results/part-c/s0013_1_3_slow_known.json` and looked at from TESS itself (JPL Horizons, object -95, vectors about the Solar System barycentre; TESS was 0.0006 to 0.0028 au from the Earth's centre in the sector). `code_G/rev_tess.py`. BTJD was used as TDB at TESS; the difference is at most 8 minutes, which is under 0.5 arcsec of motion.
**Result (track minus orbit).** p1: mean 0.8 E 2.9 N arcsec; trend -0.46 E +0.36 N arcsec per day (0.59 arcsec per day, 16 arcsec from end to end of the 27 days, 0.75 TESS pixel); scatter about that line 0.3 and 0.2 arcsec; speed 83.37 (track) against 83.00 (orbit) arcsec per day, 0.4% apart. p2: mean 1.8 E 2.5 N arcsec; trend -0.44 E +0.68 N arcsec per day (0.81 arcsec per day, 22 arcsec end to end, 1 pixel); scatter about the line 1.9 and 3.6 arcsec; speed 92.56 against 92.20 arcsec per day, 0.4% apart. Seen from the Earth's centre instead, the mean offsets are 8.5 and 8.6 arcsec and the scatter about the line is 4 to 7 arcsec: the TESS position matters and Horizons' position takes the 14-day wobble out. The p2 record's "1.3 W 2.4 S, rms 6.1 per point" is the same result with the other sign (orbit minus track).
**What follows.** Both ground orbits pass through their TESS tracks to 3 arcsec in the mean (0.15 of a 21 arcsec TESS pixel) and to 0.4% in speed. The ground positions alone, with no TESS data, give the place and the motion of the TESS peak. The link holds for both. Weak point seen: the tracks turn against the orbits by 16 to 22 arcsec over the sector, the same sense in both objects (the track runs more to the west and north with time). This is under one pixel and both objects share it, so it looks like a property of how the track is laid through the pixels (straight line, rate grid, or the pixel-to-sky map near the CCD edge), not of the objects. I did not find its cause. It is also the likely reason why orbit clouds made from the track alone were off by about 1 arcmin four weeks away (the p2 record's finding with 2022 OU15): 0.6 to 0.8 arcsec per day times 20 to 40 days is 12 to 32 arcsec, plus the curvature.


## 1. Orbit with my own code (13:56 UTC)
**Tested.** Own integrator `code_G/rev_nb.py` (Sun, Mercury to Neptune and Pluto from DE440s, barycentric, DOP853 steps; written without reading `nb.py`, `p2_orb.py` or `search/orbit.py`), Cerro Tololo topocentric, light time, UTC to TDB by astropy. Fit of a six-number state to the listed positions (`code_G/rev_fit.py`); p1 has the four positions of the obs file plus the two 2018-07-13 positions from the record. Then each night left out and predicted from the rest.
**Result.** p1 (6 positions, 5 nights): rms 0.031 arcsec, largest residual 0.072 arcsec (2019-08-08, the NSC position), chi2 0.39 for 12 numbers; a 52.675, e 0.3616, i 18.530, node 47.359, peri 228.05, M 6.27 at JD 2458668.5, q 33.63, r 33.90 au. The claim says a 52.67, e 0.3615, i 18.53, r 33.9: same. p2 (8 nights): rms 0.055, largest 0.134 arcsec (2021-09-21), chi2 1.21 for 16 numbers; a 39.6248, e 0.2472, i 16.6987, node 16.463, peri 244.353, M 15.901, q 29.83, r 30.48 au: the record's elements to the last digit given. Starts with the distance scaled by 0.85 and 1.15 end at the same minimum.
Leave one night out (miss; predicted 1 sigma long x short axis; chi2 with the measuring error added):

| Object | Night left out | Miss (arcsec) | Predicted 1 sigma (arcsec) | chi2 (numbers) |
|---|---|---|---|---|
| p1 | 2018-07-13 (two images) | 0.21 | 4.23 x 0.14 | 0.19 (4) |
| p1 | 2019-06-06 | 0.21 | 0.65 x 0.07 | 0.10 (2) |
| p1 | 2019-08-08 | 0.10 | 0.11 x 0.07 | 0.21 (2) |
| p1 | 2019-10-05 | 0.07 | 0.32 x 0.07 | 0.06 (2) |
| p1 | 2022-10-09 | 20.95 (0.43 sigma along, 0.09 across) | 48.7 x 0.47 | 0.19 (2) |
| p2 | 2019-05-17 | 0.06 | 0.18 x 0.10 | 0.08 |
| p2 | 2019-06-06 | 0.06 | 0.14 x 0.10 | 0.07 |
| p2 | 2019-06-23 | 0.03 | 0.11 x 0.10 | 0.01 |
| p2 | 2019-08-20 | 0.14 | 0.16 x 0.09 | 0.38 |
| p2 | 2019-10-05 | 0.06 | 0.23 x 0.09 | 0.09 |
| p2 | 2021-09-21 | 0.20 | 0.19 x 0.09 | 0.69 |
| p2 | 2022-10-09 | 0.16 | 0.22 x 0.12 | 0.34 |
| p2 | 2024-06-27 | 0.94 (0.54 sigma along) | 1.73 x 0.27 | 0.32 |

**Time convention.** The Legacy Surveys viewer CCD page for decam-900668-N23 gives "2019-10-05 01:52:24.341 UT", exposure 90 s, for file c4d_191005_015224: the file-name time is the start of the exposure cut to the second. "Name time + half the exposure" is right to under 1 s. The viewer's exposure list gives the exposure times: all 90 s except c4d_190517_073453 (80 s), c4d_190820_033640 (84 s) and **c4d_180713_041303 r (50 s)**. p2's file uses the true times (to 1 s). **p1's record assumes 90 s for every image, so its time for the 2018 r image is 20 s late.** The objects move at most 3 arcsec per hour, so 20 s is 0.02 arcsec; my fit with the right time changes chi2 from 0.34 to 0.39 and no element in the digits given. A small mistake in the record, no effect on the result. c4d_190808_010736 is not in the viewer, so its exposure time was not checked by me (a 45 s error there would be 0.03 arcsec).
**What follows.** Both sets of positions lie on one bound orbit each to 0.03 to 0.06 arcsec rms, and every night is predicted by the others inside its error. For the nights of 2019 the others pin the place to 0.1 to 0.6 arcsec and the source is there to 0.03 to 0.2 arcsec. One source per 16,900 square arcsec (the p2 record's own count of star-like one-night sources) gives a chance of about 1e-5 per night for a stray source to sit within 0.2 arcsec. Weak points of this test: p1's 2022 night is only tested across the track (0.04 arcsec against 0.47) because the others leave 49 arcsec along it; all chi2 are far below the number of data, so the stated errors (0.15 to 0.2 arcsec) are about 4 times too large and the formal element errors are not to be trusted either way; and all positions were measured at places where an orbit said to look, which the leave-one-out numbers answer (the fit agrees 10 to 100 times better than the search regions were wide).
