# Peak 4 (S19 1-4): nights that show it alone

Session A, 24 December 2026. Private. Nothing was sent to anyone.

**Result: 7 nights reach the limit by themselves in session A's first measurement: 5 in Pan-STARRS (2010 to 2013) and 2 in ZTF (2018, 2022). All are weak, S/N 5.1 to 6.2, and all are stacks of 2 to 6 images of one night. Three of them hold in all three measurements made in this session: 2010-11-07, 2011-10-23 and 2013-11-28.** Session R's code passes only the first of the three by itself (table below). One orbit fits all seven (chi2 8.7 for 14 numbers). No single image counts by itself.

![single nights](peak4_single_nights.png)

## How far to trust each night
The object lies in the Milky Way (galactic latitude -13 to +4), so star light is the main danger. 400 to 600 shifted places were put through each stack.

| Night | Shifted places that pass | Session R, own code | Stars subtracted: S/N (shifted places as high) | Independent check: S/N (shifted places that pass) | Remark |
|---|---|---|---|---|---|
| 2010-11-07 | 2 of 600 | pass, S/N 6.0 | 5.6 (7 of 1000) | pass, 5.1 (1 of 387) | |
| 2011-10-23 | 0 of 600 | 4.7, just below | 5.3 (5 of 1000) | pass, 5.0 (1 of 708) | 11.6" from a star of r 15.5 |
| 2012-12-31 | 9 of 600 | S/N 5.4 with the next night, fails its extra rule | 4.5 (19 of 1000) | no decision, 4.65 (0 of 738) | the weakest: 1.5% of empty places do as well |
| 2013-01-01 | 0 of 600 | same as above | 4.7 (2 of 1000) | no decision, 5.3 (0 of 965) | one of its four images carries it: 2.3 without that image |
| 2013-11-28 | 3 of 600 | 3.4 and 4.2 in two parts | 5.4 (5 of 1000) | pass, 6.3 (0 of 1540) | the firmest night |
| 2018-09-09 | 0 of 400 | not measured | already a difference image | not measured | about 1.7 times brighter than expected: noise helped |
| 2022-11-23 | 0 of 400 | not measured | already a difference image | not measured | about 1.6 times brighter than expected: noise helped |

**Stars subtracted (second method).** The deep Pan-STARRS stack of the same sky was matched to each image and subtracted, and the night stacks were made again. Rule and test came first (513 added copies came back at 0.92 to 1.01 of their brightness). Three nights hold at S/N 5 or more, two hold weakly (4.5, 4.7). The places agree with the first method to 0.06". These are the same pixels, so this checks the measuring and the star light, not the sky.

**The nights that did not pass, added together.** 13 Pan-STARRS nights fell below the limit. They were not used in the orbit. Added at the exact place the orbit gives, with stars subtracted, they reach **S/N 12.1 where 11.1 is expected**, and the brightness is 1.09 ± 0.09 of r 22.35. 1 of 1000 shifted places is as high (a star that does not subtract); the others scatter by 1.0. Each of the 13 is positive (1.6 to 4.6). This sum has no selection in its favour. It was thought of after the single nights were known, and its rule was pushed before it was calculated. It supports the object and its brightness. It gives no position, because it covers many nights.

