# Part 2a: one night out, for the ZTF sums of A8, A14, A3 and A10

One Claude Opus subagent of session "safeguards", 24 December 2026. No astronomer has checked this. Nothing was sent to anyone. Rules: `../RULES.md` part 2 and `RULES-ADDED.md`.

**What was done.** Han et al. 2026 take each night out of a summed detection in turn and ask for S/N 8 without it. Our sums had not been tested this way. No values per image were saved, so all images were fetched again from IRSA and measured again with the published loaders, cuts and places. "F" is the sum at the frozen best orbit. "R" is the highest value over the same orbits, searched again. Both are given; F decides.

**How to read the numbers.** The first "found again" value is the highest over a set of orbits (a search), except for A3, where it is a forced sum at the exact place of a frozen orbit. "Holds" is S/N 8 or more without any one night. "Weak" means the full sum passes and the sum with one night less does not. "Below the floor" means that the full sum itself does not pass. "Place known" needs an orbit region of 2 arcsec or less.

| Object | Sum | Images | Nights | Published S/N | Found again | Lowest without one night (night) | R there | Heaviest night: weight | Largest signal share | Region searched (95%) | Highest displaced search, full / without that night | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A8 | 2018 | 54 | 22 | 7.7 (54 images) | 7.47 | **6.55** (2018-09-07) | 6.55 | 17% (2018-09-10) | 17% (2018-09-07) | 5.3 arcsec, 1500 orbits x 169 shifts | 5.04 / 4.99 (48) | Below the floor |
| A8 | 2021 | 67 | 29 | 6.7 (67 images) | 6.77 | **6.23** (2021-11-03) | 6.24 | 11% (2021-11-03) | 13% (2021-11-03) | 9.8 arcsec, 300 orbits x 25 shifts | 3.48 / 3.87 (48) | Below the floor |
| A8 | 2020 | 100 | 46 | 8.2 (100 images) | 8.24 | **7.74** (2020-07-24) | 7.74 | 7% (2020-07-24) | 9% (2020-07-24) | 111.3 arcsec, 600 orbits x 25 shifts | 4.42 / 4.19 (48) | Weak |
| A8 | 2018 wide | 54 | 22 | 8.8 (54 images) | 9.13 | **8.05** (2018-09-10) | 8.05 | 15% (2018-09-10) | 19% (2018-09-10) | 5.3 arcsec, 1500 orbits x 169 shifts | 4.64 / 4.44 (48) | numbers only: filter chosen after a look |
| A14 | Z1 | 27 | 16 | 8.65 (26 images) | 8.83 | **7.73** (2020-01-16) | 7.9 | 27% (2020-01-16) | 25% (2020-01-16) | 16.5 arcsec, 3000 orbits x 1 shifts | 4.75 / 5.02 (120) | Weak |
| A14 | Z4a | 63 | 31 | 11.5 (63 images) | 11.53 | **10.76** (2019-11-04) | 10.76 | 9% (2019-11-04) | 11% (2019-11-04) | 15.0 arcsec, 2000 orbits x 1 shifts | 4.56 / 4.36 (120) | Holds |
| A14 | Z4b | 61 | 27 | 12.8 (61 images) | 12.84 | **11.57** (2020-02-19) | 11.58 | 12% (2020-02-19) | 16% (2020-02-19) | 4.0 arcsec, 2000 orbits x 1 shifts | 4.55 / 4.19 (120) | Holds |
| A14 | Z5 | 174 | 56 | 18.8 (179 images) | 18.7 | **17.95** (2021-11-08) | 17.95 | 7% (2021-11-06) | 7% (2021-11-08) | 17.4 arcsec, 2000 orbits x 1 shifts | 4.65 / 5.1 (120) | Holds |
| A14 | Z6a | 74 | 32 | 21.7 (74 images) | 21.7 | **20.27** (2021-01-18) | 20.27 | 9% (2021-01-18) | 11% (2021-01-18) | 2.4 arcsec, 2000 orbits x 1 shifts | 3.58 / 3.66 (120) | Holds |
| A14 | Z6b | 72 | 35 | 15.8 (72 images) | 15.84 | **14.84** (2018-09-21) | 14.84 | 9% (2018-09-22) | 9% (2018-09-21) | 4.2 arcsec, 2000 orbits x 1 shifts | 4.12 / 4.13 (120) | Holds |
| A3 | late | 529 | 253 | 26.0 (550 images) | 24.96 | **24.52** (2022-08-10) | none | 2% (2022-08-10) | 3% (2022-08-10) | exact place, no search | 2.06 / 2.02 (112) | Holds |

| Object, sum | Even source: S/N, lowest without one night | Source in one night: S/N, lowest |
|---|---|---|
| A8 2018 | 7.94, 7.01 | 10.4, 1.27 |
| A8 2021 | 6.66, 6.13 | 10.99, 1.56 |
| A8 2020 | 7.83, 7.23 | 9.37, 0.47 |
| A8 2018 wide | 7.92, 7.24 | 10.57, 0.97 |
| A14 Z1 | 7.32, 6.1 | 8.86, 0.99 |
| A14 Z6b | 16.78, 15.65 | 8.81, 1.46 |
| A3 late | 23.3, 22.97 | not run |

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
- The planted even source in Z1 gives 7.3 and falls to 6.1. So Z1 is too shallow for S/N 8 without its best night. In Z6b the planted even source gives 16.8 and keeps 15.7: it holds, as it must. The source planted in one night gives 8.8 and falls to 1.5: it is caught.

## A3 (peak 4)
- The images from April 2021 to September 2026 were read at the exact place of an orbit that was fitted to earlier images only. This is a forced sum with no search. S/N 24.96 from 529 images on 253 nights (published: 26.0 from 550). Without any one night it is 24.5 or more. **It holds.**
- No night carries more than 1.6% of the weight or 2.6% of the signal.
- Taken alone, four seasons (2021-22 to 2024-25) are also over 8 without any one night: 9.6, 14.6, 10.1 and 10.1. The season 2025-26 is not: 7.18, and 6.70 without 15 January 2026. The published review had 7.0 at the exact place there and 9.0 at 0.8 arcsec beside it. The orbit fitted only to images before April 2021 has drifted by then. The 12 images of autumn 2026 are too few (3.7).
- First run: "not reproduced" (22.5 from 397 images), because the image list was not complete. The list was completed for two of the four gaps, and the sum came back within 4%. Both files are kept.
- Not tested: the older ZTF sums of A3 (December 2019, seasons A and B, the 201 later images with a best value within 1.5 arcsec), the fit of all 497 images, the Pan-STARRS and LCO sums. They are no longer the strongest ground for the claim.
- By the rule A3 keeps "confirmed by stacked images".
- The planted even source gives 23.3 and keeps 23.0. A source in one night only was not planted in A3.

