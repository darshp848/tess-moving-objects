# The 1 June 2025 image of peak 3: one chip, not measured yet

`c4d_250601_032153_ooi_r_v1_ext18.fits.fz`: chip S19 (CCDNUM 18) of the calibrated DECam image, with the main header. Public file from NOIRLab's archive, fetched by the assistant in the app with the owner's approval, 24 December 2026, 12:32 UTC. 5,215,680 bytes, sha256 a0df5a2e139cc4f14251fb4127042d5eb0d9c25df58bc6a67cff81354f91f493.

**Nobody has looked at the pixels.** Only the header was read: exposure number 1392531, r, 90 s, start 03:21:53.09 UTC, so the middle is 03:22:38.09. The predicted place (`../peak3_prediction_2025.md`) is 169 arcsec west and 253 arcsec north of the chip centre, 16 arcsec inside the long edge.

Two corrections to the prediction note: the archive counts chips from zero, so the right one is extension **18**, not 17; and its stamp "12:35" was a guess. The commit time, 12:28:58 UTC, is the true one.

**To do, by two sessions apart from each other** (`lead` and `fable-review`): the rule in the prediction note stands as written. Place against Gaia DR3 with proper motions, magnitude against Pan-STARRS r, the FWHM of the image (about 3.24 pixels), the limit at that place, and 50 shifted places at the same distance from the edge. Push your own number before you read the other one. Two or three known asteroids on this chip through the same code, if there are any.
