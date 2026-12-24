# Peak 3: my blind positions against the lead's

Session R, 24 December 2026. `my_positions.json` was finished and its sha256 noted (ccde905e...) at 12:46 UTC, before I opened
any of the lead's peak 3 measurements. After that I read `results/followup/peak3_astrometry_v2.json` (branch `fable-review`)
and `results/followup/peak3_final.json` (`origin/lead`, fetched 12:46 UTC). Code: `compare.py`, numbers in `compare.json`.

Signs: mine minus lead. "Combined 1-sigma" is my error and the lead's in quadrature.
**Both of us measured the same pixels, so the noise in the centroids is shared.** The sigma units below are therefore too
small as a test of the noise; they test the method (star tie, centroid estimator, time), not the detection.

### mine minus lead (final)

| image | filter | dRA*cosDec (arcsec) | dDec (arcsec) | combined 1-sigma RA, Dec | dRA (sigma) | dDec (sigma) | dt mine-lead (s) | motion in dt (arcsec) | my mag | lead mag | my S/N | lead S/N |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c4d_170316_070319 | z | +0.013 | -0.004 | 0.060, 0.057 | +0.21 | -0.08 | +1.00 | -0.0007, +0.0004 | 21.41 | 21.39 | 13.9 | 14.5 |
| c4d_170329_051349 | g | -0.007 | +0.004 | 0.157, 0.150 | -0.04 | +0.03 | +1.01 | -0.0008, +0.0003 | 23.31 | 23.28 | 6.8 | 6.0 |
| c4d_170329_051504 | r | +0.008 | +0.002 | 0.073, 0.073 | +0.11 | +0.02 | +1.01 | -0.0008, +0.0003 | 22.26 | 22.29 | 11.4 | 10.5 |
| c4d_170522_013310 | g | +0.001 | -0.021 | 0.143, 0.146 | +0.01 | -0.14 | +1.01 | -0.0005, -0.0002 | 23.07 | 23.25 | 8.8 | 7.6 |
| c4d_180214_080406 | r | -0.000 | +0.004 | 0.048, 0.050 | -0.00 | +0.07 | +0.05 | -0.0000, +0.0000 | 22.20 | 22.18 | 14.7 | 14.7 |
| c4d_180314_062626 | r | -0.010 | +0.012 | 0.119, 0.102 | -0.09 | +0.11 | -1.31 | +0.0009, -0.0006 | 22.36 | 22.39 | 11.6 | 9.8 |
| c4d_180314_062753 | g | -0.004 | -0.005 | 0.141, 0.141 | -0.03 | -0.03 | -1.31 | +0.0009, -0.0006 | 23.14 | 23.13 | 8.8 | 7.5 |
| c4d_210220_090216 | i | +0.000 | +0.006 | 0.037, 0.039 | +0.00 | +0.16 | +0.16 | -0.0001, +0.0001 | 21.77 | 21.76 | 19.1 | 20.4 |
| c4d_210601_010217 | i | -0.005 | +0.011 | 0.065, 0.073 | -0.08 | +0.15 | +0.15 | -0.0001, -0.0000 | 21.84 | 21.85 | 15.2 | 15.6 |
| c4d_210601_010557 | i | -0.004 | -0.009 | 0.091, 0.084 | -0.04 | -0.11 | +0.17 | -0.0001, -0.0000 | 21.76 | 21.75 | 14.5 | 14.8 |
| 2024-04-01 (1285454) | i | +0.008 | -0.011 | 0.055, 0.052 | +0.15 | -0.20 | +0.19 | -0.0001, +0.0001 | 21.44 | 21.47 | 17.0 | 16.3 |

mean difference: RA -0.000, Dec -0.001 arcsec; rms: RA 0.007, Dec 0.010; sum of squared sigma units: 0.2 for 22 numbers; largest |sigma| 0.21

### mine minus lead (v2)

