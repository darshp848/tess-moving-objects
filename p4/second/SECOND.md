# Second, blind measurement of 21 regions

Date: 25 December 2026. The measurer was not told which regions hold something, or what object this is about. Only the files of this folder were read. No earlier place was seen. Nothing was sent to anyone. A source accepted here passed fixed rules on one image. It is not a confirmed object.

## What was done
- Images and flag maps of 7 DECam chips came from the Legacy Surveys viewer (DR11).
- Stars came from Gaia DR3 (G 15 to 20.8, proper motions applied to the date of each image).
- Each region was searched to 10 arcsec for peaks of S/N 3.5 or more.
- For each source of S/N 5 or more, 3 or 4 chips of other nights were probed with the same filter. The largest value within 1.0 arcsec counts.
- Pan-STARRS DR2 (stack and mean, 2 arcsec) and the Legacy Surveys DR10 catalogue (3 arcsec) were asked for each such source.
- "Deep enough" means: the S/N 5 limit of that chip is at least as faint as the source, both on the Gaia G scale of their own image.

## Changes to the program
- `measure2_wide.py` is `measure2.py` with a search radius of 10 arcsec instead of 4. The old extra margin of 0.5 arcsec was kept. Results are stored by region id. The noise box was not changed: it is 200 pixels (about 53 arcsec) wide and still surrounds the region.
- `fetch.py`, `others.py`, `probe.py`, `lscat.py`, `extra.py`, `r09_neighbour.py`, `finish.py` and `md.py` are new. They fetch data, probe other nights, check the rules and write the tables. `check2.py` was not used.
- R07 lies on the chip edge, where the program stops. The part on the chip was searched in one more run, centred 43 pixels further in, with the same program. This is an addition to the task.

## Result by region
Errors are the total error (centroid from 60 planted copies, plus the Gaia tie). Magnitudes are on the Gaia G scale, without a colour term. Width is relative to the stars.

