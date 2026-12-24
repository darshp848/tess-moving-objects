# Blind check of 16 sets, 14 DECam images, 2014 to 2023

24 December 2026. The rule was written before any set was measured: `rule.txt`. Code: that of blindA20, changes in `rule.txt`.

## Result

- **Set 3 passes.** No other set passes.
- Statistic A (point-like): best is set 3 with 22.45, second set 6 with 4.71. Limit 5.63.
- Statistic B (5 arcsec aperture): best is set 3 with 15.93, second set 9 with 4.07. Limit 5.79.
- Free-peak background (each image takes its own best peak): highest of 4000 is 11.76. Best set in the same test: set 3 with 22.45.
- Not compared with any list of known objects.

## Control (before the sets)

- Own path at E -33.9, N -19.0 arcsec, planted S/N 6: A = 20.3, 14 of 14 images at S/N 2 or more: found. Shift right to 0.03 arcsec.
- 30 more paths, point-like: S/N 3 found 29, S/N 4 found 30.

## All sets

p: larger of the two background fractions. n: images not masked. n2: images with S/N 2 or more. Free: free-peak value.

| set | A | p | n | n2 | free | B | p | n | n2 | pass |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1.57 | 0.9448 | 12 | 0 | 8.54 | 0.50 | 0.9720 | 12 | 1 | no |
| 1 | 3.05 | 0.2509 | 9 | 2 | 7.69 | 2.16 | 0.3622 | 9 | 0 | no |
| 2 | 2.43 | 0.5626 | 12 | 1 | 8.42 | 2.37 | 0.2829 | 12 | 1 | no |
| 3 | 22.45 | 0.0002 | 14 | 14 | 22.45 | 15.93 | 0.0002 | 14 | 14 | **yes** |
| 4 | 3.18 | 0.2004 | 11 | 2 | 10.99 | 3.37 | 0.0585 | 10 | 3 | no |
| 5 | 2.05 | 0.7806 | 14 | 1 | 8.67 | 2.49 | 0.2384 | 14 | 2 | no |
| 6 | 4.71 | 0.0092 | 13 | 4 | 9.82 | 3.24 | 0.0735 | 12 | 1 | no |
| 7 | 2.98 | 0.2782 | 14 | 2 | 8.07 | 1.98 | 0.4484 | 11 | 0 | no |
| 8 | 3.36 | 0.1470 | 11 | 1 | 9.05 | 1.52 | 0.6643 | 11 | 1 | no |
| 9 | 3.37 | 0.1437 | 11 | 2 | 8.81 | 4.07 | 0.0167 | 10 | 2 | no |
| 10 | 2.88 | 0.3289 | 14 | 3 | 9.29 | 1.66 | 0.5999 | 14 | 0 | no |
| 11 | 4.17 | 0.0377 | 14 | 4 | 10.83 | 2.87 | 0.1385 | 13 | 1 | no |
| 12 | 4.47 | 0.0225 | 14 | 4 | 9.72 | 3.40 | 0.0550 | 14 | 2 | no |
| 13 | 3.49 | 0.1242 | 12 | 1 | 9.10 | 2.80 | 0.1500 | 12 | 1 | no |
| 14 | 3.70 | 0.0945 | 13 | 3 | 8.59 | 2.85 | 0.1405 | 11 | 1 | no |
| 15 | 1.83 | 0.8713 | 12 | 0 | 8.80 | 0.94 | 0.8910 | 14 | 0 | no |

## Set 3, image by image

Common shift E -0.43, N -0.06 arcsec. Places from a star-shape fit in the image. Error per axis: larger of the fit error and the scatter of 30 planted sources. Residual: measured minus listed after the shift. Extra width: Gaussian FWHM beyond the star shape, with chi2 gain for 3 more numbers.

