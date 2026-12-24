# Peak 2 in single CFHT MegaPrime images: second, separate measurement (session R)

24 December 2026, 16:37 to 17:05 UTC by the machine clock. Private. Nothing was sent or submitted to anyone.

## What was kept apart
- From `review/peak2/cfht/` I read only `predictions.json`, and of it only the exposure list, bands, times and the predicted places rounded to 2 arcsec (`images.json`).
- Rules: `rules.txt`, 16:38 UTC, before any pixel (addendum on reference images before any pixel too).
- **`my_positions.json` closed 2026-12-24T16:58:22Z, sha256 211bf4a7d0560f8a8b62be57b16dc04882f06caaa570407d2adf84d5b55d5e07** (`closed.txt`). Only after that were `cfht/my_positions.json`, `cfht/my_orbit.json`, `cfht/README.md` and the head of `cfht/rules.txt` opened.
- How separate the two codes really are, found afterwards: the other agent's single-star centroid routine (`review/peak2/cfht/measure.py` lines 50 to 80, `gfit`) is the same routine, line for line, that I reuse from my S13 review for the tie stars. Both of us fit fixed-width Gaussians to the same pixels and tie to the same Gaia stars.
  Mine alone: the star matching, the tie fit, the multi-source fit of the object (`cfmeas.py`), and an empirical-PSF fit (`psffit.py`). The agreement below therefore tests matching, tie and bookkeeping. The estimator is tested only by my PSF fit.

## Method (own code: `fetch_cfht.py`, `cfmeas.py`, `measure_all.py`, `psffit.py`, `assemble.py`, `fit_orbit.py`)
- Pixels: CADC cutout service, processed `p` files, circle of 0.11 deg, the chip named in the task. No login.
- Time: chip header MJD-OBS + EXPTIME/2. MJD-OBS agrees with DATE-OBS + UTC-OBS to 0.001 s. I take MJD-OBS as the shutter opening in UTC; not checked against any other source.
- Stars: Gaia DR3 (ESA archive) moved to the date with proper motion and parallax.
- Matching: histogram of detection minus header prediction; its three highest peaks are each grown (linear, then quadratic pixel map, radius 4 to 7 arcmin, tolerance 6 to 2 px, chance pairs dropped); the one with most stars wins.
  The header WCS is off by 11 to 13 arcsec on ccd01 (2009-09-20 and 21) and 21 to 25 arcsec on ccd27 and ccd18. (My first version took a wrong histogram peak for 1038341p and matched 46 stars with rms 0.09 arcsec; fixed before the positions were closed.)
- Tie: quadratic fit of pixels to Gaia within 5 arcmin, 96 to 166 stars, rms 0.007 to 0.025 arcsec per axis. Cubic minus quadratic at the object: below 0.004 arcsec.
  In g the RA residuals follow star colour: -0.035 to -0.039 arcsec per mag of BP-RP on 2009-09-21 (airmass 1.38 to 1.46), -0.016 to -0.019 on the other g nights; i band below 0.004. The object's colour is not measured; 0.4 mag times the slope is in the tie error.
- Object: brightest star-like source within 3 arcsec that is not a fixed star of the reference night. Cosmic rays are thrown out by width (ratio to the stars below 0.65; these single 450 s images hold many: 1119094p has three within 4 arcsec). Where the object did not stand alone, the fixed stars were fitted and removed and the residual searched. Final position: object and every fixed star within 3.5 arcsec fitted together (fixed-width Gaussians).
- Second estimator: empirical PSF from 40 stars of the same exposure, same sources fitted together. Its difference from the Gaussian fit is added to the error per axis.
- Errors: centroid (fit covariance) + tie (formal, cubic minus quadratic, colour) + estimator difference, in quadrature. No injections (time).

## Positions
| Exposure | band | mid MJD (UTC) | RA | Dec | error (arcsec) | S/N | neighbour star: distance, brightness ratio | residual to my orbit (arcsec) |
|---|---|---|---|---|---|---|---|---|
| 1038341p | i | 54765.281415 | 14.090443 | +41.839893 | 0.023, 0.023 | 20.3 | 3.09", 8.3x | +0.036, +0.021 |
| 1038342p | i | 54765.287227 | 14.090172 | +41.839789 | 0.042, 0.035 | 15.1 | 2.26", 9.4x | -0.089, -0.025 |
| 1038343p | i | 54765.292990 | 14.089967 | +41.839690 | 0.059, 0.037 | 22.0 | 1.60", 7.4x | -0.040, -0.053 |
| 1118978p | g | 55094.412684 | 19.029161 | +43.370680 | 0.018, 0.022 | 30.6 | 1.20", 1.4x; 2.38", 0.5x | -0.059, +0.011 |
| 1118979p | g | 55094.418451 | 19.028980 | +43.370683 | 0.025, 0.025 | 24.7 | 1.44", 1.5x; 2.83", 0.6x | +0.043, +0.008 |
| 1119092p | g | 55095.350882 | 18.993985 | +43.371038 | 0.022, 0.015 | 28.4 | none | -0.011, +0.019 |
| 1119093p | g | 55095.356648 | 18.993751 | +43.371034 | 0.020, 0.016 | 29.1 | none | -0.046, -0.008 |
| 1119094p | g | 55095.362429 | 18.993558 | +43.371036 | 0.045, 0.024 | 26.4 | none | +0.028, -0.009 |
| 1119102p | i | 55095.422646 | 18.991235 | +43.371061 | 0.013, 0.013 | 21.9 | none | +0.004, +0.001 |
| 1119103p | i | 55095.428420 | 18.991017 | +43.371063 | 0.014, 0.013 | 23.8 | none | +0.014, -0.001 |
| 1119104p | i | 55095.434187 | 18.990794 | +43.371061 | 0.011, 0.011 | 27.6 | none | +0.011, -0.011 |
| 1119414p | g | 55096.414543 | 18.953630 | +43.370973 | 0.029, 0.029 | 12.4 | none | +0.028, -0.016 |
| 1119451p | i | 55096.459030 | 18.951896 | +43.370982 | 0.037, 0.034 | 10.3 | 3.42", 4.6x | +0.019, +0.052 |

