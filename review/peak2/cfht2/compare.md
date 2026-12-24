# Peak 2, CFHT: my positions against the other agent's (`review/peak2/cfht/my_positions.json`)

Opened only after my file was closed (2026-12-24T16:58:22Z, sha256 211bf4a7...). Numbers: `compare.json`.

| Exposure | mine minus theirs RA, Dec (arcsec) | dt (s) | combined sigma | in sigma | my error | their error | my PSF fit minus my Gaussian fit |
|---|---|---|---|---|---|---|---|
| 1038341p i (blended) | +0.001, -0.000 | 0.00 | 0.049, 0.041 | +0.03, -0.00 | 0.023, 0.023 | 0.043, 0.034 | +0.005, -0.005 |
| 1038342p i (blended) | -0.002, -0.002 | 0.00 | 0.072, 0.069 | -0.02, -0.03 | 0.042, 0.035 | 0.059, 0.059 | +0.024, +0.007 |
| 1038343p i (blended) | -0.000, -0.000 | 0.00 | 0.081, 0.066 | -0.01, -0.00 | 0.059, 0.037 | 0.054, 0.054 | +0.056, +0.031 |
| 1118978p g (blended) | +0.000, -0.001 | 0.00 | 0.104, 0.105 | +0.00, -0.01 | 0.018, 0.022 | 0.102, 0.102 | +0.004, -0.014 |
| 1118979p g (blended) | -0.004, -0.004 | 0.00 | 0.110, 0.110 | -0.04, -0.04 | 0.025, 0.025 | 0.107, 0.108 | -0.010, -0.011 |
| 1119092p g | +0.004, -0.000 | 0.00 | 0.042, 0.045 | +0.09, -0.00 | 0.022, 0.015 | 0.036, 0.042 | -0.002, +0.002 |
| 1119093p g | +0.003, -0.000 | 0.00 | 0.039, 0.043 | +0.08, -0.00 | 0.020, 0.016 | 0.034, 0.040 | -0.000, +0.007 |
| 1119094p g | +0.004, +0.000 | 0.00 | 0.058, 0.047 | +0.06, +0.00 | 0.045, 0.024 | 0.037, 0.041 | +0.039, +0.016 |
| 1119102p i | +0.001, -0.001 | 0.00 | 0.036, 0.044 | +0.04, -0.03 | 0.013, 0.013 | 0.034, 0.042 | -0.002, +0.000 |
| 1119103p i | +0.001, -0.001 | 0.00 | 0.037, 0.046 | +0.04, -0.02 | 0.014, 0.013 | 0.035, 0.044 | -0.004, +0.001 |
| 1119104p i | +0.001, -0.001 | 0.00 | 0.035, 0.045 | +0.03, -0.01 | 0.011, 0.011 | 0.033, 0.043 | -0.001, +0.000 |
| 1119414p g | +0.000, -0.000 | 0.00 | 0.059, 0.042 | +0.00, -0.00 | 0.029, 0.029 | 0.051, 0.030 | -0.005, +0.004 |
| 1119451p i (blended) | +0.000, -0.000 | 0.00 | 0.066, 0.049 | +0.01, -0.01 | 0.037, 0.034 | 0.055, 0.036 | +0.014, +0.005 |

## Reading
- **No exposure disagrees by more than 2 sigma. The worst case is 1118979p: -0.004, -0.004 arcsec (0.04 sigma).** Times agree to under 0.01 s (same keywords).
- This agreement is closer than the noise allows for two independent measurements, and the reason is plain: same pixels, same Gaia stars, the same Gaussian model, and the same single-star centroid routine (`review/peak2/cfht/measure.py` lines 50 to 80 are identical to `review/s13/measure.py`, which I reuse for the tie stars).
  What is separate in my code (star matching, quadratic tie, multi-source fit of the object) reproduces their numbers to 0.004 arcsec. So their matching, tie and two-source fits have no mistake that mine does not share.
