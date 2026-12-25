# Second, blind measurement of 24 regions on older images (R51 to R74)

Date: 25 December 2026. The measurer was not told which regions hold something, or what object this is about. Only the files of this folder were read. Nothing was sent to anyone. A source accepted here passed fixed rules on one image. It is not a confirmed object.

## What was done
- `round3/measure3.py` is the same program with a radius of 25 arcsec and two new readers. Detection, centroid, planted copies and limits are as before.
- CFHT 12K reader: only the data section is used, 1.6 electrons per ADU as given in the task (the header says 2.1), pixels above 54000 ADU are flagged (90% of 60000). The time is the start in UTC plus half of the exposure.
- SDSS reader: nanomaggies are turned into electrons with the median calibration of the frame and the gain of that camera column from the SDSS data model. The six gains were checked against the SDSS page for frame files. The time follows the row, as given in the task. In the table the time of an accepted SDSS source is for its own row. Other times are for the row of the region centre.
- Two small changes to the program: the box for the noise grows with the radius (1.6 times the radius, for CFHT 41 arcsec to each side), and planted copies whose stamp would leave the frame are skipped.
- The Gaia tie uses proper motions carried back to 2000 or 2001. The header maps were off by less than 3 pixels.
- Every source of S/N 5 or more was read on 2 to 4 DECam chips of other nights (g or r, 2017 to 2018 for all but a few), in Pan-STARRS DR2 and in the Legacy Surveys DR10 catalogue. One S/N map was made per chip and region and read at each place. A Gaia star within 1.0 arcsec at the date of the image also counts as fixed.
- Without a flag map, saturated pixels are flagged by the reader. A cosmic ray is judged by the width rule. The number `sharpness` in `measured3.json` (brightest pixel against its 8 neighbours) is given for a check. It had no fixed limit and rejected nothing.

## Result by region
Errors are the total error (centroid from 60 planted copies, plus the Gaia tie). Magnitudes are on the Gaia G scale, without a colour term. Width is relative to the stars.

