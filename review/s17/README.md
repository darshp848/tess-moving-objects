# S17 1-3 slow object: blind measurement on DECam images (session R)

`my_positions.json` complete: sha256 `bbb6956e6cd1760a412033a81a107b49ceb2fac4cfcf36c94958c71ce7f3ba07`, written 2026-12-24T13:53:18Z, before reading anything of origin/archive-hunt, session F's S17 files or own_nbody.py.

Private. Nothing was sent or submitted. Rules: `rules.txt` (13:36:00 UTC, before any pixel). Code copied from `review/peak3/` and adapted here; `review/peak3/` was not edited.

## The five images: all PASS by my rule

| image | chip | filter | mid-exposure UTC (header OPENSHUT + EXPTIME/2) | RA (deg) | Dec (deg) | error RA*cosDec, Dec (arcsec) | centroid part | tie part | S/N | tie stars | tie rms (arcsec) | mag | width / star width | same place, other nights (forced S/N) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c4d_180902_061924 | N1 | z | 2018-09-02T06:20:04.411 | 9.679206 | +23.045808 | 0.049, 0.050 | 0.048, 0.049 | 0.009, 0.008 | 14.2 | 61 | 0.013, 0.015 | 21.31 ± 0.08 | 1.01 | 2018-10-13 z -1.4; 2014-08-11 z -0.8; 2017-10-25 z -0.1 |
| c4d_181013_032906 | N19 | r | 2018-10-13T03:30:02.631 | 8.389092 | +22.408304 | 0.058, 0.055 | 0.058, 0.053 | 0.006, 0.013 | 16.6 | 94 | 0.021, 0.027 | 21.84 ± 0.07 | 0.97 | 2018-10-15 z -1.0; 2018-09-18 z +1.6; 2017-09-15 r +1.7; 2014-08-11 z +0.5 |
| c4d_181015_015027 | S30 | z | 2018-10-15T01:52:32.551 | 8.326788 | +22.367278 | 0.078, 0.078 | 0.078, 0.077 | 0.007, 0.006 | 11.4 | 55 | 0.020, 0.013 | 21.27 ± 0.10 | 1.12 | 2018-09-18 z +0.3; 2017-09-15 r +0.2; 2014-08-11 z +0.4; 2018-10-13 r +0.1 |
| c4d_231025_031208 | S30 | i | 2023-10-25T03:12:53.897 | 26.089544 | +17.842769 | 0.099, 0.108 | 0.099, 0.107 | 0.008, 0.012 | 7.7 | 38 | 0.012, 0.014 | 21.56 ± 0.14 | 0.82 | 2018-07-25 z +0.7; 2017-11-12 r -0.5 |
| c4d_241109_023556 | N20 | i | 2024-11-09T02:36:41.876 | 28.792891 | +16.608395 | 0.033, 0.032 | 0.031, 0.031 | 0.012, 0.008 | 15.4 | 51 | 0.013, 0.023 | 21.85 ± 0.07 | 0.94 | 2019-01-02 z +0.8; 2018-10-15 z -1.5; 2014-08-12 z -0.2 |

