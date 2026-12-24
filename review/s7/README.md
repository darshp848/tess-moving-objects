# S7 camera 1 CCD 4 slow peak (783.8, 1741.8): blind check on DECam images (session R)

`my_positions.json` complete: sha256 `a4a79876d7b04738f5375eb36b2a862118fe31ba86feac921ada3f9af1b5e937`, written 2026-12-24T15:48:17Z, before opening session F's or worker E's measured positions or orbit. Rules: `rules.txt` (15:32:47 UTC).

Private. Nothing was sent or submitted. Code copied from `review/s17/` and adapted; `review/peak3/` and `review/s17/` were not edited.

## Verdict, in the project's words

- **A moving object is there: linked candidate on six DECam nights (2019-12-11 to 2023-01-28), ten images, by my own measurement.** One orbit fits (chi-square 14.7 for 14 degrees of freedom); every night left out is predicted by the others.
- **It is the TESS peak (783.8, 1741.8).** My orbit uses ground positions only. Seen from TESS at the peak's reference time it lies 0.40 px from the peak (tolerance 1 px); its mean rate differs by 0.015 and 0.021 px/day (tolerance 0.3). It passes 453 px from the other peak (335.9, 1813.4).
- **It is not TNO-8** (a 43.9, e 0.10, i 25.9, r 42.2): mine has a 47.75, e 0.068, i 30.78, r 45.54 au. No object of Han et al. 2026 in `LITERATURE.md` has i near 31 with r near 45.5. JPL finds no known object at the place.
- Of the three nights in the claim: **2020-02-03 and 2020-03-17 pass my rule. 2016-03-03 I could not test** (VR pixels not served; Data Lab cutouts and catalogue returned errors). Session F's 2016 place, from the NSC catalogue, lies 3.5 and 2.4 arcsec from my orbit's prediction, whose error is 2.6 and 1.8 arcsec: consistent, not a strong test.
- "Confirmed from the ground" fits the project's words for 2019 to 2023. No person has looked at it.

## Images (rules in `rules.txt`, written 15:32:47 UTC before any pixel)

The list of 50 exposures and places rounded to 2 arcsec came from session F's record (`image_list_rounded.json`). The Legacy Surveys viewer lists 14 of them with the place on a chip and serves 12; 10 show the object:

| image | chip | filter | mid UTC (header OPENSHUT + EXPTIME/2) | RA | Dec | error RA*cosDec, Dec (arcsec) | S/N | tie stars | tie rms | width / stars | same place, other nights (forced S/N) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| c4d_191211_083330 | N14 | z | 2019-12-11T08:35:43.747 | 115.406976 | +4.874173 | 0.053, 0.052 | 11.1 | 205 | 0.019, 0.021 | 1.09 | 2019-11-13 z -0.7; 2020-03-17 r -0.9 |
| c4d_191211_083824 | S19 | z | 2019-12-11T08:40:03.827 | 115.406910 | +4.874196 | 0.056, 0.061 | 10.2 | 199 | 0.019, 0.018 | 1.05 | 2019-11-13 z -0.7; 2020-03-17 r -0.9 |
| c4d_200131_040102 | N23 | g | 2020-01-31T04:01:17.928 | 114.465222 | +4.901310 | 0.123, 0.124 | 5.5 | 397 | 0.020, 0.030 | 1.03 | 2019-11-13 z -0.4; 2019-12-11 z +0.0; 2020-03-17 r -1.0; 2019-11-13 z -1.4 |
| c4d_200131_040201 | S4 | g | 2020-01-31T04:02:18.577 | 114.465322 | +4.901359 | 0.123, 0.124 | 6.0 | 277 | 0.023, 0.032 | 0.93 | 2019-11-13 z -0.4; 2019-12-11 z +0.0; 2020-03-17 r -1.0; 2019-11-13 z -1.4 |
| c4d_200203_055720 | S21 | g | 2020-02-03T05:57:35.408 | 114.408888 | +4.911908 | 0.058, 0.068 | 10.2 | 268 | 0.027, 0.031 | 0.96 | 2019-12-11 z +0.3; 2019-11-13 z -1.4 |
| c4d_200203_055819 | N23 | r | 2020-02-03T05:58:34.717 | 114.408881 | +4.911920 | 0.027, 0.030 | 17.6 | 453 | 0.012, 0.018 | 0.94 | 2019-12-11 z +0.3; 2019-11-13 z -1.4 |
| c4d_200317_031814 | N24 | r | 2020-03-17T03:18:53.745 | 113.839971 | +5.112340 | 0.028, 0.028 | 20.4 | 416 | 0.014, 0.014 | 1.02 | 2019-02-22 z -0.0; 2019-02-22 z -0.9; 2019-11-13 z -0.1 |
| c4d_200317_032001 | S8 | r | 2020-03-17T03:20:35.585 | 113.839954 | +5.112366 | 0.032, 0.026 | 23.3 | 257 | 0.021, 0.021 | 0.91 | 2019-02-22 z -0.0; 2019-02-22 z -0.9; 2019-11-13 z -0.1 |
| c4d_230123_064701 | N3 | g | 2023-01-23T06:47:44.663 | 117.556083 | +2.680252 | 0.040, 0.039 | 16.7 | 228 | 0.028, 0.030 | 0.90 | 2019-11-13 z -3.4; 2019-11-14 z -1.2; 2020-01-06 r -2.4; 2015-01-10 z -2.8 |
| c4d_230128_062242 | N11 | g | 2023-01-28T06:23:23.853 | 117.460601 | +2.695221 | 0.050, 0.049 | 19.8 | 196 | 0.032, 0.037 | 0.95 | 2020-01-06 r -0.1; 2015-01-10 z -0.2; 2020-02-03 r +1.3 |

