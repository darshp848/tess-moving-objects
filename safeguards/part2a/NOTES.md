# Part 2a: one night out, for the ZTF sums of A8, A14, A3 and A10

One Claude Opus subagent of session "safeguards", 24 December 2026. No astronomer has checked this. Nothing was sent to anyone. Rules: `../RULES.md` part 2 and `RULES-ADDED.md`.

**What was done.** Han et al. 2026 take each night out of a summed detection in turn and ask for S/N 8 without it. Our sums had not been tested this way. No values per image were saved, so all images were fetched again from IRSA and measured again with the published loaders, cuts and places. "F" is the sum at the frozen best orbit. "R" is the highest value over the same orbits, searched again. Both are given; F decides.

**How to read the numbers.** The first "found again" value is the highest over a set of orbits (a search), except for A3, where it is a forced sum at the exact place of a frozen orbit. "Holds" is S/N 8 or more without any one night. "Weak" means the full sum passes and the sum with one night less does not. "Below the floor" means that the full sum itself does not pass. "Place known" needs an orbit region of 2 arcsec or less.

| Object | Sum | Images | Nights | Published S/N | Found again | Lowest without one night (night) | R there | Heaviest night: weight | Largest signal share | Region searched (95%) | Highest displaced search, full / without that night | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A8 | 2018 | 54 | 22 | 7.7 (54 images) | 7.47 | **6.55** (2018-09-07) | 6.55 | 17% (2018-09-10) | 17% (2018-09-07) | 5.3 arcsec, 1500 orbits x 169 shifts | 5.04 / 4.99 (48) | Below the floor |
| A8 | 2021 | 67 | 29 | 6.7 (67 images) | 6.77 | **6.23** (2021-11-03) | 6.24 | 11% (2021-11-03) | 13% (2021-11-03) | 9.8 arcsec, 300 orbits x 25 shifts | 3.48 / 3.87 (48) | Below the floor |
| A8 | 2020 | 100 | 46 | 8.2 (100 images) | 8.24 | **7.74** (2020-07-24) | 7.74 | 7% (2020-07-24) | 9% (2020-07-24) | 111.3 arcsec, 600 orbits x 25 shifts | 4.42 / 4.19 (48) | Weak |
| A8 | 2018 wide | 54 | 22 | 8.8 (54 images) | 9.13 | **8.05** (2018-09-10) | 8.05 | 15% (2018-09-10) | 19% (2018-09-10) | 5.3 arcsec, 1500 orbits x 169 shifts | 4.64 / 4.44 (48) | information only: filter chosen after a look |
| A14 | Z1 | 27 | 16 | 8.65 (26 images) | 8.83 | **7.73** (2020-01-16) | 7.9 | 27% (2020-01-16) | 25% (2020-01-16) | 16.5 arcsec, 3000 orbits x 1 shifts | 4.75 / 5.02 (120) | Weak |
| A14 | Z4a | 63 | 31 | 11.5 (63 images) | 11.53 | **10.76** (2019-11-04) | 10.76 | 9% (2019-11-04) | 11% (2019-11-04) | 15.0 arcsec, 2000 orbits x 1 shifts | 4.56 / 4.36 (120) | Holds |
| A14 | Z4b | 61 | 27 | 12.8 (61 images) | 12.84 | **11.57** (2020-02-19) | 11.58 | 12% (2020-02-19) | 16% (2020-02-19) | 4.0 arcsec, 2000 orbits x 1 shifts | 4.55 / 4.19 (120) | Holds |
| A14 | Z5 | 174 | 56 | 18.8 (179 images) | 18.7 | **17.95** (2021-11-08) | 17.95 | 7% (2021-11-06) | 7% (2021-11-08) | 17.4 arcsec, 2000 orbits x 1 shifts | 4.65 / 5.1 (120) | Holds |
| A14 | Z6a | 74 | 32 | 21.7 (74 images) | 21.7 | **20.27** (2021-01-18) | 20.27 | 9% (2021-01-18) | 11% (2021-01-18) | 2.4 arcsec, 2000 orbits x 1 shifts | 3.58 / 3.66 (120) | Holds |
| A14 | Z6b | 72 | 35 | 15.8 (72 images) | 15.84 | **14.84** (2018-09-21) | 14.84 | 9% (2018-09-22) | 9% (2018-09-21) | 4.2 arcsec, 2000 orbits x 1 shifts | 4.12 / 4.13 (120) | Holds |
| A3 | late | 529 | 253 | 26.0 (550 images) | 24.96 | **24.52** (2022-08-10) | none | 2% (2022-08-10) | 3% (2022-08-10) | exact place, no search | 2.06 / 2.02 (112) | Holds |
| A10 | 13 to 25 d | 35 | 12 | 9.25 (35 images) | 9.0 | **7.56** (2019-10-03) | 7.59 | 36% (2019-10-03) | 32% (2019-10-03) | 220.1 arcsec, 3000 orbits x 1 shifts | 5.24 / 5.61 (300) | Weak |
| A10 | 25 to 45 d | 61 | 19 | 6.5 (61 images) | 6.57 | **5.86** (2019-09-22) | 5.88 | 12% (2019-09-25) | 15% (2019-09-25) | 4.6 arcsec, 3000 orbits x 1 shifts | 3.51 / 3.47 (300) | Below the floor |
| A10 | 0 to 13 d | 201 | 22 | 19.3 (201 images) | 19.34 | **14.25** (2019-10-23) | 14.42 | 50% (2019-10-23) | 48% (2019-10-23) | 0.8 arcsec, 3000 orbits x 1 shifts | 3.24 / 3.82 (300) | not a test (fit); numbers only |