| id | image | UTC middle | result | RA | Dec | error RA, Dec (arcsec) | S/N | mag | width | ratio | other nights: S/N within 1 arcsec |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R01 | decam-660462-N26 (r) | 2017-07-21T05:42:20.166 | nothing accepted; highest peak S/N 3.29 (3.5 limit mag 23.75) | | | | | | | | |
| R02 | decam-660463-N26 (g) | 2017-07-21T05:44:38.994 | nothing accepted; highest peak S/N 2.71 (3.5 limit mag 22.82) | | | | | | | | |
| R03 | decam-1321786-S11 (i) | 2024-08-26T06:28:56.075 | nothing accepted; region is off this chip (centre at pixel x -162, y 2870) | | | | | | | | |
| R04 | decam-660462-N26 (r) | 2017-07-21T05:42:20.166 | nothing accepted; highest peak S/N 2.13 (3.5 limit mag 23.67) | | | | | | | | |
| R05 | decam-661964-N27 (r) | 2017-07-25T06:49:34.396 | nothing accepted; highest S/N 24.21, rejected | | | | | | | | |
| R06 | decam-660463-N26 (g) | 2017-07-21T05:44:38.994 | accepted | 342.9779167 | 8.3312362 | 0.046, 0.043 | 19.67 | 21.10 | 1.09 | 1.18 | 2017-07-25 g 1.1, 2017-09-17 g 1.3, 2017-07-30 g 0.6, 2017-07-26 r 1.5 |
| R07 | decam-1321786-S11 (i) | 2024-08-26T06:28:56.075 | nothing accepted; centre 1.8 px from the edge, about half of the region is on the chip; no peak of 3.5 there (limit mag 23.75) | | | | | | | | |
| R08 | decam-669945-S28 (r) | 2017-08-21T04:20:01.769 | nothing accepted; highest S/N 106.19, rejected | | | | | | | | |
| R09 | decam-1321786-S11 (i) | 2024-08-26T06:28:56.075 | accepted | 347.9433955 | 14.8226688 | 0.078, 0.068 | 10.00 | 22.67 | 0.78 | 1.39 | 2018-08-09 g 1.0, 2018-08-12 g 1.2, 2014-08-11 z 0.6 (too shallow), 2017-10-25 z 3.1 |
| R10 | decam-488158-N1 (z) | 2015-10-29T00:53:18.338 | nothing accepted; highest S/N 14.55, rejected | | | | | | | | |
| R11 | decam-488158-N1 (z) | 2015-10-29T00:53:18.338 | nothing accepted; highest S/N 174.50, rejected | | | | | | | | |
| R12 | decam-669945-S28 (r) | 2017-08-21T04:20:01.769 | nothing accepted; highest S/N 5.72, rejected | | | | | | | | |
| R13 | decam-670328-N27 (r) | 2017-08-22T04:01:55.276 | nothing accepted; region is off this chip (centre at pixel x 2, y -176) | | | | | | | | |
| R14 | decam-670328-N27 (r) | 2017-08-22T04:01:55.276 | nothing accepted; highest peak S/N 3.00 (3.5 limit mag 23.99) | | | | | | | | |
| R15 | decam-661964-N27 (r) | 2017-07-25T06:49:34.396 | nothing accepted; region is off this chip (centre at pixel x -123, y 2289) | | | | | | | | |
| R16 | decam-670328-N27 (r) | 2017-08-22T04:01:55.276 | nothing accepted; region is off this chip (centre at pixel x 317, y -524) | | | | | | | | |
| R17 | decam-661964-N27 (r) | 2017-07-25T06:49:34.396 | accepted | 342.9221617 | 8.3324804 | 0.038, 0.054 | 14.33 | 22.07 | 0.91 | 1.17 | 2017-07-21 r 1.9, 2017-08-22 r 1.6, 2017-09-17 g 1.4, 2014-08-15 z 1.6 |
| R18 | decam-669945-S28 (r) | 2017-08-21T04:20:01.769 | accepted | 342.4709731 | 8.2736747 | 0.117, 0.079 | 10.42 | 22.22 | 1.17 | 1.17 | 2017-07-21 r 1.1, 2017-07-25 r -0.3, 2018-09-09 r 2.9, 2016-08-11 g 0.1 |
| R19 | decam-660462-N26 (r) | 2017-07-21T05:42:20.166 | accepted | 342.9779406 | 8.3312243 | 0.060, 0.053 | 15.94 | 22.16 | 1.02 | 1.13 | 2017-07-26 r 1.2, 2017-07-25 r 1.7, 2017-08-22 r 2.0, 2017-09-17 g 1.3 |
| R20 | decam-488158-N1 (z) | 2015-10-29T00:53:18.338 | accepted | 339.7911166 | 5.9005751 | 0.093, 0.107 | 7.18 | 23.22 | 0.76 | 1.82 | 2014-08-15 z 1.0, 2016-08-13 z 1.9, 2017-07-19 g 0.2 (too shallow), 2018-09-10 g 0.9 (too shallow) |
| R21 | decam-660463-N26 (g) | 2017-07-21T05:44:38.994 | nothing accepted; highest peak S/N 2.52 (3.5 limit mag 22.98) | | | | | | | | |

## Rejected sources of S/N 5 or more