Rule A (S/N >= 5 within 3 arcsec): all 13 pass (S/N 10.3 to 30.6; 0.3 to 1.6 arcsec from the rounded places).
Rule B (absent elsewhere): all pass. Forced S/N at my place, with neighbours fitted along: -1.9 to +1.9 in 7 to 9 other exposures for the 2009 places; -0.6 to -1.4 for the 2008 places, but there only one image exists (1038243p, g, 2 nights earlier; 1038922p does not cover the place).
Rule C (motion in a night, `motion.json`):

| Night (UT) | first to last | measured motion RA, Dec (arcsec) | rate (arcsec/h) | against my orbit |
|---|---|---|---|---|
| 2008-10-26 | 16.7 min | -1.275 +- 0.064, -0.728 +- 0.044 | -4.59, -2.62 | orbit gives -1.199 in RA: differs by 0.076 (1.2 sigma): pass |
| 2009-09-20 | 8.3 min | -0.473 +- 0.031, +0.013 +- 0.034 | -3.42, +0.10 | orbit gives -0.575: 0.10 arcsec too little, **3.3 sigma: fails my rule C** |
| 2009-09-21 | 2.00 h | -8.353 +- 0.024, +0.083 +- 0.019 | -4.18, +0.04 | differs by 0.026 (1.1 sigma): pass |
| 2009-09-22 | 64 min | -4.537 +- 0.047, +0.034 +- 0.044 | -4.25, +0.03 | differs by 0.009: pass |

All motions are westward at about the predicted rate. The 2009-09-20 failure is the blend: the object is 1.2 to 1.4 arcsec from a star 1.4 to 1.5 times as bright, and the two positions come out 0.06 arcsec west and 0.04 arcsec east of the orbit. My formal errors (0.02) are too small there; the real error of a position on that night is about 0.05 to 0.06 arcsec in RA.

## Orbit (`fit_orbit.py`, `my_orbit.json`)
Own n-body (Sun, 8 planets, DE440s), per-site topocentric (568, G37, V00 from geodetic coordinates I typed in), all six elements free; start = the frozen orbit of this session's earlier review (`../orbit_ztf_all.json`). MPC positions at 0.3 arcsec.
- **All 13 + 7 MPC: chi2 40.8 for 34 degrees of freedom (p 0.20).** CFHT part 39.2 for 26 numbers; MPC part 1.6 for 14 (0.3 arcsec is generous). a 27.563, e 0.3568, i 31.512, q 17.728 (heliocentric, osculating at JD 2458828.5).
  Largest residuals: 1118978p RA -0.059 (-3.2 sigma), 1119093p RA -0.046 (-2.3), 1038342p RA -0.089 (-2.1). Everything else inside 1.7 sigma.
- Without the six blended positions (7 CFHT + 7 MPC): chi2 12.0 for 22. That orbit has no 2008 night; it predicts 2008-10-26 to 3.8 x 1.7 arcsec and the three 2008 positions lie -2.9, -1.3 arcsec from it (0.8 sigma). The 2009-09-20 pair lies -0.05 and +0.05 arcsec in RA from it; 1119451p +0.00, +0.06.
- One orbit goes through my 13 positions and the 7 MPC positions. Rule F passes.

## What follows
- The object is in all 13 exposures, star-like, moving as predicted, absent elsewhere.
- Positions I would put into a report: the six of 2009-09-21 and the two of 2009-09-22 as they stand (1119451p has a star at 3.4 arcsec; both estimators agree to 0.014). 1038341p (star at 3.1 arcsec, estimators agree to 0.005) with its error.
- Only with larger errors, or left out: 1038342p and 1038343p (star 7 to 9 times as bright at 2.3 and 1.6 arcsec; estimators differ by up to 0.056 arcsec; residual -0.09): error at least 0.08 arcsec. 1118978p and 1118979p (blend at 1.2 to 1.4 arcsec, motion test failed): error 0.1 arcsec as the other agent gives, or one mean position for the night, or left out.
- Comparison with the other agent: `compare.md`.

## Not checked
- Injections; trailing (0.5 arcsec in 450 s; object and stars differ by that trail, stars do not trail); the object's colour and so the size of the refraction term in g; magnitudes.
- Whether MJD-OBS is the true shutter opening. 1 s is 0.0012 arcsec.
- Absence for 2008 in more than one image. The 2008-10-24 and 2008-11-02 exposures of the list as positions (not in my task; the other agent reports the place off the chip).
- MPC observatory coordinates were typed in, not taken from the MPC table.
- Fringe or scattered-light residuals in i; chip gaps; charge-transfer effects.
- No other exposures than the 13 named were searched.

## Files
`rules.txt`, `images.json`, `refs.json`, `fetch_cfht.py`, `cfmeas.py`, `look.py`, `stamps_look.py`, `stamps.png`, `measure_all.py`, `psffit.py`, `psffit.json`, `assemble.py`, `my_positions.json`, `closed.txt`, `motion.json`, `fit_orbit.py`, `my_orbit.json`, `compare.py`, `compare.json`, `compare.md`. Downloads: `/home/user/work-r/cfht2/`.
