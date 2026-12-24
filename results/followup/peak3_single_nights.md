# Peak 3 (S23 1-2): nights that show it alone, outside DECam and CFHT

Session A, 24 December 2026. The measurements were made by AI agents; no astronomer has reviewed them. The owner sent the 11 DECam positions of this object to the Minor Planet Center on 24 December 2026, no answer yet. **The six nights on this page were not sent.** The full report with all checks and failures is `results/archive/peak3/RESULTS.md`. This page holds the positions.

**Result: six nights pass a rule that was pushed before any pixel was read: SDSS 2004-12-15 and five Pan-STARRS nights from 2010 to 2014.** One orbit fits them and the 11 DECam positions (chi2 19.7; the DECam positions alone give 12.8; 12 numbers were added). The arc now runs from December 2004 to April 2024.

![nights](../archive/peak3/peak3_nights.png)

## Table 1. Nights that pass
Positions are ICRS, tied to Gaia DR3 moved to the date. Errors are 1 sigma (RA x cos Dec, Dec). For a stack the place holds at the weighted middle time.

| Night | Middle (UTC) | Images | S/N | RA (deg) | Dec (deg) | Error (") | Magnitude | Station | Observed minus predicted E, N (") | After the joint fit E, N (") |
|---|---|---|---|---|---|---|---|---|---|---|
| 2004-12-15 | 11:03:32 | SDSS run 5071 camcol 1 field 413 (g, r, i) | 12.4 | 179.169585 | +28.934457 | 0.09, 0.09 | g 23.25 ± 0.19, r 22.43 ± 0.14, i 21.95 ± 0.14 | 645 | -0.50, +0.21 | -0.03, +0.02 |
| 2010-02-21 | 14:48:04 | PS1 r, 2 | 7.5 | 185.547004 | +27.814575 | 0.09, 0.08 | r 21.97 ± 0.14 | F51 | -0.20, +0.24 | +0.01, +0.12 |
| 2011-03-25 | 11:33:13 | PS1 r, 2 | 5.7 | 186.324568 | +27.701042 | 0.12, 0.09 | r 22.29 ± 0.19 | F51 | -0.07, +0.13 | +0.10, +0.03 |
| 2012-03-14 | 09:23:58 | PS1 g 2, r 2 | 8.9 | 187.903942 | +27.169005 | 0.07, 0.06 | r 22.07 ± 0.12 | F51 | -0.10, +0.07 | +0.03, -0.02 |
| 2012-04-01 | 11:44:59 | PS1 i 2, r 2 | 9.7 | 187.540964 | +27.311611 | 0.05, 0.06 | r 22.29 ± 0.19, i 21.71 ± 0.14 | F51 | -0.12, +0.08 | +0.01, -0.01 |
| 2014-05-05 | 06:38:53 | PS1 r, 6 | 8.1 | 189.662954 | +26.469901 | 0.08, 0.07 | r 22.44 ± 0.14 | F51 | -0.13, -0.01 | -0.06, -0.06 |

The error of the prediction itself was 0.50", 0.15" (E, N) in 2004 and 0.09", 0.05" in 2014.

PS1 image names (skycell.filter.MJD_seconds):
- 2010-02-21: 1890.092.wrp.r.55248_61216, _62081
- 2011-03-25: 1890.090.wrp.r.55645_47576, _48716
- 2012-03-14: 1891.076.wrp.g.56000_35983, _37617, 1891.076.wrp.r.56000_38829, _39969
- 2012-04-01: 1891.087.wrp.i.56018_47128, _48407, 1891.087.wrp.r.56018_49737, _50926
- 2014-05-05: 1891.063.wrp.r.56782_25917, _26448, _27212, _27757, _28528, _29846

## Table 2. Single images with S/N 5 or more

| Image | Middle (UTC) | S/N | RA (deg) | Dec (deg) | Error (") |
|---|---|---|---|---|---|
| PS1 r.55248_61216 | 2010-02-21 14:41:50.6 | 6.2 | 185.547119 | +27.814486 | 0.10, 0.09 |
| PS1 r.55248_62081 | 2010-02-21 14:54:18.0 | 5.1 | 185.546896 | +27.814657 | 0.12, 0.11 |
| PS1 r.56000_38829 | 2012-03-14 09:19:28.3 | 5.3 | 187.903941 | +27.168991 | 0.12, 0.11 |
| PS1 r.56000_39969 | 2012-03-14 09:35:53.2 | 7.8 | 187.903799 | +27.169078 | 0.08, 0.06 |
| PS1 i.56018_47128 | 2012-04-01 11:19:01.1 | 6.2 | 187.541370 | +27.311459 | 0.07, 0.09 |
| PS1 i.56018_48407 | 2012-04-01 11:37:26.1 | 6.2 | 187.541032 | +27.311613 | 0.08, 0.08 |
| PS1 r.56018_49737 | 2012-04-01 11:56:32.8 | 5.2 | 187.540804 | +27.311705 | 0.11, 0.10 |

## Subaru
Subaru images show the place and are deep enough (S/N about 25 in 2018, 15 in 2025), but they need an account. None was made. Exact frames: `results/archive/peak3/WANTED-subaru.md`.

## Other archives asked later the same day
- **Isaac Newton WFC:** nine R images of 90 s from 11 and 12 May 2014, but the place is 19.6' to 20.3' north of the centre of a field 34' wide. Just outside. Images of 17 February 2011 miss it in the same way.
- **Kiso Schmidt KWFC, 2013-02-11:** 13 i images of 300 s hold the place, with an expected S/N of about 1 each, so about 4 together. Pixels not asked for.
- **Subaru Suprime-Cam** (2000 to 2017): none. **Rubin alerts of 2026:** no data within 1 deg of the path.
- **OrbitSift** (Cerati 2026, arXiv 2611.14330): the nearest of 11,018 published positions is 0.20 deg away (GCT0319), so not this object.

## Where to point in 2027
`results/archive/peak3_finding_2027.csv`: place, motion, error, brightness, angle to sun and moon every 5 days (seen from Hawaii).

## Limits
- 2011-03-25 passes narrowly (width 0.61 of the stars; the limit is 0.60).
- SDSS is a catalogue entry tied again to Gaia. Its frames could not be fetched.
- Las Cumbres 2020-06-12 (S/N 3.9) and ESO WFI 2016-04-07 (S/N 4.8) stay below the limit.
- SkyBoT was asked again with a circle of 0.6 deg around each of the six nights (`peak3/skybot_wide.json`): the circles held 9, 6, 4, 7, 3 and 6 known objects, so the service did look. None is within 180". The nearest is 2015 MY43 (V 22.2), 194" away on 2014-05-05.