| id | RA | Dec | S/N | mag | width | ratio | reason |
|---|---|---|---|---|---|---|---|
| R05 | 342.936692 | 8.307946 | 24.2 | 22.01 | 1.66 | 1.33 | shape: width 1.66, ratio 1.33; S/N 3.5 or more at the place on 3 other night(s), highest 29.9; fewer than two deep enough empty nights; fixed catalogue source 0.13 arcsec away (Legacy DR10, r 21.02) |
| R06 | 342.974560 | 8.328989 | 8.5 | 22.31 | 0.94 | 2.02 | shape: width 0.94, ratio 2.02; S/N 3.5 or more at the place on 4 other night(s), highest 9.1; fewer than two deep enough empty nights; fixed catalogue source 0.11 arcsec away (Legacy DR10, r 22.53) |
| R08 | 342.471767 | 8.254404 | 106.2 | 19.78 | 0.32 | 1.14 | shape: width 0.32, ratio 1.14 |
| R08 | 342.471890 | 8.255393 | 13.0 | 21.66 | 1.54 | 1.29 | shape: width 1.54, ratio 1.29; S/N 3.5 or more at the place on 4 other night(s), highest 13.3; fewer than two deep enough empty nights; fixed catalogue source 0.05 arcsec away (Legacy DR10, r 22.23) |
| R09 | 347.942421 | 14.824464 | 110.6 | 20.30 | 1.35 | 1.21 | S/N 3.5 or more at the place on 3 other night(s), highest 49.9; fewer than two deep enough empty nights; fixed catalogue source 0.02 arcsec away (Legacy DR10, r 19.3) |
| R09 | 347.940676 | 14.821188 | 51.4 | 21.09 | 1.39 | 1.54 | S/N 3.5 or more at the place on 4 other night(s), highest 52.2; fewer than two deep enough empty nights; fixed catalogue source 0.04 arcsec away (Legacy DR10, r 20.3) |
| R09 | 347.942122 | 14.820781 | 7.6 | 22.92 | 0.96 | 1.42 | S/N 3.5 or more at the place on 1 other night(s), highest 4.5; fixed catalogue source 0.08 arcsec away (Legacy DR10, r 23.63) |
| R10 | 339.796723 | 5.876375 | 14.6 | 22.22 | 1.26 | 1.19 | S/N 3.5 or more at the place on 2 other night(s), highest 19.9; fixed catalogue source 0.05 arcsec away (Legacy DR10, r 23.19) |
| R11 | 339.766022 | 5.892240 | 174.5 | 19.49 | 1.37 | 1.06 | S/N 3.5 or more at the place on 4 other night(s), highest 248.9; fewer than two deep enough empty nights; fixed catalogue source 0.07 arcsec away (Legacy DR10, r 17.06) |
| R11 | 339.764413 | 5.892933 | 5.6 | 24.22 | 1.08 | 5.94 | S/N 3.5 or more at the place on 4 other night(s), highest 12.2; fewer than two deep enough empty nights |
| R12 | 342.463877 | 8.292935 | 5.7 | 23.04 | 0.97 | 1.70 | S/N 3.5 or more at the place on 4 other night(s), highest 7.2; fewer than two deep enough empty nights; fixed catalogue source 0.41 arcsec away (Legacy DR10, r 22.71) |
| R17 | 342.922887 | 8.331878 | 21.4 | 21.62 | 1.00 | 1.16 | S/N 3.5 or more at the place on 3 other night(s), highest 31.0; fewer than two deep enough empty nights; fixed catalogue source 0.05 arcsec away (Legacy DR10, r 21.62) |
| R17 | 342.924129 | 8.329826 | 12.6 | 22.49 | 1.49 | 1.30 | shape: width 1.49, ratio 1.30; S/N 3.5 or more at the place on 3 other night(s), highest 14.8; fewer than two deep enough empty nights; fixed catalogue source 0.03 arcsec away (Legacy DR10, r 21.92) |
| R18 | 342.474547 | 8.271539 | 12.9 | 21.70 | 1.06 | 1.29 | S/N 3.5 or more at the place on 4 other night(s), highest 22.9; fewer than two deep enough empty nights; fixed catalogue source 0.10 arcsec away (Legacy DR10, r 21.69); 8 flagged pixels within 4 px |

## Image numbers

