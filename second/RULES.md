# Rules of the second measurement (session second-1), A11 and A14

Written 25 December 2026, 00:11 UTC by the machine's clock, and pushed before this session opened an image.
Made by an AI program (Claude). No astronomer has checked it. Nothing is sent to anyone.

**What this session knew.** The image names and dates (`images.json`), the notes on branches `mpc-1`, `mpc-2` and `mpc-final`, and the statement of the task that another AI system examined these images. The result on them was not given. Branch `link-1` was not opened and no result on these images was looked for. The names alone suggest that something was found in at least some of them; that is a bias, so a non-detection must be stated as plainly as a detection.

## Predicted place
Orbit from the reported single positions (`assistant/report/mpc-final/*.psv`) and, as a prior with its covariance, the earlier orbit made from TESS, ZTF and Mt Lemmon sums (`archive-hunt`). Code: `code/predict.py`, output `predicted.json`. This orbit is used only to say where to look.
Search radius: 3 sigma of the ellipse, but at least 0.7 arcsec (1.5 arcsec for ZTF and Mt Lemmon, with their 1 and 1.5 arcsec pixels). A source farther out than that is not the object by these rules.

## Labels, one per image
- **Seen:** S/N at least 5 in the single image, and rules 2 to 5 hold.
- **Weak:** S/N 3.5 to 5, and rules 2 to 5 hold. The place is given and used in the fits with its larger error; the main test is also done without the weak ones.
- **Not seen:** anything less. The limit of the image is given.
- **Not usable** (chip edge, mask, star at the place) or **not measured** (archive refused).

## Rules
1. **S/N** = flux of the star-shape fit over the scatter of the same fit, with the same freedom to move inside the search radius taken into account by a second number: the fraction of at least 200 blank places near by where the best fit within the same radius is as high (chance of a false peak).
2. **Shape:** width 0.7 to 1.4 of the stars of the chip; for S/N under 8 the central 95% range of planted copies is used if wider.
3. **Stars:** no Gaia DR3 source, moved to the date with its proper motion, within 1.5 FWHM of the place.
4. **Other nights:** the same sky place on two other nights in images deep enough for S/N 5 (same instrument first; else any deeper one, or the Pan-STARRS DR2 stack catalog, which is named "catalog only"). S/N 3.5 or more within 1 arcsec there fails the image. Fewer than two such nights is a named doubt.
5. **Pixels:** 10 pixels from the edge, no masked pixel inside 1 FWHM (half a FWHM for Pan-STARRS warps, whose masks are dense; the lost share of the star shape is given), no single pixel over 5 sigma above the fitted star shape.

## Position
- Star shape of the same chip fitted to the source. Tie to Gaia DR3, proper motion and parallax moved to the date, at least 15 stars (10 for a small cutout, then named). Polynomial order chosen by the leave-one-out scatter of the stars only.
- Error per axis = root of the sum of squares of the centroid error (artificial copies of the same brightness in the same image), the tie error, and a floor: 0.02 arcsec CFHT, 0.03 Pan-STARRS and WFI, 0.05 ZTF, 0.10 Mt Lemmon; add 0.04 in u and g for color. Not changed after an orbit was fitted.
- **Time:** middle of the exposure in UTC. CFHT: shutter open to close where given. ZTF: OBSMJD or SHUTOPEN plus half the exposure. Pan-STARRS: MJD-OBS is TAI (UTC = TAI - 34 or 35 s); whether it is the start or the middle is decided by the header and written down. Mt Lemmon and WFI: header start plus half the exposure.

## Locked step
`positions.json` is pushed before any orbit is fitted to these positions. Later changes to it are listed in `RESULT.md` with the reason.

## After that
1. One orbit (Sun, planets, Moon, Pluto, light time, true place of the telescope) to the reported positions plus these. Chi-square, residuals, each night left out in turn. A bad point stays in and is named. If the fit without it is shown, the fit with it is shown too.
2. **Main test.** Two sides: early nights and late nights (A11: up to 2014 / 2017 and later; A14: up to 2013 / 2018 and later). One side is moved as a rigid group on the sky by a shift (east, north). For every shift one orbit is fitted. The region of shifts where the fit is at most 3 sigma worse for two degrees of freedom (chi-square 11.8 above the best) is given as a long and a short half axis in arcsec, without and with the new positions, and with each new night left out in turn.
3. **Verdict yes** ("the single images alone show that early and late are the same object") only if: (a) the region with the new positions has a long half axis under 10 arcsec, (b) it contains zero, (c) (a) and (b) hold with every single new night left out, (d) they hold with only the images labelled "seen". Otherwise **no**.
4. A reviewer on the Fable model gets data and code, not the conclusion.

## Notes
- 25 December 2026, 00:24 UTC, before any orbit was fitted. Rule 4 names "two other nights". Used are the Pan-STARRS stack images in r and i (many nights in one image), and single other nights where they are deep enough. The number of single nights is given for each position. Nothing else was changed.
