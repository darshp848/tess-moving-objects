# Outside review of p1 and p2 (S13 1-3 slow peaks), 24 December 2026

Reviewer session (Fable subagent). Private. Nothing was sent to anyone. Newest entry first. Code: `code_G/rev_*.py`. Work files: `/root/work/g_rev/` on the cloud machine.

## 4. A known asteroid or comet passing by? (14:23 UTC)
**Tested.** JPL `sb_ident` (`code_G/rev_ident.py`), observatory 807, two-pass, half-widths 0.05 deg, asteroids then comets, at the measured places: p1 on 2018-07-13, 2019-06-06, 2022-10-09; p2 on 2019-05-17, 2019-06-23, 2021-09-21, 2024-06-27. Control: the 2019-06-06 p1 place with half-widths 0.25 deg.
**Result.** No asteroid and no comet in any of the 14 boxes (second pass 0 of 2,110 to 9,719 first-pass asteroids and 351 to 472 comets). The control box holds 4 asteroids, the nearest 653 arcsec away, moving 15 to 27 arcsec per hour; so the service does return objects when they are there. p1 itself moved 0.94 arcsec in the 14.6 minutes between the two 2018 images (3.9 arcsec per hour).
**What follows.** No known main-belt object explains any of the seven detections tested. It also means JPL's list holds no object on either orbit. That does not make the objects unknown: `NOTE-FOR-G.md` (14:00 UTC) says p2 agrees with TNO-9 of Han et al. 2026 and p1 probably with their Candidate-1. I did not check that paper.

## 2. A fixed source at the places? (14:23 UTC)
**Tested.** The Data Lab TAP service answered "cannot get a database connection" on most tries (three of my queries got through in 25 minutes), so the main check used another open route: the public Legacy Surveys DR10 tractor brick files (`code_G/rev_brick.py`; files deleted after use), nearest sources to all 14 measured places. NSC DR2 through TAP: answers for p1's two 2018 places only (`code_G/rev_cat.py`, still trying).
**Result.** Twelve places have no DR10 source within 1 arcsec (nearest 2.2 to 10.9 arcsec). Two places have one, and in both it is the detection itself: p1 2019-10-05 i: point source 0.06 arcsec away, i 21.50 from one i exposure (nobs_i 1), nothing in g and r (S/N -0.4 and 0.1); p2 2019-05-17 z: point source 0.01 arcsec away, z 21.14 from one z exposure (nobs_z 1), nothing in g, r, and i (three i exposures, S/N 0.2). A fixed star that bright in z would show in the three i exposures and in the other-night z images of point 3 (S/N at most 1.2 there). NSC DR2 has no object within 3 arcsec of p1's 2018 places. Fixed sources 2 to 3 arcsec away: p1 2022-10-09 (star i 22.3 at 2.3 arcsec), p2 2019-08-20 (star at 2.7 arcsec), p2 2024-06-27 (faint source g 24.1 at 2.2 arcsec, 8 sigma in g; not seen in z).
**What follows.** No galaxy or star sits at any of the 14 places. Not done: NSC DR2 for the other 12 places (service down), so "ndet = 1 at the exposure's own date" was not confirmed from the catalogue; and p1's 2019-08-08 position, which comes from NSC DR2 and whose pixels nobody has seen, could not be checked again there. The three sources at 2 to 3 arcsec could pull a centroid by a few hundredths of an arcsec at most at these separations and seeing; the orbit residuals of those nights (0.01 to 0.11 arcsec) show no harm.

## 3. Pixels, measured with my own code (14:20 UTC)
**Tested.** `code_G/rev_pix.py` (own download of the viewer's CCD image, stars' width from about 280 stars on the CCD, own background, matched-filter S/N map, free Gaussian fit with two widths; nothing from `pix.py` or `p2_lib.py`). Highest peak within 2 arcsec of the listed place; the offset from the listed place was only printed afterwards. Other nights: highest S/N within 0.6 arcsec of the same sky place, six images each, same band first. Positions are on the viewer's WCS (no Gaia tie of mine).