| id | image | UTC middle | result | RA | Dec | error RA, Dec (arcsec) | S/N | mag | width | ratio | other nights: S/N within 1 arcsec |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R51 | cfht-602495 | 2001-09-11T09:36:44.610 | nothing accepted; highest S/N 146.75, 4 source(s) of 5 or more, all rejected (3.5 limit mag 23.26) | | | | | | | | |
| R52 | sdss-2576-5-52-g | 2001-09-19T06:06:25.057 | nothing accepted; highest S/N 8.53, 1 source(s) of 5 or more, all rejected (3.5 limit mag 22.06) | | | | | | | | |
| R53 | sdss-2576-5-52-r | 2001-09-19T06:01:31.885 | accepted | 329.2276249 | -7.6197793 | 0.067, 0.082 | 7.67 | 21.93 | 1.06 | 1.10 | 2018-09-03 r 0.7, 2018-09-04 g 0.6 |
| R54 | sdss-2576-5-52-i | 2001-09-19T06:02:40.989 | nothing accepted; highest S/N 6.77, 1 source(s) of 5 or more, all rejected (3.5 limit mag 22.63) | | | | | | | | |
| R55 | sdss-1659-2-158-r | 2000-09-03T05:49:38.987 | accepted | 328.6858762 | -8.5431503 | 0.089, 0.079 | 7.61 | 22.24 | 1.09 | 1.49 | 2017-09-17 r 0.8, 2018-09-11 r 0.6, 2018-09-04 r 1.1, 2018-09-07 r 1.4 |
| R56 | sdss-2576-5-52-g | 2001-09-19T06:06:18.877 | nothing accepted; highest S/N 263.64, 11 source(s) of 5 or more, all rejected (3.5 limit mag 22.31) | | | | | | | | |
| R57 | sdss-1659-2-158-i | 2000-09-03T05:50:46.572 | nothing accepted; region is off this frame (centre at pixel x 1487, y -79) | | | | | | | | |
| R58 | sdss-1659-2-158-g | 2000-09-03T05:54:21.100 | nothing accepted; region is off this frame (centre at pixel x 1665, y -96) | | | | | | | | |
| R59 | sdss-1659-2-158-g | 2000-09-03T05:54:28.044 | nothing accepted; highest S/N 9.40, 2 source(s) of 5 or more, all rejected (3.5 limit mag 22.39) | | | | | | | | |
| R60 | sdss-2576-5-52-r | 2001-09-19T06:01:33.492 | nothing accepted; highest S/N 874.06, 2 source(s) of 5 or more, all rejected (3.5 limit mag 22.52) | | | | | | | | |
| R61 | sdss-1659-2-158-i | 2000-09-03T05:50:51.699 | nothing accepted; highest S/N 28.55, 5 source(s) of 5 or more, all rejected (3.5 limit mag 23.11) | | | | | | | | |
| R62 | cfht-602494 | 2001-09-11T09:33:26.050 | nothing accepted; highest S/N 70.99, 5 source(s) of 5 or more, all rejected (3.5 limit mag 24.13) | | | | | | | | |
| R63 | sdss-1659-2-158-r | 2000-09-03T05:49:45.446 | nothing accepted; highest S/N 427.84, 4 source(s) of 5 or more, all rejected (3.5 limit mag 23.05) | | | | | | | | |
| R64 | cfht-602495 | 2001-09-11T09:36:44.610 | nothing accepted; highest S/N 233.31, 8 source(s) of 5 or more, all rejected (3.5 limit mag 23.07) | | | | | | | | |
| R65 | sdss-2576-5-52-r | 2001-09-19T06:01:30.215 | accepted | 329.2230590 | -7.5954590 | 0.083, 0.114 | 5.80 | 22.13 | 0.74 | 2.04 | 2018-09-03 r 0.9, 2018-09-04 g 1.6 |
| R66 | sdss-1659-2-158-g | 2000-09-03T05:54:25.836 | accepted | 328.6857728 | -8.5430798 | 0.071, 0.076 | 7.39 | 21.43 | 1.29 | 1.37 | 2017-09-17 g 1.6, 2018-09-07 g 1.0, 2018-09-06 g 1.6, 2018-09-11 r 0.9 |
| R67 | cfht-602494 | 2001-09-11T09:33:26.050 | accepted | 329.3663958 | -7.5781748 | 0.019, 0.015 | 27.21 | 21.94 | 0.94 | 1.14 | 2017-08-21 r -0.2, 2018-09-03 r 0.0, 2017-09-21 g 0.7, 2018-09-04 g 0.6 |
| R68 | cfht-602494 | 2001-09-11T09:33:26.050 | nothing accepted; highest S/N 2725.50, 9 source(s) of 5 or more, all rejected (3.5 limit mag 24.11) | | | | | | | | |
| R69 | sdss-2576-5-52-i | 2001-09-19T06:02:40.852 | nothing accepted; highest S/N 11.31, 1 source(s) of 5 or more, all rejected (3.5 limit mag 22.55) | | | | | | | | |
| R70 | sdss-1659-2-158-r | 2000-09-03T05:49:39.671 | accepted | 328.6908436 | -8.5234580 | 0.092, 0.086 | 5.05 | 22.31 | 0.91 | 1.48 | 2017-09-17 r 0.7, 2017-09-22 r 1.0, 2018-09-11 r 0.9, 2018-09-04 r 1.2 |
| R71 | cfht-602495 | 2001-09-11T09:36:44.610 | accepted | 329.3663498 | -7.5781756 | 0.017, 0.022 | 22.60 | 21.29 | 1.19 | 1.10 | 2017-09-21 g 0.8, 2018-09-04 g 0.7, 2018-09-05 g 1.0, 2018-09-06 g 1.8 |
| R72 | sdss-2576-5-52-i | 2001-09-19T06:02:43.618 | accepted | 329.2276624 | -7.6197496 | 0.092, 0.092 | 5.18 | 21.99 | 1.45 | 1.44 | 2018-09-04 g 0.6, 2018-09-03 g 1.0 |
| R73 | sdss-1659-2-158-i | 2000-09-03T05:50:50.592 | nothing accepted; highest S/N 1465.86, 8 source(s) of 5 or more, all rejected (3.5 limit mag 23.14) | | | | | | | | |
| R74 | sdss-2576-5-52-g | 2001-09-19T06:06:14.871 | nothing accepted; highest S/N 413.91, 4 source(s) of 5 or more, all rejected (3.5 limit mag 22.28) | | | | | | | | |

## Rejected sources of S/N 5 or more