| image | band | RA | Dec | error " | S/N | magnitude | star FWHM " | extra width " (gain) | residual E, N " | other nights: S/N of their median; highest single S/N within 0.5" (exposures) |
|---|---|---|---|---|---|---|---|---|---|---|
| 140718_041043 | r | 301.03559 | -51.98205 | 0.07 | 8.7 | 22.87 ± 0.12 | 0.92 | 0.0 (0.0) | +0.00, +0.06 | 0.0; 2.7 (5) |
| 140718_042213 | r | 301.03509 | -51.98209 | 0.08 | 7.5 | 22.77 ± 0.15 | 1.00 | 0.5 (0.3) | +0.04, +0.10 | -0.5; 2.6 (5) |
| 150911_004233 | r | 304.15908 | -50.20433 | 0.05 | 11.6 | 22.86 ± 0.09 | 0.99 | 0.5 (1.0) | -0.05, -0.01 | 0.7; 1.5 (5) |
| 160922_235552 | r | 309.61035 | -48.18474 | 0.04 | 14.2 | 22.71 ± 0.08 | 0.91 | 0.6 (0.3) | -0.04, -0.00 | -0.9; 2.0 (6) |
| 170927_005316 | r | 315.18978 | -45.94462 | 0.04 | 12.9 | 22.73 ± 0.08 | 0.82 | 0.8 (2.5) | -0.03, -0.02 | -1.4; 1.0 (6) |
| 171016_024917 | i | 314.81867 | -45.51245 | 0.08 | 7.9 | 22.65 ± 0.14 | 1.19 | 0.1 (-0.0) | +0.06, +0.06 | -0.0; 1.1 (4) |
| 171016_025115 | r | 314.81861 | -45.51245 | 0.07 | 11.3 | 22.75 ± 0.10 | 1.13 | 1.0 (6.0) | -0.08, -0.10 | -0.8; 1.9 (6) |
| 180915_045614 | r | 321.18970 | -43.53691 | 0.09 | 9.1 | 22.96 ± 0.12 | 1.32 | 1.1 (2.3) | +0.07, -0.03 | -0.2; 2.6 (5) |
| 180915_045813 | i | 321.18961 | -43.53687 | 0.06 | 11.7 | 22.35 ± 0.09 | 1.14 | 0.8 (0.6) | +0.03, +0.04 | 0.4; 9.0 (6) |
| 181022_011515 | z | 320.16348 | -42.84450 | 0.07 | 7.7 | 21.97 ± 0.14 | 0.94 | 0.9 (0.7) | -0.07, -0.09 | -0.4; 2.1 (6) |
| 181109_004631 | g | 320.21154 | -42.31901 | 0.06 | 10.6 | 23.44 ± 0.10 | 0.94 | 0.6 (0.3) | +0.05, +0.00 | 1.1; 2.3 (4) |
| 201125_020500 | i | 330.38018 | -35.64490 | 0.07 | 9.8 | 22.01 ± 0.11 | 1.04 | 0.1 (0.0) | -0.01, +0.10 | -0.7; 1.0 (4) |
| 230717_093022 | r | 348.71840 | -23.48380 | 0.04 | 18.5 | 22.23 ± 0.06 | 1.21 | 1.0 (2.1) | +0.08, -0.00 | -0.6; 1.1 (5) |
| 230731_035208 | z | 348.29254 | -23.71705 | 0.07 | 8.0 | 21.32 ± 0.14 | 0.99 | 0.8 (0.5) | -0.04, -0.07 | -1.8; 0.7 (3) |

- Residuals: chi2 22.6 for 26 degrees of freedom, rms 0.05 by 0.06 arcsec. A second way (peak of the map after removal of fixed light) gives chi2 42 for 26, same shift to 0.02 arcsec.
- Width of the sum of images: extra FWHM 0.3 by 0.2 arcsec (not significant), chi2 gain over a point 2.
- The other nights are empty at all 14 places. One exposure (24 September 2016, i, place of 180915_045813) gives S/N 9.0. I looked at its pixels: the sky is raised evenly by about 1.5 sigma per pixel, with no source. The median of the six exposures there is S/N 0.4.
- The source is point-like within the errors. No spread-out light was found.
- The source has S/N 6.6 to 14.6 at one common shift in all 14 images (seven different years).
- r magnitudes are 22.7 to 23.0 from 2014 to 2018 and 22.2 in July 2023. Not studied further.
- The two exposures of 2023 are tied with 6 and 5 stars only, by a shift alone. The tie moved them by 0.26 arcsec. The residuals there are 0.08 arcsec or less.

## Tries, failures, not checked

- All 14 images were used. None was dropped for time.
- The 16 sets were measured once, after the control. The rule and limits were not changed.
- Planted test: 29 of 30 paths with S/N 3 and 30 of 30 with S/N 4 per image were found. So a point source of S/N 4 in another set would very likely have been seen, if 8 images were free. Spread-out light was not planted this time.
- Other nights: 3 to 6 usable exposures per field.
- 5 CCD pieces of other nights had too few stars and were left out.
- Some sets have single high values (S/N 13 to 89 in 2020 and on 31 July 2023). I take them as leftovers of fixed sources but did not look at each. The cut at +6 holds them down.
- No orbit was fitted. The motion was taken from the list as given.
- Not checked: known objects, other surveys, camera flag maps, change of brightness, other motions.
- No forbidden file was opened.
