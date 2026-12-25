# Rules of the blind measurement of 33 places (session second-2)

Written 25 December 2026, about 01:45 UTC by the machine's clock, and pushed before this session opened an image.
Made by an AI program (Claude). No astronomer has checked it. Nothing is sent to anyone.

**What this session knew.** `tasks/second-2.md`, `tasks/second-2-list.json` and `second/RULES.md` and `second/code/` of branch `second-1`. Not opened: branches `arcs-1`, `report-3`, `mpc-final-3`, `assistant/report/`, and on `second-1` the files with positions, orbits or results. No place of a known or reported object was computed. The list was told to hold real places and controls, not which. The list shows that several places lie in pairs of exposures of the same night; that is a hint and a bias. "Not seen" is stated as plainly as "seen".

## Labels, one per place
- **Seen:** S/N at least 5 in the single image, and rules 2 to 5 hold.
- **Weak:** S/N 3.5 to 5, and rules 2 to 5 hold.
- **Not seen:** anything less, or a source that fails rule 2, 3 or 4 (the reason is named, and the source is still given in the doubts). The 5 sigma limit of the image is given where it could be measured.
- **Not usable** (chip edge, mask, bright star over the place) or **not measured** (archive refused, or no time left before the lock at 02:35 UTC).

## Rules
1. **S/N** = flux of the star-shape fit over the scatter of the same fit. The freedom to move is counted by a second number: the fraction of at least 200 blank places near by where the best fit within the same radius is as high (chance of a false peak).
   **Search radius: 3 arcsec** around the given place. Every source inside it with S/N at least 3.5 is given.
2. **Shape:** width 0.7 to 1.4 of the stars of the same chip. For S/N under 8 the central 95% range of planted copies is used if it is wider. Where the telescope followed a moving target and stars are trails, the star shape is the trail of the stars of the same cutout, and the width is compared with it.
3. **Stars:** no Gaia DR3 source, moved to the date with its proper motion, within 1.5 FWHM of the source.
4. **Other nights** (the main rule here): the same sky place in images of at least two other nights, deep enough for S/N 5 on a source of that brightness. "Other night" means taken at least 20 hours before or after. Order of choice: the same instrument on other nights; else a deeper stack of many nights (Legacy Surveys DR10 stack images or catalog, Pan-STARRS DR2 stack images or catalog; a catalog is named "catalog only"). A source of S/N 3.5 or more within 1 arcsec there fails the place: it is a fixed star or galaxy. Fewer than two such nights is a named doubt. A stack of many nights counts as two nights if it holds at least two, and is named as a stack. The images used are named for each place. Exposures of the same night do not count for this rule.
5. **Pixels:** 10 pixels from the edge, no masked pixel inside 1 FWHM, no single pixel over 5 sigma above the fitted star shape.

## Position
- Star shape of the same chip (or cutout) fitted to the source. Tie to Gaia DR3, moved to the date with proper motion, at least 15 stars (10 for a small cutout, then named). Polynomial order chosen by the leave-one-out scatter of the stars only. If the tie has fewer than 10 stars the header solution is used, compared with the Gaia stars that exist, and that is a named doubt.
- Error per axis = root of the sum of squares of the centroid error (planted copies of the same brightness in the same image, or FWHM / (2.35 S/N) if there was no time for copies; which one is named), the tie error, and a floor: 0.02 arcsec CFHT, 0.03 arcsec DECam; add 0.04 in u and g for color. For a trail the error along the trail is given from the planted copies or from the trail length term.
- **Time:** middle of the exposure in UTC, worked out by this session from the header of the image. The header fields used are named for each instrument in `RESULT.md`. Planned: CFHT shutter open to close where given (else start plus half the exposure time); DECam start (DATE-OBS or MJD-OBS) plus half of EXPTIME.
- **Magnitude:** zero point from stars of the same cutout in the Pan-STARRS DR2 or Legacy Surveys catalog in the nearest band (VR is tied to r and this is named). No color term. Stated with its error; a rough number.

## Locked step
`second-2/positions.json` is pushed by 02:35 UTC with all 33 places. A place not measured by then is labelled "not measured". Later changes only as a dated list in `RESULT.md` with the reason. No threshold above is changed after an image is opened.

## After that
`RESULT.md`: table of all 33 places. A reviewer on the Opus model repeats at least six places of its own choice with other code before it sees these numbers.