| image | UTC middle | Gaia stars | scatter RA, Dec (arcsec) | star FWHM (arcsec) | 3.5 limit mag |
|---|---|---|---|---|---|
| R01 decam-660462-N26 | 2017-07-21T05:42:20.166 | 67 | 0.0139, 0.012 | 1.125 | 23.75 |
| R02 decam-660463-N26 | 2017-07-21T05:44:38.994 | 47 | 0.0218, 0.0198 | 1.211 | 22.82 |
| R03 decam-1321786-S11 | 2024-08-26T06:28:56.075 | 47 | 0.0111, 0.0118 | None | None |
| R04 decam-660462-N26 | 2017-07-21T05:42:20.166 | 60 | 0.0144, 0.0138 | 1.128 | 23.67 |
| R05 decam-661964-N27 | 2017-07-25T06:49:34.396 | 75 | 0.014, 0.0109 | 1.215 | 23.65 |
| R06 decam-660463-N26 | 2017-07-21T05:44:38.994 | 62 | 0.0205, 0.0198 | 1.21 | 22.98 |
| R07 decam-1321786-S11 | 2024-08-26T06:28:56.075 | 62 | 0.0102, 0.0126 | None | None |
| R08 decam-669945-S28 | 2017-08-21T04:20:01.769 | 68 | 0.0135, 0.0193 | 1.699 | 23.57 |
| R09 decam-1321786-S11 | 2024-08-26T06:28:56.075 | 70 | 0.0098, 0.0137 | 1.378 | 23.61 |
| R10 decam-488158-N1 | 2015-10-29T00:53:18.338 | 69 | 0.0081, 0.0103 | 1.072 | 23.64 |
| R11 decam-488158-N1 | 2015-10-29T00:53:18.338 | 64 | 0.0081, 0.0071 | 1.078 | 23.06 |
| R12 decam-669945-S28 | 2017-08-21T04:20:01.769 | 81 | 0.0127, 0.0199 | 1.704 | 23.49 |
| R13 decam-670328-N27 | 2017-08-22T04:01:55.276 | 54 | 0.0094, 0.0107 | None | None |
| R14 decam-670328-N27 | 2017-08-22T04:01:55.276 | 30 | 0.005, 0.011 | 0.84 | 23.99 |
| R15 decam-661964-N27 | 2017-07-25T06:49:34.396 | 38 | 0.0119, 0.0103 | None | None |
| R16 decam-670328-N27 | 2017-08-22T04:01:55.276 | 47 | 0.0081, 0.0112 | None | None |
| R17 decam-661964-N27 | 2017-07-25T06:49:34.396 | 54 | 0.0126, 0.0098 | 1.215 | 23.57 |
| R18 decam-669945-S28 | 2017-08-21T04:20:01.769 | 74 | 0.0125, 0.019 | 1.702 | 23.31 |
| R19 decam-660462-N26 | 2017-07-21T05:42:20.166 | 60 | 0.0132, 0.0128 | 1.132 | 23.71 |
| R20 decam-488158-N1 | 2015-10-29T00:53:18.338 | 84 | 0.0093, 0.01 | 1.073 | 23.9 |
| R21 decam-660463-N26 | 2017-07-21T05:44:38.994 | 52 | 0.021, 0.0192 | 1.21 | 22.98 |

R07 edge run: star FWHM and Gaia numbers are in `measured.json` under `edge_run`.

## Doubts
- R20 is the weakest accepted source. Its axis ratio is 1.82, above 1.6. It passes only because its S/N is below 8 and planted copies stand in: 300 copies on the same chip gave a width of 0.61 to 1.80 and a ratio of 1.06 to 3.46 (central 95%). Only the two z-band nights are deep enough. Pan-STARRS has one single g-band detection (magnitude 21.7) less than 0.1 arcsec from this place, not repeated and not in the stack. The four other DECam nights show nothing there. A star of z magnitude 18.7 lies 7.9 arcsec away. So an artefact is not excluded.
- R09: the width is 0.78 and the ratio 1.39, close to the limits. On 2017-10-25 (z) there is a peak of S/N 3.9 at 1.4 arcsec from the source. It is not in the DR10 catalogue. At its place the other z images of 2014 and 2018 and the g and r images of 2018 show 1.5 or less. It was taken as noise, not as a fixed source. If it were counted as fixed, R09 would be rejected. The same image gives 3.1 within 1.0 arcsec of the source, just under the limit of 3.5. No i-band image of another night was found, so other bands stand in.
- R06 and R19 have the same place within the errors, on two images 2.3 minutes apart. The g image gives a magnitude 1.1 brighter than the r image. The colour term is not modelled, and it may not explain all of this.
- R18: the seeing is poor (FWHM 1.7 arcsec). On 2018-09-09 the place has S/N 2.9.
- R17: a fixed star lies 3.4 arcsec away. The two were fitted together.
- The rule on fixed sources within 2.0 arcsec asks for a depth of 2.5 mag below the source. The single chips and the DR10 catalogue do not reach that for the faint sources. A very faint fixed neighbour is not excluded.
- Four regions (R03, R13, R15, R16) lie off the named chip. Nothing can be said about them. About half of R07 is off the chip.
- Four other-night chips were probed for some places, where the task asked for 2 or 3.
- One image cannot show that a source moves. A cosmic ray with the width of a star, or a variable source, could also pass these rules.
- Not checked: known minor planets at these places and times. This was left out to keep the measurement blind.
