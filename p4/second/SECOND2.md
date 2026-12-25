# Second, blind measurement of 18 more regions (R31 to R48)

Date: 25 December 2026. The measurer was not told which regions hold something, or what object this is about. Only the files of this folder were read. Nothing was sent to anyone. A source accepted here passed fixed rules on one image. It is not a confirmed object.

## What was done
- Same program (`measure2_wide.py`), rules and limits as for the first list. See `SECOND.md` for the method.
- Four images are viewer chips. Up to 4 chips of other nights were probed for each source of S/N 5 or more. Pan-STARRS DR2 and the Legacy Surveys DR10 catalogue were asked too.
- Two images are raw DECam chips (30 s, r). They were read with the reader of the program: overscan, gain, no flat, and the bad mask of the program, as no flag map exists.
- The scripts of this run are in `round2/`.
- R48 lies within 30 pixels of a chip corner, where the program stops. It was searched in one more run, centred further in, with a wider radius (24 arcsec) that covers the whole region. Only sources within the region were kept. This is an addition to the program.

## The two raw frames cannot be used
Both raw frames are far out of focus. Each star is a ring about 10 arcsec wide. The program tied only 3 Gaia stars, and 15 are needed. Those 3 are probably chance matches. So no source, limit or star width is valid for R32, R34, R42, R44, R45 and R46. This is not a statement that nothing is there. The cosmic-ray check was not needed, as no source was kept.

A rough match of 7 bright rings per frame to Gaia (G 11.5 to 15.5) agrees with the header places used here to about 10 pixels. By it, only R42 and R46 fall on the chips. The other four are off the chip. From the light spread over the ring, a guess of the depth is magnitude 18. This was not measured.

## Result by region
Errors are the total error (centroid from 60 planted copies, plus the Gaia tie). Magnitudes are on the Gaia G scale, without a colour term. Width is relative to the stars.

| id | image | UTC middle | result | RA | Dec | error RA, Dec (arcsec) | S/N | mag | width | ratio | other nights: S/N within 1 arcsec |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R31 | decam-661967-N27 (g) | 2017-07-25T06:58:48.466 | nothing accepted; highest peak S/N 2.02 (3.5 limit mag 23.07) | | | | | | | | |
| R32 | c4d_150829_014247_ori (r) | 2015-08-29T01:41:39.241 | nothing accepted; frame far out of focus: every star is a ring about 10 arcsec wide; the Gaia tie has 3 stars (15 needed), so no width, limit or place is valid; the region is also off this chip | | | | | | | | |
| R33 | decam-562820-N10 (g) | 2016-08-11T05:43:50.144 | accepted | 341.8656404 | 7.3548263 | 0.043, 0.048 | 17.91 | 21.70 | 0.91 | 1.18 | 2017-07-26 g 2.9, 2017-07-23 r 1.1, 2017-08-21 r 1.6, 2018-09-09 r 1.9 |
| R34 | c4d_150829_014344_ori (r) | 2015-08-29T01:42:36.445 | nothing accepted; frame far out of focus: every star is a ring about 10 arcsec wide; the Gaia tie has 3 stars (15 needed), so no width, limit or place is valid; the region is also off this chip | | | | | | | | |
| R35 | decam-661967-N27 (g) | 2017-07-25T06:58:48.466 | accepted | 342.9220668 | 8.3324730 | 0.041, 0.048 | 16.95 | 21.26 | 1.02 | 1.02 | 2017-07-21 g 1.7, 2017-09-17 g 1.6, 2017-08-22 r 1.6, 2014-08-15 z 1.3 |
| R36 | decam-562813-N10 (z) | 2016-08-11T05:28:43.771 | nothing accepted; highest peak S/N 3.02 (3.5 limit mag 22.67) | | | | | | | | |
| R37 | decam-670328-N26 (r) | 2017-08-22T04:01:55.276 | nothing accepted; region is off this chip (centre at pixel x -95, y 3746) | | | | | | | | |
| R38 | decam-562813-N10 (z) | 2016-08-11T05:28:43.771 | nothing accepted; highest S/N 16.11, rejected | | | | | | | | |
| R39 | decam-562820-N10 (g) | 2016-08-11T05:43:50.144 | nothing accepted; highest S/N 97.30, rejected | | | | | | | | |
| R40 | decam-670328-N26 (r) | 2017-08-22T04:01:55.276 | nothing accepted; region is off this chip (centre at pixel x 296, y 4274) | | | | | | | | |
| R41 | decam-562820-N10 (g) | 2016-08-11T05:43:50.144 | nothing accepted; highest peak S/N 2.38 (3.5 limit mag 23.36) | | | | | | | | |
| R42 | c4d_150829_014344_ori (r) | 2015-08-29T01:42:36.445 | nothing accepted; frame far out of focus: every star is a ring about 10 arcsec wide; the Gaia tie has 3 stars (15 needed), so no width, limit or place is valid | | | | | | | | |
| R43 | decam-562813-N10 (z) | 2016-08-11T05:28:43.771 | nothing accepted; highest S/N 4.64, rejected | | | | | | | | |
| R44 | c4d_150829_014247_ori (r) | 2015-08-29T01:41:39.241 | nothing accepted; frame far out of focus: every star is a ring about 10 arcsec wide; the Gaia tie has 3 stars (15 needed), so no width, limit or place is valid; the region is also off this chip | | | | | | | | |
| R45 | c4d_150829_014344_ori (r) | 2015-08-29T01:42:36.445 | nothing accepted; frame far out of focus: every star is a ring about 10 arcsec wide; the Gaia tie has 3 stars (15 needed), so no width, limit or place is valid; the region is also off this chip | | | | | | | | |
| R46 | c4d_150829_014247_ori (r) | 2015-08-29T01:41:39.241 | nothing accepted; frame far out of focus: every star is a ring about 10 arcsec wide; the Gaia tie has 3 stars (15 needed), so no width, limit or place is valid | | | | | | | | |
| R47 | decam-661967-N27 (g) | 2017-07-25T06:58:48.466 | nothing accepted; region is off this chip (centre at pixel x -140, y 2224) | | | | | | | | |
| R48 | decam-670328-N26 (r) | 2017-08-22T04:01:55.276 | accepted | 342.4525771 | 8.2694029 | 0.042, 0.037 | 17.23 | 22.18 | 0.94 | 1.38 | 2017-08-21 r 1.4, 2017-07-21 r 1.3, 2017-07-25 r 1.0, 2016-08-11 g 2.3 |

