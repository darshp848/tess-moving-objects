# Independent review of peak 3

Reviewer: separate agent, own code in `/home/user/review2/`. 24 December 2026.

## Predictions written before looking (11:33 UTC, 24 December 2026)

Orbit: my own refit of the 12 positions in `peak3_astrometry.json` (Sun, 8 planets and Pluto from DE440, topocentric, light time). At this time I had seen only image lists (names, dates, depths), no pixels and no catalog rows of these exposures.

| Image (not used in peak3.md) | Mid-exposure UTC | RA | Dec | 1 sigma E x N (") |
|---|---|---|---|---|
| DECam c4d_240401_041621 i 90 s (expnum 1285454, N21) | 2024-04-01 04:17:06 | 203.93345 | +20.77095 | 0.33 x 0.16 |
| DECam c4d_160229_070500 z 80 s | 2016-02-29 07:05:40 | 193.63663 | +25.06068 | 0.09 x 0.06 |
| DECam c4d_150411_040219 z 112 s | 2015-04-11 04:03:15 | 191.48243 | +25.93851 | 0.20 x 0.10 |
| DECam c4d_180213_075320 g 91 s | 2018-02-13 07:54:06 | 196.56438 | +23.79108 | 0.05 x 0.03 |
| DECam c4d_170329_050743 r 54 s | 2017-03-29 05:08:10 | 194.47893 | +24.82801 | 0.04 x 0.03 |

Expected brightness from peak3.md: i 21.8, z 21.5, r 22.3, g 23.2.

**Test A (main, pixels): DECam 2024-04-01 i.** Listed 5-sigma depth 22.99, so expected S/N about 15.
- Pass: a star-like source with S/N >= 5 within 1.2" of the prediction (3 sigma plus 0.2"), i between 21.3 and 22.3, and no source within 1.0" of that place in the Legacy Surveys DR10 catalog or in images of other nights.
- Fail: place is on good pixels and no peak with S/N >= 4 within 1.5".
- No test: place on a gap, bad pixels or a blend with a fixed source.

**Test B (catalog): NOIRLab Source Catalog DR2 single-exposure detections** (a different pipeline from the one used in peak3.md) for the four other exposures above (2015, 2016, 2017, 2018). Expected S/N is only 5 to 8, so one missing row proves little.
- Pass for an exposure: a detection row from that exposure within 1.0" of the prediction, magnitude within 0.6 of expected.
- Overall pass: at least 2 exposures pass. Overall fail: the place lies on a chip in at least 3 exposures and none has a row. Otherwise no decision.
- If pixels are reachable (Legacy viewer "cut" list), the pixel rule of Test A applies with S/N >= 4.

**Test C (consistency):** NSC DR2 rows for the exposures that peak3.md did use must lie within 0.3" of the positions in the table. A row at that place from any other night (2013 to 2019) counts against the claim.

## Results (written 11:48 UTC, after the tests)

Aim: show that the object is not real or is already known. I could not do either. Code, logs and a cutout picture are in `/home/user/review2/` (`fit.py`, `refit2.py`, `measure.py`, `testA.py`, `mpcorb.py`, `review_cutouts.png`).

### 1. Orbit, refitted from scratch
- Six different starting guesses (35, 45, 60 au, both directions) all end at chi2 9.82 for 24 numbers and 6 parameters. a 45.6878 +- 0.0025, e 0.1637, i 27.8779, q 38.211, node 98.645, peri 159.58 +- 0.017, r 42.182 au. DECam alone: chi2 8.71. This agrees with peak3.md.
- Leave one night out, 9 nights: every left-out position lies within 0.28" of the prediction from the other nights (largest: 2021-02-20, 0.28" E, prediction error 0.24"). CFHT nights are 0.18" off, inside their 0.25" error.
- chi2 9.8 for 18 degrees of freedom: a value this low or lower happens 6% of the time. So the errors are a little generous, not suspicious. With my own positions and my own errors (0.04" to 0.11") chi2 is 13.6 (25%).
- **Timing error found.** The DECam times in the table and in `peak3_astrometry.json` are the end of each exposure (they equal the header value MJD-END to 0.1 s), not the middle. They are late by 23 to 97 s. With the true mid-times chi2 is 10.63 and a changes by 0.0006 au. The conclusion does not change.
- Chance fit: I moved all 12 positions at random within 1" of the real ones, 2 million times. None fitted an orbit (chi2 below 28.9). Within 0.5": 305 of 2 million. Unrelated sources are not placed within 1" in advance, so a chance fit of 12 of them is out of the question. The weaker link is the first step (finding the 2021 and 2018 sources in ellipses of 600 square arcsec, where 1 or 2 of 50 shifted places also pass). The 2017 and 2024 predictions are what settle it.

