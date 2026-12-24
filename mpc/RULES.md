# Rules for the positions of A5, A11 and A24 (session mpc-2)

Written 24 December 2026, 21:04 UTC by the machine's clock, and pushed before any image was opened by this session.
The notes and results of earlier sessions on these objects had been read (places, S/N, widths, failed nights). So these rules are not blind to the earlier numbers. They are fixed before the new measurements. Nothing is sent to anyone.

## Exposures
1. Every single DECam exposure in which an earlier session claimed the object is listed, those that failed an earlier rule too. For A24 this includes the 23 further exposures of the lead's review.
2. If the exposure list of the Legacy Surveys viewer shows more exposures at the orbit place, they may be added. They follow the same rules and are marked "added".
3. Not reported: ZTF, Mt Lemmon, Bok and TESS places that rest on sums, and any single image of theirs under S/N 5. They are named in `excluded` as groups.

## An exposure passes if all of these hold
- **R1 Signal.** S/N at least 5: flux of the star-shape fit over its error, the error scaled to the real scatter of the pixels or of empty places near the source. Search radius for the source: 1.0 arcsec around the claimed place.
- **R2 Shape.** Fitted width 0.7 to 1.5 times the width of stars on the same chip, and reduced chi-square of the star-shape fit under 2.
- **R3 Empty on other nights.** S/N below 3.5 within 0.5 arcsec of the same sky place on at least two other nights, each deep enough to show a fixed source of this brightness at S/N 5 or more. The same band first; another band only if the depth holds for a normal color (g-r 0.6, r-i 0.3, r-z 0.5). A night with S/N 3.5 or more there fails the exposure, unless flagged pixels or the object itself explain it. That is then said.
- **R4 No blend.** No other source within 2 arcsec in deeper images or the Legacy Surveys catalog, unless it is at least 2.5 mag fainter.
- **R5 Chip.** At least 20 pixels from the chip edge. No flagged pixel (saturated, bad, cosmic ray) within one stellar width of the center.
- **R6 Star tie.** At least 15 Gaia DR3 stars on the chip, with proper motions carried to the date, scatter under 0.05 arcsec per axis after the fit.
- **R7 Time.** Middle of the exposure known from the header of the image, checked as below.

The orbit is not a rule. An exposure that passes R1 to R7 stays in the list even if it spoils the fit. A residual above 3 sigma is named.

## Position and error
- The place reported is that of code 1. Code 2 is given as a difference (code 2 minus code 1, arcsec, east times cos Dec, and north). No mean is taken.
- Error per axis: centroid error, tie error, and a floor of 0.02 arcsec, added in squares. The centroid error comes from artificial copies of the object in empty places of the same image, or from the fit if that is larger. In g the floor is 0.04 arcsec if no color term could be fitted.
- Code 2 differs by more than 0.1 arcsec, or by more than 2 of the reported errors, on either axis: look for the reason and write it. If no reason is found, the exposure stays with that doubt named, and its error is raised to the difference.

## Time
- Middle = header DATE-OBS (UTC) + EXPTIME / 2. Compared with MJD-OBS and MJD-END, and with the archive's own field for the middle if a source for it is open. `astroarchive.noirlab.edu` resets connections from this machine.
- The DECam shutter needs about 1 s to cross the field. It is not added; its effect is under 0.003 arcsec at these speeds.
- One known asteroid on the same exposure (any chip) against JPL Horizons, on as many nights as possible, at least one per object. The time error that this test would show is 3 times its position error divided by the asteroid's speed.

## Brightness
Pan-STARRS DR2 mean magnitudes of stars on the same chip, same band, at least 10 stars with g-r 0.3 to 1.2. Otherwise empty. South of Dec -30 it stays empty. Never from VR.

## Orbit
Ground positions only, Sun and planets from DE440s, light time, topocentric observer. First the same program on a known object of similar distance. Each night left out in turn. Then the TESS places are compared, not fitted. Then a fit with TESS.

## Known object
As in `tasks/mpc-report.md`, step 9, each check tested on one known object. A tracklet of others that fits within 3 arcsec along the orbit and in motion means: **do not report as unknown**.

## Verdict
- **Ready:** at least 5 passing exposures on at least 3 nights over at least 2 years, rms of the orbit under 0.15 arcsec, no residual above 3 sigma, the two codes agree by the rule above, the asteroid test passes, all known-object checks were answered and empty.
- **Ready with a named doubt:** at least 3 nights pass and one orbit fits them, but one of the other conditions is not met.
- **Not ready:** otherwise.

A later change is a dated entry below, with the reason.
