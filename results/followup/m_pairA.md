# Pair A: ground images

Written 24 December 2026 by a helper of worker M (session of branch `survey-m`). Rules, with the time of each entry: `m_pairA_rules.txt`. Code: `code/m_pairA/`. Orbit and places: `m_pairA_orbit.json`. Picture: `m_pairA.png`.

**Status: linked candidate in three TESS sectors, now confirmed from the ground.** 14 public DECam images on 11 nights, July 2014 to July 2023, pass the rule that was pushed before any pixel was opened. They fit one orbit with the three TESS tracks. No catalogued object was found that matches. Searched on 24 December 2026; the lists are named below. An empty search does not show that nobody else has it.

## The source
S1 1-1 fast (1338.5, 470.8) z 9.0, S28 1-2 fast (126.7, 1046.1) z 8.1, S69 1-4 fast (1066.2, 1675.2) z 8.8.

## Order of events (UTC)
| Time | What |
|---|---|
| 17:15:27 | Rules pushed (commit 6b30211): exposures, places and 95% regions from TESS alone, depth, pass rule. Only exposure lists had been opened |
| 17:16 to 17:18 | 15 September 2018, r and i: one source passes in each, 2.5 arcsec from the middle of a region of 12.6 x 36.8 arcsec (half axes) |
| 17:18:45 | Places for the next nights pushed (8d8cb12), then 8 and 9 November 2018 opened |
| 17:22:53 | Places pushed again (0f9e042), then October 2018 and October 2017 opened |
| 17:33:25 | Places pushed again (4d9a9c4), then 2016, 2015, 2020, September 2017 and 2014 opened |
| 17:41:27 | Places pushed again (7126f40), then 2021, 2022 and 2023 opened |

Each night after the first was predicted before it was opened. The regions had half axes of 1 to 10 arcsec.

## Checks of the method
- The predictor uses the Sun and eight planets (DE440s) and the place of the observatory. It agrees with JPL Horizons to better than 0.01 arcsec for three known Centaurs seen from DECam at eight dates of 2013 to 2025.
- The TESS cloud returns the three TESS tracks within 2.6 arcsec per axis.
- Control in the r image of 15 September 2018: asteroids 463651, 770459 and 2022 LS9 were found 0.13, 0.08 and 0.07 arcsec from the JPL place (S/N 61, 28 and 31). Before the correction of the times (see below) it was 0.25 to 0.28 arcsec. For 2024 SM51 (V 22.4) the nearest source (S/N 19, r 22.27) is 3.8 arcsec from the JPL place. The rule asked for 1 arcsec, so this one fails as a control; JPL gives a 3-sigma error of 21 arcsec for it.
- **An error found and corrected:** I had added half an exposure to times that were already mid-exposure times. The predicted places used for looking were up to 0.1 arcsec off for this reason. No pass or fail depends on it. All times below are corrected.

## Images that passed
Mid-exposure time (UTC), place (ICRF, tied to the stars of the Legacy Surveys catalog), error used in the fit, magnitude, S/N, measured minus final orbit (arcsec, E and N), distance from the Sun.

