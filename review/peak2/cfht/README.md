# Peak 2 on CFHT MegaPrime images, 2008 and 2009: single-image positions (session R, measurer)

24 December 2026. Private. Nothing was sent or submitted; public CADC data, no login. Rules: `rules.txt`, 16:06:42 UTC, before any CFHT pixel or header was fetched.
`my_positions.json` sha256 `64285df2fe58814b...`. I did not read `../cfht.py`, `../cfht_tri.py` or any CFHT pixel result of the other reviewer.

## Verdict per night, by the rule

| night (UT) | images holding the place | result |
|---|---|---|
| 2008-10-24 | 6 g | **No decision.** The predicted place is 185 to 260 px (34 to 48 arcsec) outside chip ccd27 in the two exposures where the header put it near the chip; off every chip in the other four |
| **2008-10-26** | 3 i (ccd27) | **Pass**, with a caveat: the object passes 2.9, 2.3 and 1.6 arcsec from a star 7 to 9 times as bright. Exposure 1 is a clean single source (S/N 22). Exposures 2 and 3 are two-source fits (S/N 17 and 26). Offsets from the prediction stay within 0.1 arcsec while a fixed star drifts 1.2 arcsec |
| 2009-09-20 | 2 g (ccd01) | **No decision by the letter; supports.** The object is 1.2 and 1.4 arcsec from a star of about the same brightness. My peak search saw only the star. A two-source fit, started at the offset seen on the other nights, gives the object at S/N 28 and 15 at that offset. Because the start value came from the other nights, I do not count this night as an independent pass |
| **2009-09-21** | 3 g + 3 i (ccd01) | **Pass.** One clean star-like source in each of six exposures, S/N 28 to 34, at the same offset from the prediction to 0.04 arcsec over two hours, in which the object moves 7.3 arcsec |
| **2009-09-22** | 1 g + 1 i (ccd18) | **Pass.** S/N 12.3 and 9.2, 64 minutes apart (4.5 arcsec of motion), same offset to 0.07 arcsec |
| 2008-11-02, 2009-09-17, 2009-09-24 | 9 | place on no chip |

**Three nights pass (2008-10-26, 2009-09-21, 2009-09-22): single-image positions of our own on three nights, 11 years before the ZTF arc. A fourth night supports.**
The object lies +0.75 arcsec east, +0.11 north of my prediction in every 2009 exposure, and +0.9, +0.22 in 2008: 0.7 to 1.0 formal sigma along the track, 0.19 arcsec across it.

## Prediction (`p2orbit.py`, `predictions.json`)

Own n-body code (Sun + 8 planets, DE440s), seen from CFHT. Orbit used: the other reviewer's frozen ZTF orbit `../orbit_fit2_full.json` (731 images to 2023-04-28) with its covariance as a prior, combined with the seven unlinked MPC positions (`../itf_from_methods.json`, 0.3 arcsec each).
Formal error at the CFHT dates: 1.0 x 0.2 arcsec (2008), 0.8 x 0.1 (2009). The ZTF orbit alone: 2.2 x 0.3; it lies -1.4, -0.8 arcsec from the combined one, and `../orbit_ztf_all.json` +1.3, +0.8. Search region: 7.5 arcsec along the track, 3 across.
Predicted motion: -4.3, -2.4 arcsec/h (2008-10-26); -4.2, +0.1 to 0.0 (2009-09-20 to 22).

## Positions