| Object, image | My S/N (map) | Record S/N | My place minus listed (E, N arcsec) | Width / stars | Other nights, highest S/N |
|---|---|---|---|---|---|
| p1 180713_035806 g | 23.2 | 20.2 | -0.01, 0.00 | 0.99 | 3.1 (16 images; second highest 2.4) |
| p1 180713_041303 r (50 s) | 30.8 | 25.1 | 0.00, -0.01 | 0.98 | 3.2 (16 images) |
| p1 190606_084903 g | 25.5 | 19.1 | +0.01, 0.00 | 1.03 | 2.1 (6) |
| p1 191005_015224 i | 16.3 | 12.1 | -0.01, -0.01 | 0.94 | 0.9 (6) |
| p1 221009_024630 z | 7.8 | 6.0 | -0.03, -0.06 | 0.93 | 1.1 (5) |
| p2 190517_073453 z | 16.8 | 15.6 | +0.01, 0.00 | 0.97 | 1.2 (6) |
| p2 190606_084903 g | 27.2 | 24.5 | 0.00, +0.02 | 0.96 | 0.6 (6) |
| p2 210921_023423 z | 11.0 | 8.9 | -0.02, +0.07 | 1.10 | 1.1 (6) |
| p2 240627_082800 z | 7.5 | 7.3 | -0.02, +0.04 | 0.82 | 1.5 (6) |

The widths in the two pixel directions agree to 15% in every image, and the peak pixel holds 5 to 9% of the light in a 7 x 7 box: not a cosmic ray, not a bad column, not a trail, not a galaxy. Pictures: `s0013_1_3_869_1928_review_G.png`, `s0013_1_3_995_1995_review_G.png`.
**What follows.** Every source is there, star-like, at the listed place to 0.07 arcsec, and gone on other nights. My S/N values are 3 to 30% higher than the records' (different noise estimate); none is lower. Points against the records: (a) at p1's 2018 place the record says "17 images, at most 1.9"; I get 3.1 and 3.2 in one of the two z images of 2017-08-08 (the other gives 0.7) and worker E reports 3.9 to 4.0. All three are under or near the 3.5 limit and far under the source's 23 to 31, so the detection stands, but the record's 1.9 is too low by my count and it does not mention E's number. Within 1.5 arcsec I see up to 4.0 (z, 2014) and 3.8 (g, 2019-06-07): a faint fixed source may lie about 1 arcsec away, as E says. (b) p2's 2024 source has width 0.82 of the stars (record: 0.81), the narrowest of all; at S/N 7.5 the width is uncertain by about 15%, so this is inside the rule's 0.7 limit but it is the weakest single detection of p2. (c) p1's 2018 sources lie 94 to 105 pixels from the chip edge; no harm seen. (d) 2019-08-08 i for p1 is not in the viewer; nobody in this project has seen its pixels. It rests on the NSC DR2 list alone.

## 1b, result. Forward test for p1 (14:20 UTC)
The places of entry 1b were pushed at 14:06 UTC (commit ae64b96), the pixels read afterwards (`code_G/rev_fwd.py measure`).

| Exposure | Highest S/N in the 3 sigma region | From my place (E, N arcsec) | chi2 | Width / stars | Found place on other nights | Verdict |
|---|---|---|---|---|---|---|
| c4d_190603_044201 g | 24.8 | +0.07, -0.02 | 0.05 | 0.91 | 4.9 in one i image (2019-08-08), under 1 in four others | source at the place; not a clean pass because of the 4.9 (E: wing of a bright star) |
| c4d_190820_033640 z | 41.2 | -0.67, -0.53 | 7.3 | 1.30 | 34, 12, 7, 5 | a fixed star; not usable (as E found) |
| c4d_230617_064551 r | 25.1 (28.1 with the noise of undamaged columns) | +0.01, -0.19 | 0.26 | 1.03 | 0.2 and 1.3 (two images only) | pass |
| c4d_240627_082155 z | 5.7 (6.8 with the noise of undamaged columns) | +0.06, -0.22 | 0.32 | 0.91 | 1.2, 0.8, 0.0, 0.6, 1.3 | pass; a night nobody had looked at |

Predicted errors were 0.15 x 0.07, 0.55 x 0.22 and 0.87 x 0.27 arcsec; the sources lie 0.07, 0.19 and 0.23 arcsec from the places. The 2024 region (3 sigma, 0.3 arcsec added) covers about 14 square arcsec; the stamp holds 2 peaks that high, fixed stars included, in 803 square arcsec, so a chance peak there has a probability of about 0.03, and a chance peak that is also absent on five other nights much less. Weak points: the 2024 source is faint (S/N 6 to 7), sits 31 pixels from the chip edge in a 20 pixel wide strip between columns that the camera pipeline filled in by interpolation (10 pixels away on each side), and the image is one exposure. The 2023 source is 79 pixels from the edge with filled columns 10 pixels away. Measured places (viewer WCS): 2023-06-17 r, MJD 60112.28236, 304.483469 -38.045210; 2024-06-27 z, MJD 60488.34907, 306.878811 -37.842939. **p1 is now seen on eight nights from 2018-07-13 to 2024-06-27 (seven clean), all on the orbit of point 1.** No deep image with an empty place was found for p1: of the 26 nights tried, four exposures held the place and none was empty.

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