## Rejected sources of S/N 5 or more

| id | RA | Dec | S/N | mag | width | ratio | reason |
|---|---|---|---|---|---|---|---|
| R33 | 341.862704 | 7.354704 | 6.2 | 22.75 | 0.80 | 2.78 | S/N 3.5 or more at the place on 4 other night(s), highest 7.9; fewer than two deep enough empty nights; fixed catalogue source 0.16 arcsec away (Legacy DR10, r 23.39) |
| R35 | 342.922906 | 8.331872 | 13.6 | 21.51 | 1.03 | 1.07 | S/N 3.5 or more at the place on 3 other night(s), highest 31.0; fewer than two deep enough empty nights; fixed catalogue source 0.06 arcsec away (Legacy DR10, r 21.62) |
| R38 | 341.838528 | 7.346002 | 16.1 | 21.61 | 1.24 | 1.26 | S/N 3.5 or more at the place on 4 other night(s), highest 27.4; fewer than two deep enough empty nights; fixed catalogue source 0.09 arcsec away (Legacy DR10, r 21.4) |
| R38 | 341.841047 | 7.343386 | 10.6 | 22.22 | 3.16 | 1.03 | shape: width 3.16, ratio 1.03; S/N 3.5 or more at the place on 4 other night(s), highest 13.5; fewer than two deep enough empty nights; fixed catalogue source 0.07 arcsec away (Legacy DR10, r 21.74) |
| R39 | 341.885552 | 7.366075 | 97.3 | 19.85 | 1.00 | 1.03 | S/N 3.5 or more at the place on 4 other night(s), highest 129.2; fewer than two deep enough empty nights; fixed catalogue source 0.01 arcsec away (Legacy DR10, r 19.72) |
| R39 | 341.886091 | 7.363251 | 5.7 | 23.00 | 2.66 | 1.28 | S/N 3.5 or more at the place on 3 other night(s), highest 5.5; fewer than two deep enough empty nights; fixed catalogue source 0.14 arcsec away (Legacy DR10, r 23.51) |

