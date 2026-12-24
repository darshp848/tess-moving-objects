# Peak 3 in images outside DECam and CFHT: results

Session A, subagent. 24 December 2026. Rules and predicted places: `RULES.txt` (commit 07aa169, 13:16:57 UTC), pushed before any pixel was read. Numbers: `results.json`. Picture: `peak3_nights.png`.

## Result
- **Six nights pass the rules: SDSS 2004-12-15 and five Pan-STARRS1 nights (2010 to 2014).**
- Each shows a star-like source at the place predicted from the 11 DECam positions. The largest miss is 0.54".
- One orbit fits the 11 DECam positions and the six new ones: chi2 rises from 12.8 to 19.7 for 12 more numbers (probability 0.87). The arc now runs from December 2004 to April 2024.
- On three of these nights two or more single images show it alone at S/N 5 or more (table 2).
- No image from Subaru could be read without an account. The exact frames are in `WANTED-subaru.md`.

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

## Checks
- **Shifted places.** 50 places in each night's stack, 8" to 60" away: none passes on the six nights. For SDSS, 19 of 5000 shifted places (0.4%) have a star-like catalogue source with S/N 5 inside the ellipse.
- **Same sky place on other nights.** 3 to 13 deep DECam nights per place (10 for SDSS). The highest S/N is 2.5. The source would give at least 5 if it stood still. The Legacy DR10 coadd shows at most 10% of its flux there.
- **Known asteroids.** JPL small-body identification gave no answer (first an error "maximum number of matched bodies exceeded", then no reply within 300 s). SkyBoT (IMCCE) was used instead: nothing known within 194" on any of the six nights. This is a change from rule 5.
- **Second method.** `tools/archive/meas.py` on two single images gives the same place within 0.06" and S/N 8.9 and 6.1 (here 7.8 and 6.2).
- **Pan-STARRS1's own catalogue** (DR2 detection table; looked at afterwards, not in the rules). It lists nine detections, on 2010-02-21, 2011-04-04 (two), 2011-04-06, 2012-03-14 (two) and 2012-04-01 (three), S/N 5.2 to 7.4. All lie within 0.5" of the predicted place. At shifted places the chance is 0.05% to 0.35% per night. The night 2011-04-04 has two detections 16 minutes apart, but our own S/N there is 4.7, so it does not pass the rules.
- **Faint nights together** (not in the rules, done afterwards). The 18 usable Pan-STARRS1 nights below the limit give S/N 13.8 together at the predicted places; 13.3 was expected. The highest of 1000 shifted places is 4.0.

## Nights that do not pass
| Night | Images used | Expected S/N from the images | Found | Remark |
|---|---|---|---|---|
| 2020-06-12 LCO 1 m, Siding Spring (Q63), i | 31 x 100 s | 4.2 | 3.9 | not star-like; sky fringes limit the stack |
| 2016-04-07 ESO WFI (809), Rc | 3 x 30 s | 4.1 | 4.8 | 0.62" from the prediction, width 1.35 |
| 2011-04-06 PS1 i | 2 | 2.4 | 4.9 | one image 5.1, too wide (1.42) |
| 2011-01-25 PS1 z | 1 | 3.8 | 4.8 | |
| 2011-04-04 PS1 r | 1 | 4.1 | 4.7 | |
| 2013-03-04 PS1 r | 2 | 3.7 | 4.6 | |
| 13 more PS1 nights | 1 to 3 | 0.9 to 4.5 | 1.6 to 4.3 | in `results.json` |
| 2010-02-19 PS1 g | 2 | 1.8 | no peak | |

Eight PS1 nights have no usable pixel at the place (gaps and masks): 2011-03-26, 2012-03-29, 2012-06-14, 2012-12-31, 2013-03-06, 2013-03-08, 2014-02-09, 2014-02-21.

The list in `RULES.txt` promised S/N 5 or more for four nights that fall short: LCO (11.3), 2013-03-02 (6.9), 2011-04-06 (6.7) and WFI (5.2). Measured on the images, all four are shallower than 5. The list was too hopeful, mostly because of masks, fringes and noise.

## Weak points
- **LCO was processed several times.** The first look showed strong sky fringes and no peak at the place. The fringe removal was then changed. The six versions of the last run gave -1.4, 1.2, 2.9, 3.9, 3.3 and 2.8 at the place. The version with the lowest noise at blank places counts (3.9). That choice was written down after four of the six values were known. No version reaches 5, and LCO is not used.
- **2011-03-25 passes narrowly.** S/N 5.7 and a width of 0.61 of the stars (limit 0.60).
- **SDSS is a catalogue entry.** The frame servers did not answer. The picture uses the cutout of the Legacy Surveys viewer. S/N and magnitudes come from SkyServer. We only tied the position to Gaia (27 stars). It is one pass of the telescope over 5 minutes.
- **The new positions are less accurate than the best DECam ones.** Their errors are 0.05" to 0.12". The DECam errors are 0.03" to 0.11".

## Not checked
- Subaru pixels (account needed).
- PS1 warps other than those listed by MAST; PS1 single-chip images.
- Spitzer, JWST, Kiso and the other SMOKA cameras, WFCAM, INT/WHT, LBT and Keck directly (only through the CADC image search where it covers them).
- Single ZTF nights (too shallow). The MAST list for HST in 2003 to 2005 was incomplete; the ESA list showed no HST image within 12'.
- Known objects announced after the version SkyBoT uses.