| image | filter | dRA*cosDec (arcsec) | dDec (arcsec) | combined 1-sigma RA, Dec | dRA (sigma) | dDec (sigma) | dt mine-lead (s) | motion in dt (arcsec) | my mag | lead mag | my S/N | lead S/N |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c4d_170316_070319 | z | +0.016 | +0.010 | 0.075, 0.073 | +0.21 | +0.14 | +1.00 | -0.0007, +0.0004 | 21.41 | 21.47 | 13.9 | not given |
| c4d_170329_051349 | g | -0.016 | -0.032 | 0.159, 0.161 | -0.10 | -0.20 | +1.01 | -0.0008, +0.0003 | 23.31 | 23.25 | 6.8 | not given |
| c4d_170329_051504 | r | -0.012 | -0.003 | 0.092, 0.093 | -0.13 | -0.04 | +1.01 | -0.0008, +0.0003 | 22.26 | 22.25 | 11.4 | not given |
| c4d_170522_013310 | g | +0.002 | -0.027 | 0.182, 0.176 | +0.01 | -0.16 | +1.01 | -0.0005, -0.0002 | 23.07 | 23.24 | 8.8 | not given |
| c4d_180214_080406 | r | -0.011 | -0.041 | 0.072, 0.073 | -0.15 | -0.57 | +0.05 | -0.0000, +0.0000 | 22.20 | 22.23 | 14.7 | not given |
| c4d_180314_062626 | r | -0.061 | -0.019 | 0.129, 0.116 | -0.47 | -0.16 | -1.31 | +0.0009, -0.0006 | 22.36 | 22.4 | 11.6 | not given |
| c4d_180314_062753 | g | -0.057 | +0.016 | 0.163, 0.162 | -0.35 | +0.10 | -1.31 | +0.0009, -0.0006 | 23.14 | 23.1 | 8.8 | not given |
| c4d_210220_090216 | i | -0.025 | -0.021 | 0.066, 0.067 | -0.38 | -0.31 | +0.16 | -0.0001, +0.0001 | 21.77 | 21.78 | 19.1 | not given |
| c4d_210601_010217 | i | -0.016 | -0.022 | 0.080, 0.084 | -0.20 | -0.26 | +0.15 | -0.0001, -0.0000 | 21.84 | 21.85 | 15.2 | not given |
| c4d_210601_010557 | i | -0.013 | -0.023 | 0.112, 0.107 | -0.12 | -0.22 | +0.17 | -0.0001, -0.0000 | 21.76 | 21.76 | 14.5 | not given |
| 2024-04-01 (1285454) | i | -0.030 | -0.073 | 0.080, 0.080 | -0.38 | -0.91 | +0.33 | -0.0003, +0.0001 | 21.44 | 21.5 | 17.0 | not given |

mean difference: RA -0.020, Dec -0.021 arcsec; rms: RA 0.030, Dec 0.032; sum of squared sigma units: 2.3 for 22 numbers; largest |sigma| 0.91


## What the comparison says

- **No image disagrees by more than 2 sigma. The largest difference from the final file is 0.21 sigma** (0.013 arcsec in RA, 2017-03-16 z).
  The largest in arcsec is 0.021 (Dec, 2017-05-22 g). Mean difference from the final file: 0.000 arcsec in RA, -0.001 in Dec; rms 0.007 and 0.010.
- Against v2 the differences are larger (rms 0.03 arcsec, mean -0.02 in both axes, worst 0.07 arcsec in Dec for 2024, 0.9 sigma).
  v2 was tied to Legacy Surveys star positions; the final file and mine are tied to Gaia DR3 moved to the date. A mean shift of
  0.02 arcsec is what I would expect from that change. I did not test this cause further.
- **Times.** Mine: header OPENSHUT + EXPTIME/2. Lead (final): header DATE-OBS + EXPTIME/2. Mine minus lead: +1.0 s for the four 2017
  images, +0.05 to +0.19 s for 2018-02 and 2021 to 2024, **-1.31 s for the two 2018-03-14 images** (there OPENSHUT is 1.3 s before DATE-OBS
  and DARKTIME is shorter than EXPTIME, which is odd). The object moves at most 0.0009 arcsec in these intervals. No effect on the positions or the orbit.
  Which keyword is the true shutter opening I cannot tell from the headers; either way the question is worth 0.001 arcsec.
- **The file names are not start times for the 2017 images.** `c4d_170316_070319` started at 06:59:16 (the name is 4 min later, a
  post-exposure stamp); `c4d_170329_051349` started 05:11:11; `c4d_170329_051504` 05:13:28; `c4d_170522_013310` 01:29:57. From 2018 on the name
  is the start. Anyone who takes the time from the name of a 2017 file is late by 1.6 to 4.1 min, which is 0.1 to 0.2 arcsec. The lead's v2 note
  says v1 had this kind of error (ends for middles); v2 and final have the right times. I checked all 11.
- Magnitudes agree within 0.03 mag except 2017-05-22 g (mine 23.07, lead 23.25; 1 sigma of either). Both tied to Legacy Surveys DR10 point sources.
  The 2024 i magnitude (21.44) is 0.3 to 0.4 mag brighter than the three 2021 i values (21.76 to 21.84) in both sets. Nothing is at that
  place in three z images of other nights, so I do not think it is a blend; I did not model phase angle or rotation.
- Pixel positions: the lead's x, y are mine + 1.0 (1-based against 0-based) to 0.03 px.

## One orbit through my own 11 positions (my code: `orbit.py`, `fit_orbit.py`, result `my_orbit.json`)

Sun and 8 planets (DE440s), state at JD 2458941.25 TDB, topocentric places with light time.

