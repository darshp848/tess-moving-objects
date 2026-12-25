# Second measurement of A11 and A14

Session second-1, 25 December 2026. Made by an AI program (Claude). **No astronomer has checked it.** Nothing was sent to the Minor Planet Center or to anyone else.

## Verdict
| Object | Do the single images alone show that the early and the late sightings are the same object? | Main doubt |
|---|---|---|
| **A11** | **Yes** | The new images were searched only near a place predicted by an orbit that already assumed the link (0.7 arcsec; 1.5 for ZTF and Mt Lemmon). The tests below without that orbit, and without whole groups of nights, still hold. |
| **A14** | **Yes by the rule fixed beforehand, but clearly weaker than A11** | The link rests on five faint Pan-STARRS images of 2012 and 2013 (S/N 5.0 to 6.6) together with the faint images of 2020 and 2021. Without either set the test fails its limit of 10 arcsec. The rule only left out single nights, not whole sets. The four late images also pull apart. |

"Yes" means that the four conditions in `RULES.md`, written before an image was opened, all hold. "Early" is before 2015, "late" is after. It does not say that nobody else knows the object.

## Main test: how far can the early nights be moved on the sky, with one orbit still fitting?
Half axes in arcsec of the region where chi-square is at most 11.8 above the best (3 sigma, two numbers).

| Positions used | A11 | A14 |
|---|---|---|
| Reported ones only | about 7,500 x 170 (over 2 degrees; linear estimate) | about 280 x 58 |
| Reported + new | **0.25 x 0.24** | **1.10 x 0.44** |
| Reported + new, only those labelled "seen" | 0.27 x 0.27 | 1.20 x 0.45 |
| Worst case with one new night left out | 0.28 x 0.26 (without 24 August 2017) | 1.37 x 0.46 (without 24 October 2012) |
| Worst case, "seen" only and one new night left out | 0.30 x 0.30 | 1.60 x 0.47 |

Zero shift (the link as it stands) is inside the region in every row. For the rows with new positions, the orbit was fitted again at both ends of the long axis; chi-square rose by 11.8 there, as it should.

One group moved alone, against all others (reported + new):
- A11: 2010 0.42, 2011 0.25, early 2012 0.18, December 2012 0.31, **2014 0.18**, 2016 0.37, 2017 0.08, 2018 0.10, 2023 0.99 arcsec (long half axis).
- A14: **2009 3.7 x 0.19**, 2012 0.37, 2013 0.32, 2018 0.65, 2020 to 2021 1.18 arcsec.

One side alone predicts the other:
- A11: the late nights alone put the image of 13 August 2014 within 0.04 arcsec (1 sigma 0.10 x 0.06) and those of 2010 and 2012 within 0.06 arcsec (0.4 x 0.1).
- A14: the early nights alone (2009 to 2013) predict the Bok place of 12 December 2018 to 5.3 x 0.11 arcsec. The object lies 5.5 arcsec away along the long direction, 1 sigma. The late nights alone predict 2009 only to 270 arcsec, so that direction is no test.

