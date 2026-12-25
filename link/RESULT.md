# Do the early and late sightings belong to the same object? A14 and A11

Session link-1, 24/25 December 2026. Made by AI programs (Claude). **No astronomer has checked this work.** Nothing was sent to anyone. Rules: `RULES.md`, pushed before an image was opened and not changed.

- **A11: link shown by single images alone.**
- **A14: link shown only with TESS.** Single images of November 2013 now lie between the two groups and fit, but alone they still leave the groups movable by 64 to 81 arcsec along one line. The rule allows 5.

**Report now?**
- **A11: yes**, with the new positions. Sentence of doubt: "Most nights have one or two archival images that cannot be repeated; the link does not need TESS; no astronomer has checked it."
- **A14: yes**, with the three new positions and this sentence: "The positions of 2009, 2013 and 2018 fit one orbit, but the ground positions alone fix the place along the path only to about a minute of arc; the link also rests on TESS images that are not in this report."

"Yes" is about the link only. The search for known objects was not repeated here (see Doubts).

## New positions (`positions.json`)
| Object | Image | Middle, UTC | S/N | Mag | Width / stars | Second code minus first, E N (") |
|---|---|---|---|---|---|---|
| A11 | CFHT 1522055p | 2012-01-28 05:21 | 33 | r 22.26 | 0.95 | not measured twice |
| A11 | CFHT 1525521p | 2012-02-15 06:16:41 | 20 | r 22.27 | 0.97 | +0.009 +0.003 |
| A11 | Mayall Mosaic3 k4m_160126_032550 | 2016-01-26 03:26:43 | 12 | z 21.34 | **1.34** | +0.009 -0.003 |
| A11 | CFHT 2164376p | 2017-08-18 14:27:38 | 63 | r 22.19 | 0.96 | +0.003 -0.007 |
| A11 | CFHT 2165468p | 2017-08-24 13:16:56 | 53 | r 22.21 | 1.07 | +0.001 -0.001 |
| A11 | CFHT 2165469p | 2017-08-24 13:20:38 | 55 | r 22.18 | 0.96 | +0.004 0.000 |
| A11 | CFHT 2229696p | 2017-11-24 10:05:22 | 39 | r 22.27 | 1.14 | -0.010 -0.008 |
| A14 | Pan-STARRS r 56621_30487 | 2013-11-25 07:19:56 | 6.1 | r 21.93 | 0.79 | -0.003 -0.055 |
| A14 | Pan-STARRS r 56621_31634 | 2013-11-25 07:36:28 | 6.2 | r 21.73 | 1.31 | +0.058 -0.012 |
| A14 | Pan-STARRS r 56625_33502 | 2013-11-29 08:03:21 | 6.0 | r 21.87 | 1.13 | -0.075 -0.018 |

The second codes were written by separate AI agents that had only the image names and rounded places. Both use the same images. The Pan-STARRS team's own detection table (DR2) also lists a source at all three A14 places and times, S/N 6.7 to 7.7, and at the fourth, weak one.

## Prediction
Evidence used: the old single positions, TESS (10 arcsec error), Mt Lemmon night sums, and for A14 also ZTF season sums. For every year from 2003 to 2026: `work/A14_path.csv`, `work/A11_path.csv`. Formal 1-sigma ellipse, long axis: at most 0.6" (A14) and 0.8" (A11). All ten sources lie within 0.4" of the predicted place.

## Main test: how far can a group be moved, one orbit still fitting (3 sigma, worst direction, arcsec)?
| A11 group | old singles | old + TESS | old + new singles | all + TESS |
|---|---|---|---|---|
| 2012 | - | - | 0.61 | 0.61 |
| 2014 | over 300 | over 300 | 0.17 | 0.17 |
| 2016 | - | - | 0.20 | 0.20 |
| 2017 (August; November) | - | - | 0.09; 0.11 | 0.07 (as one group) |
| 2018 | over 300 | 278 | 0.12 | 0.12 |

| A14 group | old singles | old + TESS | old + new singles | all + TESS |
|---|---|---|---|---|
| 2009 | 244 | 104 | 73 | 30 |
| 2013 | - | - | 64 | 14 |
| 2018 | 138 | 28 | 81 | 11 |

- **A11:** one orbit fits all 14 positions: chi-square 17.0 for 22, chance 0.76, a 54.18 au, e 0.354, i 16.88. The old positions alone (2014 and 2018) predict the 2016 place to 0.9" by 0.04"; the source is 0.6" away, on that line (chance 0.79). TESS alone does not carry this link: with 2018 it predicts 2014 only to 690".
- **A14:** one orbit fits all 24: chi-square 25.2 for 42, chance 0.98, a 26.86 au. Across the line the groups are now fixed to 0.7 to 1.5" (before: 51 to 95"). With TESS, 2009 and 2018 predict the 2013 place to 5.0" by 0.2"; it is met within 0.7". TESS plus 2009 predicts 2018 to 9.5" by 4.5"; it is met within 2.0".
- Large shifts are linear estimates. Real refits show that they are not symmetric (`work/link_test_*.json`). In those files, ignore predictions made from one single year without TESS: they are not real orbits.