| Object, sum | Even source: S/N, lowest without one night | Source in one night: S/N, lowest |
|---|---|---|
| A8 2018 | 7.94, 7.01 | 10.4, 1.27 |
| A8 2021 | 6.66, 6.13 | 10.99, 1.56 |
| A8 2020 | 7.83, 7.23 | 9.37, 0.47 |
| A8 2018 wide | 7.92, 7.24 | 10.57, 0.97 |
| A14 Z1 | 7.32, 6.1 | 8.86, 0.99 |
| A14 Z6b | 16.78, 15.65 | 8.81, 1.46 |
| A3 late | 23.3, 22.97 | not run |
| A10 13 to 25 d | 11.68, 9.67 | not run |
| A10 25 to 45 d | 7.77, 7.05 | not run |

## A8
- All three sums came back: 7.47 (published 7.7), 6.77 (6.7) and 8.24 (8.2), with the same number of images and the same best shift in 2018.
- **No sum of A8 holds.** Autumn 2020 is the only one over 8, and it falls to 7.74 without 24 July 2020: "Weak". It is close. The night carries 7% of the weight and 9% of the signal, so no single night makes this sum.
- September 2018 falls from 7.47 to 6.55, autumn 2021 from 6.77 to 6.23. Both stay above every displaced search (5.0 and 3.9). They are "below the floor" because the full sums are under 8 and the place was not known to 2 arcsec.
- Autumn 2020 with the published cut: six blank images out. Without this cut the sum is 5.96 and falls to 2.44 without 27 July 2020. That night then carries 78% of the weight. So the result needs the cut. The cut is by depth, not by effect.
- September 2018 with the wide filter (15 x 2 arcsec) gives 9.13 and still 8.05 without 10 September. This is not a test: the filter was chosen after a look at these images. It is given as information.
- By the rule, A8 has no sum that carries the words "confirmed by stacked images". It is already a "linked candidate", and stays one.
- The planted even source at the flux of A8 does not reach 8 without one night either (7.0, 6.1, 7.2). So these sums are too shallow for Han's limit: a real source of this brightness can fail too (one trial per sum). The result is "not strong enough", not "false".

## A14 (N1)
- Every sum came back to within 3%, on nearly the same images (174 of 179 in Z5, 27 against 26 in Z1).
- Every sum after the first **holds**: the lowest value without one night is 10.8 or more. In each case the orbit had been fixed on other images (Z4 and Z5 on the orbit of Z1, Z6 on the orbit of Z1 and Z4), so these are tests and not fits.
- **Z1, the first sum (January 2020), is weak.** It falls from 8.83 to 7.73 without 16 January 2020, or 7.90 if the orbit is searched again. That night carries 27% of the weight. Z1 alone would not meet Han's limit. The orbit used for Z4 and Z5 came from Z1.
- By the rule A14 keeps "confirmed by stacked images". Its CFHT and BASS single nights (rules C2 and C3) are a separate and stronger kind of evidence; they were not looked at here.
- In Z6a, on an orbit fixed before, two single nights reach S/N 7.9 (18 January 2021, 6 images) and 7.4 (12 February 2021, 4 images). This was seen after the sum and is not a test.
- The planted even source in Z1 gives 7.3 and falls to 6.1. So Z1 is too shallow for S/N 8 without its best night. In Z6b the planted even source gives 16.8 and keeps 15.7: it holds, as it must. The source planted in one night gives 8.8 and falls to 1.5: it is caught.

## A3 (peak 4)
- The images from April 2021 to September 2026 were read at the exact place of an orbit that was fitted to earlier images only. This is a forced sum with no search. S/N 24.96 from 529 images on 253 nights (published: 26.0 from 550). Without any one night it is 24.5 or more. **It holds.**
- No night carries more than 1.6% of the weight or 2.6% of the signal.
- Taken alone, four seasons (2021-22 to 2024-25) are also over 8 without any one night: 9.6, 14.6, 10.1 and 10.1. The season 2025-26 is not: 7.18, and 6.70 without 15 January 2026. The published review had 7.0 at the exact place there and 9.0 at 0.8 arcsec beside it. That review found the source 0.25 to 0.75 arcsec west of this orbit by then. The 12 images of autumn 2026 are too few (3.7).
- First run: "not reproduced" (22.5 from 397 images), because the image list was not complete. The list was completed for two of the four gaps, and the sum came back within 4%. Both files are kept.
- Not tested: the older ZTF sums of A3 (December 2019, seasons A and B, the 201 later images with a best value within 1.5 arcsec), the fit of all 497 images, the Pan-STARRS and LCO sums. They are no longer the strongest ground for the claim.
- By the rule A3 keeps "confirmed by stacked images".
- The planted even source gives 23.3 and keeps 23.0. A source in one night only was not planted in A3.