| id | RA | Dec | S/N | mag | width | ratio | reason |
|---|---|---|---|---|---|---|---|
| R51 | 329.342946 | -7.574397 | 146.8 | 18.93 | 0.25 | 1.45 | shape: width 0.25, ratio 1.45 |
| R51 | 329.332121 | -7.576653 | 78.2 | 19.64 | 0.37 | 2.53 | shape: width 0.37, ratio 2.53 |
| R51 | 329.338117 | -7.573717 | 13.4 | 21.82 | 0.91 | 1.26 | there on 4 other night(s), highest S/N 24.7; fewer than two deep enough empty nights; Gaia star at 0.01 arcsec, G 20.5; fixed Legacy DR10 source at 0.26 arcsec (r 20.78) |
| R51 | 329.331689 | -7.574389 | 5.0 | 23.03 | 1.18 | 1.78 | there on 1 other night(s), highest S/N 3.7; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.19 arcsec (r 23.94); shape: width 1.18, ratio 1.78 |
| R52 | 329.251756 | -7.627582 | 8.5 | 21.07 | 1.30 | 1.34 | there on 2 other night(s), highest S/N 27.6; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.09 arcsec (r 21.73) |
| R53 | 329.224306 | -7.617759 | 426.2 | 17.63 | 0.99 | 1.04 | there on 2 other night(s), highest S/N 948.5; fewer than two deep enough empty nights; Gaia star at 0.00 arcsec, G 17.7; fixed Legacy DR10 source at 0.01 arcsec (r 17.58) |
| R53 | 329.232876 | -7.617856 | 41.6 | 20.13 | 0.97 | 1.05 | there on 2 other night(s), highest S/N 94.7; fewer than two deep enough empty nights; Gaia star at 0.04 arcsec, G 20.2; fixed Legacy DR10 source at 0.08 arcsec (r 20.09) |
| R53 | 329.226249 | -7.621203 | 22.8 | 20.75 | 0.98 | 1.22 | there on 2 other night(s), highest S/N 56.7; fewer than two deep enough empty nights; Gaia star at 0.04 arcsec, G 20.6; fixed Legacy DR10 source at 0.11 arcsec (r 20.67) |
| R53 | 329.225526 | -7.624108 | 21.6 | 20.86 | 1.13 | 1.06 | there on 2 other night(s), highest S/N 58.0; fewer than two deep enough empty nights; Gaia star at 0.05 arcsec, G 20.3; fixed Legacy DR10 source at 0.18 arcsec (r 20.63) |
| R53 | 329.226410 | -7.620568 | 15.9 | 21.14 | 0.81 | 1.17 | there on 2 other night(s), highest S/N 40.7; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.17 arcsec (r 21.01) |
| R53 | 329.231603 | -7.621588 | 15.1 | 21.40 | 1.26 | 1.21 | there on 2 other night(s), highest S/N 40.0; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.09 arcsec (r 21.0) |
| R53 | 329.229350 | -7.613617 | 9.6 | 21.84 | 1.17 | 1.26 | there on 2 other night(s), highest S/N 21.7; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.11 arcsec (r 21.51) |
| R53 | 329.228391 | -7.625625 | 8.5 | 21.96 | 0.81 | 2.75 | there on 2 other night(s), highest S/N 19.1; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.04 arcsec (r 21.7); shape: width 0.81, ratio 2.75 |
| R53 | 329.231440 | -7.616797 | 8.5 | 22.10 | 1.57 | 2.23 | there on 2 other night(s), highest S/N 21.2; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.40 arcsec (r 21.22); shape: width 1.57, ratio 2.23 |
| R53 | 329.228614 | -7.615651 | 7.6 | 22.18 | 1.26 | 1.35 | there on 2 other night(s), highest S/N 23.3; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.19 arcsec (r 21.44) |
| R54 | 329.208505 | -7.640494 | 6.8 | 21.85 | 0.83 | 1.28 | there on 4 other night(s), highest S/N 13.3; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.11 arcsec (r 22.19) |
| R55 | 328.688835 | -8.537620 | 1747.4 | 16.29 | 0.99 | 1.11 | there on 4 other night(s), highest S/N 3626.2; fewer than two deep enough empty nights; Gaia star at 0.01 arcsec, G 16.3; fixed Legacy DR10 source at 0.02 arcsec (r 16.24) |
| R55 | 328.688660 | -8.536611 | 16.5 | 21.66 | 1.02 | 1.31 | there on 4 other night(s), highest S/N 66.7; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.31 arcsec (r 21.41) |
| R55 | 328.690506 | -8.539985 | 6.7 | 22.30 | 1.59 | 1.67 | there on 4 other night(s), highest S/N 14.8; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.18 arcsec (r 21.81); shape: width 1.59, ratio 1.67 |
| R55 | 328.687413 | -8.536898 | 6.6 | 22.34 | 0.97 | 2.64 | there on 4 other night(s), highest S/N 15.3; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.14 arcsec (r 22.36); shape: width 0.97, ratio 2.64 |
| R55 | 328.689466 | -8.543228 | 5.9 | 22.53 | 1.78 | 2.42 | there on 4 other night(s), highest S/N 10.5; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.16 arcsec (r 22.54); shape: width 1.78, ratio 2.42 |
| R55 | 328.691772 | -8.544448 | 5.6 | 22.65 | 1.35 | 1.39 | there on 4 other night(s), highest S/N 10.4; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.28 arcsec (r 21.76) |
| R55 | 328.682852 | -8.538021 | 5.2 | 22.67 | 1.46 | 1.25 | there on 4 other night(s), highest S/N 11.0; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.25 arcsec (r 21.92); shape: width 1.46, ratio 1.25 |
| R56 | 329.224304 | -7.617760 | 263.6 | 17.64 | 0.96 | 1.04 | there on 2 other night(s), highest S/N 836.6; fewer than two deep enough empty nights; Gaia star at 0.01 arcsec, G 17.7; fixed Legacy DR10 source at 0.01 arcsec (r 17.58) |
| R56 | 329.232865 | -7.617852 | 26.5 | 20.15 | 1.02 | 1.19 | there on 2 other night(s), highest S/N 84.9; fewer than two deep enough empty nights; Gaia star at 0.02 arcsec, G 20.2; fixed Legacy DR10 source at 0.11 arcsec (r 20.09) |
| R56 | 329.231624 | -7.621586 | 12.3 | 21.15 | 1.07 | 1.11 | there on 2 other night(s), highest S/N 40.1; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.16 arcsec (r 21.0) |
| R56 | 329.228348 | -7.625663 | 8.1 | 21.47 | 0.91 | 1.42 | there on 2 other night(s), highest S/N 19.8; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.21 arcsec (r 21.7) |
| R56 | 329.232840 | -7.614835 | 7.5 | 21.44 | 0.83 | 1.15 | there on 2 other night(s), highest S/N 25.7; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.16 arcsec (r 20.93) |
| R56 | 329.226272 | -7.621146 | 7.3 | 21.48 | 1.10 | 1.90 | there on 2 other night(s), highest S/N 24.6; fewer than two deep enough empty nights; Gaia star at 0.25 arcsec, G 20.6; fixed Legacy DR10 source at 0.30 arcsec (r 20.67); shape: width 1.10, ratio 1.90 |
| R56 | 329.225503 | -7.624146 | 7.1 | 21.61 | 0.94 | 1.40 | there on 2 other night(s), highest S/N 28.4; fewer than two deep enough empty nights; Gaia star at 0.11 arcsec, G 20.3; fixed Legacy DR10 source at 0.15 arcsec (r 20.63) |
| R56 | 329.231431 | -7.616698 | 6.6 | 22.06 | 1.86 | 1.14 | there on 2 other night(s), highest S/N 19.8; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.16 arcsec (r 21.22); shape: width 1.86, ratio 1.14 |
| R56 | 329.228572 | -7.615646 | 6.3 | 21.48 | 0.82 | 1.09 | there on 2 other night(s), highest S/N 19.0; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.23 arcsec (r 21.44) |
| R56 | 329.229302 | -7.613667 | 6.3 | 21.76 | 1.14 | 1.27 | there on 2 other night(s), highest S/N 19.4; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.16 arcsec (r 21.51) |
| R56 | 329.227593 | -7.619834 | 5.7 | 21.93 | 0.44 | 5.38 | shape: width 0.44, ratio 5.38 |
| R59 | 328.693882 | -8.560734 | 9.4 | 21.47 | 1.20 | 2.01 | there on 4 other night(s), highest S/N 30.8; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.13 arcsec (r 20.65); shape: width 1.20, ratio 2.01 |
| R59 | 328.695148 | -8.561830 | 5.8 | 22.09 | 1.61 | 1.24 | there on 4 other night(s), highest S/N 23.3; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.37 arcsec (r 20.89); shape: width 1.61, ratio 1.24 |
| R60 | 329.237182 | -7.649477 | 874.1 | 16.59 | 1.00 | 1.06 | there on 4 other night(s), highest S/N 2235.6; fewer than two deep enough empty nights; Gaia star at 0.05 arcsec, G 16.6; fixed Legacy DR10 source at 0.05 arcsec (r 16.56) |
| R60 | 329.233422 | -7.642744 | 5.4 | 23.14 | 0.53 | 5.27 | there on 4 other night(s), highest S/N 12.7; fewer than two deep enough empty nights; shape: width 0.53, ratio 5.27 |
| R61 | 328.688972 | -8.570284 | 28.6 | 20.95 | 1.52 | 1.22 | there on 4 other night(s), highest S/N 67.8; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.05 arcsec (r 20.29); shape: width 1.52, ratio 1.22 |
| R61 | 328.685829 | -8.563956 | 25.6 | 20.98 | 1.00 | 1.22 | there on 3 other night(s), highest S/N 40.5; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.21 arcsec (r 21.31) |
| R61 | 328.683368 | -8.568201 | 11.4 | 21.86 | 0.94 | 1.60 | there on 4 other night(s), highest S/N 19.5; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.06 arcsec (r 21.88); shape: width 0.94, ratio 1.60 |
| R61 | 328.690122 | -8.560948 | 10.9 | 21.81 | 0.91 | 1.54 | there on 4 other night(s), highest S/N 25.2; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.13 arcsec (r 21.76) |
| R61 | 328.686474 | -8.559911 | 7.6 | 22.48 | 1.54 | 1.76 | there on 4 other night(s), highest S/N 10.8; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.12 arcsec (r 21.5); shape: width 1.54, ratio 1.76 |
| R62 | 329.347642 | -7.573992 | 71.0 | 20.84 | 0.32 | 2.37 | there on 3 other night(s), highest S/N 4.9; fewer than two deep enough empty nights; shape: width 0.32, ratio 2.37 |
| R62 | 329.348548 | -7.572970 | 14.3 | 22.71 | 0.93 | 1.14 | there on 4 other night(s), highest S/N 9.2; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.12 arcsec (r 22.09) |
| R62 | 329.347723 | -7.573085 | 6.1 | 24.20 | 0.66 | 10.06 | there on 4 other night(s), highest S/N 8.9; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.30 arcsec (r 21.29); shape: width 0.66, ratio 10.06 |
| R62 | 329.349739 | -7.573207 | 5.5 | 23.89 | 2.23 | 1.41 | there on 2 other night(s), highest S/N 4.5; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.06 arcsec (r 23.32); shape: width 2.23, ratio 1.41 |
| R62 | 329.348150 | -7.574305 | 5.1 | 23.54 | 0.66 | 9.77 | there on 4 other night(s), highest S/N 8.3; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.37 arcsec (r 22.2); shape: width 0.66, ratio 9.77 |
| R63 | 328.707146 | -8.560870 | 427.8 | 17.87 | 0.98 | 1.09 | there on 4 other night(s), highest S/N 983.5; fewer than two deep enough empty nights; Gaia star at 0.03 arcsec, G 17.9; fixed Legacy DR10 source at 0.09 arcsec (r 17.78) |
| R63 | 328.713991 | -8.555430 | 40.4 | 20.42 | 1.01 | 1.08 | there on 4 other night(s), highest S/N 93.8; fewer than two deep enough empty nights; Gaia star at 0.02 arcsec, G 20.2; fixed Legacy DR10 source at 0.18 arcsec (r 20.3) |
| R63 | 328.714494 | -8.558826 | 6.0 | 22.42 | 0.37 | 1.94 | there on 4 other night(s), highest S/N 14.4; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.02 arcsec (r 22.03); shape: width 0.37, ratio 1.94 |
| R63 | 328.708030 | -8.556820 | 5.2 | 22.57 | 1.39 | 2.53 | there on 4 other night(s), highest S/N 13.9; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.40 arcsec (r 22.41); shape: width 1.39, ratio 2.53 |
| R64 | 329.388789 | -7.590795 | 233.3 | 19.29 | 1.39 | 1.38 | there on 4 other night(s), highest S/N 514.6; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.14 arcsec (r 16.16) |
| R64 | 329.392518 | -7.594756 | 36.7 | 21.21 | 1.86 | 1.41 | there on 4 other night(s), highest S/N 66.7; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.02 arcsec (r 18.68); shape: width 1.86, ratio 1.41 |
| R64 | 329.388232 | -7.588876 | 15.1 | 22.16 | 4.24 | 1.60 | there on 4 other night(s), highest S/N 54.9; fewer than two deep enough empty nights; shape: width 4.24, ratio 1.60 |
| R64 | 329.387971 | -7.588222 | 6.8 | 23.66 | 0.72 | 9.58 | there on 4 other night(s), highest S/N 27.4; fewer than two deep enough empty nights; shape: width 0.72, ratio 9.58 |
| R64 | 329.384967 | -7.589589 | 6.6 | 22.60 | 0.53 | 1.18 | there on 4 other night(s), highest S/N 11.5; fewer than two deep enough empty nights; shape: width 0.53, ratio 1.18 |
| R64 | 329.387348 | -7.588507 | 6.5 | 23.86 | 0.45 | 3.10 | there on 4 other night(s), highest S/N 14.2; fewer than two deep enough empty nights; shape: width 0.45, ratio 3.10 |
| R64 | 329.389751 | -7.593573 | 6.0 | 23.59 | 4.88 | 1.21 | there on 4 other night(s), highest S/N 20.0; fewer than two deep enough empty nights; shape: width 4.88, ratio 1.21 |
| R64 | 329.382109 | -7.595803 | 5.2 | 22.86 | 0.71 | 4.80 | there on 4 other night(s), highest S/N 5.8; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.11 arcsec (r 23.24); shape: width 0.71, ratio 4.80 |
| R66 | 328.688840 | -8.537616 | 1155.3 | 16.05 | 1.01 | 1.04 | there on 4 other night(s), highest S/N 3332.1; fewer than two deep enough empty nights; Gaia star at 0.03 arcsec, G 16.3; fixed Legacy DR10 source at 0.04 arcsec (r 16.24) |
| R67 | 329.365272 | -7.571879 | 753.5 | 18.36 | 1.01 | 1.04 | there on 4 other night(s), highest S/N 425.3; fewer than two deep enough empty nights; Gaia star at 0.02 arcsec, G 18.2; fixed Legacy DR10 source at 0.07 arcsec (r 18.38) |
| R67 | 329.367307 | -7.572267 | 29.0 | 22.02 | 1.31 | 1.22 | there on 4 other night(s), highest S/N 26.1; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.02 arcsec (r 21.56) |
| R67 | 329.371203 | -7.575641 | 21.6 | 22.86 | 1.93 | 1.64 | there on 4 other night(s), highest S/N 23.9; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.07 arcsec (r 20.2); shape: width 1.93, ratio 1.64 |
| R67 | 329.360650 | -7.579204 | 19.2 | 22.36 | 0.97 | 1.07 | there on 4 other night(s), highest S/N 10.5; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.08 arcsec (r 22.42) |
| R67 | 329.361276 | -7.581473 | 15.8 | 22.52 | 0.97 | 1.42 | there on 3 other night(s), highest S/N 8.1; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.24 arcsec (r 22.56) |
| R67 | 329.368913 | -7.582543 | 7.5 | 23.57 | 0.93 | 2.23 | there on 3 other night(s), highest S/N 5.3; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.11 arcsec (r 22.95); shape: width 0.93, ratio 2.23 |
| R67 | 329.369544 | -7.579064 | 5.8 | 23.63 | 1.76 | 1.04 | there on 4 other night(s), highest S/N 5.2; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.15 arcsec (r 23.36); shape: width 1.76, ratio 1.04 |
| R68 | 329.384754 | -7.573104 | 2725.5 | 16.98 | 1.07 | 1.08 | there on 4 other night(s), highest S/N 1601.2; fewer than two deep enough empty nights; Gaia star at 0.07 arcsec, G 17.3; fixed Legacy DR10 source at 0.16 arcsec (r 16.95) |
| R68 | 329.377882 | -7.581769 | 1892.4 | 17.36 | 0.99 | 1.03 | there on 4 other night(s), highest S/N 1107.4; fewer than two deep enough empty nights; Gaia star at 0.01 arcsec, G 17.4; fixed Legacy DR10 source at 0.13 arcsec (r 17.34) |
| R68 | 329.373911 | -7.571897 | 74.0 | 21.16 | 1.35 | 1.21 | there on 4 other night(s), highest S/N 55.4; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.01 arcsec (r 20.03) |
| R68 | 329.382981 | -7.577257 | 22.0 | 22.36 | 1.32 | 1.29 | there on 4 other night(s), highest S/N 16.4; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.13 arcsec (r 21.75) |
| R68 | 329.377075 | -7.582330 | 8.8 | 23.75 | 1.97 | 3.99 | there on 4 other night(s), highest S/N 55.7; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.33 arcsec (r 22.03); shape: width 1.97, ratio 3.99 |
| R68 | 329.376514 | -7.577821 | 8.8 | 23.24 | 1.01 | 1.53 | there on 4 other night(s), highest S/N 6.0; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.08 arcsec (r 22.75) |
| R68 | 329.379443 | -7.574210 | 7.2 | 23.35 | 1.09 | 1.32 | there on 2 other night(s), highest S/N 5.2; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.12 arcsec (r 22.63) |
| R68 | 329.378930 | -7.570920 | 6.2 | 23.63 | 1.60 | 1.27 | fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.59 arcsec (r 22.93); shape: width 1.60, ratio 1.27 |
| R68 | 329.377753 | -7.577653 | 6.1 | 23.69 | 1.72 | 1.51 | there on 2 other night(s), highest S/N 3.7; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.14 arcsec (r 23.2); shape: width 1.72, ratio 1.51 |
| R69 | 329.222060 | -7.591676 | 11.3 | 21.50 | 1.24 | 1.48 | there on 3 other night(s), highest S/N 24.9; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.13 arcsec (r 21.06) |
| R70 | 328.693071 | -8.534301 | 2793.0 | 15.76 | 1.00 | 1.11 | there on 4 other night(s), highest S/N 5775.0; fewer than two deep enough empty nights; Gaia star at 0.01 arcsec, G 15.8; fixed Legacy DR10 source at 0.21 arcsec (r 15.71) |
| R70 | 328.687472 | -8.532662 | 404.2 | 17.80 | 1.00 | 1.11 | there on 4 other night(s), highest S/N 867.1; fewer than two deep enough empty nights; Gaia star at 0.01 arcsec, G 17.8; fixed Legacy DR10 source at 0.12 arcsec (r 17.78) |
| R70 | 328.691466 | -8.531237 | 17.6 | 21.20 | 1.03 | 1.29 | there on 4 other night(s), highest S/N 40.9; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.03 arcsec (r 21.08) |
| R70 | 328.698418 | -8.525716 | 11.6 | 21.82 | 1.14 | 1.34 | there on 4 other night(s), highest S/N 27.2; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.12 arcsec (r 20.7) |
| R71 | 329.367294 | -7.572272 | 23.8 | 21.47 | 1.44 | 1.10 | there on 4 other night(s), highest S/N 30.8; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.04 arcsec (r 21.56); shape: width 1.44, ratio 1.10 |
| R71 | 329.371246 | -7.575635 | 13.0 | 22.64 | 2.12 | 1.29 | there on 4 other night(s), highest S/N 24.7; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.09 arcsec (r 20.2); shape: width 2.12, ratio 1.29 |
| R71 | 329.369563 | -7.579051 | 6.1 | 22.88 | 1.39 | 1.24 | there on 4 other night(s), highest S/N 6.0; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.09 arcsec (r 23.36) |
| R71 | 329.368882 | -7.582564 | 5.3 | 23.07 | 0.33 | 2.63 | there on 3 other night(s), highest S/N 5.5; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.19 arcsec (r 22.95); shape: width 0.33, ratio 2.63 |
| R72 | 329.224309 | -7.617755 | 287.6 | 17.72 | 0.98 | 1.08 | there on 2 other night(s), highest S/N 824.5; fewer than two deep enough empty nights; Gaia star at 0.02 arcsec, G 17.7; fixed Legacy DR10 source at 0.03 arcsec (r 17.58) |
| R72 | 329.225529 | -7.624116 | 39.7 | 19.86 | 1.03 | 1.05 | there on 2 other night(s), highest S/N 28.0; fewer than two deep enough empty nights; Gaia star at 0.05 arcsec, G 20.3; fixed Legacy DR10 source at 0.15 arcsec (r 20.63) |
| R72 | 329.226246 | -7.621206 | 28.1 | 20.22 | 1.01 | 1.04 | there on 2 other night(s), highest S/N 24.2; fewer than two deep enough empty nights; Gaia star at 0.04 arcsec, G 20.6; fixed Legacy DR10 source at 0.10 arcsec (r 20.67) |
| R72 | 329.232854 | -7.617845 | 26.0 | 20.31 | 1.06 | 1.09 | there on 2 other night(s), highest S/N 83.6; fewer than two deep enough empty nights; Gaia star at 0.06 arcsec, G 20.2; fixed Legacy DR10 source at 0.16 arcsec (r 20.09) |
| R72 | 329.226372 | -7.620561 | 23.0 | 20.48 | 0.96 | 1.06 | there on 2 other night(s), highest S/N 19.3; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.04 arcsec (r 21.01) |
| R72 | 329.223764 | -7.626257 | 12.2 | 21.34 | 1.06 | 1.45 | there on 2 other night(s), highest S/N 12.2; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.18 arcsec (r 20.81) |
| R72 | 329.231594 | -7.621616 | 10.2 | 21.33 | 1.23 | 1.23 | there on 2 other night(s), highest S/N 39.5; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.07 arcsec (r 21.0) |
| R72 | 329.228619 | -7.615607 | 9.4 | 21.40 | 0.91 | 1.32 | there on 2 other night(s), highest S/N 18.7; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.03 arcsec (r 21.44) |
| R72 | 329.231394 | -7.616690 | 6.1 | 22.05 | 1.56 | 1.22 | there on 2 other night(s), highest S/N 19.5; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.05 arcsec (r 21.22); shape: width 1.56, ratio 1.22 |
| R73 | 328.688835 | -8.537618 | 1465.9 | 16.58 | 1.01 | 1.32 | there on 4 other night(s), highest S/N 3354.6; fewer than two deep enough empty nights; Gaia star at 0.02 arcsec, G 16.3; fixed Legacy DR10 source at 0.02 arcsec (r 16.24) |
| R73 | 328.687425 | -8.536846 | 18.5 | 21.37 | 1.06 | 1.14 | there on 4 other night(s), highest S/N 10.2; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.15 arcsec (r 22.36) |
| R73 | 328.688675 | -8.536585 | 15.9 | 21.77 | 0.87 | 1.24 | there on 4 other night(s), highest S/N 67.3; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.41 arcsec (r 21.41) |
| R73 | 328.682888 | -8.537987 | 7.5 | 22.50 | 1.43 | 1.35 | there on 4 other night(s), highest S/N 10.1; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.20 arcsec (r 21.92); shape: width 1.43, ratio 1.35 |
| R73 | 328.685859 | -8.543112 | 7.1 | 22.38 | 0.52 | 3.05 | shape: width 0.52, ratio 3.05 |
| R73 | 328.690499 | -8.540006 | 6.5 | 22.57 | 0.95 | 2.35 | there on 4 other night(s), highest S/N 13.3; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.15 arcsec (r 21.81); shape: width 0.95, ratio 2.35 |
| R73 | 328.691818 | -8.544523 | 6.1 | 22.79 | 2.04 | 1.17 | there on 4 other night(s), highest S/N 10.8; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.04 arcsec (r 21.76); shape: width 2.04, ratio 1.17 |
| R73 | 328.689705 | -8.543583 | 5.4 | 23.01 | 1.73 | 1.93 | there on 4 other night(s), highest S/N 10.4; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.03 arcsec (r 22.36); shape: width 1.73, ratio 1.93 |
| R74 | 329.209931 | -7.633303 | 413.9 | 17.15 | 0.98 | 1.06 | there on 4 other night(s), highest S/N 1233.7; fewer than two deep enough empty nights; Gaia star at 0.01 arcsec, G 17.6; fixed Legacy DR10 source at 0.20 arcsec (r 17.56) |
| R74 | 329.204080 | -7.629060 | 102.7 | 18.63 | 0.93 | 1.09 | there on 4 other night(s), highest S/N 601.6; fewer than two deep enough empty nights; Gaia star at 0.05 arcsec, G 18.0; fixed Legacy DR10 source at 0.10 arcsec (r 17.9) |
| R74 | 329.208324 | -7.626290 | 74.3 | 19.53 | 1.37 | 1.21 | there on 4 other night(s), highest S/N 251.8; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.05 arcsec (r 17.33) |
| R74 | 329.206166 | -7.625706 | 17.5 | 21.24 | 2.32 | 2.57 | there on 4 other night(s), highest S/N 71.7; fewer than two deep enough empty nights; fixed Legacy DR10 source at 0.28 arcsec (r 19.25); shape: width 2.32, ratio 2.57 |

