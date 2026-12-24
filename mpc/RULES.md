# Rules for measuring A19, A27 and A32 again (session mpc-3)

Written 24 December 2026, 21:05 UTC by the machine's clock, before any pixel was measured by this session. Submit nothing, contact nobody. No astronomer has checked any of this.

**What I knew when I wrote this:** the older notes, with their places, S/N values, widths and flags. So these rules are not blind. In particular I knew that one image of A32 (5 May 2018) has the object 16 pixels from the chip edge, one of A27 (3 September 2018, second) 25 pixels, that three later A32 images carry flags, and that one g image of A19 gave a poor fit. The search itself is not repeated here; this is a new measurement of claimed places.

## Images
- Every single exposure named in the older notes. No sums. DECam is W84. CFHT MegaCam is used only for A27 (25 August 2017), with the code taken from the list of the Minor Planet Center.
- Source of pixels: calibrated DECam chips and their quality masks from the public Legacy Surveys viewer (DR10, else DR11). `astroarchive.noirlab.edu` resets every connection from this machine; it is not worked around. The Data Lab list was asked shortly before this file was written and holds nothing at these places after 2019. Images that no open route serves are listed under "excluded" with that reason. They are not reported from another session's numbers.

## A position is kept only if all of these hold
1. **S/N at least 5** in the single image: flux of the fitted star shape divided by its error, where the error comes from the scatter of the same fit at blank places on the same chip.
2. **Star-like:** fitted width 0.70 to 1.40 times that of the stars of the chip; axis ratio below 1.6, unless stars of the same brightness planted in the image are as elongated in more than 5% of cases.
3. **Not fixed:** at that sky place S/N below 3.5 within 1.0 arcsec on at least two other nights, on images deep enough that the object at its measured brightness would reach S/N 5 (same or neighbouring band; say which).
4. **No blend:** no fixed source within 2.0 arcsec that is brighter than 2.5 magnitudes below the object. Between 2 and 3 arcsec it is named as a doubt.
5. **Edge:** the whole fit box (at least 8 pixels each way) lies on the chip. Within 30 pixels of the edge the position is kept with a named doubt and an added error (half the change between two fit boxes).
6. **Defects and cosmic rays:** no pixel flagged bad, saturated, bleed trail, cosmic ray or streak within 4 pixels of the center. The flag "seen in only one of several exposures" (code 7 of these masks) is expected for a moving object. It is named, and it does not reject by itself. No single pixel may hold more light than the star shape allows by 5 sigma.
7. **Star tie:** at least 15 Gaia DR3 stars, proper motions carried to the date.

A position that fails is listed with its reason, and also with its residual from the orbit, so that a reader sees whether it was dropped because it spoils the fit.

## Error per axis
Square root of the sum of squares of: (a) centroid error from planted copies or the fit; (b) tie error: star scatter divided by the root of the star count, with the larger number for a model with more terms; (c) color refraction of the air: in g and r at airmass above 1.2, half of the estimated shift; (d) a floor of 0.02 arcsec for what I cannot name. Each is given in the notes.

## Second code
A subagent that gets only image names, chip names and rounded places (about 2 arcsec) writes its own code and does not open the notes, the older results or the first code. Difference above 0.1 arcsec, or above 2 sigma of the larger centroid error, on either axis: the reason is looked for and written down, the two are not averaged. The reported place is always that of the first code, unless a fault is found in it.

## Time
Middle = header start (DATE-OBS) plus half of EXPTIME. Compared with OPENSHUT, MJD-END and, where another session wrote it down, the archive's own middle. Then known asteroids in the same exposure, any chip, against JPL Horizons for W84: offset along the motion divided by the speed is the time error. The error of the asteroid's own orbit and of its centroid limits this test; the time error that would have shown at 3 sigma is stated for each exposure. An exposure with no usable asteroid says so.

## Brightness
Only against Pan-STARRS DR2 stars in the same image and band (g, r, i, z), color g-r 0.3 to 1.2, at least 8 stars, else the median of fewer than 8 is not used and the field stays empty. Pan-STARRS ends near declination -30: images south of that get no magnitude.

## Orbit
Reported positions alone, no TESS: Sun, eight planets, light time, W84. A known object at a similar distance goes through the same program first, with places from JPL Horizons at the same times. Then each night left out in turn. **An orbit passes** if chi2 has a probability above 0.01 and no left-out night misses by more than 3 combined sigma. TESS is compared afterwards and never used for the reported orbit.

## Known objects
Orbit file and daily update of the Minor Planet Center (24 December 2026), the isolated tracklets by place and motion, JPL's service at the reported times, SkyDex and OrbitSift. Each check must find one known or planted object. SkyBoT (IMCCE) does not answer this machine.

## Verdict
- **Ready:** at least three nights kept, orbit passes, the two codes agree everywhere kept, no listed object.
- **Ready with a named doubt:** as above, with a doubt an MPC reader should know.
- **Not ready:** anything else. If isolated tracklets of others fit: **do not report as unknown**.

## Added on 24 December 2026, 21:31 UTC, after the measurements of A27 (says why)
- **Color term in the star tie of the three CFHT images.** The rules named refraction only for g and r. In the wide filter gri of MegaCam at airmass 1.47 stars shift by about 0.09 arcsec per magnitude of BP-RP; without a color term they scatter by 0.046 arcsec, with it by 0.009. Both codes, neither knowing of the other, put the term in. The place moves by 0.05 to 0.08 arcsec. No threshold was changed, and no image was kept or lost by this.
- **CFHT time:** the middle between SHUTOPEN and SHUTCLOS of the header, 3.3 s later than UTC-OBS plus half the exposure. The object moves 0.002 arcsec in that time.
