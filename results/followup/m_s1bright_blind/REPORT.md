# Blind check of 25 sets of places: report

Date: 24 December 2026, 17:52 to 18:15 UTC. Rule written before any set was measured: `rule.txt`.

## Result

- **Set 11 passes. No other set passes.** Set 11 holds a source that moves with the listed places.
- Statistic A (point-like): set 11 has 16.73. The second best is set 21 with 3.87. The limit is 5.56.
- Statistic B (5 arcsec aperture): set 11 has 17.79. The second best is set 22 with 3.63. The limit is 5.73.
- Set 11 has S/N 3.0 to 12.3 in all 10 images at one common shift. Chance from 8000 trials: none as high (below 1 in 4000 per background).
- The light is not point-like. It has a core and a one-sided spread to the north-north-west.
- I did not compare it with any list of known objects. I do not say what it is or whether it is known.

## Method

- Ten DECam exposures of 90 s, DR10 per-CCD images from www.legacysurvey.org. Other nights: 4 to 8 exposures per field, same band.
- Each image was tied to DR10 catalogue stars (Gaia places, moved to the date). Star scatter 0.004 to 0.018 arcsec per axis.
- S/N map with the star shape measured in each image. The median of the other nights was subtracted. Fixed sources above S/N 3.5 were masked.
- Per set: sum of S/N, each cut to -2..+6, over root n, at one common shift within 3 arcsec.
- Background: 4000 paths moved as a whole and 4000 scrambled paths, all 8 arcsec or more from every set.

## Control (done before the sets)

- Own path at E -44.0, N -7.8 arcsec, planted S/N 6: found, A = 16.5, 9 of 9 images at S/N 2 or more. Shift found to 0.14 arcsec.
- Own path at E -75.7, N 4.5 arcsec, planted S/N 6: found, A = 14.6, 7 of 7 images at S/N 2 or more. Shift found to 0.12 arcsec.
- 40 more paths for each case, found by A or B: point-like S/N 3, 4, 6: 40, 40, 40. Spread out (3 arcsec) S/N 3, 4, 6: 40, 40, 40.
- So a source of S/N 3 per image in any other set would have been found, if at least 6 images were free.

## All sets

p is the larger of the two background fractions. n is the number of images not masked. n2 is the number with S/N 2 or more.

| set | A | p | n | n2 | B | p | n | n2 | pass |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2.52 | 0.4896 | 7 | 1 | 2.51 | 0.2402 | 7 | 2 | no |
| 1 | 3.04 | 0.2437 | 9 | 1 | 2.92 | 0.1260 | 9 | 1 | no |
| 2 | 2.54 | 0.4814 | 9 | 1 | 2.69 | 0.1905 | 9 | 2 | no |
| 3 | 3.19 | 0.1865 | 9 | 2 | 2.83 | 0.1502 | 7 | 1 | no |
| 4 | 2.67 | 0.4076 | 9 | 1 | 2.33 | 0.3172 | 9 | 0 | no |
| 5 | 1.75 | 0.9008 | 10 | 1 | 1.29 | 0.8313 | 7 | 0 | no |
| 6 | 3.07 | 0.2354 | 9 | 0 | 1.89 | 0.5366 | 9 | 0 | no |
| 7 | 3.27 | 0.1687 | 8 | 1 | 2.58 | 0.2212 | 8 | 0 | no |
| 8 | 1.84 | 0.8673 | 10 | 1 | 1.63 | 0.6753 | 9 | 1 | no |
| 9 | 2.13 | 0.7303 | 10 | 1 | 1.25 | 0.8443 | 10 | 1 | no |
| 10 | 2.41 | 0.5549 | 10 | 1 | 1.19 | 0.8638 | 10 | 0 | no |
| 11 | 16.73 | 0.0002 | 10 | 10 | 17.79 | 0.0002 | 10 | 10 | **yes** |
| 12 | 1.96 | 0.8130 | 9 | 0 | 1.61 | 0.6866 | 9 | 1 | no |
| 13 | 1.86 | 0.8600 | 9 | 1 | 0.88 | 0.9393 | 7 | 0 | no |
| 14 | 2.54 | 0.4781 | 9 | 1 | 1.63 | 0.6776 | 9 | 1 | no |
| 15 | 2.02 | 0.7911 | 8 | 1 | 1.23 | 0.8520 | 6 | 0 | no |
| 16 | 3.84 | 0.0597 | 8 | 3 | 3.36 | 0.0617 | 7 | 2 | no |
| 17 | 2.84 | 0.3254 | 9 | 3 | 3.23 | 0.0742 | 9 | 2 | no |
| 18 | 2.06 | 0.7716 | 9 | 0 | 1.05 | 0.9073 | 6 | 0 | no |
| 19 | 2.41 | 0.5526 | 6 | 1 | 1.80 | 0.5831 | 7 | 1 | no |
| 20 | 1.55 | 0.9515 | 10 | 0 | 1.26 | 0.8405 | 10 | 1 | no |
| 21 | 3.87 | 0.0570 | 10 | 3 | 2.34 | 0.3129 | 10 | 0 | no |
| 22 | 3.59 | 0.0950 | 9 | 3 | 3.63 | 0.0410 | 8 | 1 | no |
| 23 | 3.34 | 0.1517 | 9 | 2 | 0.99 | 0.9208 | 8 | 0 | no |
| 24 | 3.61 | 0.0877 | 9 | 1 | 3.01 | 0.1057 | 7 | 0 | no |