## Image numbers

| id | image | UTC middle | Gaia stars | scatter RA, Dec (arcsec) | tie error (arcsec) | star FWHM (arcsec) | 3.5 limit mag |
|---|---|---|---|---|---|---|---|
| R51 | cfht-602495 | 2001-09-11T09:36:44.610 | 51 | 0.014, 0.012 | 0.0048 | 0.711 | 23.26 |
| R52 | sdss-2576-5-52-g | 2001-09-19T06:06:25.057 | 159 | 0.032, 0.029 | 0.0061 | 1.49 | 22.06 |
| R53 | sdss-2576-5-52-r | 2001-09-19T06:01:31.964 | 176 | 0.024, 0.032 | 0.0053 | 1.201 | 22.78 |
| R54 | sdss-2576-5-52-i | 2001-09-19T06:02:40.989 | 171 | 0.021, 0.025 | 0.0045 | 1.27 | 22.63 |
| R55 | sdss-1659-2-158-r | 2000-09-03T05:49:39.296 | 126 | 0.021, 0.021 | 0.0047 | 1.038 | 23.0 |
| R56 | sdss-2576-5-52-g | 2001-09-19T06:06:18.877 | 150 | 0.033, 0.029 | 0.0064 | 1.487 | 22.31 |
| R57 | sdss-1659-2-158-i | 2000-09-03T05:50:46.572 | 121 | 0.018, 0.017 | 0.004 | None | None |
| R58 | sdss-1659-2-158-g | 2000-09-03T05:54:21.100 | 96 | 0.029, 0.044 | 0.0097 | None | None |
| R59 | sdss-1659-2-158-g | 2000-09-03T05:54:28.044 | 134 | 0.030, 0.045 | 0.0083 | 1.255 | 22.39 |
| R60 | sdss-2576-5-52-r | 2001-09-19T06:01:33.492 | 176 | 0.025, 0.032 | 0.0053 | 1.203 | 22.52 |
| R61 | sdss-1659-2-158-i | 2000-09-03T05:50:51.699 | 143 | 0.019, 0.017 | 0.0038 | 0.947 | 23.11 |
| R62 | cfht-602494 | 2001-09-11T09:33:26.050 | 55 | 0.012, 0.012 | 0.0042 | 0.691 | 24.13 |
| R63 | sdss-1659-2-158-r | 2000-09-03T05:49:45.446 | 151 | 0.022, 0.022 | 0.0045 | 1.048 | 23.05 |
| R64 | cfht-602495 | 2001-09-11T09:36:44.610 | 88 | 0.015, 0.021 | 0.0049 | 0.709 | 23.07 |
| R65 | sdss-2576-5-52-r | 2001-09-19T06:01:29.416 | 168 | 0.024, 0.032 | 0.0054 | 1.202 | 22.82 |
| R66 | sdss-1659-2-158-g | 2000-09-03T05:54:26.096 | 119 | 0.030, 0.047 | 0.0091 | 1.251 | 22.31 |
| R67 | cfht-602494 | 2001-09-11T09:33:26.050 | 70 | 0.011, 0.015 | 0.0041 | 0.688 | 24.12 |
| R68 | cfht-602494 | 2001-09-11T09:33:26.050 | 73 | 0.011, 0.013 | 0.0036 | 0.687 | 24.11 |
| R69 | sdss-2576-5-52-i | 2001-09-19T06:02:40.852 | 169 | 0.020, 0.025 | 0.0044 | 1.272 | 22.55 |
| R70 | sdss-1659-2-158-r | 2000-09-03T05:49:40.296 | 115 | 0.021, 0.021 | 0.0049 | 1.033 | 22.98 |
| R71 | cfht-602495 | 2001-09-11T09:36:44.610 | 72 | 0.016, 0.017 | 0.0049 | 0.713 | 23.25 |
| R72 | sdss-2576-5-52-i | 2001-09-19T06:02:43.559 | 177 | 0.020, 0.025 | 0.0043 | 1.272 | 22.46 |
| R73 | sdss-1659-2-158-i | 2000-09-03T05:50:50.592 | 122 | 0.018, 0.015 | 0.0038 | 0.939 | 23.14 |
| R74 | sdss-2576-5-52-g | 2001-09-19T06:06:14.871 | 143 | 0.033, 0.030 | 0.0066 | 1.482 | 22.28 |

