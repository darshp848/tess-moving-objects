# A32 in other years: notes of a helper (25 December 2026)

Made by an AI session. No astronomer has checked it. Nothing was sent to anyone.

**Result: two accepted positions, both from 15 April 2005, 13 years before the old list.** They are two CFHT MegaCam exposures of the CFHT Legacy Survey, 12 minutes apart. No year between 2005 and 2018 could be filled.

| Exposure | Middle (UTC) | RA | Dec | Error E, N (") | S/N | i mag | Miss from the prediction E, N (") |
|---|---|---|---|---|---|---|---|
| 789146p, ccd27 | 2005-04-15 06:01:35.275 | 134.8680974 | -3.8197281 | 0.036, 0.034 | 13.6 | 23.12 +- 0.08 | +0.148, -0.030 |
| 789147p, ccd27 | 2005-04-15 06:13:48.838 | 134.8680529 | -3.8196452 | 0.050, 0.046 | 9.3 | 23.37 +- 0.12 | +0.146, -0.054 |

- The orbit from the 14 old positions alone gives the place in 2005 to 0.62 x 0.39" (1 sigma, east and north). The misses are 0.15".
- **It moves.** Between the two exposures it went 0.160" west and 0.299" north. Predicted: 0.158" and 0.323". Errors 0.06". A thing that stands still is excluded with chi2 34 for 2 numbers.
- **One orbit fits all 16 positions:** chi2 10.7 for 26, no residual above 1.7 sigma. The old 14 alone: 10.0 for 22.
- **The place is empty on other nights.** Eight exposures of 27 and 28 December 2005, 6 January, 3 and 4 May 2008 show at most S/N 2.6 within 1"; the object would reach 8 to 40.
- **Chance:** none of 229 and 117 star-like sources of like brightness in the same images vanishes on other nights. Expected in the search region: about 0.0002 or less for each image.

## Doubts
- **It is brighter than expected.** Measured i 23.12 +- 0.08 and 23.37 +- 0.12. From the DECam i images of 2021 (i 21.90, survey zero point) and the distances we expect about 23.5. The gap is 0.2 to 0.4 mag. A turning, uneven body can do that; we have not shown it.
- **Time:** the headers of 2005 have no shutter times. We take the start in the header plus half the exposure. One asteroid (187034, V 19.9) in both images, against JPL Horizons, says the header is too early by 7.5 +- 2.5 and 6.6 +- 2.6 s. Its orbit error is the same in both images, so this counts as one test. No correction was made: A32 moves only 0.004" in 8 s.
- 789146p: axis ratio 1.28 (stretched star shape) or 1.51 (plain Gaussian). The limit is 1.60. 4 to 13% of planted copies are as long. 789147p: 1.04 and 1.21.
- A faint fixed source (r about 23.8) lies about 3" away. Nothing brighter than magnitude 25 lies within 2".
- Both images are from one night, one camera and one chip. A second program has not measured them yet.
- The second place is 80 px from the chip edge, the first one 563 px.

## Opened or looked at, not accepted
- 789145p and 789148p, same night: the place falls in the gap between detector rows (160 and 155 px outside). 789149p: 4 px from the edge.
- DECam 968651 (i, 26 February 2021): S/N 11.8 and 0.02" from the prediction, but the survey's mask marks the object as a cosmic ray (rule 6). That night has a position already.
- DECam 817365 (z, 29 January 2019): S/N 6.5, width 0.61, too narrow (rule 2). Session mpc-3 left it out for its axis ratio.
- DECam 742574 (r, 5 May 2018): left out by mpc-3 for the masked edge 3.5 px away. Not repeated.
- DECam 1019886 (g, 25 July 2021): S/N 4.2, weak.

## Lists read
CADC (all of 2000 to 2026; near the path in 2003 to 2006 MegaCam took many more fields, none of the others holds the place), Legacy Surveys tables DR10 and DR11, NSC DR2, SMOKA (Subaru, Kiso), ESO raw frames. In the ESO list OmegaCAM (ATLAS, 2013 to 2019), WFI (2010) and VIRCAM (2012) hold or touch the place, with expected S/N of at most 4. Pan-STARRS single warps: about 1. None of these was opened.