## Set 11, image by image

Places are after removal of the fixed light. Error is per axis, from 30 planted sources per image. Star width is the image header value.
Residual is measured minus listed after one common shift of E +0.45, N -0.08 arcsec. Orbit is measured minus one orbit fit.

| image | band | RA | Dec | error " | S/N | point mag | 5" aperture mag | star width " | residual E, N " | orbit E, N " | other nights: highest S/N within 0.5" (nights) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 170908_001556 | z | 312.48315 | -41.86127 | 0.09 | 8.7 | 21.80 | 21.11 ± 0.14 | 1.09 | +0.01, -0.10 | +0.02, -0.07 | 1.9 (6) |
| 170912_014009 | g | 312.29548 | -41.84485 | 0.18 | 8.6 | 23.20 | 22.76 ± 0.13 | 1.43 | +0.01, +0.13 | +0.10, +0.25 | 1.5 (8) |
| 170912_015544 | r | 312.29490 | -41.84483 | 0.10 | 11.4 | 22.51 | 22.01 ± 0.09 | 1.48 | +0.06, +0.10 | -0.14, +0.11 | 2.9 (8) |
| 170923_000316 | z | 311.90067 | -41.74489 | 0.09 | 6.6 | 22.24 | 21.32 ± 0.15 | 0.84 | -0.02, +0.04 | +0.16, -0.10 | 1.4 (4) |
| 170923_005413 | r | 311.89960 | -41.74445 | 0.06 | 12.4 | 22.84 | 21.99 ± 0.09 | 0.92 | -0.00, +0.08 | +0.09, -0.12 | 1.7 (8) |
| 170924_235635 | z | 311.84773 | -41.71813 | 0.21 | 5.1 | 22.05 | 21.69 ± 0.26 | 1.33 | -0.93, -0.99 | +0.28, +0.34 | 7.7 (4) |
| 170925_234504 | i | 311.82356 | -41.70404 | 0.06 | 8.8 | 22.67 | 21.50 ± 0.10 | 0.88 | -0.00, -0.15 | -0.16, +0.09 | 3.9 (4) |
| 171011_003101 | g | 311.65644 | -41.42159 | 0.27 | 4.7 | 23.90 | 23.27 ± 0.22 | 1.30 | +0.04, -0.10 | -0.03, +0.54 | 1.6 (7) |
| 171017_020508 | i | 311.69711 | -41.27566 | 0.07 | 9.1 | 22.71 | 21.72 ± 0.12 | 0.87 | -0.07, +0.05 | -0.04, -0.06 | 2.3 (6) |
| 171017_020708 | g | 311.69740 | -41.27550 | 0.26 | 3.4 | 24.39 | 23.20 ± 0.20 | 1.06 | +0.70, +0.19 | +0.69, +0.39 | 2.4 (8) |