## Image numbers

| image | UTC middle | Gaia stars | scatter RA, Dec (arcsec) | star FWHM (arcsec) | 3.5 limit mag |
|---|---|---|---|---|---|
| R31 decam-661967-N27 | 2017-07-25T06:58:48.466 | 60 | 0.0182, 0.0277 | 1.304 | 23.07 |
| R32 c4d_150829_014247_ori | 2015-08-29T01:41:39.241 | 3 | 0.0, 0.0 | None | None |
| R33 decam-562820-N10 | 2016-08-11T05:43:50.144 | 51 | 0.0171, 0.0187 | 1.396 | 23.42 |
| R34 c4d_150829_014344_ori | 2015-08-29T01:42:36.445 | 3 | 0.0, 0.0 | None | None |
| R35 decam-661967-N27 | 2017-07-25T06:58:48.466 | 54 | 0.0189, 0.027 | 1.303 | 22.95 |
| R36 decam-562813-N10 | 2016-08-11T05:28:43.771 | 51 | 0.0134, 0.0139 | 1.825 | 22.67 |
| R37 decam-670328-N26 | 2017-08-22T04:01:55.276 | 38 | 0.0093, 0.0082 | None | None |
| R38 decam-562813-N10 | 2016-08-11T05:28:43.771 | 63 | 0.0145, 0.0165 | 1.828 | 23.01 |
| R39 decam-562820-N10 | 2016-08-11T05:43:50.144 | 37 | 0.0166, 0.0184 | 1.398 | 23.38 |
| R40 decam-670328-N26 | 2017-08-22T04:01:55.276 | 26 | 0.0088, 0.0087 | None | None |
| R41 decam-562820-N10 | 2016-08-11T05:43:50.144 | 36 | 0.0167, 0.0181 | 1.398 | 23.36 |
| R42 c4d_150829_014344_ori | 2015-08-29T01:42:36.445 | 3 | 0.0, 0.0 | None | None |
| R43 decam-562813-N10 | 2016-08-11T05:28:43.771 | 53 | 0.0142, 0.0142 | 1.828 | 22.96 |
| R44 c4d_150829_014247_ori | 2015-08-29T01:41:39.241 | 3 | 0.0, 0.0 | None | None |
| R45 c4d_150829_014344_ori | 2015-08-29T01:42:36.445 | 3 | 0.0, 0.0 | None | None |
| R46 c4d_150829_014247_ori | 2015-08-29T01:41:39.241 | 3 | 0.0, 0.0 | None | None |
| R47 decam-661967-N27 | 2017-07-25T06:58:48.466 | 40 | 0.0177, 0.0236 | None | None |
| R48 decam-670328-N26 | 2017-08-22T04:01:55.276 | 30 | 0.0099, 0.0086 | 0.863 | 23.91 |

## Doubts
- R48: the source is 19 pixels from the chip edge. The nearest flagged pixel is 6.4 pixels away. The fit box is on the chip. Chip edges can shift places by an amount that the error given here does not include. Gaia stars lie on one side of it only.
- R35: a fixed star lies 3.7 arcsec away. The two were fitted together.
- R33: Pan-STARRS has two single detections, 0.6 and 1.5 arcsec from the place, not repeated and not in the stack. The other-night chips show nothing there above 2.9.
- R43: a peak of S/N 4.64 lies at 341.86575, 7.35480. It is below the limit of 5 and its shape is not that of a star, so it is not accepted. It is 0.4 arcsec from the accepted source of R33. That image was taken 15 minutes later.
- The rule on fixed sources within 2.0 arcsec asks for a depth of 2.5 mag below the source. The data do not reach that for the faint sources.
- One image cannot show that a source moves. A variable source could also pass these rules.
- Known minor planets were not checked, to keep the measurement blind.

## Correction to the first list (R07)
`SECOND.md` says that the part of R07 on the chip was searched. That run used 10 arcsec around a shifted point and so missed part of the region. It was run again with a wider radius. About half of the region is on the chip, and 43% of that half is flagged edge. The highest peak is 2.42 (limit magnitude 23.75). The result stays: nothing accepted. The first files were not changed.
