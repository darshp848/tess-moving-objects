# Peak 3: one more DECam image, 1 June 2025. Prediction written before any pixel was seen

Written by the assistant in the app, 24 December 2026, 12:35 UTC. Nobody in this project has opened this image.

**The image.** c4d_250601_032153 (r, 90 s, proposal 2019A-0305, exposure number 1392531), middle of the exposure 2025-06-01 03:22:38.09 UTC, public since 31 May 2025. Calibrated file `c4d_250601_032153_ooi_r_v1.fits.fz`, md5 `282ac50301481abd7ead3027fc88bb61`, chip in extension 17. The archive's own chip list puts the place on that chip. The same query finds the 2024 image on extension 51 (control).

**Predicted place**, from the state vector in `peak3_astrometry_v2.json` with separate code (`code/exact_place.py`: Kepler orbit about the barycentre, observer from JPL Horizons, light time once): **RA 204.161369, Dec +20.273472**. On the 11 measured images this code leaves at most 0.15 arcsec. The place is 16 arcsec (about 60 pixels) inside the long edge of the chip.

**Rule.** Pass: a star-like source with S/N of at least 5 within 0.5 arcsec of the predicted place, r between 21.9 and 22.7, and nothing at S/N 3.5 or more at that place in any image of another night. Fail: the image reaches r 23.0 at 5 sigma at that place and shows nothing within 1 arcsec. Anything else, such as edge glow or a bad column: no decision.

**Not usable:** the second image of that night (03:28:43) misses the object by about 1 arcmin; 2017-03-28 05:12:34 g puts it 3 arcsec from a chip edge; 2023-05-09 and 2017-03-29 05:06 put it off the chips.

**Other images of the single nights.** The archive's list of DECam exposures for 2013 to 2026 (all proposals, within 1.15 deg of the path) holds no second image of the object on 2017-03-16, 2017-05-22, 2018-02-14, 2021-02-20 or 2024-04-01. Other cameras in that archive: none useful. CFHT, Subaru and others were not part of this search.