**Whole groups left out** (added after the reviewer's report; not in the rules written beforehand). Half axes in arcsec:

| A11, left out | Region | A14, left out | Region |
|---|---|---|---|
| all new early images | 0.39 x 0.24 | all five Pan-STARRS images | **77 x 1.2; zero shift lies OUTSIDE the region** |
| all new late images | 2.8 x 0.41 | the same and the u image | 100 x 3.4; zero shift inside |
| CFHT 2012 | 0.25 x 0.24 | all images of 2020 and 2021 | **40 x 0.56**; zero shift inside |
| CFHT 2017 | 0.44 x 0.33 | both nights of 2013 | 2.0 x 0.82 |
| | | both ZTF images and the u image | 1.8 x 0.49 |

- A11 passes with any of these groups left out.
- A14: without Pan-STARRS, the reported positions and the late images do not agree with the link at 3 sigma. The u image of 17 December 2020 causes this; without it they agree. This is a real warning about that image, or about its error.

**Without the TESS orbit** (`code/noncircular.py`, also added later). An orbit from the reported single positions alone predicts each new image as a long thin strip. Every measured place lies inside it.
- A11: the strip of 24 August 2017 is 4.9 x 0.03 arcsec (1 sigma) and the object, at S/N 59, is 0.5 sigma along it and 1.2 sigma across. All 14 images: at most 0.6 sigma along, 1.2 across.
- A14: 21 to 30 x 0.25 to 0.44 arcsec; all nine images at 0.9 to 1.0 sigma along and at most 0.7 across.
- This orbit assumes the link already present in the reported positions (2014 with 2018, 2009 with 2018): what it shows is that independent new images confirm its path. The images were still searched only near the TESS prediction, so other sources in the strips were not counted.

## One orbit
Reported positions plus the new ones labelled seen or weak. Sun, planets, Moon and Pluto, light time, true place of the telescope. Heliocentric, J2000 ecliptic, formal errors.

| | A11 | A14 |
|---|---|---|
| Chi-square, numbers, chance | 24.0 for 36, 0.77 | 49.0 for 60, 0.67 |
| a (au) | 54.330 +- 0.001 | 26.828 +- 0.0005 |
| e | 0.35505 | 0.44559 |
| i (deg) | 16.8844 | 24.8849 |
| q (au) | 35.0405 | 14.8736 |
| Epoch (JD TDB) | 2458802.6535563287 | 2458855.0 |

The reported positions alone gave a = 54.21 +- 0.22 and 26.822 +- 0.021 at the same epochs.

**The good chance for A14 hides a weak spot.** The 42 reported numbers have errors that look too large (chi-square 20.5). The 18 new numbers add 28.4. The four images of December 2020 and January 2021 pull apart: the u image lies 0.34 arcsec east and 0.26 south of the orbit, the two ZTF images 0.32 and 0.40 arcsec west. Without the u image chi-square falls from 49.0 to 31.0.

## Images: is the object visible?
- **A11, seen (S/N at least 5, all rules hold):** 6 October 2010 (Pan-STARRS), 2 November 2011 (ESO WFI), 28 January and 15 February 2012 (CFHT), 24 August 2017 twice, 13 September and 24 November 2017 (CFHT).
- **A11, weak (S/N 3.5 to 5):** 30 December 2012 (Pan-STARRS z, 4.5), 5 January 2016 (CFHT u, 4.8), 21 October 2023 (ZTF, 4.99).
- **A11, a source is there but rule 4 fails**, because a fainter fixed source lies within 1 arcsec: 18 August 2017 (CFHT; S/N 59, the neighbour has about 8% of the light), 20 September 2020 (ZTF; about 20 to 25%), 28 November 2021 (Mt Lemmon; about 23% in i, not visible in r). These are not used in the main fit. Adding them changes nothing that matters (chi-square 29.8 for 42 numbers).
- **A11, not measured:** the ten Mayall images of 8 January 2017. `astroarchive.noirlab.edu` reset the connection (tried 25 December 2026, 00:08 to 00:10 UTC). No way around it was tried.
- **A14, seen:** all five Pan-STARRS images of 2012 and 2013, ZTF 13 and 18 January 2021, Mt Lemmon 14 January 2021.
- **A14, weak:** 17 December 2020 (CFHT u, 4.2).
- **A source was found at all 23 places. This is not a success rate:** the list was chosen by somebody who had looked at the images. How many images were passed over is not known here.
- **The faint images show the objects too bright.** From the CFHT brightness (A11) and the reported r magnitudes (A14), these S/N are expected: ZTF 2.4 to 3.4 (measured 5.0 to 7.4), Mt Lemmon 3.4 and 3.9 (6.4 and 6.1), Pan-STARRS 3.0 to 4.6 (4.5 to 6.6), WFI 5.5 (7.3). The ZTF image of 13 January 2021 is 1.0 mag too bright. The scale is rough (Gaia G; color ignored), but the sign is the same in all of them. Images picked because noise helped them would look like this. Some of the ZTF and Mt Lemmon peaks could be partly or wholly noise. The CFHT r images of A11 agree with one brightness within 0.15 mag.
- For A14 the list holds all four r warps that the archive shows for the two nights of 2013, so there no image was passed over. For 24 October 2012 the archive has two more i warps (56224.53671 and .53737). They were not on the list and were not measured.
- Pictures: `stamps.png`. All numbers: `positions.json`, pushed at 00:23:45 UTC, before any orbit was fitted to them.

## Reviewer
A second AI session on the Fable model had data and code, not the conclusion. It wrote its own measuring and orbit code (with this session's station table and start orbit).
- **Positions:** five images measured again (1522055p, 2165468p, three Pan-STARRS warps of 2013). Differences at most 0.015 arcsec with a quadratic plate model. It started at the places given here, so this checks the tie, not the detection.
- **Orbit:** chi-square 24.0 (A11) and 48.9 (A14), the same as here. Same regions: 0.25 x 0.24 and 1.10 x 0.44 arcsec. From the new positions alone: 0.82 x 0.45 (A11) and 84 x 4.2 (A14).
- **Circular search:** it could steer which source is picked, but does not explain residuals of 0.01 to 0.1 arcsec. Chance of a false source of S/N 5 within 0.7 arcsec: 0.003 (CFHT) and 0.008 (Pan-STARRS) per place.
- **Its first fault:** A14 rests on the five Pan-STARRS warps, and the rule never removes them all together. This is right. The table above was added because of it, and the verdict line was changed.
- Its other faults (no image "not seen", brightness of the late A14 images, chance values, shape rule, time of 1522055p, date of a note) are named in this file. It also calls the tie error of 1522055p (under 0.01 arcsec) too small, by its two plate models 0.03 arcsec apart; the value was not changed.
- **Its verdict:** A11 yes; A14 yes, weaker.

## A11: positions
| Date, station | Image | Label | S/N | RA, Dec (deg) | Error E, N | From the prediction E, N | Residual in sigma E, N |
|---|---|---|---|---|---|---|---|
| 2010-10-06 F51 | 1852.053.wrp.r.55475_53367 | seen | 5.7 | 18.299482 +26.328743 | 0.109 0.120 | -0.22 -0.18 | +0.1 -0.3 |
| 2011-11-02 809 | WFI.2011-11-02T02:15:09.971 | seen | 7.2 | 19.616896 +26.919161 | 0.071 0.064 | -0.17 -0.04 | +0.2 +1.2 |
| 2012-01-28 T14 | 1522055p | seen | 30.4 | 19.030603 +26.140682 | 0.025 0.024 | -0.20 -0.16 | +0.4 -0.5 |
| 2012-02-15 T14 | 1525521p | seen | 20.6 | 19.338199 +26.117720 | 0.032 0.034 | -0.23 -0.16 | -1.0 -0.2 |
| 2012-12-30 F51 | 1853.077.wrp.z.56291_27828 | weak | 4.5 | 20.763641 +27.101494 | 0.082 0.090 | -0.04 +0.01 | +1.4 +1.4 |
| 2016-01-05 T14 | 1860547p | weak | 4.8 | 26.754459 +29.313955 | 0.104 0.092 | +0.03 -0.09 | +0.8 -0.3 |
| 2017-08-18 T14 | 2164376p | fails rules | 58.7 | 33.476608 +31.427639 | 0.021 0.021 | +0.04 -0.02 | -0.1 -0.3 |
| 2017-08-24 T14 | 2165468p | seen | 59.2 | 33.440405 +31.463650 | 0.021 0.021 | +0.04 -0.02 | -0.1 -0.5 |
| 2017-08-24 T14 | 2165469p | seen | 52.4 | 33.440387 +31.463667 | 0.021 0.021 | +0.04 -0.01 | +0.2 +0.0 |
| 2017-09-13 T14 | 2170829p | seen | 61.9 | 33.199131 +31.533267 | 0.021 0.021 | +0.03 -0.01 | -0.1 -0.1 |
| 2017-11-24 T14 | 2229696p | seen | 40.9 | 31.547671 +31.134439 | 0.023 0.022 | -0.03 -0.04 | -0.4 -0.6 |
| 2020-09-20 I41 | ztf_20200920367211_000653_zr_c06 | fails rules | 7.4 | 39.908995 +33.265160 | 0.161 0.159 | +0.17 +0.10 | +1.3 +0.8 |
| 2021-11-28 G96 | g96_20211128_2b_n34016_01_0003.a | fails rules | 6.4 | 40.631175 +33.449252 | 0.229 0.264 | -0.50 +0.16 | -1.6 +0.8 |
| 2023-10-21 I41 | ztf_20231021365741_000654_zr_c11 | weak | 5.0 | 46.483498 +34.624001 | 0.214 0.192 | -0.20 -0.22 | +0.1 -0.9 |

## A11: every night left out
| Night | Kind | Miss E, N (arcsec) | Error of the prediction | Chance |
|---|---|---|---|---|
| 2010-10-06 F51 | seen | +0.006 -0.043 | 0.033 0.027 | 0.9386 |
| 2011-11-02 809 | seen | +0.014 +0.086 | 0.021 0.021 | 0.4383 |
| 2012-01-28 T14 | seen | +0.019 -0.026 | 0.027 0.026 | 0.6422 |
| 2012-02-15 T14 | seen | -0.046 -0.012 | 0.021 0.020 | 0.4682 |
| 2012-12-30 F51 | weak | +0.121 +0.125 | 0.018 0.016 | 0.1401 |
| 2014-08-13 W84 | reported | -0.008 +0.017 | 0.027 0.015 | 0.9125 |
| 2016-01-05 T14 | weak | +0.086 -0.029 | 0.028 0.014 | 0.6878 |
| 2017-08-18 T14 | fails rules | -0.002 -0.007 | 0.012 0.009 | 0.9514 |
| 2017-08-24 T14 | seen | +0.002 -0.007 | 0.018 0.012 | 0.9186 |
| 2017-09-13 T14 | seen | -0.004 -0.002 | 0.011 0.010 | 0.9811 |
| 2017-11-24 T14 | seen | -0.029 -0.021 | 0.030 0.013 | 0.5969 |
| 2018-10-02 W84 | reported | -0.024 +0.040 | 0.016 0.013 | 0.4605 |
| 2018-11-03 W84 | reported | +0.062 +0.042 | 0.019 0.013 | 0.0938 |
| 2018-11-04 W84 | reported | -0.103 -0.081 | 0.016 0.012 | 0.1499 |
| 2020-09-20 I41 | fails rules | +0.213 +0.123 | 0.052 0.021 | 0.3453 |
| 2021-11-28 G96 | fails rules | -0.374 +0.207 | 0.069 0.028 | 0.2128 |
| 2023-10-21 I41 | weak | +0.014 -0.173 | 0.189 0.048 | 0.6736 |

## A14: positions
| Date, station | Image | Label | S/N | RA, Dec (deg) | Error E, N | From the prediction E, N | Residual in sigma E, N |
|---|---|---|---|---|---|---|---|
| 2012-10-24 F51 | 1940.025.wrp.i.56224_55109 | seen | 6.5 | 45.229118 +29.031054 | 0.092 0.088 | +0.15 +0.00 | +0.6 -0.6 |
| 2013-11-25 F51 | 2019.020.wrp.r.56621_30487 | seen | 6.2 | 49.588027 +32.939524 | 0.077 0.078 | +0.15 +0.14 | +0.8 +1.3 |
| 2013-11-25 F51 | 2019.020.wrp.r.56621_31634 | seen | 6.6 | 49.587322 +32.939385 | 0.084 0.095 | +0.00 -0.03 | -1.1 -0.8 |
| 2013-11-29 F51 | 2019.020.wrp.r.56625_33502 | seen | 5.3 | 49.363769 +32.904567 | 0.092 0.092 | +0.06 +0.07 | -0.3 +0.2 |
| 2013-11-29 F51 | 2019.020.wrp.r.56625_34659 | seen | 5.0 | 49.363119 +32.904443 | 0.099 0.101 | +0.06 -0.01 | -0.3 -0.5 |
| 2020-12-17 T14 | 2570633p | weak | 4.2 | 118.211380 +47.689971 | 0.127 0.135 | +0.32 -0.28 | +2.6 -1.9 |
| 2021-01-13 I41 | ztf_20210113286863_000748_zr_c12 | seen | 6.8 | 116.406379 +48.121973 | 0.153 0.150 | -0.36 -0.21 | -2.1 -1.3 |
| 2021-01-14 G96 | g96_20210114_2b_n47037_01_0004.a | seen | 6.0 | 116.333777 +48.130501 | 0.263 0.238 | -0.18 -0.04 | -0.5 -0.1 |
| 2021-01-18 I41 | ztf_20210118408299_000748_zr_c12 | seen | 5.3 | 116.032890 +48.159081 | 0.181 0.174 | -0.43 +0.02 | -2.2 +0.2 |

## A14: every night left out
| Night | Kind | Miss E, N (arcsec) | Error of the prediction | Chance |
|---|---|---|---|---|
| 2009-12-13 T14 | reported | +0.005 +0.011 | 0.009 0.009 | 0.6928 |
| 2009-12-14 T14 | reported | -0.003 -0.012 | 0.011 0.011 | 0.6826 |
| 2012-10-24 F51 | seen | +0.059 -0.051 | 0.050 0.028 | 0.6988 |
| 2013-11-25 F51 | seen | -0.006 +0.034 | 0.045 0.031 | 0.8669 |
| 2013-11-29 F51 | seen | -0.042 -0.019 | 0.039 0.028 | 0.8531 |
| 2018-12-12 695 | reported | -0.067 +0.093 | 0.042 0.031 | 0.1243 |
| 2018-12-13 695 | reported | +0.102 +0.012 | 0.034 0.028 | 0.5083 |
| 2018-12-14 695 | reported | +0.029 -0.032 | 0.040 0.031 | 0.7642 |
| 2020-12-17 T14 | weak | +0.658 -0.302 | 0.120 0.032 | 0.0001 |
| 2021-01-13 I41 | seen | -0.423 -0.199 | 0.086 0.031 | 0.0227 |
| 2021-01-14 G96 | seen | -0.154 -0.025 | 0.078 0.030 | 0.8487 |
| 2021-01-18 I41 | seen | -0.471 +0.041 | 0.079 0.030 | 0.0572 |

## Limits and what was not checked
- **Circular search.** Radius 0.7 arcsec (three times the ellipse if larger). At 23 of 23 places a source was found. In each image, 0 to 0.8% of 250 blank places near by show a peak as high within the same radius. Zero of 250 only means less than about 1%. The CFHT images of A11 (S/N 21 to 62) cannot be noise.
- **Other nights.** The Pan-STARRS stacks (many nights in one image) are the main proof that no fixed source is at the places. Single other nights deep enough for S/N 5 exist only for some; the count is in `positions.json`. That is a named doubt under rule 4.
- **Time.** From the headers, not tested here on asteroids. Pan-STARRS warp headers give TAI at the start (tested by session `mpc-1` on eight asteroids). The CFHT shutter fields of 2012 and 2016 are 0, so the start field was used; where both exist the shutter is 2.4 to 3.3 s later. A11 moves under 0.01 arcsec and A14 under 0.03 arcsec in 20 s.
- **CFHT time of 28 January 2012:** the reviewer finds that the header's start and end fields give a middle 24 s later than start plus half the exposure. Effect about 0.02 arcsec. The position was not changed.
- **Shape** says little at low S/N: widths 0.53 (A11, 2010) and 1.69 (A14, 25 November 2013) pass only because planted copies scatter as much.
- **Date of a note:** the note in `RULES.md` on rule 4 says 00:24 UTC; the machine wrote it at 00:23, in the same push as the locked positions, after the measurements and before any orbit fit.
- **Color.** No color term was fitted. In the u images the light is bent more by the air than for the average star; 0.04 arcsec was allowed, which may be too little for 17 December 2020.
- **WFI** is a raw frame without sky coordinates. Its solution was made here from 130 Gaia stars. No flat field was applied.
- Pan-STARRS warps and Mt Lemmon cutouts are processed images, not raw ones.
- Magnitudes in `positions.json` are on a rough scale tied to Gaia G, not for a report.
- `link-1` was not opened. No comparison with the other measurement was made.

## Repeat it
`code/predict.py`, `get.py`, `ps1refs.py`, `times.py`, `wfi.py`, `measure.py`, `lock.py`, `link.py A11`, `link.py A14`, `report.py`; added later: `noncircular.py`, `groups_out.py`, `a14_variants.py`. Orbit numbers and every residual: `orbit_A11.json`, `orbit_A14.json`.
