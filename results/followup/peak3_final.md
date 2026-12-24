# Peak 3: final positions and brightness (11 DECam images)

24 December 2026. Measured from 12:15 to 12:40 UTC. Private. Nothing was sent to anyone. All numbers: `peak3_final.json`. Code: `code/peak3_final/`.

**Answer.** Two separate codes agree to 0.03" or better in every image. One orbit fits all 11 positions: chi2 12.8 for 22 numbers and 6 parameters (a fit this bad or worse is expected 69% of the time). The 2021-02-20 position now rests on 52 to 64 Gaia stars, and its error is 0.025" per axis.

## Positions
ICRS degrees. The error is one sigma per axis; E is measured on the sky (RA times cos Dec).

| Image | Exp. | CCD | Mid-exposure UTC | RA (deg) | Dec (deg) | Error E, N (") |
|---|---|---|---|---|---|---|
| c4d_170316_070319 | 630796 | N5 | 2017-03-16 07:00:53.4 | 194.7307108 | +24.7093856 | 0.041, 0.042 |
| c4d_170329_051349 | 634867 | N6 | 2017-03-29 05:12:05.3 | 194.4789054 | +24.8280330 | 0.108, 0.093 |
| c4d_170329_051504 | 634868 | N6 | 2017-03-29 05:13:50.6 | 194.4788057 | +24.8280315 | 0.051, 0.050 |
| c4d_170522_013310 | 650116 | S3 | 2017-05-22 01:31:07.0 | 193.5107269 | +24.9319493 | 0.094, 0.109 |
| c4d_180214_080406 | 721226 | S4 | 2018-02-14 08:04:36.9 | 196.5537455 | +23.8041642 | 0.032, 0.035 |
| c4d_180314_062626 | 730194 | S14 | 2018-03-14 06:26:55.1 | 196.1403812 | +24.1435264 | 0.083, 0.080 |
| c4d_180314_062753 | 730195 | S14 | 2018-03-14 06:29:06.1 | 196.1403167 | +24.1435155 | 0.098, 0.100 |
| c4d_210220_090216 | 966793 | N21 | 2021-02-20 09:02:53.6 | 200.5376837 | +22.1665864 | 0.025, 0.025 |
| c4d_210601_010217 | 1003721 | N18 | 2021-06-01 01:03:52.8 | 198.8009275 | +22.6974046 | 0.045, 0.048 |
| c4d_210601_010557 | 1003722 | S3 | 2021-06-01 01:07:32.7 | 198.8008904 | +22.6973819 | 0.062, 0.061 |
| c4d_240401_041621 | 1285454 | N21 | 2024-04-01 04:17:06.1 | 203.9334246 | +20.7709538 | 0.039, 0.035 |

## Quality

| Image | Filter | Mag (AB) | S/N | Seeing (") | Gaia stars A / B | Star scatter A, E and N (") | Star-tie error E, N (") | A minus B, E and N (") | Residual E, N (") | Residual / error |
|---|---|---|---|---|---|---|---|---|---|---|
| 170316_070319 | z | 21.39 +- 0.08 | 14.5 | 1.09 | 38 / 34 | 0.004, 0.005 | 0.013, 0.013 | +0.017, +0.013 | -0.028, +0.023 | -0.7, +0.6 |
| 170329_051349 | g | 23.28 +- 0.18 | 6.0 | 1.45 | 51 / 49 | 0.007, 0.011 | 0.015, 0.021 | -0.026, +0.011 | +0.173, -0.021 | +1.6, -0.2 |
| 170329_051504 | r | 22.29 +- 0.10 | 10.5 | 1.15 | 59 / 52 | 0.008, 0.013 | 0.013, 0.013 | -0.000, -0.005 | -0.072, -0.061 | -1.4, -1.2 |
| 170522_013310 | g | 23.25 +- 0.14 | 7.6 | 1.49 | 52 / 38 | 0.008, 0.012 | 0.011, 0.016 | +0.000, +0.001 | +0.140, -0.030 | +1.5, -0.3 |
| 180214_080406 | r | 22.18 +- 0.08 | 14.7 | 1.03 | 66 / 55 | 0.007, 0.011 | 0.012, 0.012 | -0.008, +0.009 | +0.007, +0.024 | +0.2, +0.7 |
| 180314_062626 | r | 22.39 +- 0.11 | 9.8 | 1.33 | 60 / 52 | 0.008, 0.009 | 0.014, 0.021 | +0.002, +0.002 | +0.096, +0.055 | +1.1, +0.7 |
| 180314_062753 | g | 23.13 +- 0.15 | 7.5 | 1.59 | 58 / 48 | 0.009, 0.014 | 0.018, 0.022 | -0.008, -0.008 | -0.024, -0.043 | -0.2, -0.4 |
| 210220_090216 | i | 21.76 +- 0.06 | 20.4 | 1.06 | 64 / 52 | 0.009, 0.006 | 0.011, 0.011 | -0.008, -0.006 | +0.008, +0.002 | +0.3, +0.1 |
| 210601_010217 | i | 21.85 +- 0.07 | 15.6 | 1.30 | 67 / 56 | 0.009, 0.008 | 0.011, 0.011 | -0.007, +0.016 | -0.015, -0.011 | -0.3, -0.2 |
| 210601_010557 | i | 21.75 +- 0.08 | 14.8 | 1.55 | 58 / 50 | 0.009, 0.011 | 0.013, 0.013 | +0.009, -0.013 | -0.038, -0.040 | -0.6, -0.7 |
| 240401_041621 | i | 21.47 +- 0.07 | 16.3 | 1.23 | 72 / 60 | 0.011, 0.008 | 0.013, 0.013 | -0.001, +0.010 | +0.001, +0.005 | +0.0, +0.2 |

- "Star scatter" is the RMS of the Gaia stars after the fit of code A. Values for code B are in the JSON file.
- Final minus version 2 is at most 0.06" in each axis.

## Method
- **Images.** Calibrated single CCDs with their masks and weights, from the Legacy Surveys viewer (DR10; DR11 for 2024).
- **Code A.** Centroid with a Gaussian window. Own plate solution from pixels to sky: cubic polynomial over the whole CCD, outliers rejected. Stars moved with proper motion and parallax.
- **Code B.** Star shape built from bright stars on the same CCD, then fitted to the object and the stars. Stars found on the image first. Distortion from the image header, plus a robust linear correction to Gaia. Proper motion only, no parallax.
- **Both** use Gaia DR3 from the ESA archive, moved from 2016.0 to the image date.
- **Colour.** The object was low in the sky (airmass 1.65 to 1.80), so air shifts blue and red stars differently: 0.06" to 0.09" per magnitude of colour in g, 0.02" in r, about 0.01" in i. Both codes fit this and give the place for a star of the object's colour (assumed BP-RP 1.2, g-r 0.95). The spread of the g positions of the stars falls from about 0.04" to 0.012".
- **Final position:** plain mean of A and B, decided before the orbit was fitted.
- **Errors.** 240 copies of the object were added to each image at blank places and measured by both codes. Their scatter is the centroid error. Added to it: star fit, half the change when the plate model is changed, 0.2 mag doubt in colour, and 0.01" for the rest. The centroid error dominates.
- **Brightness.** Code B flux, tied to 41 to 79 Legacy Surveys DR10 point sources in the same CCD and filter. AB magnitudes in the DECam system. The aperture values of code A agree within 0.2 mag.
- **S/N** is the flux divided by the scatter of the added copies.
- **Times.** Middle of the exposure: header DATE-OBS (equal to MJD-OBS) plus EXPTIME/2. MJD-END gives the same. They equal the NOIRLab archive values to 1 ms. Both come from the same camera clock, so this does not test the clock. One second of error would move the object by about 0.001".
- **Site.** MPC code **W84**, "Cerro Tololo-DECam", in the MPC list read today: longitude 289.193580, rho cos phi 0.865572, rho sin phi -0.499793. Code 807 is the general Cerro Tololo entry and is not the right one here.

## Orbit
Sun, planets, Moon and Pluto from DE440s; seen from W84; light time included. No TESS and no CFHT data. Epoch JD 2458941.25 TDB, ecliptic J2000.

| | a (au) | e | i (deg) | q (au) | node (deg) | peri (deg) | M (deg) |
|---|---|---|---|---|---|---|---|
| Around the Sun | 45.6869 | 0.16362 | 27.87784 | 38.2118 | 98.6450 | 159.580 | -53.757 |
| Error | 0.0011 | 0.00002 | 0.00001 | 0.0010 | 0.0002 | 0.006 | 0.005 |
| Around the barycentre | 45.6479 | 0.16091 | 27.87426 | 38.3027 | 98.4738 | 159.394 | -53.741 |

- Distance from the Sun at the epoch 42.182 au. Next perihelion about 2066.
- Code A alone gives chi2 12.8, code B alone 13.3. The elements change by less than their errors.
- Each night left out in turn: its positions fall within 0.24" of the place predicted by the others, at most about 2 sigma.
- Largest residual: 0.17" E on 2017-03-29 in g (1.6 sigma), the faintest detection.

## Second exposures and other nights
**No second exposure covers the place on any of the five single-image nights.** Searched: Legacy viewer lists DR9, DR10 and DR11; the DR11 CCD table; the NOIRLab Data Lab image list; the CADC list. The Data Lab list has few images after 2019, so 2021 and 2024 rest on the other lists.

| Image | Result |
|---|---|
| 2015-04-10 z (two) | outside the field |
| 2015-04-11 z, 2016-02-29 z | in a gap, 20" and 16" from the nearest chip |
| 2017-03-28 g | 3" from a chip edge and blended with a fixed star. Not used |
| 2017-03-29 r (05:06) | 53" off the chip |
| 2018-02-13 g | 18" off the chip |
| 2021-03-25 i | 13' off the nearest working chip |
| 2023-05-09 i (exp. 1200539) | 96" off the nearest chip |
| CFHT 2024-07-27 r | a daytime test with no stars |
| CFHT 2024-07-27 r (second), 2025-06-18 r | do not cover the place |

**Not reached, and worth getting:**
- **DECam 2025-06-01, two r images of 90 s** (c4d_250601_032153 and _032758). They would give a second night with a pair and a longer arc. Predicted place at 03:22:38 UTC: RA 204.16134, Dec +20.27345, error 0.06" x 0.04".
- DECam 2025-07-16 r (c4d_250716_002326): RA 203.90714, Dec +19.85698. It may not be public yet.
- I do not know whether these places fall on a chip. The NOIRLab archive resets connections from this machine, and the Data Lab cutout service returned an error for the first one.
- Subaru HSC 2018-01-11 g (five of 120 s) and 2025-05-05 g (three of 60 s). As far as I know, the raw data need an account. Not tried.

## What is uncertain
- The cubic plate model of code A was chosen after a first look at both codes on six images. The first choice, a quadratic model near the object, differed by up to 0.035" near CCD edges. Half of that change is in the errors.
- On 2018-03-14 the object is only about 60 to 70 pixels from the CCD edge, and on 2024-04-01 about 75.
- On 2021-02-20 a cosmic-ray trail ends about 2" away. It is masked. Copies measured with the same mask show no shift above 0.004".
- The colour correction assumes that the object behaves like a star of the same g-r.
- The object is about 0.3 mag brighter in i in 2024 than in 2021. This may be a light curve. Not studied.
- Both codes use the same images, masks and Gaia stars, so A minus B does not test errors in those. The version 2 positions and the review orbit gave the starting places; the measured centroids do not depend on them.

## For the report form
- Three nights have two positions (2017-03-29, 2018-03-14, 2021-06-01). Five have one.
- `peak3_mpc_draft/draft1.psv` still holds the older positions, errors and magnitudes. Its star catalogue code is `Gaia3E` (EDR3). These positions use DR3, for which the MPC list has `Gaia3`.
- The MPC list of catalogue codes has no entry for the Legacy Surveys, so the magnitude source has to go in a comment.
