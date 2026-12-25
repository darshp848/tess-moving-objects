# C35 at CFHT (MegaCam): written before any image was opened

Written 2026-12-25 03:35 UTC. Lists from CADC; every image is public. Orbit: 12 weekly places from the ZTF sums of August to December 2019 ([C35_obs.json](C35_obs.json)) and the S17 track. Places seen from CFHT; error 1 sigma, long and short axis.

| Image | Middle, UTC | Filter | Seconds | RA | Dec | Error (arcsec) |
|---|---|---|---|---|---|---|
| 2184196 | 2017-09-22 12:53:54 | gri.MP9605 | 40 | 14.840045 | +24.368562 | 23.7 x 4.2 |
| 2184197 | 2017-09-22 12:55:15 | gri.MP9605 | 40 | 14.840003 | +24.368558 | 23.7 x 4.2 |
| 2184198 | 2017-09-22 12:56:37 | gri.MP9605 | 40 | 14.839962 | +24.368555 | 23.7 x 4.2 |
| 2506865 | 2020-08-18 11:48:33 | r.MP9602 | 210 | 28.627557 | +35.442696 | 5.6 x 1.5 |
| 2506867 | 2020-08-18 11:56:56 | r.MP9602 | 210 | 28.627476 | +35.442819 | 5.6 x 1.5 |
| 2694923 | 2022-01-05 05:12:06 | i.MP9703 | 121 | 28.445207 | +38.127012 | 13.3 x 7.1 |
| 2694924 | 2022-01-05 05:14:51 | i.MP9703 | 121 | 28.445196 | +38.126977 | 13.3 x 7.1 |
| 2694925 | 2022-01-05 05:17:37 | i.MP9703 | 121 | 28.445186 | +38.126943 | 13.3 x 7.1 |
| 2694926 | 2022-01-05 05:20:23 | i.MP9703 | 121 | 28.445175 | +38.126908 | 13.3 x 7.1 |
| 2694927 | 2022-01-05 05:23:09 | i.MP9703 | 121 | 28.445165 | +38.126874 | 13.3 x 7.1 |
| 2770934 | 2022-07-20 13:30:31 | r.MP9602 | 180 | 38.034434 | +40.839662 | 28.6 x 6.9 |
| 2770935 | 2022-07-20 13:34:16 | r.MP9602 | 180 | 38.034503 | +40.839745 | 28.6 x 6.9 |
| 2770936 | 2022-07-20 13:38:01 | r.MP9602 | 180 | 38.034573 | +40.839828 | 28.6 x 6.9 |
| 2770937 | 2022-07-20 13:41:45 | r.MP9602 | 180 | 38.034642 | +40.839911 | 28.6 x 6.9 |
| 2770939 | 2022-07-20 13:50:07 | r.MP9602 | 180 | 38.034796 | +40.840096 | 28.6 x 6.9 |
| 2780502 | 2022-08-31 12:45:11 | r.MP9602 | 180 | 38.280417 | +41.992403 | 32.2 x 8.0 |
| 2780503 | 2022-08-31 12:48:55 | r.MP9602 | 180 | 38.280373 | +41.992460 | 32.2 x 8.0 |
| 2780505 | 2022-08-31 12:56:24 | r.MP9602 | 180 | 38.280285 | +41.992573 | 32.2 x 8.0 |
| 2780507 | 2022-08-31 13:03:53 | r.MP9602 | 180 | 38.280197 | +41.992686 | 32.2 x 8.0 |
| 2780755 | 2022-09-01 13:36:20 | r.MP9602 | 180 | 38.263240 | +42.014544 | 32.2 x 8.0 |
| 2780758 | 2022-09-01 13:47:45 | r.MP9602 | 180 | 38.263096 | +42.014712 | 32.2 x 8.0 |

**Rule.** First the two r images of 18 August 2020, 8 minutes apart. Expected r 21.9 (S/N well over 50). Pass:
- one source of S/N 5 or more in each of the two images, inside the 3-sigma ellipse, star-like (width 0.7 to 1.4 of the stars of the chip), r 20.9 to 22.9;
- shift between the two images as predicted (0.24 arcsec west, 0.44 north) within 0.2 arcsec;
- no star or galaxy brighter than r 23 at the place in Pan-STARRS or another catalogue or image;
- at most 1 in 100 moved ellipses in the same images holds a pair that passes the same tests (at least 100 places; fixed stars are kept out by the shift and the catalogue).
Then the orbit is fitted again, the places for 2022 and 2017 are written and pushed, and those images are opened one night after another under the same rule.