All ten pass: one star-like peak of S/N 5.5 to 23.3 within 2.5 arcsec of the rounded place, and forced S/N below 3.5 on other nights (1 to 4 usable images per place).
Not found or not usable:
- c4d_190222_032247 z (exposure 826071, chip S16): not measured (image not served or fit failed)
- c4d_190222_033433 z (exposure 826078, chip N27): not measured (image not served or fit failed)
- c4d_191113_083749 z (exposure 907302, chip N25): the place is 7 px from the chip edge; not usable.
- c4d_200106_070419 g (exposure 925203, chip S9): no peak above 3.5 (smoothed map) within 2.5 arcsec. 30 s in 1.97 arcsec seeing: too shallow to decide anything.
- c4d_190222_032247 and c4d_190222_033433 (z): listed among the viewer's cut exposures, image request answered HTTP 500.
- The other 35 exposures of the list: not served by the viewer at the place (among them all VR images of 2015 and 2016 and everything after January 2023).

Warnings:
- Crowded field (low galactic latitude; 480 to 740 Gaia stars per chip). Tie: 196 to 453 stars within 6 arcmin, rms 0.012 to 0.037 arcsec.
- 2023-01-23: at the measured place a fixed source of S/N 5.1 lies within 1.5 arcsec in an r image of 2020-01-06, and forced values on other nights are negative (-3.4 to -1.2): a neighbour. The position still fits the orbit to 0.4 sigma.
- 2020-01-31: two 30 s g images with S/N 5.5 and 6.0, 0.4 arcsec apart (2.2 sigma in RA for the first). Weak.
- 2020-03-17 second image: object 34 px from the chip edge. 2023-01-28: 61 px.
- **No magnitudes**: Legacy Surveys DR10 has no catalogue here and Data Lab returned database errors.

## Orbit through my own positions alone (`s7_orbit.py`, `my_orbit.json`)

```
chi2 14.65 for 20 numbers, 6 parameters, 14 degrees of freedom
state (barycentric ICRF, au, au/day) at JD 2458828.86 TDB: [-1.895651341e+01  4.119912553e+01  4.191863462e+00 -1.906466005e-03
 -8.604167359e-04 -1.559415032e-03]
1-sigma: [3.171253199e-04 6.799294774e-04 5.946991758e-05 1.357876082e-06
 2.660778170e-06 1.593887662e-07]
barycentric elements: {'a': 47.7518, 'e': 0.0675, 'i': 30.777, 'q': 44.5301, 'node': 266.9064, 'r': 45.5444}
c4d_191211_083330  z  dRA +0.035 (+0.66 sig)  dDec -0.063 (-1.21 sig)
c4d_191211_083824  z  dRA -0.032 (-0.57 sig)  dDec +0.048 (+0.78 sig)
c4d_200131_040102  g  dRA -0.273 (-2.22 sig)  dDec -0.120 (-0.97 sig)
c4d_200131_040201  g  dRA +0.131 (+1.06 sig)  dDec +0.047 (+0.38 sig)
c4d_200203_055720  g  dRA -0.012 (-0.20 sig)  dDec -0.016 (-0.24 sig)
c4d_200203_055819  r  dRA +0.005 (+0.18 sig)  dDec +0.017 (+0.55 sig)
c4d_200317_031814  r  dRA +0.014 (+0.50 sig)  dDec -0.037 (-1.32 sig)
c4d_200317_032001  r  dRA -0.014 (-0.42 sig)  dDec +0.032 (+1.24 sig)
c4d_230123_064701  g  dRA -0.011 (-0.27 sig)  dDec +0.015 (+0.38 sig)
c4d_230128_062242  g  dRA +0.017 (+0.33 sig)  dDec -0.025 (-0.50 sig)

leave one night out, predict its images from the other nights (measured minus predicted):
2019-12-11 c4d_191211_083330  z dRA +0.012 dDec -0.095 arcsec; predicted 1-sigma 0.129 0.066; combined 0.140 0.084; in sigma +0.08 -1.13; chi2(2) 1.84; fit of the others: chi2 11.56 (10 dof)
2019-12-11 c4d_191211_083824  z dRA -0.055 dDec +0.016 arcsec; predicted 1-sigma 0.129 0.066; combined 0.141 0.090; in sigma -0.39 +0.18; chi2(2) 0.32; fit of the others: chi2 11.56 (10 dof)
2020-01-31 c4d_200131_040102  g dRA -0.276 dDec -0.121 arcsec; predicted 1-sigma 0.017 0.016; combined 0.124 0.125; in sigma -2.22 -0.97; chi2(2) 5.86; fit of the others: chi2 7.50 (10 dof)
2020-01-31 c4d_200131_040201  g dRA +0.128 dDec +0.046 arcsec; predicted 1-sigma 0.017 0.016; combined 0.124 0.125; in sigma +1.03 +0.37; chi2(2) 1.20; fit of the others: chi2 7.50 (10 dof)
2020-02-03 c4d_200203_055720  g dRA -0.012 dDec -0.011 arcsec; predicted 1-sigma 0.023 0.019; combined 0.062 0.071; in sigma -0.19 -0.16; chi2(2) 0.06; fit of the others: chi2 14.15 (10 dof)
2020-02-03 c4d_200203_055819  r dRA +0.005 dDec +0.022 arcsec; predicted 1-sigma 0.023 0.019; combined 0.036 0.036; in sigma +0.14 +0.60; chi2(2) 0.40; fit of the others: chi2 14.15 (10 dof)
2020-03-17 c4d_200317_031814  r dRA +0.024 dDec -0.042 arcsec; predicted 1-sigma 0.053 0.046; combined 0.060 0.054; in sigma +0.40 -0.77; chi2(2) 0.59; fit of the others: chi2 10.93 (10 dof)
2020-03-17 c4d_200317_032001  r dRA -0.003 dDec +0.027 arcsec; predicted 1-sigma 0.053 0.046; combined 0.062 0.053; in sigma -0.05 +0.51; chi2(2) 0.32; fit of the others: chi2 10.93 (10 dof)
2023-01-23 c4d_230123_064701  g dRA -0.032 dDec +0.039 arcsec; predicted 1-sigma 0.054 0.049; combined 0.067 0.063; in sigma -0.48 +0.63; chi2(2) 0.60; fit of the others: chi2 14.05 (12 dof)
2023-01-28 c4d_230128_062242  g dRA +0.031 dDec -0.040 arcsec; predicted 1-sigma 0.046 0.039; combined 0.068 0.063; in sigma +0.45 -0.64; chi2(2) 0.62; fit of the others: chi2 14.04 (12 dof)
prediction at MJD 57450.117: 110.058607 +7.908208, 1-sigma 2.57 1.77 arcsec
prediction at MJD 57450.119: 110.058586 +7.908216, 1-sigma 2.57 1.77 arcsec
prediction at MJD 57089.120: 109.034921 +8.631969, 1-sigma 3.64 2.51 arcsec
```

