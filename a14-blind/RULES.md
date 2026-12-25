# Rules of session a14-blind

Written 25 December 2026, before any brightness on the strip was measured. Made by an AI program (Claude); no astronomer has checked it. Nothing is sent to anyone.

**What I had seen before writing this.** The results of `mpc-final-2`, `second-1` and `link-1`. They give S/N at the accepted place for several of these images (the twin of 24 October 2012: 2.6; others 1.8 to 4.1). So "nobody picked them" holds, but "nobody has looked" does not. I had also seen depth, star width and masked share of each image (`quality.json`), not the brightness on the strip.

## Orbits
Positions of 2009 (18, CFHT) and 2018 (3, Bok) only. What they leave open is, to 0.02 arcsec in 2010 to 2015, two numbers (`family.json`):
- **s**: arcsec along the long axis of the predicted place on 27 November 2013, positive to the east. 1 sigma 24.2.
- **t**: a second, much smaller freedom, in units of its 1 sigma (up to 1.0 arcsec on the sky in October 2012, 0.25 in November 2013).
Searched: s from -105 to +105 (3 sigma and 30 arcsec more) in steps of 0.25; t from -2 to +2 in steps of 0.5. For each s the best t counts, the same for A14, decoys and planted objects.
The accepted link (2009, 2018 and the five accepted Pan-STARRS positions of file sha256 983484f01605566a) lies at **s = -22.85, t = +0.3**.

## Images
All 115 Pan-STARRS DR2 warps (exposures) of `ps1_all.json`, all five filters. None is left out for its depth; the weight takes care of that. Left out, or left out at some s, only for: fewer than 4 unmasked stars for the star shape or 5 for the scale; place masked, or at the edge; a fixed star there in the stack (see next). If one exposure is in two cells, the first with a usable value counts once.

## Brightness
Matched filter with the star shape of the image. The stack of the same cell and filter, scaled on common stars, is subtracted in the filtered image. Where the scaled star light exceeds 4 times the noise of the image, the place is masked. Noise: robust scatter in 36 fields of the cutout. Single hot pixels are masked by shape. The object itself is in the stack in part: expected brightness is lowered by (exposure of that night and filter) / (exposure of the stack).
A value more than 5 sigma above the expected S/N of the object in that image, or below -5, is dropped (a star or a defect, not A14).
**Expected magnitude:** r = 10.00 + 5 log10(r delta) + 0.08 x phase angle. 10.03 comes from the CFHT r magnitudes of 2009 (mean 22.72), 9.97 from Bok in 2018 (21.71). Colors: r - z = 0.35 measured by CFHT; from this slope g - r = 0.55, r - i = 0.23, r - y = 0.43 (assumed).

## Sum
For each (s, t): height = sum(f d / v) / sqrt(sum(f^2 / v)), brightness = sum(f d / v) / sum(f^2 / v), with d the measured flux, v its variance, f the expected flux. Brightness 1 is the expected one. A place (s, t) with less than 40 percent of the largest possible sum(f^2 / v) is not used.
- **Clean sum:** without the five accepted images 1940.025 i 56224_55109, 2019.020 r 56621_30487, 56621_31634, 56625_33502, 56625_34659. This one decides.
- Sum of all, and sum of the five alone: given for comparison.

## Decoys
Same images, same search over all s and t; the highest peak anywhere on the strip counts.
- **A:** the strip moved sideways (at right angles to the long axis) by 5 to 60 arcsec on both sides in steps of 0.5: 222 decoys.
- **B:** 1,000 decoys with another random sideways move (5 to 60 arcsec, either side) for each night. These are more independent.

## Planted objects
220 objects of the expected brightness (after the loss in the stack), on strips of kind A, random s within +-75, t normal within +-1.5, put into the warps with the measured star shape (not the smooth one used for the filter) and photon noise, before masking and star subtraction. Found = the three conditions below, with the true s instead of -22.85.

## Verdict (Pan-STARRS, clean sum)
- **linked**, if all three hold: (1) the highest peak of the whole strip lies within 1.0 arcsec in s of -22.85; (2) fewer than 1 in 200 decoys reach its height, in A and in B; (3) its brightness is between 1/1.6 and 1.6.
- **not linked**, if at least 90 percent of the planted objects are found, and the clean sum has within 1.0 arcsec of s = -22.85 no peak that meets (2).
- otherwise **open**. If a peak meets (2) and (3) at another s, the verdict on the accepted link is "not linked" or "open" by these rules, and the other place is reported.
Also reported, not used: the chance at the accepted place alone (decoys looked at only within 1 arcsec of s = -22.85), each image's value there, and the result without each night.

## ZTF, if time is left
Same strip, own list, pushed before measuring; the same three conditions. It is a second test and cannot turn a "not linked" into "linked"; if Pan-STARRS is open, a joint sum with the same three conditions decides, and the result says that this was a second try.
No TESS sum, ZTF sum or orbit made with them is used. One comparison at the very end is marked as such.
