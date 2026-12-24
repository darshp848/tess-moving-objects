# S17 object: my blind positions against session A's

Session R, 24 December 2026. My file was frozen at 13:53:18 UTC (sha256 in `README.md`). Only then, at 14:05 UTC, I fetched `origin/archive-hunt`
(commit 817f59b) and read `results/archive/s17_positions.json`, `s17_orbit8.json`, `s17_orbit_nights_only.json`, `tools/archive/meas.py`, and
`results/followup/code/own_nbody.py` on `origin/lead` (commit a85839c). Code: `compare.py`, numbers in `compare.json`.

Mine minus A. Both measured the same pixels, so the centroid noise is shared and the sigma units are small for that reason: this tests the method, not the detection.

| image | filter | dRA*cosDec (arcsec) | dDec (arcsec) | combined 1-sigma | dRA (sigma) | dDec (sigma) | dt mine-A (s) | motion in dt (arcsec) | my S/N / A | my mag / A | my sigma RA, Dec / A |
|---|---|---|---|---|---|---|---|---|---|---|---|
| c4d_180902_061924 | z | +0.011 | +0.002 | 0.065, 0.069 | +0.17 | +0.02 | -0.09 | +0.0001, +0.0000 | 14.2 / 16.6 | 21.31 / 21.39 | 0.049, 0.050 / 0.043, 0.048 |
| c4d_181013_032906 | r | +0.004 | -0.016 | 0.073, 0.078 | +0.05 | -0.20 | -0.36 | +0.0005, +0.0003 | 16.6 / 20.5 | 21.84 / 21.94 | 0.058, 0.055 / 0.045, 0.055 |
| c4d_181015_015027 | z | -0.025 | -0.003 | 0.116, 0.109 | -0.22 | -0.03 | -0.13 | +0.0002, +0.0001 | 11.4 / 10.1 | 21.27 / 21.41 | 0.078, 0.078 / 0.086, 0.076 |
| c4d_231025_031208 | i | +0.010 | +0.033 | 0.140, 0.137 | +0.07 | +0.24 | +0.03 | -0.0000, -0.0000 | 7.7 / 12.9 | 21.56 / 21.73 | 0.099, 0.108 / 0.099, 0.085 |
| c4d_241109_023556 | i | +0.003 | +0.005 | 0.045, 0.052 | +0.07 | +0.09 | +0.03 | -0.0000, -0.0000 | 15.4 / 17.4 | 21.85 / 22.04 | 0.033, 0.032 / 0.031, 0.041 |

rms difference: RA 0.013, Dec 0.017 arcsec; largest 0.033 arcsec; largest in sigma 0.24

- **No image differs by more than 0.24 sigma or 0.033 arcsec.**
- **Times** agree to 0.4 s (largest: A is 0.36 s later for 2018-10-13). That moves the object by 0.0005 arcsec. No effect.
- **S/N:** different measures (A: flux over the scatter of injected copies with an empirical PSF; mine: Gaussian fit amplitude over its error). They agree within 25 % except **2023-10-25: A 12.9, mine 7.7** (5.5 in my smoothed map).
  A's own centroid error for that image (0.098 arcsec at 1.46 arcsec seeing) fits an S/N near 8 to 10 better than 12.9. I did not find an error in A's code; I would quote "about 8" for that image.
- **Magnitudes: A is fainter than mine by 0.08 to 0.19 mag in every image** (z 0.08 and 0.14, r 0.10, i 0.17 and 0.19). A ties to 3 to 15 Pan-STARRS stars with scatter 0.04 to 0.12 mag (`s17_positions.json` lines 771, 892, 930, 1162, 1202; 3 stars for 2024);
  I tie to 84 to 130 Legacy Surveys DR10 stars with scatter 0.013 to 0.024 (i from r and z). Part may be the Pan-STARRS against DECam system. Not resolved. In `tools/archive/meas.py` line 66 the star cut is only "brighter limit 15 mag"; stars of 15 to 16.5 mag can be saturated in these exposures. I did not test whether that is the cause.
- A's `tie_err` values (0.001 to 0.003 arcsec) are formal errors of the fit only; my tie models differ among themselves by 0.01 to 0.02 arcsec. A adds a 0.01 arcsec floor in `sig` (`meas.py` line 86), so the totals are fine.

## Orbits side by side