All 21 start values reach the same minimum. Largest residual 2.2 sigma (first 2020-01-31 image).

## Is it the TESS peak? (`tess_check.py`, `tess_check.json`)

TESS position from JPL Horizons (-95 relative to the barycentre). SPOC WCS of seven Sector 7 camera 1 CCD 4 frames, each used at its own time (spacecraft time = BTJD - BARYCORR). Search pixels x = column - 1 - 44.

| | x | y | rate x | rate y (px/day) |
|---|---|---|---|---|
| my ground-only orbit at BTJD 1503.8927 | 783.53 | 1741.48 | 3.325 | 0.221 |
| peak (worker E, `results/part-c/s0007_1_4_slow.json`) | 783.77 | 1741.80 | 3.340 | 0.242 |
| difference | -0.25 | -0.32 | -0.015 | -0.021 |

- Distance from the peak 0.40 px. The orbit's own error at that time is 0.02 and 0.01 px, so the 0.4 px is TESS-side (peak centring, WCS), not orbit error.
- Distance from the other peak (335.9, 1813.4): 453 px.
- On the false peaks found by the other reviewer (z 8.1 to 8.5 within 25 to 60 px): they do not change this. The ground object is real on its own evidence, and its ground-only orbit goes through the peak to 0.4 px and 0.02 px/day, not 25 px away. What this does NOT show is that the TESS peak alone would have been believable; it was not, by the project's own rule 5.
- A limit: the ground images were searched at places that descend from the TESS track (through worker E's ZTF orbit), so an object found there had to lie near the track. The agreement to 0.4 px (8 arcsec) and 0.02 px/day is far tighter than a chance TNO in that window would give, but I did not put a number on it.

## Known objects

JPL sb_ident (version 1.1), observer W84, +-0.0334 deg (2 arcmin) around my position, asteroids and comets, at 2019-12-11, 2020-02-03, 2020-03-17 and 2023-01-28: 0 objects in the second pass in all eight queries (queried about 15:55 UTC; `sb_ident.json`). MPC not queried by me.

## What failed, what was not checked

- 2016-03-03 and 2015-03-08 VR: `datalab.noirlab.edu/svc/cutout` lists the two 2016 images but answered HTTP 500; the NSC catalogue query got database errors on every try (15:35 to 16:01 UTC). `astroarchive.noirlab.edu` not used.
- Magnitudes and colours. Trailing. Edge effects. Colour term (inside the error).
- The ZTF stacks of E and F: not looked at. The other peak (TNO-8): not measured.
- Chance of an unrelated object: not computed.
- Commit times are committer dates in git; I cannot see push times.
