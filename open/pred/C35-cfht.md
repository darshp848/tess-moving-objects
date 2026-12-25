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

## 18 August 2020 (opened after the push of 03:35 UTC): one image shows it, the other does not hold the place
Image 2506865: one source in the whole ellipse, **S/N 31, r 22.11, width 0.98 of the stars, 0.9 arcsec from the place** (0.6 sigma): RA 28.627445, Dec +35.442934. Nothing in Pan-STARRS within 23 arcsec. Image 2506867: the place falls into the gap between two chips, so the pair test of the rule could not be made. By the letter of the rule this night alone is therefore no pass, but a single image at S/N 5 or more at a predicted place.

## Step 2, written 03:37 UTC: places with that image in the orbit
```
chi2 12.1 chance 0.978 {'a': 29.763, 'e': 0.371, 'i': 30.097, 'q': 18.72, 'node': 352.729, 'peri': 26.179, 'r': 18.954}
[[-0.1, 0.05], [0.01, 0.01], [0.23, -0.08], [-0.3, -0.09], [0.09, 0.12], [-0.31, -0.04], [0.19, -0.01], [-0.2, -0.08], [0.14, 0.08], [0.03, 0.04], [-0.06, 0.04], [-0.33, -0.03], [0.0, -0.0]]
{'a': [29.7451, 29.7636, 29.7822], 'e': [0.3705, 0.371, 0.3716], 'i': [30.0962, 30.0966, 30.097], 'q': [18.7138, 18.7197, 18.7254], 'node': [352.7283, 352.7292, 352.73], 'peri': [25.9848, 26.1752, 26.3616], 'r': [18.9533, 18.9538, 18.9543]}
2184196 58018.5374 gri.MP9605 14.843074 24.370703 [10.54, 0.3]
2184197 58018.5384 gri.MP9605 14.843033 24.3707 [10.54, 0.3]
2184198 58018.5393 gri.MP9605 14.842991 24.370696 [10.54, 0.3]
2506865 59079.4921 r.MP9602 28.627445 35.442933 [0.1, 0.1]
2506867 59079.4979 r.MP9602 28.627364 35.443057 [0.1, 0.1]
2694923 59584.2167 i.MP9703 28.445233 38.12836 [2.33, 0.33]
2694924 59584.2187 i.MP9703 28.445222 38.128325 [2.33, 0.33]
2694925 59584.2206 i.MP9703 28.445212 38.12829 [2.33, 0.33]
2694926 59584.2225 i.MP9703 28.445201 38.128256 [2.33, 0.33]
2694927 59584.2244 i.MP9703 28.445191 38.128221 [2.33, 0.33]
2770934 59780.5629 r.MP9602 38.03728 40.841876 [8.1, 0.32]
2770935 59780.5655 r.MP9602 38.037349 40.841959 [8.1, 0.32]
2770936 59780.5681 r.MP9602 38.037418 40.842042 [8.1, 0.32]
2770937 59780.5707 r.MP9602 38.037487 40.842125 [8.1, 0.32]
2770939 59780.5765 r.MP9602 38.037642 40.842311 [8.1, 0.32]
2780502 59822.5314 r.MP9602 38.283631 41.995097 [9.4, 0.34]
2780503 59822.534 r.MP9602 38.283587 41.995154 [9.4, 0.34]
2780505 59822.5392 r.MP9602 38.283499 41.995267 [9.4, 0.34]
2780507 59822.5444 r.MP9602 38.28341 41.99538 [9.4, 0.34]
2780755 59823.5669 r.MP9602 38.266455 42.017249 [9.42, 0.34]
2780758 59823.5748 r.MP9602 38.266312 42.017418 [9.42, 0.34]
```
Rule as above. For nights with more than two images: a chain is a source in all images that hold the place but one. Next: 5 January 2022 (five i images; expected i about 21.8), then July to September 2022, then 22 September 2017.

## July to September 2022 (opened after the push of 03:38 UTC): found on three nights
| Image | Middle, UTC | S/N | r | Width | Off the place, E N (arcsec) | Sigma |
|---|---|---|---|---|---|---|
| 2770934 | 2022-07-20 13:30 | 25.8 | (no catalogue star list loaded) | 1.03 | -18.1, -11.6 | 2.65 |
| 2780503 | 2022-08-31 12:49 | 37.5 | 21.97 | 0.98 | -20.0, -14.9 | 2.65 |
| 2780758 | 2022-09-01 13:48 | 48.7 | 22.04 | 0.96 | -20.0, -14.9 | 2.65 |

The three lie at the same distance along the long axis, as one orbit asks. In the other images of these nights the place is off the chips or in a gap (2770935: 2.6 sigma region partly on the chip, nothing measured), so no pair within a night exists; the pair test of the rule could not be made on any night. **One orbit through the 12 ZTF places, S17 and the four CFHT images: chi-square 19.9, chance 0.92; the CFHT images fit within 0.03 arcsec.** The images of 5 January 2022 do not hold the place.

## Step 3, written 03:43 UTC: 22 September 2017
Three images of 40 s in the wide gri filter: 2184196 at RA 14.837246 Dec +24.365043, 2184197 at 14.837205 +24.365040, 2184198 at 14.837163 +24.365036; error 0.45 x 0.09 arcsec. The files were loaded with the others at 03:41 and a search of them was started and stopped before it printed anything. **Pass:** a star-like source of S/N 5 in at least two of the images that hold the place, within 3 sigma plus 0.3 arcsec, at a brightness of 21 to 23, with no fixed star there.