| Exposure | JD | RA | Dec | Error (") | Magnitude (AB) | S/N | Residual E, N | r (au) |
|---|---|---|---|---|---|---|---|---|
| c4d_140718_041043 | 2456856.67327 | 301.035585 | -51.982056 | 0.20 | r 22.91 +- 0.12 | 8.8 | 0.02, 0.00 | 20.31 |
| c4d_140718_042213 | 2456856.68128 | 301.035083 | -51.982091 | 0.20 | r 22.80 +- 0.14 | 7.7 | 0.03, 0.07 | 20.31 |
| c4d_150911_004233 | 2457276.52841 | 304.159082 | -50.204331 | 0.20 | r 22.85 +- 0.09 | 12.4 | -0.05, -0.02 | 19.77 |
| c4d_160922_235552 | 2457654.49604 | 309.610344 | -48.184735 | 0.20 | r 22.75 +- 0.07 | 14.7 | -0.03, -0.00 | 19.29 |
| c4d_170927_005316 | 2458023.53752 | 315.189781 | -45.944618 | 0.20 | r 22.75 +- 0.09 | 12.6 | -0.02, -0.02 | 18.82 |
| c4d_171016_024917 | 2458042.61808 | 314.818665 | -45.512445 | 0.20 | i 22.69 +- 0.14 | 7.9 | 0.05, 0.05 | 18.80 |
| c4d_171016_025115 | 2458042.61945 | 314.818607 | -45.512448 | 0.20 | r 22.75 +- 0.09 | 11.9 | -0.07, -0.09 | 18.80 |
| c4d_180915_045614 | 2458376.70624 | 321.189700 | -43.536895 | 0.20 | r 22.95 +- 0.12 | 9.4 | 0.09, -0.03 | 18.38 |
| c4d_180915_045813 | 2458376.70762 | 321.189615 | -43.536858 | 0.20 | i 22.34 +- 0.09 | 12.4 | 0.03, 0.05 | 18.38 |
| c4d_181022_011515 | 2458413.55279 | 320.163469 | -42.844498 | 0.20 | z 22.00 +- 0.14 | 8.0 | -0.09, -0.09 | 18.33 |
| c4d_181109_004631 | 2458431.53283 | 320.211533 | -42.318997 | 0.20 | g 23.43 +- 0.10 | 11.0 | 0.06, 0.02 | 18.31 |
| c4d_201125_020500 | 2459178.58733 | 330.380174 | -35.644895 | 0.20 | i 22.08 +- 0.11 | 10.0 | -0.01, 0.09 | 17.40 |
| c4d_230717_093022 | 2460142.89661 | 348.718389 | -23.483786 | 0.20 | r 22.27 +- 0.06 | 18.6 | 0.05, 0.02 | 16.35 |
| c4d_230731_035208 | 2460156.66192 | 348.292526 | -23.717040 | 0.20 | z 21.34 +- 0.14 | 7.7 | -0.07, -0.04 | 16.33 |

Every passing image had 0 of 200 shifted regions with a passing source, except the first one (15 September 2018 r: 1 of 200). On other nights the same sky places show nothing: S/N below 3.5 in 4 to 10 images each. None of these places has a source of that band in the Legacy Surveys catalog within 1 arcsec (DR10; DR11 for 2023).

**Motion inside a night.** 18 July 2014, two r images 11.5 minutes apart: moved 1.11 arcsec west; the orbit gives 1.13. The two images of 15 September 2018 and of 16 October 2017 are only 2 minutes apart and are no motion test.

## Images that did not pass
All four of these hold a source at the predicted place, but they fail the rule and are not in the orbit.

| Exposure | JD | RA | Dec | Found | Measured minus final orbit (") |
|---|---|---|---|---|---|
| c4d_181108_014019 | 2458430.57019 | 320.199181 | -42.349317 | r 22.60 S/N 17.6 | -0.00, -0.03 |
| c4d_171017_030900 | 2458043.63178 | 314.810747 | -45.485882 | g 23.56 S/N 6.2 | -0.07, -0.26 |
| c4d_211118_010444 | 2459536.54548 | 334.968763 | -32.245195 | z 21.61 S/N 13.2 | 0.02, 0.02 |
| c4d_220702_084144 | 2459762.86284 | 344.582160 | -27.891952 | g 23.28 S/N 7.8 | -0.07, 0.04 |

- 8 November 2018 r: one image of 10 October 2017 has a cosmic-ray streak at the same place, flagged by the DECam pipeline. With the entry of 17:22 UTC (flagged pixels of other-night images do not count) it passes. That entry was written after the look, so the image stays listed as failed.
- 17 October 2017 g and 2 July 2022 g: the fitted width is 0.57 and 0.61 of the stars; the rule asks for 0.7. Both are faint (S/N 6 to 8).
- 18 November 2021 z: a faint fixed source lies at the same place (z 22.9 in DR10, S/N 3.5 and 3.7 in two images of 2017).
- 18 July 2014 g (c4d_140718_042649): nothing found. The image is too shallow to count: 16 of 40 artificial stars of the expected brightness came back.

## Depth
Artificial stars of the expected magnitude, 40 per image, added before the source search, found by the same code and rule. In the images of 15 September 2018, 22 October 2018, 9 November 2018 and 22 September 2016 they lay inside the first region; in the others within 40 arcsec of the place, not inside the first region as the rules say (to save time).

| Exposure | Expected | Recovered |
|---|---|---|
| c4d_140718_041043 | 22.69 | 29 of 40 |
| c4d_140718_042213 | 22.69 | 29 of 40 |
| c4d_140718_042649 | 23.24 | 16 of 40 |
| c4d_150911_004233 | 22.61 | 31 of 40 |
| c4d_160922_235552 | 22.51 | 33 of 40 |
| c4d_170927_005316 | 22.4 | 31 of 40 |
| c4d_171016_024917 | 22.17 | 33 of 40 |
| c4d_171016_025115 | 22.42 | 27 of 40 |
| c4d_171017_030900 | 22.97 | 31 of 40 |
| c4d_180915_045614 | 22.27 | 25 of 40 |
| c4d_180915_045813 | 22.02 | 26 of 40 |
| c4d_181022_011515 | 21.96 | 30 of 40 |
| c4d_181108_014019 | 22.34 | 31 of 40 |
| c4d_181109_004631 | 22.89 | 30 of 40 |
| c4d_201125_020500 | 21.88 | 36 of 40 |
| c4d_211118_010444 | 21.66 | 35 of 40 |
| c4d_220702_084144 | 22.42 | 36 of 40 |
| c4d_230717_093022 | 21.75 | 26 of 40 |
| c4d_230731_035208 | 21.37 | 35 of 39 |

At 0.5 mag fainter: 32 of 40 (15 September 2018 r), 29 (same night, i), 29 (9 November 2018 g), 21 (22 October 2018 z), 34 (22 September 2016 r).

## One orbit
Fit of 3 TESS tracks (errors 6 arcsec, 0.75 arcsec/day) and 14 places (0.2 arcsec): chi-square 4.7 for 34 degrees of freedom, probability above 0.99. Heliocentric, ecliptic J2000, epoch JD 2458339.5 TDB:

| a (au) | e | i | node | perihelion argument | mean anomaly | q (au) |
|---|---|---|---|---|---|---|
| 22.2097 +- 0.0015 | 0.33095 +- 0.00003 | 30.1295 | 7.9098 +- 0.0001 | 16.702 +- 0.006 | 317.253 +- 0.007 | 14.859 |

It is a Centaur orbit. The object is moving inward: 20.3 au from the Sun in July 2014, 18.4 au in September 2018, 16.3 au in July 2023, 15.3 au now. Place on 24 December 2026, 0h UT, from the centre of the Earth: RA 356.7315, Dec -7.9290, 95% half axes 0.5 x 1.0 arcsec.

- **Each night left out in turn:** the others predict it to within 0.2 arcsec.
- **Without TESS:** the ground images alone put the object 3 to 5 arcsec from the three TESS places, well inside the TESS errors. The TESS peaks and the DECam source are the same object.
- Residuals of the ground places are about 0.1 arcsec. The error used (0.2 arcsec) is on the safe side, so the errors of the orbit are, if anything, too large. Star positions were not corrected for proper motion; in 2023 the image and the catalog differ by 0.2 arcsec.

## Brightness
Reduced to 1 au from Sun and observer and to phase 0 with 0.1 mag/deg (assumed): g 10.5 (1 image), r 9.82 (8 images, scatter 0.16), i 9.50 (3), z 9.10 (2). The absolute magnitude in V is about 10.1. Colours are rough, because the bands were taken on different nights.
The ground images give V of about 22.9 in November 2018 (from g 23.43 and r 22.60, one night apart). TESS had given about 22.5, so the TESS value was about 0.4 too bright. r was 22.95 +- 0.12 on 15 September and 22.60 +- 0.06 on 8 November 2018: it may vary, but this was not studied.

## Known object?
| List | How | Result |
|---|---|---|
| JPL sb_ident, asteroids, no magnitude limit | 15 September 2018, 16 October 2017, 22 September 2016, 17 July 2023, 0.25 deg half width, seen from DECam | no object at the place; the nearest are 637, 364, 357 and 374 arcsec away and move differently. Comets: none (first two dates) |
| JPL small-body database | a 14 to 40 au, tilt 27.5 to 32.5 deg (142 orbits) | nearest plane 1.2 deg away (2017 BF241, a 38) |
| Reported orbits (`supp.json`, and Table S1 of the FMG catalogue) | place on three dates, 4,623 entries with a full orbit, many in both lists | the closest on all three dates is NSC0405, 3.4 to 8.2 deg away |
| Single detections of Table S5 (30,267) | place at their own time | nearest 2.5 deg away |
| Han et al. 2026 | tilt and size | no entry (none with a below 37 au) |
| MPC isolated tracklets (8.9 million lines, file of 17:27 UTC) | place at their own time | none within 60 arcsec |

NSC0300 of Giorgi (Zenodo 25157200) has nearly the same plane (0.26 deg) and size (a 21.8), but its detections of 2014 and 2018 are at RA 28 to 32, Dec +26 to +31, at about 32 au: another object.

## Not checked
- 35 of the 54 exposures with open pixels were not opened (18 more nights). 77 listed exposures have no pixels in the Legacy Surveys viewer. `astroarchive.noirlab.edu` does not connect (connection reset), so the NOIRLab archive list and its images were not used.
- NSC DR2 single-epoch values, CFHT and SkyMapper images were not opened. No search for a coma or a companion.
- At most 11 images of other nights were compared per place, not all that exist.
- Code: `srch.py`, `im.py`, `orb.py` and `ident.py` come from the pair E helper and were adapted; `arch.py` is `tools/b/archives.py`; the TESS tracks come from the linker of session P.
- **Blind second measurement, 18:28 UTC: passed.** Another helper of worker M with other code picked the true path out of 16 and got the same places within 0.06 arcsec in all 14 images (`m_pairA_blind/README.md`). Same images, same session: a review by another session is still missing.
- **Second orbit fit, worker M, 18:15 UTC** (`code/m_pairA/check_m.py`, `m_pairA_check_m.json`): own integration and light time, observer from astropy, start from a rough guess, the 14 ground places only, no TESS. a 22.2096, e 0.3309, i 30.1295, node 7.9098, q 14.859 au, r 18.424 au (from the Sun, 9 August 2018); scatter 0.05 arcsec per axis, largest residual 0.10. Same orbit. It checks the fit, not the measured places.
- Nothing was sent to anyone.
