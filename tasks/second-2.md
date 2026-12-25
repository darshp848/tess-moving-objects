# Blind measurement of 33 places in archive images

Written 25 December 2026. Work on branch `second-2`, push there only. **You send nothing to anyone.**

## What this is
`tasks/second-2-list.json` names 33 places in public archive images. At some of them another AI session saw a faint moving object; **others are controls where nothing special is known.** You are not told which, nor how many. Each place was shifted at random by up to 1.5 arcsec per axis. Your job: say for each place whether a point source is there that is absent on other nights, and measure it.

## Stay blind
Until your places are locked, do **not** open branch `arcs-1`, `report-3`, or `mpc-final-3`, any file in `assistant/report/`, or any orbit of these objects, and do not compute where a known or reported object should be. Fetch only `main` and `second-1`. If you see a result by accident, write it down.
Allowed as tools: the measuring programs of branch `second-1` (`second/code/`). Better: write the star-shape fit and the tie to Gaia yourself and use theirs as a check.

## Rules
Use the labels, rules 1 to 5 and the position and error rules of `second/RULES.md` on branch `second-1` as they stand, with these changes:
- **Search radius 3 arcsec** around the given place. If more than one source is there, give all.
- Some CFHT exposures followed a moving target, so stars are trails. Use the trail shape of the stars. An object of the outer solar system would be a trail like the stars, nearly.
- **Time:** work out the middle of each exposure in UTC from the image header yourself, and say which header fields you used. Only the date is given in the list.
- Rule 4 (other nights) is the most important one here: a fixed star or galaxy at the place fails the image. Name the images that you used for it.
Push your own `second-2/RULES.md` before you open an image. Do not change it afterwards.

## Locked step
Push `second-2/positions.json` with one entry for each of the 33 places: id, label (seen, weak, not seen, not usable, not measured), S/N, chance of a false peak, RA and Dec (J2000, 7 decimals), errors per axis, middle of the exposure in UTC, magnitude, shape, other nights used, doubts in words. **This push is final.** Later changes only as a dated list in `RESULT.md`, with the reason.

## Where the images are
- CFHT: `https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc:CFHT/<number>p.fits.fz&CIRCLE=<ra> <dec> <radius in deg>` (sometimes 503: wait and try again, at most five times).
- DECam by exposure number and detector: NOIRLab Astro Data Archive or Data Lab (`https://datalab.noirlab.edu/sia/`), and the image cutouts of the Legacy Surveys viewer (`https://www.legacysurvey.org/viewer/image-data/`, `https://www.legacysurvey.org/viewer/exposures/`).
- At most four requests at a time to one archive. Stop asking a server that refuses.

## Output
`second-2/positions.json` (locked) and `second-2/RESULT.md`: a table of all 33 places, what was seen in each, and what could not be measured. A reviewer on the Opus model repeats at least six places of its own choice with other code, before it sees your numbers.
No astronomer has checked this work; say so. Plain words, no personal data, no local paths. Contact nobody, publish nothing.