- The last column was measured at the listed place plus the shift of statistic A, not at the place in columns 3 and 4.
- 24 September (z): a faint fixed source sits at the listed place (S/N 5.6 to 7.7 on four other nights). The moving source is 1.4 arcsec south-west of it.
  An orbit through the other nine images predicts that spot. There I find S/N 4.8 with no fixed light (S/N 0.5). The aperture magnitude of this image is not clean.
- 25 September (i): weak fixed light near the place (S/N up to 3.9). The other eight places are empty on the other nights.
- 17 October (g): S/N 3.4 only. Its place is weak.
- 12 September (g): the other nights are slightly negative at the place (S/N -2.8), so the S/N there is a little too high.
- Orbit check: one orbit around the Sun follows all ten places to 0.25 arcsec rms. chi2 is 42 for 14 degrees of freedom, so formally too high. The place errors do not include the uneven shape of the source. Distance from the Sun in this fit: about 12 AU.
- Width: the sum of images is wider than stars. Extra width (FWHM) 2.5 by 1.4 arcsec (± 0.2), long axis at 168 ± 6 degrees east of north. chi2 gain over a point: 65.
- Side: the extra light 1.2 to 4.5 arcsec from the core lies at 342 degrees (north-north-west). Sectors at 0 and 315 degrees: S/N 10.0 and 10.7. Opposite sectors: S/N -1.5 and 0.3.
- The Sun is at 229 to 250 degrees, so the spread is neither towards the Sun nor straight away from it.
- Point magnitudes miss the spread-out light. The aperture magnitudes are 0.4 to 1.2 mag brighter.

## A caution about the list

- The listed places of this path look measured in these same images, not computed from a smooth motion.
  The listed place of 24 September is on the fixed source, 1.8 arcsec off the orbit. My first places (before removal of fixed light) agree with the list to 0.04 arcsec, better than their errors.
- So the small residuals are not an independent proof of the motion. The orbit check is a better one.
- If a list is made by picking peaks, noise alone can look good. I tested that: every image was free to take its own best peak within 3 arcsec. Highest of 4000 trials: 11.6. Set 11 in the same test: 17.7. Picking peaks does not explain set 11.

## Tries, failures, not checked

- The 25 sets were measured once, with 2 statistics. The rule and limits were not changed afterwards.
- Control and backgrounds were run once. The close look at set 11 was run twice: the first place fit had a rounding fault in the error estimate and was repaired.
- The free-peak, orbit, sector and second place tests were added after set 11 was known.
- The Gaia service at vizier.cds.unistra.fr answered 404 (page unavailable). I used the Gaia-based star places in the DR10 catalogue.
- 6 of the 100 CCD pieces fetched had too few stars and were left out.
- Twelve sets lie in a chip gap on 24 September. All sets had at least 6 usable images in A and in B.
- Background B has a few high trials (up to 10.3). The B map is above the limit 5 to 12 arcsec from set 11 (near its own spread-out light) and at one spot 73 arcsec away. No other place outside the sets is above the limit.
- Not checked: known objects, other surveys, the camera flag maps (cosmic rays were found by shape), colours, change of brightness, other years, other motions.
- No forbidden file was opened. I saw no information about the answer before the test. The task text said the source may be faint and may not be point-like.

Files: `result.json`, `set11.png`, `rule.txt`, scripts `net, lst, fetch, fetch2, cat, pipe, prep, ana, control, measure, detail, others, extra, orbit2, place2, shape, fig, report` (.py).