```
my orbit (5 DECam positions): state at JD 2458404.65 TDB [ 2.12718726e+01  3.31107255e+00  8.60925987e+00  4.70940542e-04
  4.02888835e-03 -4.07838498e-04]
   1-sigma [2.27453233e-04 3.68826623e-05 9.62206731e-05 1.04250936e-07
 6.35950916e-08 3.84814612e-08]
   elements {'a': 33.1456, 'e': 0.3611, 'i': 38.6883, 'q': 21.1764, 'node': 218.5951, 'r': 23.1857}

A s17_orbit8.json (epoch 2458777.0638, chi2 51.0 for n=54; ZTF arc 2019 (worker B, as prior) + sdss-run8116-camcol3-fie)
   moved to my epoch with my code: [ 2.12716553e+01  3.31103774e+00  8.60917021e+00  4.70895722e-04
  4.02882267e-03 -4.07845822e-04]
   mine minus A: [2.17320273e-04 3.48056185e-05 8.96561485e-05 4.48194001e-08
 6.56817744e-08 7.32395588e-09]  chi2 against my covariance alone: 1.7 for 6
   my positions minus A orbit (arcsec): -0.031,-0.064 +0.008,-0.021 +0.027,+0.104 +0.064,-0.024 +0.001,-0.009  chi2 4.7 for 10 numbers (no fit)
   2018-09-02T06:00:57.431: mine 9.67957 +23.04594, A 9.67958 +23.04594, mine minus A -0.04 -0.03 arcsec
   2026-12-24T12:00:00: mine 33.72552 +14.05818, A 33.72555 +14.05815, mine minus A -0.12 +0.09 arcsec
   2027-10-15T04:00:00: mine 38.35148 +14.05356, A 38.35160 +14.05354, mine minus A -0.40 +0.08 arcsec

A s17_orbit_nights_only.json (epoch 2458777.0638, chi2 26.9 for n=36; single nights only, no ZTF)
   moved to my epoch with my code: [ 2.12716627e+01  3.31103969e+00  8.60917219e+00  4.70896840e-04
  4.02882427e-03 -4.07845869e-04]
   mine minus A: [2.09918886e-04 3.28584089e-05 8.76784011e-05 4.37020716e-08
 6.40874941e-08 7.37102934e-09]  chi2 against my covariance alone: 1.5 for 6
   my positions minus A orbit (arcsec): -0.036,-0.054 -0.000,-0.011 +0.019,+0.114 +0.063,-0.012 +0.002,+0.002  chi2 4.4 for 10 numbers (no fit)
   2018-09-02T06:00:57.431: mine 9.67957 +23.04594, A 9.67958 +23.04594, mine minus A -0.05 -0.02 arcsec
   2026-12-24T12:00:00: mine 33.72552 +14.05818, A 33.72555 +14.05815, mine minus A -0.12 +0.10 arcsec
   2027-10-15T04:00:00: mine 38.35148 +14.05356, A 38.35159 +14.05353, mine minus A -0.38 +0.09 arcsec
```

- A's orbit (54 numbers, with SDSS 2009, Pan-STARRS 2010 to 2013, ZTF) moved to my epoch with my code lies inside my 1-sigma in every component (chi-square 1.7 for 6 against my covariance).
- My five positions against A's orbit, with no fit: chi-square 4.7 for 10 numbers. So my DECam positions agree with an orbit that also rests on 15 years of other data.
- Predicted places: the two orbits differ by 0.04 arcsec at the 06:00 image, 0.15 arcsec today, 0.4 arcsec in October 2027 (mine, from 5 points, is the weaker one).

## The lead's `own_nbody.py` (Sun, Jupiter to Neptune, RK4, Horizons observer)

Run by me unchanged, once on A's five DECam positions and once on mine (it needs `ssd.jpl.nasa.gov`, which answered).

