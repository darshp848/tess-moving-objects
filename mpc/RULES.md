# Rules for measuring A2, A13 and A14 again (session mpc-1)

Written 2026-12-24 21:04:29 UTC, 24 December 2026 (machine clock), before this session opened a pixel. The old notes were read first, so the places, S/N values and doubts of the old measurements were known. These rules are therefore not blind. The second code is: its writer gets only image names and places rounded to about 1 arcsec (`mpc/inputs/`).
Nothing is sent to anyone.

## Which images
Every single exposure in which the object was claimed: `mpc/inputs/<object>_exposures.csv`. Sums of images (ZTF, Mt Lemmon, Pan-STARRS nights) are not reported; they go to `excluded` as groups. Stations, from the MPC list read today: W84 Cerro Tololo-DECam; V00 Kitt Peak-Bok (BASS); 695 Kitt Peak (Mayall, Mosaic3); T14 Canada-France-Hawaii Telescope, Maunakea; F51 Pan-STARRS 1, Haleakala; 645 Apache Point-Sloan Digital Sky Survey.

## An exposure passes if all of these hold
1. S/N at least 5 in that image alone: fitted flux divided by the scatter of the same fit at blank places near by (at least 100) or of planted copies. Search radius 1.5 arcsec around the listed place.
2. Star-like: fitted width 0.7 to 1.4 times that of the stars of the chip. For S/N under 8 the central 95% range of planted copies of the same S/N is used instead if it is wider.
3. Nothing (S/N under 3.5 within 1 arcsec) at the same sky place on at least two other nights, in images deep enough to show the object at S/N 5. Fewer than two such nights: a deep catalogue with no source within 1.5 arcsec to 1 mag fainter can stand in, but the position is marked "catalogue only" and that is a named doubt.
4. No blend: no other source within 1.5 times the seeing (FWHM) that has more than 10% of its flux.
5. No edge: at least 3 FWHM and at least 10 pixels from the chip edge, and no masked pixel inside 1 FWHM of the centre.
6. No cosmic ray: no pixel within 1 FWHM stands more than 5 sigma above the fitted star shape.

Failing exposures go to `excluded` with the clause and the numbers. An exposure that passes 1 to 6 but does not fit the orbit stays in the table and is named.

## Measuring
- Gaia DR3 stars, proper motion (and parallax where given) carried to the date. At least 15 stars, otherwise the exposure fails. Order of the plate model: chosen by the stars alone (leave-one-out scatter), never by the object's residual.
- Star shape of the same chip fitted to the object. RA times cos Dec for errors.
- Error per axis = root sum of squares of (a) centroid error, from planted copies, (b) tie error at the place, (c) floor 0.020 arcsec in r, i, z and 0.040 arcsec in g, for color, plate model and star shape. Not changed after the orbit fit.
- Reported place: the first code's. Not the mean. If a fault is found in it, the fault is mended and the change is stated.
- Second code more than 0.1 arcsec or more than 2 sigma (of the reported error) away in either axis: look for the reason and write it down. Unresolved: the position goes to `excluded`.

## Time
Middle of the exposure from the archive's own field, checked against start + half the exposure (+ shutter travel where documented). Agreement within 1 s or explained. A known asteroid measured in at least one exposure per telescope against JPL Horizons; the time error that this would have shown (3 sigma) is stated. No asteroid measured for a telescope: a named doubt.

## Brightness
Only against Pan-STARRS DR2 mean PSF magnitudes in the same band (g, r, i, z) with at least 8 stars of the same chip, g-r 0.4 to 1.2. Otherwise empty. No conversion from other bands.

## Orbit
Reported positions only; Sun, planets, light time, the real place of the telescope. Fits if the chi-square probability is at least 0.01. Residuals over 3 sigma are named. Each night left out in turn. Then TESS is compared. A known distant object is repeated with the same program first (within 0.05 arcsec of Horizons).

## Verdict
- **Not ready:** fewer than three nights pass, or no orbit fits, or a known object or somebody else's isolated tracklet matches ("do not report as unknown"), or a difference between the codes on more than a quarter of the positions stays unexplained.
- **Ready with a named doubt:** none of these, but any doubt named above holds, or a list could not be searched.
- **Ready:** none of both.
