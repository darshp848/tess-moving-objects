# Peak 3: an independent, blind measurement of the 11 DECam positions (session R)

24 December 2026. Private. Nothing was sent or submitted to anyone.

## What I did

1. **Prediction.** `orbit.py`: my own propagation of the state given in the task (Sun and 8 planets from the local DE440s file, DOP853),
   topocentric at the Blanco telescope, light time iterated. Check: geocentric 2026-12-24.2 gives 208.37398 +17.75815 (task: 208.3740 +17.7582).
2. **Images.** `find_exposures.py`, `fetch.py`. Real CCD pixels: the community-pipeline calibrated single-CCD images with full headers and
   data-quality masks, served by the Legacy Surveys viewer (`www.legacysurvey.org/viewer/image-data/<layer>/decam-<expnum>-<ccd>`).
   Ten are in layer `ls-dr10`. The 2024-04-01 image I found in the `ls-dr11` CCD list: exposure 1285454, chip N21, i, 90 s (DELVE field).
3. **Time.** From each image's primary header: OPENSHUT + EXPTIME/2.
4. **Stars.** Gaia DR3 `gaia_source` within 0.19 deg of the chip centre, moved from 2016.0 to the image date with proper motion and
   parallax (observer position from astropy). Stars without proper motions are dropped. Source: the ESA archive (`gea.esac.esa.int`) for all chips. It answered 503 once during the work; the code can fall back to the copy at
   NOIRLab Data Lab (`gaia_dr3.gaia_source`), but the final run did not need it. Each record in the JSON says which source was used.
5. **Centroids.** `measure.py`. Stars and object with the same estimator: circular Gaussian of fixed width (width from bright clean stars
   of the same chip) plus flat background, masked pixels left out. 53 to 110 Gaia stars matched per chip.
6. **Tie.** Adopted: 6-parameter linear fit to Gaia of star positions within 6 arcmin of the object (21 to 57 stars, rms 0.008 to 0.049 arcsec per axis),
   3-sigma clipping, error floor set so reduced chi-square is 1. Pixel positions first go through the header's TPV distortion polynomial; its zero
   point, scale and rotation are refitted, so the pipeline's calibration is not trusted (three 2018 headers say WCSCAL "Failed"; the tie is fine there).
   Cross-checks: the same over the whole chip (linear and quadratic), and plain pixels to Gaia without the header (linear within 4 arcmin, quadratic over the chip).
   They agree with the adopted place to 0.03 arcsec; the spread is in the tie error.
7. **Object.** Highest peak within 5 arcsec of the prediction, same Gaussian fit. All 11 found, 0.06 to 0.22 arcsec from the predicted place.
   Centroid error: the larger of the fit error and the scatter of 80 injected copies of the same flux placed at random sub-pixel places on empty sky nearby and refitted after a peak search.
8. **Errors.** Centroid part and tie part are given apart and combined in quadrature. Tie part = formal error of the fit at the object's place,
   spread between tie models, and a colour (atmospheric dispersion) term for an assumed BP-RP of 1.25 +- 0.3. Totals: 0.03 to 0.12 arcsec per axis; the centroid dominates everywhere.
9. **Magnitude.** Same Gaussian flux for stars and object; zero point from Legacy Surveys DR10 point-source magnitudes (DECam system, AB) of 42 to 96 tie stars, scatter 0.01 to 0.02 mag.
10. **Same place on other nights.** `empty_check.py`: for each of the 8 nights, forced photometry at my measured place in up to 3 images of other nights (longest r, i, z first).
    24 images: forced S/N between -1.8 and +2.3. Empty.
11. `assemble.py` writes `my_positions.json` (sha256 ccde905e..., 12:46 UTC) and `stamps.png`.
12. Only then: `fit_orbit.py` (`my_orbit.json`), `compare.py` (`compare.md`, `compare.json`), and the 2025 image test (`rule_2025.txt` written first, `test_2025.py`, `result_2025.json`).

## Results in short

- All 11 measured. S/N 6.8 to 19.1. One orbit fits my 11 positions: chi-square 11.6 for 16 degrees of freedom.
- Against the lead's final file: rms difference 0.007 arcsec (RA) and 0.010 (Dec), largest 0.021 arcsec, largest 0.21 combined sigma. Same pixels, so this tests the method, not the noise.
- Times agree to 1.3 s (different header keyword), worth 0.001 arcsec.
- 2025 image: a faint source 0.28 arcsec from my predicted place, S/N 4.8 against my line of 5: no decision by my rule. See `compare.md`.

## What failed or was not available

- `astroarchive.noirlab.edu` does not answer from this machine. Not worked around. The 11 images came from the Legacy Surveys viewer; the 2025 chip is the copy on `origin/lead`.
- `vizier.cds.unistra.fr` answered "Page unavailable" and `tapvizier.cds.unistra.fr` reset the connection, so no Pan-STARRS magnitudes; Legacy Surveys DR10 was used instead.
- `gea.esac.esa.int` gave 503 once; the final run got every chip from it.
- CADC and Data Lab image lists hold no DECam image of 2024-04-01 (looked; not needed in the end).

## Warnings on single images (also in the JSON)

- 2018-03-14 r and g: object 62 and 71 px from the chip edge; header OPENSHUT is 1.3 s before DATE-OBS.
- 2021-02-20: a cosmic-ray track, masked, passes 3.4 px from the centroid.
- 2021-06-01 (both): a second, fixed source 2.5 arcsec away (S/N 7).
- 2021-06-01 S3 and 2024-04-01: object 124 and 76 px from the chip edge.
- 2024-04-01: 0.3 to 0.4 mag brighter in i than in 2021.

## Not checked

- Colour and magnitude trends of the tie beyond one linear colour slope per image (largest: -0.06 arcsec per mag of BP-RP in Dec, g band; shift for the object below 0.015 arcsec, not applied).
- CCD edge effects, tree rings, brighter-fatter. Trailing. Differential refraction across the exposure.
- Whether OPENSHUT or DATE-OBS is the true opening time.
- Other nights were checked in at most 3 images per place, not all listed ones; for 2024 and 2025 only z-band images.
- The CFHT stacks. Known-object lists. The phase curve.
- The 5-sigma limits in `my_positions.json` under `same_place_other_nights` come from header zero points and are rough.