**Independent check.** A second agent measured all Pan-STARRS nights with its own code and rule, before it saw these results (`results/archive/check_ps1/CHECK.md`). It passes three of the five. The other two are threshold cases, not failures. It also added the nights that do not pass, in its own way: S/N 12.8, all 14 positive. On the longest night (2013-11-28, 16.6" of motion) the stack along the motion gives 6.3 and the stack fixed on the sky 2.1. A star cannot do that. Positions agree within the errors.

**Orbit from the three firm nights only** (with the ZTF orbit as start; `peak4_orbit_firm.json`): a 39.19 au, e 0.103, i 16.80 deg. It puts the other four nights where they were measured: chi2 2.2, 1.8, 0.8 and 2.9, each for 2 numbers. The ZTF nights are part of the ZTF orbit as well, so only the two Pan-STARRS ones are a separate test.

Safest for a report to the Minor Planet Center, if the owner ever wants one: 2010-11-07, 2011-10-23, 2013-11-28. The other two Pan-STARRS nights are threshold cases. The two ZTF nights are the highest of 32, so their S/N is biased upward. Their positions are not biased by that in any known way, but their errors are larger.

## How the nights were chosen
- Rule and places were pushed before any pixel was read (`results/archive/RULES.txt`): S/N 5 or more, star-like, inside the 95% ellipse, no fixed source at S/N 3.5.
- Pan-STARRS: 31 nights have images at the place; 13 of them have no usable pixel there. ZTF: 33 nights stacked, chosen from the image list alone (expected S/N 2 or more); 32 have the place on good pixels. All 32 together: S/N 14.9, 0.94 of the light of a star of r 22.35.
- Deep Pan-STARRS stacks at the seven places: S/N 2.6 or less; a fixed source would give 5.5 to 12.
- One change after the first run: the star list had been placed at the middle of the night only, and 30 of 600 empty places passed on 2013-11-28. Stars are now placed at the time of each image (3 of 600). The five nights that pass did not change.

## Positions
RA and Dec are J2000 (ICRS), tied to Gaia DR3 moved to the date. Errors are 1 sigma, east and north. Time is the weighted middle of the stack in UTC, from the image headers.

| Night | Middle of the exposures (UTC) | Images | Station | RA (deg) | Dec (deg) | Error (") | S/N | Magnitude | Minus orbit E, N (") |
|---|---|---|---|---|---|---|---|---|---|
| 2010-11-07 | 12:55:48.5 | Pan-STARRS g, 2 images | F51 | 56.658908 | +37.562216 | 0.10, 0.11 | 5.1 | g 22.55 ± 0.21 (r scale; about g 23.2) | +0.09, -0.12 |
| 2011-10-23 | 14:15:24.6 | Pan-STARRS r, 2 images | F51 | 59.280203 | +37.989945 | 0.10, 0.12 | 5.1 | r 22.32 ± 0.21 | -0.04, +0.12 |
| 2012-12-31 | 09:44:28.0 | Pan-STARRS i, 2 images | F51 | 59.628121 | +38.054954 | 0.13, 0.13 | 5.1 | i 21.84 ± 0.21 | -0.10, -0.08 |
| 2013-01-01 | 06:58:26.7 | Pan-STARRS g+r, 4 images | F51 | 59.608970 | +38.047355 | 0.12, 0.14 | 5.5 | mixed filters | -0.05, +0.11 |
| 2013-11-28 | 10:36:21.7 | Pan-STARRS g+r, 6 images | F51 | 62.799325 | +38.638610 | 0.09, 0.12 | 6.2 | mixed filters | +0.06, -0.00 |
| 2018-09-09 | 11:37:03.2 | ZTF g+r, 4 images | I41 | 75.784530 | +39.363615 | 0.26, 0.27 | 5.9 | not measured | +0.04, +0.21 |
| 2022-11-23 | 08:18:32.6 | ZTF g+r, 5 images | I41 | 84.304506 | +39.683035 | 0.31, 0.31 | 5.2 | not measured | +0.32, -0.41 |

### Single images
All 42 usable Pan-STARRS images were also measured alone. One reaches the limit (2013-01-01 07:12:47, r, S/N 5.4). It does not count: 112 of 2100 empty places (5%) do the same in this crowded field when only one image is used, 6 of 50 in that image. The two images of 2010-10-31 show the star of r 19.0. In ZTF the highest single image has S/N 4.8.

### Image names

- 2010-11-07: 2096.031.wrp.g.55507_53244, 2096.031.wrp.g.55507_54426
- 2011-10-23: 2097.046.wrp.r.55857_58765, 2097.046.wrp.r.55857_59917
- 2012-12-31: 2097.055.wrp.i.56292_39782, 2097.055.wrp.i.56292_41046
- 2013-01-01: 2097.055.wrp.g.56293_26183, 2097.055.wrp.g.56293_27402, 2097.055.wrp.r.56293_28803, 2097.055.wrp.r.56293_29991
- 2013-11-28: 2098.069.wrp.g.56624_32922, 2098.069.wrp.g.56624_34182, 2098.069.wrp.r.56624_35397, 2098.069.wrp.r.56624_36553, 2098.069.wrp.r.56624_50766, 2098.069.wrp.r.56624_51922
- 2018-09-09: ztf_20180909464120_000703_zg_c08_o_q3, ztf_20180909464583_000702_zg_c05_o_q4, ztf_20180909491262_000702_zr_c05_o_q4, ztf_20180909491713_000703_zr_c08_o_q3
- 2022-11-23: ztf_20221123277454_000703_zg_c05_o_q1, ztf_20221123306308_001702_zr_c16_o_q4, ztf_20221123352130_000704_zg_c08_o_q2, ztf_20221123359294_000703_zr_c05_o_q1, ztf_20221123384757_000704_zr_c08_o_q2

### Pan-STARRS nights that do not pass

| Night | Images used | Expected S/N | Found | Remark |
|---|---|---|---|---|
| 2010-09-12 | 0 | | | no usable pixel at the place |
| 2010-09-13 | 0 | | | no usable pixel at the place |
| 2010-09-16 z | 2 | 3.8 | 4.9 |  |
| 2010-10-31 r | 2 | 4.4 | no decision; 4.0 with stars subtracted | 1.4" from a star of r 19.0; what is seen in the plain stack is the star |
| 2010-11-16 | 0 | | | no usable pixel at the place |
| 2011-02-03 z | 2 | 2.9 | 3.9 |  |
| 2011-08-18 z | 2 | 2.7 | 3.6 |  |
| 2011-10-09 | 0 | | | no usable pixel at the place |
| 2011-10-19 | 0 | | | no usable pixel at the place |
| 2011-10-25 | 0 | | | no usable pixel at the place |
| 2011-10-29 g | 1 | 1.6 | 3.0 |  |
| 2012-01-29 z | 2 | 2.9 | 3.0 |  |
| 2012-09-30 z | 4 | 2.1 | 3.6 |  |
| 2012-11-12 g | 2 | 1.8 | 2.1 |  |
| 2012-12-29 | 0 | | | no usable pixel at the place |
| 2012-12-30 | 0 | | | no usable pixel at the place |
| 2013-01-10 | 0 | | | no usable pixel at the place |
| 2013-10-17 r | 2 | 2.5 | 3.3 |  |
| 2013-11-22 z | 1 | 3.0 | 4.0 |  |
| 2013-11-27 | 0 | | | no usable pixel at the place |
| 2013-12-07 | 0 | | | no usable pixel at the place |
| 2013-12-12 | 0 | | | no usable pixel at the place |
| 2014-01-06 r | 2 | 2.7 | 3.3 |  |
| 2014-10-07 z | 2 | 2.5 | 4.1 |  |
| 2014-12-03 i | 2 | 3.2 | 4.3 |  |
| 2014-12-13 | 0 | | | no usable pixel at the place |

ZTF nights stacked: 33, with the place on good pixels: 32, S/N 5 or more: 2. S/N of the others: 0.5 to 4.5.

## Orbit
Heliocentric elements at JD 2458828.43 (10 December 2019), n-body fit of the ZTF arc 2018 to 2026 (session R) and the seven nights: a 39.18 au, e 0.103, i 16.80 deg, node 335.63, argument of perihelion 122.9, distance from the Sun then 35.34 au. State and covariance: `results/archive/peak4_orbit3.json`. The orbit is not independent of the ZTF stacks. The Pan-STARRS nights were predicted by the ZTF orbit alone and lie 0.1" to 0.5" from their places.

## Las Cumbres 1 m series, December 2021 to January 2022
58 images in the i filter, 1 m telescopes, eight nights. No single block of images passes (highest S/N 3.5). The whole series gives S/N 7.9, but one block (McDonald, 3 January 2022) holds star light that is not explained. Without McDonald, Tenerife alone gives S/N 5.1 where 5.1 was expected, 0.15" from the place; 3 of 400 empty places do as well. This is a stack over several nights, so it gives no position the Minor Planet Center would take. It supports the orbit in between.

## Known objects
Session R asked JPL's identification service at four dates: none within 2'. SkyBoT was asked for all seven nights with a radius of 180" (`p4_skybot.json`): the nearest are 2017 QA218 (V 21.8), 125" away on 2013-01-01, and 2010 RP217 (V 22.4), 168" away on 2022-11-23. Nothing at the place. The orbits of Han et al. 2026 (arXiv 2611.18452) do not match. Their TNO-9 has nearly the same a (39.2 au) and i (16.7 deg), but it is 31 au away with e 0.24, and was seen in another part of the sky.

## Not settled
- 2010-10-31: the object was 1.4" from a star of r 19.0. With the stars subtracted S/N 4.0: below the limit.
- 2014-12-13 and the other nights marked above: no usable pixel.
- SDSS scanned the region on 2005-12-06; the place was just off the chip.