```
chi2 11.56 for 22 measurements, 6 parameters, 16 degrees of freedom
chi2 of the same positions against the lead orbit as given (no fit): 28.25
state (au, au/d) at JD 2458941.25 TDB: [-3.698344897e+01 -1.223638341e+01  1.618851839e+01  7.035937826e-04
 -2.369458659e-03 -1.203136854e-03]
minus lead state: [ 7.902545330e-05  3.559494925e-05 -3.861458133e-05 -5.921741487e-08
 -1.365928175e-08  2.414643070e-08]
1-sigma: [2.045145745e-04 6.976316589e-05 9.152609112e-05 5.604238253e-08
 2.438769481e-08 2.559006238e-08]
c4d_170316_070319    z  dRA -0.020 (-0.5 sig)  dDec +0.014 (+0.4 sig)
c4d_170329_051349    g  dRA +0.161 (+1.4 sig)  dDec -0.020 (-0.2 sig)
c4d_170329_051504    r  dRA -0.069 (-1.3 sig)  dDec -0.064 (-1.2 sig)
c4d_170522_013310    g  dRA +0.135 (+1.3 sig)  dDec -0.054 (-0.6 sig)
c4d_180214_080406    r  dRA +0.007 (+0.2 sig)  dDec +0.023 (+0.6 sig)
c4d_180314_062626    r  dRA +0.084 (+1.0 sig)  dDec +0.062 (+1.0 sig)
c4d_180314_062753    g  dRA -0.029 (-0.3 sig)  dDec -0.052 (-0.5 sig)
c4d_210220_090216    i  dRA +0.011 (+0.4 sig)  dDec +0.006 (+0.2 sig)
c4d_210601_010217    i  dRA -0.015 (-0.3 sig)  dDec -0.002 (-0.0 sig)
c4d_210601_010557    i  dRA -0.037 (-0.6 sig)  dDec -0.052 (-0.9 sig)
expnum 1285454 (2024 i  dRA -0.001 (-0.0 sig)  dDec +0.003 (+0.1 sig)
rms residual: RA 0.073 Dec 0.040 arcsec
```

chi-square 11.6 for 16 degrees of freedom: the 11 positions fit one orbit with my errors. No residual is above 1.4 sigma.
The lead state as handed to me in the task, without a fit, gives 28.3 for 22 numbers on my positions, with a mean residual of about -0.04 arcsec in RA;
v2 also used two CFHT u-band stacks that I did not measure.

```
my code fitted to the LEAD final positions (their times, their errors): chi2 12.84 for 22 numbers, 16 dof
my fit of lead positions minus lead final state: [ 2.395849208e-08  8.075259572e-09 -1.079883205e-08 -1.732230028e-12
  9.430099930e-13  1.247487573e-12]
my orbit (my positions) minus lead final state : [ 8.191134313e-06  3.628005105e-06 -2.949220352e-06  2.111623086e-08
  7.869436652e-09 -1.008946364e-08]
my 1-sigma                                    : [2.045145745e-04 6.976316589e-05 9.152609112e-05 5.604238253e-08
 2.438769481e-08 2.559006238e-08]
state difference in sigma units (my cov + lead cov, treated as independent, which they are not: same pixels): chi2 0.12 for 6
lead orbit chi2 as stated in their file: {'chi2': 12.84, 'numbers': 22, 'parameters': 6}
prediction 2025-06-01T03:22:38: mine 204.16135 +20.27345 ; lead final state through my code 204.16134 +20.27345 ; diff +0.014 -0.014 arcsec
prediction 2026-12-24T12:00: mine 208.37837 +17.75974 ; lead final state through my code 208.37836 +17.75975 ; diff +0.042 -0.035 arcsec
prediction 2027-04-10T04:00: mine 207.81655 +18.86273 ; lead final state through my code 207.81654 +18.86274 ; diff +0.041 -0.030 arcsec
lead prediction listed: {'what': 'c4d_250601_032153 r 90 s', 'utc_mid': '2025-06-01T03:22:38', 'ra_deg': 204.16134, 'dec_deg': 20.27345, 'sigma_E_N_arcsec': [0.06, 0.04]}
lead prediction listed: {'what': 'c4d_250601_032758 r 90 s', 'utc_mid': '2025-06-01T03:28:43', 'ra_deg': 204.16129, 'dec_deg': 20.27343, 'sigma_E_N_arcsec': [0.06, 0.04]}
lead prediction listed: {'what': 'c4d_250716_002326 r 90 s', 'utc_mid': '2025-07-16T00:24:11', 'ra_deg': 203.90714, 'dec_deg': 19.85698, 'sigma_E_N_arcsec': [0.06, 0.04]}
lead prediction listed: {'what': 'now', 'utc_mid': '2026-12-24T12:00:00', 'ra_deg': 208.37836, 'dec_deg': 17.75975, 'sigma_E_N_arcsec': [0.12, 0.08]}
lead prediction listed: {'what': 'opposition season', 'utc_mid': '2027-04-10T04:00:00', 'ra_deg': 207.81654, 'dec_deg': 18.86274, 'sigma_E_N_arcsec': [0.12, 0.07]}
```