### 2. Pixels, measured by me
I downloaded 48 DECam CCD images from the Legacy Surveys viewer and measured all 10 DECam sources with my own centroid, star tie (Legacy DR10 stars) and aperture photometry.
- My positions minus theirs: at most 0.06" in each axis, except 2021-02-20 (0.03" E, 0.08" N; only 2 tie stars, cosmic-ray trail 2" away).
- My S/N: 11.7, 6.0, 12.1, 8.0, 15.7, 9.0, 7.9, 21.1, 16.1, 13.3. Magnitudes: z 21.44, g 23.38, r 22.22, g 23.10, r 22.26, r 22.45, g 23.31, i 21.73, i 21.79, i 21.74. All within 0.14 mag of theirs.
- Widths match the stars within 12%, except 2021-02-20 (1.73 against 1.37 px, 2 stars).
- Same place on other nights: 50 image checks, S/N between -3.3 and +2.7. Nothing there.
- Legacy DR10 catalog: nearest source 3.1" to 9.5" away at 8 places. At the June 2021 place the catalog has a source 0.07" away with flux in i only (g, r, z are zero within errors). That is what a moving object seen in two of three i images would leave.
- Gaia and Pan-STARRS1 were not queried separately. DR10 is deeper than both.

### 3. Images they did not use
- **Test A: pass.** DECam 2024-04-01 i (expnum 1285454, N21, from Legacy DR11). Source with S/N 17.8, 0.05" W and 0.08" N of the prediction (1 sigma 0.33" x 0.16"). i 21.50 +- 0.06. Width 1.71 against 1.71 px for stars. No DR10 source within 4.1". Same place on six other images (2017 to 2021, g, i, z): S/N at most 1.6. This extends the arc to 7.0 years and 8 nights.
- The i magnitude is 0.25 mag brighter than in 2021. Only 3 calibration stars. It may be a light curve; not studied.
- **Test B: no decision.** The NOIRLab Data Lab database did not answer (connection pool timeouts). The pixel fallback gave no test: the predicted place is on no CCD in the 2015-04-11, 2016-02-29, 2017-03-29 (05:07) and 2018-02-13 exposures.
- **Test C: not done**, for the same reason.
- Not reachable or not tried: `astroarchive.noirlab.edu` (connection reset; I did not go around it), HSC, CFHT 2024, ZTF. Pan-STARRS1 single images are too shallow.

### 4. Known object?
All by position, no astrometry list sent anywhere.
- JPL Small-Body Identification, DECam site, 3' half-width, 2018-02-14, 2021-02-20 and 2024-04-01: no matching records.
- SkyBoT, 0.1 deg, 2018-02-14 and 2024-04-01: empty (HTTP 204). A 1 deg control query returned Makemake, 0.82 deg away. The 2021 query timed out.
- MPChecker, 30' radius, 2024-04-01, V < 26: three main-belt asteroids, the nearest 15' away, moving 30"/h or more.
- MPCORB (file of 24 December 07:50 UTC, 9,801 orbits with a > 12): nothing within 0.8 deg on the sky in 2018, 3.7 deg in 2024, 4.6 deg in April and June 2026, other than Makemake. Nearest by elements: 2014 UU277, 2021 LP58, 2026 GU21. Their perihelion arguments differ by 38 to 164 deg; 2021 LP58 and 2026 GU21 were 45 deg away on the sky in 2026.
- JPL SBDB by elements (a 43.5 to 48, i 25.5 to 30.5, e 0.10 to 0.23, node 93 to 104): the same five objects, none a match.
- Han et al. 2026: **TNO-6 has a 46.40, e 0.165, r 42.5, close to this object.** Its i is 26.31 against 27.88, and its sectors (17, 42, 43, 57, 70) are autumn fields on the other side of the sky. Not the same object. TNO-8 (r 42.2) is in sectors 7 and 88, also elsewhere.
- Not checked by me: SkyDex, GCT, Giorgi and the other Zenodo lists (I relied on their supplement), Bernardinelli DES, OSSOS and DEEP (their fields do not reach ecliptic latitude +28 deg or declination +17 to +26, but I did not load the catalogs), MPC isolated tracklets, December MPEC texts one by one, embargoed lists.

### 5. Verdict
**Linked candidate, confirmed from the ground.** One orbit fits 11 DECam images on 8 nights from 2017 to 2024, including one image that I predicted and tested myself. The object is a real moving source at 42 au. It is in no list checked by me on 24 December 2026 (JPL, MPC, SkyBoT). That does not show that nobody has found it. I did not recheck the TESS S/N values or the CFHT positions.

### Sentences in peak3.md to correct
1. "Mid-exposure UTC" and "start plus half the exposure": the DECam times are exposure ends. Correct them before any use outside this repository. CADC also has no DECam collection, so the stated source of the times is doubtful.
2. "Not tried: ... DECam 2015 and 2023 to 2025": a 2024 image exists and passes.
3. "compared by a, e, i only (none agrees)": TNO-6 agrees in a and e. Say why it is excluded.
4. "about 0.2 mag too shallow": the Legacy DR11 CCD table gives 5-sigma depths of 23.82 to 23.94 for those three g images, and my values are 23.57 to 23.80. The exclusion is cautious, but the depth measure should be named.
5. The count of images is now 11 on 8 nights. "V about 22.7" and "H about 6.5" are consistent with my photometry.
