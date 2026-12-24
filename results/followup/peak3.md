# Peak 3 (S23 cam1 ccd2, x 729.4, y 253.2)

24 December 2026, about 11:25 UTC. Private. Nothing was submitted or sent to anyone.

**Corrections after the independent review (`peak3_review.md`, 11:50 UTC)**
- Now 11 DECam images on 8 nights, 2017 to 2024. The reviewer predicted an unused image of 2024-04-01 with their own orbit fit, wrote the pass rule first, and found the object 0.09" from the predicted place (i 21.50, S/N 17.8). So "Not tried: DECam 2023 to 2025" below is out of date.
- The DECam times below are exposure **ends**, not middles (23 to 97 s late). Corrected, the fit has chi2 10.6 instead of 9.8 and a changes by 0.0006 au. Do not use the table for a report before the times are corrected.
- TESS TNO-6 (Han et al.) is close in a and e, but its inclination is 26.3 deg (here 27.9) and it was seen in another part of the sky. It is a different object.
- The depth limits called "too shallow" are our own estimates; the DR11 image lists give slightly different depths.

**Status: confirmed from the ground.** One orbit fits 10 DECam images on 7 nights (2017 to 2021) and two CFHT nightly stacks (2020). The same orbit, fitted without TESS data, gives S/N 10.0 in Sector 23 and 6.6 in Sector 50. No catalog or list checked below holds this object. That does not show that nobody has found it.

## Orbit
Fit to 12 ground positions, TESS not used: chi2 9.8 for 24 numbers and 6 parameters. Heliocentric, J2000 ecliptic, osculating at JD 2458941.25 TDB (time the light left the object).

| a (au) | e | i (deg) | q (au) | node (deg) | peri (deg) | r (au) |
|---|---|---|---|---|---|---|
| 45.688 +- 0.003 | 0.164 | 27.878 | 38.21 | 98.645 | 159.58 +- 0.02 | 42.18 |

Errors are formal. Barycentric ICRF state (au, au/day): -36.983528, -12.236419, 16.188557, 0.000703653, -0.002369445, -0.001203161.
Prediction, geocentre to about 1": 2026-12-24.2 UTC RA 208.3740, Dec +17.7582 (1 sigma 0.9" x 0.5"). 2027-01-15.3 RA 208.6094, Dec +17.9197.

## Positions
ICRS degrees. **The DECam times in this table are exposure ends, 23 to 98 s late (found by the reviewer). Use `peak3_astrometry_v2.json`, which has the middle of each exposure and the 2024 image.** DECam positions are tied to the Legacy Surveys star catalog, magnitudes (AB) too. The error is one sigma per axis, used in the fit.