On A's positions:
```
DECam only: 5 positions, chi2 3.2 for 4 free; largest residual 0.111 arcsec; 4 s
    c4d_180902_061924 +0.012 -0.041  sigma 0.043 0.048
    c4d_181013_032906 -0.020 -0.002  sigma 0.045 0.055
    c4d_181015_015027 +0.024 +0.108  sigma 0.086 0.076
    c4d_231025_031208 +0.013 -0.009  sigma 0.099 0.085
    c4d_241109_023556 -0.001 +0.001  sigma 0.031 0.041
barycentric a 33.146 e 0.3611 i 38.688 q 21.18 r 23.19 au
   without 180902: chi2 1.5 for 2; that image is +0.18 -0.03 arcsec off, prediction error 0.47 0.16
   without 181013: chi2 2.3 for 2; that image is -0.08 -0.02 arcsec off, prediction error 0.08 0.05
   without 181015: chi2 0.5 for 2; that image is +0.04 +0.14 arcsec off, prediction error 0.05 0.04
   without 231025: chi2 1.5 for 2; that image is +0.88 -0.40 arcsec off, prediction error 0.68 0.30
   without 241109: chi2 1.5 for 2; that image is -1.23 +0.58 arcsec off, prediction error 0.96 0.46
2018-09-02 06:00:57 place 9.679564 +23.045938 error 0.042 0.035 arcsec
2019-08-21: orbit from the ZTF stacks alone minus DECam-only orbit -0.01 +0.39 arcsec (DECam-only error 0.11 0.04)
2019-10-20: orbit from the ZTF stacks alone minus DECam-only orbit +0.10 +0.53 arcsec (DECam-only error 0.12 0.04)
2019-12-19: orbit from the ZTF stacks alone minus DECam-only orbit -1.58 +1.47 arcsec (DECam-only error 0.15 0.06)
seconds 9
```
On my positions:
```
DECam only: 5 positions, chi2 2.9 for 4 free; largest residual 0.112 arcsec; 4 s
    c4d_180902_061924 +0.012 -0.036  sigma 0.049 0.050
    c4d_181013_032906 -0.018 -0.012  sigma 0.058 0.055
    c4d_181015_015027 -0.001 +0.112  sigma 0.078 0.078
    c4d_231025_031208 +0.021 +0.015  sigma 0.099 0.108
    c4d_241109_023556 -0.002 -0.001  sigma 0.033 0.032
barycentric a 33.146 e 0.3611 i 38.688 q 21.18 r 23.19 au
   without 180902: chi2 1.7 for 2; that image is +0.05 -0.06 arcsec off, prediction error 0.54 0.18
   without 181013: chi2 2.5 for 2; that image is -0.05 -0.03 arcsec off, prediction error 0.07 0.05
   without 181015: chi2 0.3 for 2; that image is +0.01 +0.14 arcsec off, prediction error 0.06 0.04
   without 231025: chi2 1.6 for 2; that image is +0.79 -0.32 arcsec off, prediction error 0.70 0.31
   without 241109: chi2 1.6 for 2; that image is -1.09 +0.47 arcsec off, prediction error 0.99 0.48
2018-09-02 06:00:57 place 9.679568 +23.045937 error 0.047 0.036 arcsec
2019-08-21: orbit from the ZTF stacks alone minus DECam-only orbit -0.02 +0.39 arcsec (DECam-only error 0.12 0.04)
2019-10-20: orbit from the ZTF stacks alone minus DECam-only orbit +0.11 +0.53 arcsec (DECam-only error 0.12 0.04)
2019-12-19: orbit from the ZTF stacks alone minus DECam-only orbit -1.57 +1.48 arcsec (DECam-only error 0.16 0.07)
seconds 8
```

- Same orbit as my code to the printed digits (a 33.146, e 0.3611, i 38.688, q 21.18, r 23.19), same residuals to 0.001 arcsec, same leave-one-out numbers to 0.01 arcsec, same 06:00 place (9.679568 +23.045937 +- 0.047, 0.036). Two separate n-body codes and two separate sets of positions agree.
- No mistake found in it. Limits to know: line 30 puts every row at W84, and line 28 adds a fixed 69.184 s for TDB, so it is right only for a file of DECam rows from 2017 on (as used). Line 11 adds the inner planets' mass to the Sun at the Sun's place; against my 8-planet code the effect is below 0.01 arcsec here.

## Mistakes

- **Mine:** first leave-one-out run not converged for "2024 left out" (`review/s17/s17_orbit.py`, function `fit`; fixed, see README).
- **Session A:** none found in the five DECam positions or times. To look at: the 2023 S/N (`results/archive/s17_positions.json` line 1142) and the magnitudes (lines 752, 873, 911, 1143, 1183), 0.1 to 0.2 mag fainter than mine.
- **06:00 image:** A's first search "found nothing and gave no reason". The reason is the chip gap; that should be written next to the result.