## Chance of an unrelated source
- **A11, 2016:** 758 sources of S/N 5 or more on 130 square arcmin; 6 star-like ones, the object included, are missing in a DECam image of another night. That gives 0.0001 inside 1.5".
- **A11, CFHT 2017:** 13 sources over S/N 20 on about 5 square arcmin; none but the object vanishes six days later. The area is small: the limit is about 0.0006 per image (95%).
- **A14:** 0 to 1.2% of 500 blank places per image reach S/N 5 within 1.5" (second code: 0.2 to 1.8%; 0 to 0.4% after fixed sources are removed). With 32 warps looked at, one hit would mean little, so the rule asks for two nights. There are two, with three passing images.

## Reviewer (Fable model)
It wrote its own orbit program. For A11 it got chi-square 16.0. It did not have the image of 28 January 2012, which was measured later. The new positions alone predict 2014 within 0.02" and 2018 within 0.12". It could not break the A11 link. For A14 it had **only the old positions**, not those of 2013, and found that single images do not tie 2009 to 2018: a shift of 100" still fits. It did not count unrelated sources or look at the pixels.

## All images looked at
S/N is the highest within 1.5"; "limit" is the magnitude at S/N 5.

| Object | Image | Result |
|---|---|---|
| A11 | CFHT 2170829p (13 September 2017) | S/N 63 and on the orbit, **but fails:** a second source inside 1.5 star widths has 16% of its light (limit 10%). Not used |
| A11 | the seven above | pass, see Doubts for clause 3 |
| A11 | DECam z 783899, 784262, 790930 (October, November 2018), at the 2016 place | empty: at most 2.4 where 8 to 16 is expected |
| A14 | Pan-STARRS r 56625_34659, 29 November 2013 | **4.9, fails** by a little |
| A14 | Pan-STARRS i 56224_55109, 24 October 2012 | 5.0 (second code 5.6). **Not used:** 56224_53737, 20 minutes earlier and as deep, shows 1 to 2.4. With it the 2018 group could still move 22", so the verdict stays |
| A14 | Pan-STARRS g 55881_30160 / 31307 (16 November 2011), g 56625_32330 (29 November 2013) | 4.1 / 2.7, 3.9, fail |
| A14 | CFHT u 2570633p, 2570780p (17, 21 December 2020) | 4.6, 3.5, fail |
| A14 | Pan-STARRS i 56227_41321; 56234_56168, 57359 (2012) | 3.7; 2.1, 2.1 (limits 21.8; 21.7, 21.3) |
| A14 | Pan-STARRS r 56261_23862 (30 November 2012) | 3.8 (limit 20.9) |
| A14 | Pan-STARRS i 56704, 3 images (16 February 2014) | 1.8 to 2.7 (limits 20.6 to 21.1) |
| A14 | Pan-STARRS i 56938_47781 (8 October 2014) | 1.9 (limit 21.9) |
| A14 | Pan-STARRS i 56965_38091, 41929 (4 November 2014); 56993, 4 images (2 December 2014) | 2.6, 3.1; 1.8 to 2.4 (limits 20.5 to 21.3) |
| A14 | 17 other Pan-STARRS r and i warps, 2011 to 2014 | place masked, or too few stars |

All warps: `work/A14_ps1_all.json`.

## Doubts
- **A11, other nights (clause 3).** The 2016 place is empty on three other nights, the 18 August 2017 place on one. A DECam-based catalog (DR10, to about r 24.5) has no source within 6" of the places of 15 February 2012, 24 August and 24 November 2017, so these are "catalogue only". The place of 28 January 2012 was not checked on other nights; the verdict does not need that image. At the 18 August place it has a faint one 1.0" away (r 24.1, about a sixth of the light).
- **A14, clause 3.** For each place only the other November 2013 night was deep enough (2.6 at most where 4.4 to 5.9 is expected). Pan-STARRS lists no object seen more than once there. So "catalogue only".
- **The 2016 source is wide** (1.34 and 1.27 times the stars; copies of a star give up to 1.25). The limit was 1.4. The cause was not found. A11 does not need this image: 2012, 2014, 2017 and 2018 remain.
- **Star tie of A14.** The Gaia service failed, so the tie is to 29 to 34 stars of the Pan-STARRS mean catalog. That catalog agrees with a Gaia EDR3 list to 0.01" (272 stars).
- **Times.** No known asteroid was measured in the new images, so the clocks are not tested here. The good fit speaks against large errors only. For 2012 the CFHT header has no shutter times; start plus half the exposure was used.
- **Known object?** Not searched again; earlier sessions found no match on 24 December. The 2012 CFHT image comes from another team's survey program (run 11BF25, field "hl14"). That team may have seen A11 without it being in the lists we asked.
- The places of all images were found with an orbit that includes sums and TESS. The search was not blind. The fits marked "singles" use single images only.
- I had read in an older note that a GPT session has one Mt Lemmon image of A14 from 2021. I did not open it or use it. If it holds, it may fix the A14 link without TESS.

## Exists, but not measured
- **A11:** CFHT 2229697p: the place is on no chip of the cutout. CFHT r 20 s (12 September 2012, two) and u 80 s (5 January 2016, two): not opened.
- **A11 at NOIRLab only, connection reset:** 17 Mosaic3 VR images of 8 and 9 January 2017, three DECam N680 images of 25 November 2015.
- **A14:** CFHT CaHK of 21 April 2026 is not public until August 2027. CFHT exposures of 2 to 3 s from 2004 and 2005 are too shallow. The Bok survey list (2025, 2026) has no image with the place on it.
- **Not searched or no answer:** ZTF single images (IRSA timed out; too shallow for these magnitudes), SDSS frames, ESO, Pan-STARRS for A11, Catalina single images, Subaru pixels (account needed). SSOIS was not used; the CADC tables were asked directly.