Times: header MJD-OBS (start, UTC) + EXPTIME/2 (450 s exposures). Frame: Gaia DR3 moved to the date (ESA archive). Tie: quadratic fit of pixels to Gaia within 5 arcmin of the object, 89 to 166 stars, rms 0.01 to 0.02 arcsec; three other tie models agree to 0.06 arcsec (in the error).
Centroid: fixed-width Gaussian (stars' width); error = larger of fit error and scatter of 60 injected copies. The object trails 0.6 arcsec in 450 s; the centroid of the trail is the mid-exposure place.

| image | chip | filter | mid UTC | RA | Dec | error RA*cosDec, Dec (arcsec) | S/N | tie stars | tie rms | offset from prediction E, N | method |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1038341p | ccd27 | i | 2008-10-26T06:45:14.290 | 14.090442 | +41.839893 | 0.043, 0.034 | 22.4 | 89 | 0.010, 0.012 | +0.98, +0.26 | one source |
| 1038342p | ccd27 | i | 2008-10-26T06:53:36.375 | 14.090172 | +41.839789 | 0.059, 0.059 | 17.4 | 96 | 0.010, 0.011 | +0.86, +0.22 | two-source fit |
| 1038343p | ccd27 | i | 2008-10-26T07:01:54.346 | 14.089968 | +41.839690 | 0.054, 0.054 | 25.8 | 91 | 0.014, 0.010 | +0.90, +0.19 | two-source fit |
| 1118978p | ccd01 | g | 2009-09-20T09:54:15.903 | 19.029161 | +43.370680 | 0.102, 0.102 | 28.1 | 140 | 0.015, 0.013 | +0.68, +0.12 | two-source fit |
| 1118979p | ccd01 | g | 2009-09-20T10:02:34.123 | 19.028982 | +43.370684 | 0.107, 0.108 | 14.6 | 156 | 0.013, 0.014 | +0.79, +0.12 | two-source fit |
| 1119092p | ccd01 | g | 2009-09-21T08:25:16.181 | 18.993984 | +43.371038 | 0.036, 0.042 | 31.0 | 145 | 0.025, 0.010 | +0.73, +0.13 | one source |
| 1119093p | ccd01 | g | 2009-09-21T08:33:34.361 | 18.993750 | +43.371034 | 0.034, 0.040 | 33.7 | 142 | 0.024, 0.010 | +0.69, +0.10 | one source |
| 1119094p | ccd01 | g | 2009-09-21T08:41:53.905 | 18.993557 | +43.371036 | 0.037, 0.041 | 30.2 | 150 | 0.023, 0.011 | +0.77, +0.10 | one source |
| 1119102p | ccd01 | i | 2009-09-21T10:08:36.643 | 18.991235 | +43.371062 | 0.034, 0.042 | 29.8 | 104 | 0.010, 0.014 | +0.74, +0.11 | one source |
| 1119103p | ccd01 | i | 2009-09-21T10:16:55.481 | 18.991016 | +43.371063 | 0.035, 0.044 | 27.8 | 108 | 0.010, 0.014 | +0.75, +0.11 | one source |
| 1119104p | ccd01 | i | 2009-09-21T10:25:13.752 | 18.990793 | +43.371062 | 0.033, 0.043 | 30.2 | 108 | 0.010, 0.014 | +0.75, +0.10 | one source |
| 1119414p | ccd18 | g | 2009-09-22T09:56:56.553 | 18.953629 | +43.370973 | 0.051, 0.030 | 12.3 | 166 | 0.015, 0.011 | +0.77, +0.09 | one source |
| 1119451p | ccd18 | i | 2009-09-22T11:01:00.219 | 18.951896 | +43.370982 | 0.055, 0.036 | 9.2 | 158 | 0.007, 0.007 | +0.76, +0.16 | one source |

For the two-source fits 0.05 arcsec (2008) or 0.10 arcsec (2009-09-20) was added to the error.
Magnitudes (single-source images only, Elixir header zero point with a Gaussian flux, rough and probably 0.1 to 0.3 mag too faint): g 23.4 to 23.7, i 22.9 to 23.0. The object was 24.5 to 24.7 au from the observer then, against about 20 au in the ZTF years, which accounts for about 0.6 to 0.8 mag.
I expected S/N 15 to 20; measured 9 to 34.

## Checks

- **Moves as predicted.** A fixed star drifts 0.6 arcsec per exposure step against the prediction; the two stars near the object do exactly that (2008: -1.72,-1.17 to -1.12,-0.84 to -0.52,-0.51; 2009-09-20: +1.06,+1.24 to +1.64,+1.24). The object does not.
- **Same place empty at other times.** Forced photometry at each detection's sky place in exposures at least half an hour away or on other nights: 60 values, between -2.1 and +2.2.
  Inside one triplet, 12 to 17 minutes apart, the object has moved only 0.6 to 1.2 arcsec, so its own wing is still there: [('1038343p', '1038341', 0.0), ('1119092p', '1119094', 3.0), ('1119094p', '1119092', 5.5), ('1119102p', '1119104', 0.8), ('1119104p', '1119102', 1.3)]. My 15-minute limit in the rule was too short for that; I say so rather than change the rule.
- **No Gaia DR3 source within 1.5 arcsec** of any detection. **Fixed catalogues: not checked.** Legacy Surveys DR9 at Data Lab returned no sources at all for these fields (no coverage or no answer); VizieR (Pan-STARRS) was unavailable all day.
- Picture: `stamps.png` (blue cross: prediction; red circles: sources of S/N 5 or more in the search region, with S/N).

## One orbit (`finish.py`, `my_orbit.json`)

```
A: ZTF prior + 7 MPC + 13 CFHT: chi2 prior 2.60 (6) + positions 13.85 (40 numbers); total 16.46 for 40 dof, p 1.000
   MPC G37    dRA +0.042 (+0.14 sig) dDec -0.109 (-0.36 sig)
   MPC G37    dRA +0.061 (+0.20 sig) dDec -0.076 (-0.25 sig)
   MPC G37    dRA +0.060 (+0.20 sig) dDec -0.092 (-0.31 sig)
   MPC V00    dRA -0.303 (-1.01 sig) dDec -0.180 (-0.60 sig)
   MPC V00    dRA -0.016 (-0.05 sig) dDec -0.024 (-0.08 sig)
   MPC V00    dRA -0.253 (-0.84 sig) dDec -0.017 (-0.06 sig)
   MPC V00    dRA -0.101 (-0.34 sig) dDec -0.070 (-0.23 sig)
   1038341p   dRA +0.059 (+1.36 sig) dDec +0.032 (+0.93 sig)
   1038342p   dRA -0.063 (-1.06 sig) dDec -0.011 (-0.19 sig)
   1038343p   dRA -0.015 (-0.28 sig) dDec -0.041 (-0.76 sig)
   1118978p   dRA -0.061 (-0.60 sig) dDec +0.005 (+0.05 sig)
   1118979p   dRA +0.045 (+0.42 sig) dDec +0.005 (+0.05 sig)
   1119092p   dRA -0.016 (-0.44 sig) dDec +0.012 (+0.30 sig)
   1119093p   dRA -0.050 (-1.49 sig) dDec -0.015 (-0.37 sig)
   1119094p   dRA +0.023 (+0.63 sig) dDec -0.016 (-0.40 sig)
   1119102p   dRA +0.001 (+0.03 sig) dDec -0.005 (-0.12 sig)
   1119103p   dRA +0.011 (+0.32 sig) dDec -0.007 (-0.17 sig)
   1119104p   dRA +0.009 (+0.27 sig) dDec -0.017 (-0.40 sig)
   1119414p   dRA +0.027 (+0.53 sig) dDec -0.023 (-0.76 sig)
   1119451p   dRA +0.017 (+0.31 sig) dDec +0.045 (+1.25 sig)

B: 7 MPC + 13 CFHT, no ZTF: chi2 12.15 for 34 dof, p 1.000
   MPC G37    dRA +0.025 (+0.08 sig) dDec -0.041 (-0.14 sig)
   MPC G37    dRA +0.044 (+0.15 sig) dDec -0.008 (-0.03 sig)
   MPC G37    dRA +0.043 (+0.14 sig) dDec -0.024 (-0.08 sig)
   MPC V00    dRA -0.170 (-0.57 sig) dDec -0.100 (-0.33 sig)
   MPC V00    dRA +0.117 (+0.39 sig) dDec +0.056 (+0.19 sig)
   MPC V00    dRA -0.121 (-0.40 sig) dDec +0.063 (+0.21 sig)
   MPC V00    dRA +0.031 (+0.10 sig) dDec +0.010 (+0.03 sig)
   1038341p   dRA +0.056 (+1.29 sig) dDec +0.018 (+0.51 sig)
   1038342p   dRA -0.066 (-1.11 sig) dDec -0.026 (-0.44 sig)
   1038343p   dRA -0.018 (-0.33 sig) dDec -0.056 (-1.03 sig)
   1118978p   dRA -0.062 (-0.61 sig) dDec +0.010 (+0.10 sig)
   1118979p   dRA +0.044 (+0.41 sig) dDec +0.010 (+0.10 sig)
   1119092p   dRA -0.016 (-0.44 sig) dDec +0.018 (+0.42 sig)
   1119093p   dRA -0.050 (-1.49 sig) dDec -0.009 (-0.24 sig)
   1119094p   dRA +0.023 (+0.64 sig) dDec -0.011 (-0.27 sig)
   1119102p   dRA +0.001 (+0.04 sig) dDec +0.000 (+0.01 sig)
   1119103p   dRA +0.011 (+0.33 sig) dDec -0.002 (-0.05 sig)
   1119104p   dRA +0.009 (+0.28 sig) dDec -0.012 (-0.28 sig)
   1119414p   dRA +0.029 (+0.57 sig) dDec -0.017 (-0.58 sig)
   1119451p   dRA +0.019 (+0.35 sig) dDec +0.050 (+1.40 sig)
B minus the frozen ZTF orbit, in the two covariances: chi2 4.31 for 6 (p 0.635)

elements (barycentric, ecliptic J2000, epoch JD 2458828.51 TDB) and formal 1-sigma:
   ZTF frozen (prior)     a 27.67428 +- 0.00108 e 0.35877 +- 0.00003 i 31.47304 +- 0.00007 q 17.74559 +- 0.00035 node 300.24495 +- 0.00016 r 20.58051 +- 0.00012
   ZTF + MPC              a 27.67452 +- 0.00099 e 0.35878 +- 0.00002 i 31.47306 +- 0.00004 q 17.74534 +- 0.00020 node 300.24490 +- 0.00009 r 20.58051 +- 0.00012
   A: ZTF + MPC + CFHT    a 27.67572 +- 0.00037 e 0.35881 +- 0.00001 i 31.47302 +- 0.00000 q 17.74552 +- 0.00010 node 300.24499 +- 0.00003 r 20.58065 +- 0.00004
   B: MPC + CFHT only     a 27.67322 +- 0.00329 e 0.35878 +- 0.00003 i 31.47301 +- 0.00002 q 17.74454 +- 0.00127 node 300.24492 +- 0.00006 r 20.58030 +- 0.00046

predicted place error (formal 1-sigma, long and short axis, arcsec) seen from CFHT:
   2008-10-26: ZTF 2.19 x 0.27;  ZTF+MPC 0.95 x 0.16;  A 0.03 x 0.01;  B 0.03 x 0.02
   2009-09-21: ZTF 1.85 x 0.25;  ZTF+MPC 0.80 x 0.15;  A 0.01 x 0.01;  B 0.01 x 0.01
   2019-11-01: ZTF 0.06 x 0.05;  ZTF+MPC 0.05 x 0.05;  A 0.05 x 0.04;  B 1.49 x 0.07
   2026-12-24: ZTF 1.18 x 0.22;  ZTF+MPC 0.19 x 0.11;  A 0.16 x 0.06;  B 0.97 x 0.12
   2027-12-01: ZTF 1.64 x 0.25;  ZTF+MPC 0.32 x 0.13;  A 0.23 x 0.06;  B 2.18 x 0.12
   2030-12-01: ZTF 3.37 x 0.34;  ZTF+MPC 0.87 x 0.18;  A 0.52 x 0.06;  B 6.76 x 0.12
   2036-12-01: ZTF 7.44 x 0.41;  ZTF+MPC 2.78 x 0.22;  A 1.50 x 0.05;  B 20.11 x 0.10
```

- **A (ZTF prior + 7 MPC + 13 CFHT):** chi-square 2.6 (prior, 6) + 13.9 (40 numbers). One orbit fits everything. The low value says the assumed errors are generous (0.3 arcsec for the MPC positions; the added blend errors).
- **B (13 CFHT + 7 MPC, no ZTF at all):** chi-square 12.2 for 34. It agrees with the frozen ZTF orbit (chi-square 4.3 for 6), and predicts the ZTF years to 1.5 arcsec. So single-image positions alone, 2008 to 2026, give the same orbit as the ZTF stacks.
- **Tightening:** the formal place error for December 2027 goes from 1.6 arcsec (ZTF alone) and 0.32 (ZTF + MPC) to 0.23; for 2036 from 7.4 and 2.8 to 1.5. The error of a goes from 0.0010 to 0.0004 au. For 2008-09 the place is now known to 0.03 arcsec, from 2.2.
- Elements (barycentric, epoch JD 2458828.51): a 27.6757, e 0.35881, i 31.4730, q 17.7455, node 300.2450. (The other files quote heliocentric values, a 27.56.)

## Mistakes, with file and line

1. **Mine, fixed.** My first star matching used one offset for the whole chip; the header WCS of these files is off by 100 to 140 px (19 to 26 arcsec) and also in scale and rotation, so only 26 to 110 stars matched and three ties were poor (rms 0.2 arcsec, one object place 5 arcsec off). Found from the tie rms, fixed by seeding matches band by band (`cfht_measure.py`, function `run`); all exposures were then rerun with the same code. This is the same trap that voided the other reviewer's attempt.
2. **Mine.** My peak search merged the object with a star 1.2 arcsec away on 2009-09-20; found on the picture, handled by a two-source fit (`cfht_forced.py`, function `two`).
3. `review/peak2/orbit_fit2_full.json` line 195 (written by `review/peak2/fit_early.py` line 68): the note says "fit to ZTF images before 2021-04-01 only", but this is the fit to 731 images up to 2023-04-28 (`last_image_jd` 2460063.66). The note text is copied from the early fit.
4. `review/peak2/orbit_ztf_all.json`: its note says it equals `orbit_theirs.json` (methods session); it is not an own fit. Fine as long as nobody reads the name as "all ZTF images, own fit".
5. Task list of nights: "2009-09-19 (2 g), 2009-09-20 (3 g + 3 i)" are Hawaii evening dates; the UT dates of the exposures are 2009-09-20 and 2009-09-21. A further pair on 2009-09-22 UT (1119414 g, 1119451 i, chip ccd18) also holds the object and was not in the list.

## Not checked

- Fixed-source catalogues (see above). Chips next to the gap on 2008-10-24 beyond the header test plus my tie of ccd27.
- Trailing was not modelled (0.6 arcsec, symmetric). Colour terms and differential refraction: not applied (airmass 1.1 to 1.3).
- Magnitudes are rough. The observatory coordinates for G37 and V00 are from geodetic values I typed in, not from the MPC table; an error there would be far below 0.3 arcsec.
- MPC positions were given 0.3 arcsec each without knowing the observers' own errors.
- The ZTF covariance was taken as given from the other reviewer's file.
- I did not query JPL or the MPC for known objects at the CFHT dates.