## A10
- Worker B's chain was run again from the saved start values. It gave the same orbits and the same numbers to the last digit printed (S/N 19.3 and 21.3, new images 9.3).
- **Days 13 to 25: weak.** 9.00 falls to 7.56 without 3 October 2019, or 7.59 if the orbits are searched again. That night alone carries 36% of the weight and 32% of the signal. The orbits spread over 220 arcsec there, so the place was not known before.
- **Days 25 to 45: below the floor.** 6.57 (5.86 without 22 September 2019). It stays above all 300 displaced searches (3.5). The region is 4.6 arcsec, more than the 2 arcsec that the rule asks for.
- So no sum of A10 that was a test holds without any one night. By the rule none can carry "confirmed by stacked images". A10 is already a "linked candidate", and stays one.
- Days 0 to 13 are a fit to the same images and can not count. As information: 19.3, and 14.3 without 23 October 2019, which carries half of the weight.
- Seen first, not a test: on the orbit fitted to all images, 23 October 2019 alone gives S/N 13.1 and 22 October 9.4. This led to the test below.
- **Single nights of 22 and 23 October 2019: PASS** (rule of 18:42 UTC in `../RULES.md`, pushed before the fit; not blind, as said there). Both nights were taken out and the orbit was fitted again with the published code to the other nights (111 + 38 + 61 images, S/N 15.1). The 3,000 orbits then give a place known to 0.4 arcsec (95% radius).

| Night, UT | Images | Highest S/N (median over orbits) | 300 displaced sets, highest | r mag | One orbit for both |
|---|---|---|---|---|---|
| 22 Oct 2019 | 40 | 10.2 (9.95) | 3.5 | 21.7 | 10.2 |
| 23 Oct 2019 | 50 | 13.5 (12.8) | 2.8 | 21.95 | 13.5 |

- All 3,000 orbits give more than 5 on both nights.
- **The published start values did use these nights in part.** Their offset (2 arcsec E, 2 arcsec S, error 4 arcsec) came from a ZTF sum that included both. As information, the fit was run again with offset 0 and error 12 arcsec: 10.1 and 13.6, displaced sets 3.8 and 2.9 at most. So the result does not hang on that offset. The other start values (rate, distance 5 au) were kept; where the rate came from was not traced.
- What this does not show: each night is a sum of 40 to 50 images, no single image was looked at. It is one session's result on ZTF images of one season. It is no second sector. A10 stays a "linked candidate" until someone else has checked it. The r magnitudes carry the loader's loss (about 0.3 too faint). Files: `a10_nights.json`, `a10_nights_tess_start.json`, `a10_nights.py`.
- Planted even source: 11.7 and 9.7 in days 13 to 25, 7.8 and 7.1 in days 25 to 45. So the first window could have held for an even source, the second could hardly.
- Displaced places lie only 15 to 60 arcsec away, as published. In days 13 to 25 this is less than the size of the region, so they can catch light of the object itself.
- Not tested: days -68 to -46 (published S/N 1.7, no detection to test), the sum of both windows together (never defined before), the 290-image sum of 22.7 (a fit), the 2020 season (no decision). A source in one night only was not planted.

## Checks and doubts
- Every sum in the table came back within 4% of the published one. A3 needed a second, fuller image list.
- The published PSF loader gives back 75% to 84% of a planted flux. The magnitudes that rest on it are about 0.2 to 0.3 too faint. This does not change any S/N of an object. It fits the note in the record of A14 that magnitudes may be 0.4 too faint.
- Known answer (b), a source in one night only, was run in A8 and A14 and was caught each time: 8.8 to 11.0 with the night, 0.5 to 1.6 without. It was put in after the clip on single images, because that clip would have cut out much of it. The clip itself already limits what one bright spot can do.
- Known answer (a), an even source at the flux of the object: it holds in A14 Z6b, A3 and A10 days 13 to 25. It does not hold in A8, A14 Z1 and A10 days 25 to 45. In these the images are too shallow for S/N 8 without any one night, so a "weak" there says that the evidence is thin. It does not say that the object is false.
- The weak verdicts of A8 autumn 2020 (7.74), A14 Z1 (7.73) and A10 days 13 to 25 (7.56) are all close to the limit of 8. A sum of 8.2 can hardly keep 8 in any case.
- The orbit sets of A8 were made again and are not the lost files. The September 2018 place was used as one point.
- Not looked at: single images by eye, other causes that repeat over many nights (star leftovers, ghosts), other filters.
- Files: `a8.json`, `a14.json`, `a3.json`, `a3_first.json`, `a10.json` hold every night: date, images, weight share, signal share, S/N without it.
