# Rules for finding A13, A19 and five more objects in other years (session arcs-1)

Written 2026-12-25 00:09:28 UTC by the machine's clock, before this session opened any image. I had read the older notes first (places, S/N and faults of the known images), so these rules are not blind to earlier results. They are blind to every image outside the known list. No astronomer has checked any of this. Nothing is sent to anyone.

Sources: `mpc/RULES.md` on branch `mpc-3` for a position, `link/RULES.md` on `link-1` and `tasks/link.md` for the link.

## Prediction
- Orbit from the single-exposure positions in `mpc/<object>.json`, with their errors. TESS places are compared, with 10 arcsec per axis; they are not put into the fit unless this file says so for an object.
- Test first: two known distant objects, positions from JPL Horizons at the same dates, stations and errors; the prediction for other years must meet Horizons within 3 sigma of its own error, or 0.1 arcsec.
- Search region: the 3-sigma ellipse with the errors of the fit made twice as large, and never less than 1.5 arcsec radius.

## Which images
Single exposures only. Expected S/N from the measured brightness (moved to the distance of the date) and the depth of the image. 5 or more: opened, highest first. 3 to 5: opened if time is left. Under 3: listed only. All that exist and cannot be reached are listed with exposure numbers.

## A position is accepted only if all of these hold
1. **S/N 5 or more** in the single image: flux of the star shape over the scatter of the same fit at 100 or more blank places of the same chip.
2. **Star-like:** width 0.70 to 1.40 of the stars of the chip; axis ratio below 1.6. Below S/N 8 the central 95% of planted copies may stand in.
3. **Not fixed:** at that sky place S/N below 3.5 within 1.0 arcsec on two other nights deep enough to show the object at S/N 5. If fewer exist, a deep catalogue or stack may stand in, and that is named "catalogue only".
4. **No blend:** no fixed source within 2.0 arcsec brighter than 2.5 magnitudes below the object. Between 2 and 3 arcsec it is named.
5. **Edge:** the whole fit box on the chip. Within 30 pixels of the edge: named, with an added error.
6. **Defects:** no pixel flagged bad, saturated, bleed, cosmic ray or streak within 4 pixels of the center ("seen in only one of several exposures" is allowed and named). No pixel holds more light than the star shape allows by 5 sigma.
7. **Star tie:** Gaia DR3, proper motions carried to the date, 15 stars or more. For resampled survey images, the tie is done again on Gaia stars.
8. **Time:** UTC middle of the exposure, checked with a known asteroid in the image where one is bright enough. If not checked, that is named.
9. **Second code:** a second session, with its own program and only a rounded place (2 arcsec), agrees within 0.1 arcsec or 2 sigma. If not, the reason is looked for and written down.

S/N 3.5 to 5 is listed as "weak" and never used in an orbit. An image that should show the object at S/N 7 or more and does not is reported as a miss, in the same table.

Error per axis: centroid, tie, half the estimated color shift in u, g and r at airmass over 1.2, and a floor of 0.02 arcsec (0.04 in u, g and unfiltered), summed in squares.

## The arc is called longer only if
(a) at least one accepted position is from a date outside the old arc, or fills a year without one; (b) one orbit fits all accepted positions with a chi-square chance of 0.01 or more and no residual above 3.5 sigma; (c) the expected number of unrelated sources that pass rules 1 to 6 in the search region, summed over all images opened for that object, is under 0.01. If (c) is not met, two accepted positions on different nights are needed.
A new position that spoils the fit is reported, not dropped. If a published position or orbit turns out wrong, `ALERT.md` is written at once.

## Chance
Control areas: places on the same chip, 20 arcsec or more from the ellipse. Count sources with S/N 5 or more, star-like, of a brightness within 1 magnitude of the object, that are absent on other nights.

## What changed
Fits with and without the new positions with `tools/splits.py` (branch `tools-1`): size and shape, 3-sigma range, and how far each group of nights can be moved with one orbit still fitting.

Changes come only as dated lines below this one.
