# S13 1-3 slow p1 and p2: reviewer's numbers against sessions G and E

24 December 2026. Private. Nothing was sent to anyone. G's and E's measured numbers were read only after `my_positions.json`
(sha256 f0c56e3c..., 14:12 UTC) and `my_orbit_p1.json`, `my_orbit_p2.json` were written. Numbers: `compare.json`.

## Positions, mine minus G's (same pixels, so this tests the method, not the noise)

| Object | Image | dRA cosDec (arcsec) | dDec (arcsec) | dt (s) | my error (arcsec) | my S/N |
|---|---|---|---|---|---|---|
| p1 | c4d_180713_035806 g | -0.030 | -0.002 | +0.7 | 0.028, 0.025 | 25.6 |
| p1 | c4d_180713_041303 r | -0.001 | -0.032 | **-19.7** | 0.023, 0.018 | 29.2 |
| p1 | c4d_190606_084903 g | +0.067 | -0.029 | +1.0 | 0.024, 0.023 | 21.7 |
| p1 | c4d_190808_010736 i | not measured by me: not in the viewer. G took it from NSC DR2 | | | | |
| p1 | c4d_191005_015224 i | -0.003 | -0.049 | +0.4 | 0.033, 0.034 | 15.4 |
| p1 | c4d_221009_024630 z | -0.036 | -0.129 | +0.1 | 0.078, 0.075 | 7.4 |
| p2 | c4d_190517_073453 z | -0.010 | +0.009 | +0.1 | 0.029, 0.028 | 17.4 |
| p2 | c4d_190606_084903 g | -0.004 | +0.003 | +0.1 | 0.022, 0.024 | 23.0 |
| p2 | c4d_190623_085732 z | -0.003 | +0.001 | 0.0 | 0.040, 0.031 | 17.7 |
| p2 | c4d_190820_033640 z | -0.014 | +0.011 | +0.1 | 0.30, 0.30 (edge) | 17.4 |
| p2 | c4d_191005_013804 i | +0.003 | -0.002 | 0.0 | 0.025, 0.022 | 22.2 |
| p2 | c4d_210921_023423 z | -0.002 | +0.017 | +0.2 | 0.052, 0.056 | 12.4 |
| p2 | c4d_221009_024232 z | -0.019 | +0.009 | 0.0 | 0.045, 0.044 | 11.5 |
| p2 | c4d_240627_082800 z | -0.052 | +0.006 | +0.1 | 0.076, 0.080 | 7.7 |

- p2: rms difference 0.021 (RA), 0.009 (Dec) arcsec; largest 0.052. Times agree to 0.2 s. G's p2 positions hold.
- p1: differences up to 0.13 arcsec (2022, Dec; 1.7 of my sigma) and 0.067 (2019-06-06, RA; 2.8 of my sigma). G says its p1 positions sit on the
  Legacy Surveys WCS and are not tied to Gaia; that is what this shows. Not large enough to change the orbit (below).
- p1 2018 r image: G's time is 19.7 s late. The exposure is 50 s, not 90 s. Worth 0.020 arcsec of motion.
- Worker E gives no table of measured positions for p1 or p2 in `s0013_s0011_rules_e.txt` (one place: p2 2019-06-06 at 293.10339 -39.13023,
  mine minus E -0.003, -0.025 arcsec; E gives five decimals). E's offsets from E's own predictions cannot be compared with mine.

## Orbits side by side (heliocentric, ecliptic J2000, osculating at JD 2458650.5 TDB; G's state carried there with my code)

| | a (au) | e | i (deg) | node (deg) | q (au) | r (au) | fit |
|---|---|---|---|---|---|---|---|
| p1 mine (5 DECam positions, 4 nights, no TESS) | 52.669 | 0.3616 | 18.530 | 47.358 | 33.625 | 33.900 | chi2 2.1 / 4 |
| p1 G (4 positions incl. NSC, plus TESS; no 2018) | 52.664 | 0.3615 | 18.530 | 47.357 | 33.629 | 33.901 | G: 2.4 for 26 numbers |
| p2 mine (8 DECam nights, no TESS) | 39.6231 | 0.2472 | 16.6987 | 16.4604 | 29.8272 | 30.4714 | chi2 12.5 / 10 |
| p2 G (8 DECam nights, no TESS) | 39.6228 | 0.2472 | 16.6987 | 16.4603 | 29.8273 | 30.4713 | G: 1.21 for 16 numbers at 0.2 arcsec |

Sky, mine minus G (RA cosDec, Dec, arcsec, from the Blanco): p2 2019-07-04 -0.01, +0.04; 2022-10-09 0.00, +0.02; 2026-12-25 -0.06, -0.02.
p1 2019-07-04 +0.03, -0.03; 2022-10-09 -0.04, -0.12; 2026-12-25 -2.5, -0.9 (G's p1 fit has no 2018 point; G's own formal error there is not given).

## Extra test for p1 that neither G's list nor my first rule had
2023-06-17 r (expnum 1215273, S5), rule and prediction written 14:15 UTC before the pixels (`rules.txt`, second addendum):
predicted 304.483444 -38.045196 (error 0.18 x 0.07 arcsec), found S/N 34.3 at 304.483473 -38.045230: miss +0.08, -0.12 arcsec (0.5 and 1.7 sigma). Pass.
E reports the same image as a pass (13:33 UTC). It is a sixth night for p1, in a fifth year.

## Order of rules and results (commit times on 24 December, UTC)
- G, p1: rule file pushed 12:44:36 (8fff300); 2018 prediction pushed 12:56:34 (78e6886); result pushed 13:07:56 (a642c0f). Rule first. Appended only (no line deleted).
- G, p2: 12 pushes of `s0013_1_3_995_1995_rules_G.txt`, each only appends lines. Predictions for Aug 20, Oct 5, 2021, 2022, 2024 were pushed before the results.
  Two things changed after a result, both said openly in the file: the wider region for June 6 (lines 36 to 41, after June 6 gave no source inside the 95% ellipse),
  and the doubled ellipse (line 64, after May 17 failed G's rule). May 17 is not counted by G as a passed prediction.
- G, p1 against G's own rule (b) (`s0013_1_3_rules_G.txt` line 8: orbit from 2019 only, places written before pixels): G measured the 2022 image before any
  prediction of its own (line 17; the place was known from E), and the 2018 prediction used 2019 + 2022 (line 20). The 2022 night as a blind test is E's
  (place pushed 12:48:55, result pushed 12:51:22), not G's. With E's test counted, two other-year nights pass; by G's own tests alone, one.
- E: file only appended. p1 2019-10-05, 2018, 2022 and p2 2019-08-20, 2019-10-05: places pushed before results. Not so for p2 2019-05-17: no place for that image
  was written before the result of 12:47:23 (lines 52 and 53: "any others in the list"). p2 2021-09-21: the place tested at 13:33 was a new one "printed in the notes"
  (line 66), not the pushed place of 12:59.
- E, p1 2018-07-13 (line 49): E found S/N 3.9 to 4.0 at the place on other nights, above E's own 3.5 limit, and said so. I find -1.0 to +1.5 in 14 other-night images
  (g, i, z; `empty_more.py`), G at most 1.9 in 17. E's number is not reproduced.