## Doubts
- R65 (S/N 5.80, ratio 2.04) and R70 (S/N 5.05) are weak. No other region of this list shows a source at the same place. R65 passes its shape only through planted copies (300 copies, ratio 1.07 to 3.59). A weak cosmic ray or a noise peak is not excluded. In the six SDSS frames the same filter finds no negative peak of 5 or deeper, so pure noise at this level is rare.
- R72 (S/N 5.18) also needs the planted copies: its width of 1.45 is above 1.40 (copies: 0.39 to 1.84).
- R56 holds a peak of S/N 5.72 at 329.22759, -7.61983. It has no counterpart on other nights. It is rejected by its width: 0.44, where the copies give 0.46 to 2.60. It lies within 0.4 arcsec of the accepted sources of R53 and R72.
- R73 holds a peak of S/N 7.09 at 328.68586, -8.54311. It has no counterpart on other nights. It is rejected by its width: 0.52, where the copies give 0.63 to 1.45. It lies within 0.4 arcsec of the accepted sources of R55 and R66.
- R67 and R71 are 0.16 arcsec apart in RA, on two images 3.3 minutes apart. The error of each is about 0.02 arcsec.
- R67 and R71: Legacy DR10 has a faint source 1.7 to 1.8 arcsec away (g 25.6, r 25.0, z 24.5). For R67 it is 2.53 mag below the source in z, just past the limit of 2.5. With a slightly fainter reading R67 would be rejected.
- R53, R56, R65 and R72: only two DECam chips of other nights hold these places well inside the chip. Both are deep enough.
- No DECam i-band image was used for the i frames. g and r stand in.
- R57 and R58 lie off their frames. Nothing can be said about them.
- R55, R66, R70 and R73 lie near the lower edge of the frame. The accepted sources there are 75 pixels or more from the edge.
- The other nights are 16 to 18 years later. A star with a large motion that is not in Gaia could pass as a source that is gone.
- One image cannot show that a source moves. Known minor planets were not checked, to keep the measurement blind.