- The different estimator is my empirical-PSF fit (last column). It moves the position by at most 0.005 arcsec for clean, isolated images, but by 0.024 and 0.056 arcsec for 1038342p and 1038343p (star 7 to 9 times as bright at 2.3 and 1.6 arcsec) and by 0.039 arcsec for 1119094p (unblended; cosmic rays 2.7 to 3.7 arcsec away). That, not the 0.004, is the size of the real uncertainty of the estimator.
- Errors: theirs are mostly 1.5 to 3 times mine (0.033 to 0.108 against 0.011 to 0.059), up to 5.7 times on 2009-09-20, about equal for 1038343p. Their tie term (0.03 to 0.04 arcsec) is larger than the tie scatter supports (my tie: 0.002 to 0.016 including colour); their blend terms (0.05 for 2008, 0.10 for 2009-09-20) are sensible and mine are too small on 2009-09-20.
  Evidence: with their errors the fit of 13 CFHT + 7 MPC gives chi2 12.1 for 34 (too low); with mine 40.8 for 34, of which the 2009-09-20 pair gives 13.5.
- Orbits (CFHT + MPC only), their state B in my element convention: a 27.560, e 0.3568, i 31.512, q 17.727; mine a 27.563, e 0.3568, i 31.512, q 17.728. On the sky, mine minus theirs: 2008-10-26 +0.02, 0.00; 2009-09-21 0.00, 0.00; 2019-12-11 +0.98, -0.18; 2026-12-25 -0.50, +0.33 arcsec. The difference in 2019 comes from the weights (my smaller CFHT errors), not from the positions; it shows how loosely CFHT + MPC alone fix the middle of the arc.

## Which positions for a report
| Night (UT) | Exposures | Verdict |
|---|---|---|
| 2008-10-26 | 1038341p | yes (star at 3.1 arcsec; both codes and both estimators agree to 0.005) |
| 2008-10-26 | 1038342p, 1038343p | only with an error of at least 0.08 arcsec, or left out: a star 7 to 9 times as bright at 2.3 and 1.6 arcsec; estimators differ by up to 0.056; residual to the orbit up to -0.09 |
| 2009-09-20 | 1118978p, 1118979p | not as two positions at 0.02 arcsec. The motion between them is 0.47 arcsec where the orbit gives 0.575 (3.3 of my sigma). With 0.10 arcsec as the other agent gives, or one mean position, or left out |
| 2009-09-21 | 1119092p to 1119094p (g), 1119102p to 1119104p (i) | yes, all six. The i positions are the best (0.011 to 0.014). The g positions carry a colour term of up to 0.016 arcsec in RA; 1119094p has 0.045 because of nearby cosmic rays |
| 2009-09-22 | 1119414p, 1119451p | yes (S/N 12 and 10; 45 s exposures; star at 3.4 arcsec in the second, no effect seen) |

## Mistakes and weak points, with file and line
1. `review/peak2/cfht/measure.py` lines 50 to 80: the centroid routine is a copy of the one in `review/s13/measure.py`. "Two separate codes" holds for matching, tie and blend fits, not for the Gaussian model. Not a fault of the numbers; it limits what the agreement proves.
2. `review/peak2/cfht/my_positions.json`, entries 1118978p and 1118979p (`README.md` lines 36 and 37 there): "two-source fit". A third source lies 2.4 and 2.8 arcsec from the object (half its brightness). My three-source fit gives the same place to 0.004 arcsec, so no effect; the record should name it.
3. `review/peak2/cfht/my_positions.json`, 1038341p: "one fixed-width Gaussian", warnings empty, although a star 8 times as bright lies 3.1 arcsec away. No effect seen (0.005 arcsec); the warning list should say it.
4. `review/peak2/cfht/README.md` lines 62 and 84 (chi2 16.5 for 40 and 12.1 for 34, "p 1.000"): the errors are too large by about a factor 1.5 to 2 for the unblended images. Said there in line 123; the error column should be cut down for the clean images rather than left generous, because generous errors hide a wrong link less well than honest ones.
5. The task text says the header WCS is off by 19 to 26 arcsec. On ccd01 (2009-09-20, 2009-09-21) I find 11.0 to 12.6 arcsec; 20.6 to 24.8 on ccd27 and ccd18.
6. Mine, fixed before closing: wrong histogram peak in the star matching of 1038341p (46 stars, rms 0.09 arcsec, position 0.3 arcsec off). Now 96 stars, rms 0.007.
7. Mine, not fixed: my errors for the two 2009-09-20 positions (0.018 to 0.025) are too small; rule C fails there by my own numbers.