- My code fitted to the lead's final positions reproduces the lead's stated chi-square (12.84) and state (differences of 2e-8 au): the two
  orbit codes agree.
- My orbit minus the lead's final orbit is inside my 1-sigma in every component. Predicted places differ by 0.02 arcsec in June 2025 and 0.05 arcsec in 2027.

## The 1 June 2025 image (added by the lead after my blind file was done)

Rule written first: `rule_2025.txt`, 12:48:37 UTC, before I read any pixel. Result: `result_2025.json`, code `test_2025.py`.

- **Access.** The image is not reachable over the network from this machine: `astroarchive.noirlab.edu` gave no answer (one try, not retried),
  the Legacy Surveys viewer does not hold exposure 1392531 (HTTP 500), Data Lab's image lists end in 2019. I used the one-chip copy the lead
  committed on `origin/lead` (`results/followup/peak3_2025/..._ext18.fits.fz`, chip S19; sha256 matches the one in the lead's note, a0df5a2e...).
  I cannot check from here that it equals the archive file. It has no data-quality mask.
- Mid-exposure from its header: 2025-06-01T03:22:38.123 UTC. My predicted place: RA 204.161348, Dec +20.273448, 1-sigma 0.053 and 0.041 arcsec.
- **What is there:** one peak inside 5 arcsec, 0.25 arcsec from my place. S/N **4.8** by the measure my rule names (amplitude over its error in the
  fixed-width Gaussian fit); 6.0 in the PSF-smoothed map; about 5.2 from the scatter of 80 injected copies. Measured RA 204.161431, Dec +20.273457,
  error 0.099, 0.115 arcsec (31 Gaia stars, tie rms 0.015, 0.023). r = 22.20 +- 0.23. FWHM 0.88 arcsec. 67 px from the chip edge.
- **Offset from my predicted place:** +0.279 arcsec in RA*cosDec (+2.5 sigma), +0.030 in Dec (+0.2 sigma); total 0.28 arcsec;
  chi-square 6.3 for 2 (chance about 0.04). From the lead's note place: +0.21, -0.06. From the place in `peak3_final.json`: +0.31, +0.02.
- **Same sky place on other nights:** empty in the three images I could use, all z band: 2019-02-05 z 188 s forced S/N -0.3, 2017-05-05 z 119 s forced S/N +0.3, 2015-04-08 z 93 s forced S/N +0.6.
  A fourth (2023 r, exposure 1196534) has the place too near a chip edge. No r or i image of another night was checked. 13 exposures are listed there.
- **By my rule: NO DECISION.** Conditions 2, 3 and 4 are met (2.5 sigma and 0.28 arcsec, inside the 3 sigma and 0.30 arcsec limits; r in range; other nights empty).
  Condition 1 is missed: S/N 4.8, limit 5. It is not a fail either (a peak above 4 is there). I did not change the rule after seeing the result.
  The lead's own rule (S/N at least 5 within 0.5 arcsec of the note's place, r 21.9 to 22.7, other nights empty) would turn on how S/N is defined: 4.8 by my fit, 6.0 in the smoothed map.
- After the fact, not part of the rule: in a 400 x 1200 px strip of this chip there are 37 peaks at 6 or more in the smoothed map, stars and galaxies included,
  so the chance of one within 0.28 arcsec of a given place is about 0.0003. The image has about 1.3 mag less zero point per second than the 2017 r image (header MAGZERO), so it is shallow.
- In plain words: a faint source of the right brightness sits 0.28 arcsec east of where the orbit puts it. That supports the orbit, weakly. It is below my own S/N line and 2.5 sigma off in RA.
  If the lead's independent measurement finds the same eastward offset, the orbit's RA error for 2025 may be underestimated.

## Not checked

- No colour-term correction was applied; the measured colour slopes shift the place by less than 0.015 arcsec (in my error).
- No check of DECam edge distortion beyond comparing four tie models (they agree to 0.03 arcsec). Images with the object 62 to 124 px from an edge: 2018-03-14 (both), 2021-06-01 S3, 2024-04-01, 2025-06-01.
- Trailing (at most 0.16 arcsec in 195 s) was not modelled.
- The two CFHT stacks in the lead's v2 file were not measured by me.
- I did not check the object against lists of known objects.
- The lead's `peak3_final.json` carries observer names copied from the public headers. Not an error; the owner may want to know they are in the repository.