- One peak within 2.5 arcsec in every image, 0.03 to 0.19 arcsec from the given place. S/N 7.7 to 16.6 (fixed-width Gaussian fit, amplitude over its error). Star-like in all (width 0.82 to 1.12 of the stars').
- Same place on other nights: 16 usable images, forced S/N between -1.5 and +1.7; at least 2 per place. Empty.
- Exposures: 767967 N1, 783054 N19, 783549 S30 (Legacy Surveys viewer, `ls-dr10`, with data-quality masks); 1250190 S30 and 1339336 N20 (the local chip files, no mask).
- Stars: Gaia DR3 from the ESA archive, moved to each date with proper motion and parallax; 100 to 164 matched per chip; adopted tie 6-parameter linear within 6 arcmin (38 to 94 stars).
- Magnitudes: Legacy Surveys DR10 point sources (84 to 130 stars). There is no DR10 i band at the 2023 and 2024 places, so i was made from r and z with a stellar locus fitted on the peak 3 fields (scatter 0.016 mag). Treat the two i magnitudes as rough (add about 0.05).
- Weakest image: 2023-10-25. S/N 7.7 by the fit, 5.5 in the PSF-smoothed map, seeing 1.46 arcsec, object 111 px from the chip edge, no mask available.

## The 2018-09-02 06:00 image (`c4d_180902_060017`, exposure 767957): NO DECISION, the place is in a chip gap

Place used: my own 06:20 position moved back with the motion of my own orbit (+1.21, +0.43 arcsec in 19.1 min): RA 9.679571, Dec +23.045927 at 06:00:57.43 UTC
(header OPENSHUT 06:00:17.431 + 40 s). The place given to me differs by 0.04 and 0.05 arcsec.
With the header WCS of the two neighbouring chips (`gap_0600.json`): **82 px (21.7 arcsec) beyond the edge of chip S6 and 123 px (32.5 arcsec) beyond the edge of chip S13.**
The viewer's exposure list at that place holds no chip of 767957, also not among the cut ones. I agree with the app's note (20 and 31 arcsec).
No pixels exist there, so no injections were made. This is not a miss and says nothing against the object. The same exposure covers the later 2018-10 places only by date coincidence; it is not used.

## Known objects

JPL Small-Body Identification API (`ssd-api.jpl.nasa.gov/sb_ident.api`, version 1.1), observer W84, at each of the five mid-exposure times, box of +-0.02 deg (72 arcsec) around my position,
asteroids and comets, two-pass: **0 objects in the second pass in all ten queries.** Queried 2026-12-24 13:47 to 13:53 UTC (`sb_ident.json`). I did not query the MPC.

## One orbit through my five positions alone (`s17_orbit.py`, `my_orbit.json`)

Sun and 8 planets (DE440s), my own code. Start values from a grid in distance and radial speed; 10 of 18 starts reach the same minimum, the rest fail badly.

```
chi2 2.88 for 10 numbers, 6 parameters, 4 degrees of freedom
state (barycentric ICRF, au, au/day) at JD 2458404.65 TDB: [ 2.127187262e+01  3.311072545e+00  8.609259871e+00  4.709405414e-04
  4.028888353e-03 -4.078384982e-04]
1-sigma: [2.274617250e-04 3.688382358e-05 9.622441539e-05 1.044377173e-07
 6.362945666e-08 3.853224954e-08]
barycentric elements: {'a': 33.1456, 'e': 0.3611, 'i': 38.6883, 'q': 21.1764, 'node': 218.5951, 'r': 23.1857}
c4d_180902_061924  z  dRA +0.012 (+0.24 sig)  dDec -0.036 (-0.73 sig)
c4d_181013_032906  r  dRA -0.018 (-0.30 sig)  dDec -0.012 (-0.21 sig)
c4d_181015_015027  z  dRA -0.001 (-0.02 sig)  dDec +0.112 (+1.44 sig)
c4d_231025_031208  i  dRA +0.021 (+0.21 sig)  dDec +0.015 (+0.14 sig)
c4d_241109_023556  i  dRA -0.002 (-0.06 sig)  dDec -0.001 (-0.04 sig)

leave one image out, predict it from the other four (measured minus predicted):
c4d_180902_061924  dRA +0.046 dDec -0.061 arcsec; predicted 1-sigma 0.543 0.185; combined 0.546 0.191; in sigma +0.08 -0.32; chi2(2) 1.13; fit of the 4: chi2 1.75 (2 dof)
c4d_181013_032906  dRA -0.049 dDec -0.026 arcsec; predicted 1-sigma 0.071 0.046; combined 0.092 0.072; in sigma -0.53 -0.36; chi2(2) 0.36; fit of the 4: chi2 2.52 (2 dof)
c4d_181015_015027  dRA +0.011 dDec +0.141 arcsec; predicted 1-sigma 0.059 0.040; combined 0.097 0.087; in sigma +0.11 +1.62; chi2(2) 2.62; fit of the 4: chi2 0.26 (2 dof)
c4d_231025_031208  dRA +0.787 dDec -0.323 arcsec; predicted 1-sigma 0.701 0.313; combined 0.708 0.331; in sigma +1.11 -0.98; chi2(2) 1.26; fit of the 4: chi2 1.62 (2 dof)
c4d_241109_023556  dRA -1.089 dDec +0.474 arcsec; predicted 1-sigma 0.987 0.477; combined 0.988 0.478; in sigma -1.10 +0.99; chi2(2) 1.25; fit of the 4: chi2 1.62 (2 dof)

place at 2018-09-02T06:00:57.43 UTC: orbit 9.679568 +23.045937 (1-sigma 0.047 0.036 arcsec); my 06:20 position moved by the orbit motion: 9.679571 +23.045927; motion over the 19 min: +1.21 +0.43 arcsec
given expected place 9.67956 +23.04594: minus mine -0.04 +0.05 arcsec
```

- chi-square 2.9 for 4 degrees of freedom. Barycentric a 33.15 au, e 0.361, i 38.69 deg, q 21.18 au, distance 23.19 au in October 2018.
- Leave-one-out: every image is within 1.6 combined sigma of the place predicted from the other four. The 2023 image is predicted to 0.70 x 0.31 arcsec and found 0.79, -0.32 arcsec away; the 2024 image to 0.99 x 0.48 and found -1.09, +0.47 away.
- **My own mistake, found and fixed:** my first leave-one-out run had not converged for "2024 left out" (it gave -0.03, -0.02 arcsec; MINPACK stopped early in a flat valley). The lead's `own_nbody.py` run on my positions gave -1.09, +0.47. I added Gauss-Newton steps; my code now gives the same.

## What failed, what was not checked

- `astroarchive.noirlab.edu` not used. VizieR still unavailable (no Pan-STARRS). Data Lab returned database errors for a few minutes; retried and it worked.
- Other nights: at most 4 images per place; 4 listed images had the place too near a chip edge. No i-band image of another night.
- No colour term applied (shift below 0.01 arcsec for an assumed BP-RP of 1.2 +- 0.4). No edge-distortion model. Trailing (0.39 arcsec in 250 s at 5.5 arcsec/hour) not modelled: this may matter slightly for the 250 s image of 2018-10-15, whose Dec residual is the largest (+0.11 arcsec, 1.4 sigma).
- I did not measure the SDSS, Pan-STARRS or ZTF positions in session A's file, and did not read session F's files.
- The local 2023 and 2024 chips: I cannot check from here that they equal the archive files.