| Image | UTC | RA | Dec | Error (") | Mag |
|---|---|---|---|---|---|
| c4d_170316_070319 z | 2017-03-16T07:02:30.8 | 194.730710 | 24.709382 | 0.06 | 21.47 +- 0.07 |
| c4d_170329_051349 g | 2017-03-29T05:12:59.2 | 194.478908 | 24.828043 | 0.11 | 23.25 +- 0.12 |
| c4d_170329_051504 r | 2017-03-29T05:14:13.6 | 194.478812 | 24.828033 | 0.08 | 22.25 +- 0.08 |
| c4d_170522_013310 g | 2017-05-22T01:32:16.4 | 193.510726 | 24.931951 | 0.15 | 23.24 +- 0.13 |
| c4d_180214_080406 r | 2018-02-14T08:05:07.3 | 196.553749 | 23.804177 | 0.06 | 22.23 +- 0.07 |
| c4d_180314_062626 r | 2018-03-14T06:27:24.1 | 196.140397 | 24.143535 | 0.10 | 22.40 +- 0.10 |
| c4d_180314_062753 g | 2018-03-14T06:30:19.1 | 196.140333 | 24.143510 | 0.13 | 23.10 +- 0.12 |
| c4d_210220_090216 i | 2021-02-20T09:03:31.1 | 200.537691 | 22.166594 | 0.06 | 21.78 +- 0.05 |
| c4d_210601_010217 i | 2021-06-01T01:05:27.8 | 198.800931 | 22.697414 | 0.06 | 21.85 +- 0.06 |
| c4d_210601_010557 i | 2021-06-01T01:09:07.7 | 198.800893 | 22.697386 | 0.09 | 21.76 +- 0.07 |
| CFHT u stack, 2496200 to 2496203 | 2020-06-21T06:55:41 | 197.300249 | 23.097351 | 0.25 | 25.3 |
| CFHT u stack, 2500352 to 2500361 | 2020-07-13T06:26:34 | 197.308150 | 22.836827 | 0.25 | 25.4 |

Times came from the CADC SSOIS list, which already gives the middle of the exposure; half the exposure was added by mistake. With the right times the orbit changes by less than its errors. Pictures: `peak3_decam.png`.

## How it was found, in order
1. Sector 23 peak, z 10.2. The orbit from that sector alone put the object on S50 cam1 ccd2 only.
2. Blind slow search of S50: hit at x 1306.5, y 211.9, z 6.67, inside the predicted box. Best track of the ordinary orbits (e < 0.6). Shifted bundles do as well in 3% of cases, so this link alone was not proof.
3. Joint orbit of both sectors: r 42.4 au (42.0 to 42.8), i 27.88. Backward orbits dropped out.
4. CFHT u, June and July 2020. Two nightly stacks above 5 sigma fit one orbit. Eight nights together: S/N 9.0; 200 shifted places reach 8.7 at most, p 0.005.
5. DECam 2021 at the joint orbit: sources in all three images. The orbit from TESS and CFHT alone predicts them to 0.5" and 0.2" (predicted errors 1.7" to 3.7").
6. DECam 2018, rule and positions written first: pass, below.
7. DECam 2017 and 2016, rule and positions written first: pass, below.

## Rules and results
**Rule for steps 4 and 5** (10:38 UTC): S/N 5 or more inside the 95% region, absent on other nights, in at least two images that fit the joint orbit. In step 4 the nightly stacks were counted as images; single CFHT exposures do not reach 5, except one.

**Rule for steps 6 and 7** (10:58 and 11:04 UTC): S/N 5 or more inside the 95% ellipse, below 3.5 at that place in every image of another night, star-like, one orbit for all. An image counts only at 5-sigma depth r 22.9, g 23.8 or z 22.2, or deeper.

| Image | Predicted 1 sigma (") | Measured minus predicted (") | S/N | Same place, other nights | Result | Passes at 50 shifted places |
|---|---|---|---|---|---|---|
| 2018-02-14 r | 5.0 x 3.8 | 0.3, 0.2 | 15.3 | at most 2.3 (11 images) | pass | 2 |
| 2018-03-14 r | 6.4 x 5.0 | 0.9, 0.0 | 9.4 | 1.7 (10) | pass | 1 |
| 2018-03-14 g | 6.4 x 5.0 | 0.6, -0.1 | 7.8 | 1.7 (10) | seen; image about 0.2 mag too shallow to count | 0 |
| 2017-03-16 z | 0.37 x 0.20 | -0.3, 0.1 | 13.7 | 2.4 (12) | pass | 0 |
| 2017-03-28 g | 0.42 x 0.22 | - | - | catalog source there, S/N 25.9 | **fails**: a fixed source lies 0.3" away | 0 |
| 2017-03-29 g | 0.42 x 0.22 | 0.1, 0.0 | 7.1 | 1.4 (12) | seen; about 0.2 mag too shallow | 0 |
| 2017-03-29 r | 0.42 x 0.22 | -0.3, 0.1 | 12.3 | 1.4 (12) | pass | 0 |
| 2017-05-22 g | 0.58 x 0.22 | -0.3, 0.1 | 7.6 | 2.1 (13) | seen; about 0.1 mag too shallow | 0 |

Counted strictly, 4 images on 4 nights pass. Three more show the source but were too shallow to count. One is blended. No image that was deep enough shows an empty place.
Pixels could not be reached for: DECam 2018-02-13 g, 2017-03-29 r (first of two), 2016-02-29 z, 2021-03-25 i. Not tried: HSC 2018 and 2024, CFHT 2024 and 2025, DECam 2015 and 2023 to 2025.

## Attempts to break it
- **Motion within a night.** The two exposures of 1 June 2021 are 3.7 min apart. Shift 0.16" +- 0.10", or 2.6 +- 1.6"/h; the orbit predicts 0.11". A main-belt asteroid at 30"/h would move 1.8". Excluded.
- **Shape.** Widths agree with the stars in the same image: 1.79 against 1.80 px, 2.42 / 2.58, 1.83 / 1.74, 2.48 / 2.52 and 3.02 / 3.06. The g images are too faint for a useful shape. On 2021-02-20 a cosmic-ray trail ends about 2" from the source; the source itself is round.
- **Other sources that night.** In the 2018-03-14 r and g pair (0.0445 sq deg) three sources appear in both images and not in the Legacy catalog: this one and two much brighter ones that were not examined. Chance of one such inside the 95% ellipse: about 4 in 10,000. The same count for the June 2021 pair does not work, because the catalog was made with those images and seems to contain the object.
- **DECam alone.** Without CFHT and TESS: a 45.688 +- 0.003, e 0.164, i 27.878, chi2 8.7 for 20 numbers.
- **TESS on the ground orbit.** S/N 10.04 (S23) and 6.64 (S50), against 10.20 and 6.67 at the free maxima.

## Brightness
- g 23.2, r 22.3, i 21.8, z 21.5: a red object. From g and r, **V is about 22.7**. H about 6.5 (no phase term).
- **An earlier note of mine said V about 23. That was wrong.** It used a rough scale and assumed no colour.
- TESS flux: 0.278 +- 0.027 e/s (T 21.83) in S23 and 0.197 +- 0.028 e/s (T 22.20) in S50. With your correction of 0.45 mag, T is 21.4 and 21.75. The i magnitude and an assumed T = i - 0.35 give T about 21.45. So TESS and the ground agree within the errors.
- The apparent conflict came from the fixed V - T = 0.65 in `vet.py`. For this colour V - T is about 1.2. **For red objects our V is about 0.5 mag too bright** after the 0.45 correction.
- S50 is fainter than S23 by 0.37 +- 0.19 mag. This may be chance, a light curve or a neighbour star; not studied.

## Known-object checks with the final orbit
- MPCORB (23 December 2026): no orbit within 3 au in a, 0.7 deg in i and 2.5 deg in node.
- 3,117 recently reported orbits and JPL-only objects (worker D's supplement, rebuilt here): none similar. The nearest, 2026 EX176, was at RA 221 in April 2020.
- MPC isolated tracklets, 2004 to 2026: 170,340 observations in RA 11h to 14h, Dec +10 to +40; none within 20" of the path or its error.
- Han et al. 2026 list no detection in S23 cam1 ccd2 or S50 cam1 ccd2.
- **Not possible or not done:** the MPC does not offer all observations as one file; TESS TNO-1, 3, 4, 6, 8 to 11 and the MIT candidates have no published node, so they were compared by a, e, i only (none agrees); SkyBoT; embargoed lists; very recent MPECs.

## Failures and doubts
- **CFHT is uneven.** The night of 20 June 2020 is the deepest but gives only S/N 2.9, where the mean brightness (u about 25.6) predicts about 6.5. Another night gives nothing because the place is masked. I have no explanation. The DECam-only orbit does not depend on CFHT.
- **ZTF.** +-20 d: S/N 8.7, p 0.07, no detection. +-45 d: p 0.006, which met the rule set for it, but three nearly blank images carried 63% of the weight. That result is invalid.
- The first pass over the CFHT images was swamped by cosmic rays. Rejection of single-exposure outliers was added after seeing that, before any candidate was singled out.
- Orbit errors assume Gaussian position errors of 0.06" to 0.25".

Rules with times are in `peak3_rules.txt`.
