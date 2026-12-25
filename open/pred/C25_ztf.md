# C25: sum of ZTF images along the orbit, rule before the pixels

Written 2026-12-25 03:22 UTC, before any ZTF pixel of these dates was opened by this session for C25. AI work, no astronomer has checked it. Nothing was sent to anyone.

**Orbit.** 3001 members that fit TESS S47 and S46 and the Mt Lemmon place of 5 January 2022 (parameters from the lead session, file draws1 of 03:07 UTC). No G96 night is used.
**Images.** All public ZTF difference images (g, r, i) of 1 November 2021 to 20 February 2022 that hold the middle of the members and where their 1-sigma spread is under 80 arcsec; quality limits as for the other signals. 47 listed 43 kept {'zg': 16, 'zr': 17, 'zi': 10}. ZTF has no image of this place between 11 December 2021 and 19 January 2022 (checked with a second query), so the dates where the error is smallest are missing. List: [C25_ztf_images.json](C25_ztf_images.json).
**Sum.** Each member gives one path; every image is filtered with its own star shape and weighted by its noise, at most 15% of the weight each. Colours: g = r + 0.7, i = r - 0.2.
**Pass:** the best member has S/N 6 or more, and at most 1 in 100 of 224 copies of the whole bundle, moved in steps of 22 arcsec up to 154 arcsec each way, are as high (the true one counted with them). One search, no second choice of dates or filter.
**Power:** 60 planted stars of r 21.9, each on one member that is then left out, one at a time in moved bundles. If fewer than half pass, a miss decides nothing.

| First image of the night (UTC, middle) | Images | RA, Dec of the middle (deg) | Spread (arcsec, 1 sigma, long axis) |
|---|---|---|---|
| 2021-11-03 11:06 | 3 (rig) | 128.95388 +30.00389 | 69.9 |
| 2021-11-05 11:38 | 1 (r) | 129.08948 +30.02543 | 62.8 |
| 2021-11-06 11:40 | 1 (i) | 129.15231 +30.03713 | 59.4 |
| 2021-11-07 10:42 | 2 (rg) | 129.20988 +30.04893 | 56.2 |
| 2021-11-08 10:49 | 2 (gr) | 129.26723 +30.06196 | 53.0 |
| 2021-11-09 12:18 | 2 (ii) | 129.32443 +30.07649 | 49.8 |
| 2021-11-11 09:58 | 4 (rrgg) | 129.41916 +30.10424 | 44.2 |
| 2021-11-12 12:22 | 1 (i) | 129.46874 +30.12140 | 41.2 |
| 2021-11-13 07:59 | 5 (grrgg) | 129.50369 +30.13451 | 39.0 |
| 2021-11-18 10:26 | 4 (ggrr) | 129.67463 +30.22649 | 26.9 |
| 2021-11-19 10:15 | 1 (g) | 129.69890 +30.24617 | 24.9 |
| 2021-11-20 09:25 | 4 (ggrr) | 129.71961 +30.26585 | 23.0 |
| 2021-11-22 11:27 | 2 (ii) | 129.75443 +30.31027 | 19.2 |
| 2021-12-02 07:10 | 5 (girrg) | 129.74174 +30.54956 | 6.5 |
| 2022-01-21 09:17 | 1 (i) | 125.90108 +31.90617 | 10.8 |
| 2022-02-12 05:39 | 2 (gr) | 123.54834 +32.06941 | 46.9 |
| 2022-02-17 08:17 | 1 (r) | 123.08175 +32.04341 | 59.0 |
| 2022-02-18 05:19 | 1 (i) | 123.00708 +32.03653 | 61.2 |
| 2022-02-19 07:52 | 1 (r) | 122.91422 +32.02676 | 64.0 |

## Result (03:23 UTC, pixels opened after the push of 03:24 UTC): not passed, and a miss decides nothing
| | Asked | Found |
|---|---|---|
| Best member | S/N 6 | **4.6** (36 usable images on 19 nights; 7 dropped for depth or star residuals) |
| Moved copies as high | at most 1 in 100, the true one counted | 1 of 224, so 2 in 225 = 0.009 |
| Planted stars of r 21.9 that pass | half | 9 of 60 |

The highest moved copy gives 4.65, the middle one 3.3. The best member is at r 22.7, fainter than expected. Same member: images before 4 January 4.9, after it -0.1; odd and even nights 4.2 and 2.2; g 3.5, r 3.0, i 1.5; highest single image 3.0.
**Why the power is low.** A star of r 21.9 would give S/N 10 on its exact path, but the planted ones give 4.9 in the middle: 3000 members are too few to cover a bundle 40 to 70 arcsec wide in early November with a 2 arcsec star. This fault of the plan was seen only with the result. The found 4.6 is what a star of r 21.9 typically gives in this search; that is a remark, not support that counts, since the limit of 6 was fixed before. A repeat with a denser bundle would be a second look at the same pixels and was not made.
