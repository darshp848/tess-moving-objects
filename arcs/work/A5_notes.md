# A5 in other years: notes of a helper (25 December 2026)

Made by an AI session. No astronomer has checked it. Nothing was sent to anyone.

**Result: two accepted positions from 8 March 2015, one year before the old list.** They are the two DECam VR exposures that session mpc-2 had measured and left out, for one reason: only one other night was open. The rules of this session allow a deep stack in place of the second night. So the images are not new to the project; the change is the rule.

| Exposure | Middle (UTC) | RA | Dec | Error E, N (") | S/N | Mag (VR on the r scale) | Miss from the prediction E, N (") |
|---|---|---|---|---|---|---|---|
| c4d_150308_025451, N10 | 2015-03-08 02:52:48.660 | 109.0335546 | +8.6329104 | 0.040, 0.041 | 16.4 | 22.03 +- 0.07 | +0.044, +0.036 |
| c4d_150308_025752, N10 | 2015-03-08 02:55:47.353 | 109.0335375 | +8.6329059 | 0.040, 0.041 | 15.4 | 21.96 +- 0.07 | +0.050, -0.010 |

- The prediction comes from the 13 old positions; its error there is 0.03". One orbit fits all 15: chi2 16.6 for 24 numbers, no residual above 1.9 sigma.
- The first program of mpc-2 gave the same places to within 0.02". The public catalogue NSC DR2, made by others with other software, lists the object in both exposures, within 0.1".
- **Empty on other nights:** 3 March 2016, S/N 1.3 where the object would reach 15 (session mpc-2, not repeated here). Pan-STARRS stack: S/N 1.4 in r and 0.6 in i, where it would reach 12 and 10. So this rests on one night and a stack ("catalogue only").
- **Chance:** 40 and 43 star-like sources in the two images are not in the stack; 17 are in both. Expected in the search region: 0.0002 to 0.0006. This is an upper limit, because the faint ones lie below the depth of the stack.
- **Time:** three asteroids in the first exposure (25844, 116581, 122281) against JPL Horizons: -7.7 +- 6.9, -5.7 +- 5.7 and +13.8 +- 14.4 s, mean -5 +- 4 s. A5 moves 0.01" or less in 10 s. The second exposure was not tested by itself.

## Not accepted
- **3 February 2021, DECam i (963181), S/N 11.5, 0.02" from the prediction: fails rule 2.** Axis ratio 1.74 (stretched star shape) and 1.71 (plain Gaussian); the limit is 1.60. Only about 2 of 100 planted copies are as long. All other rules pass. The seeing was poor (1.6"). A faint neighbour may be the reason; we have not shown that. The year 2021 stays without a position. The measured place is in `A5_exposures.json`. A second program should look at it before anyone changes this.
- 6 January 2020, g (925203): S/N 3.9 in 1.74" seeing. Weak.
- 2 February 2020, i (928850): a star of magnitude 16.4 lies 1.9" from the place.
- 13 November 2019, z (907302): 9 px from the chip edge, in masked pixels.
- 8 March 2015, first VR exposure (025154): the place is 6 px outside the chip.

## Worth fetching: Subaru HSC, 5 March 2017 (SMOKA archive, account needed)
**This would fill 2017, a year without a position.** 19 exposures with the place near the camera's field, program o17205, target PSZ2G209.79+10.23: 10 in r2 (one of 30 s, nine of 360 s) and 9 in g (one of 30 s, eight of 180 s). By the header maps the place is on a detector in 17 of them. Expected S/N 50 or more in the long ones (a rough guess). Place at 06:09 UTC: 111.01929, +7.20544, error 0.02". Best frames, far from any edge: **HSCA10476225** (exposure HSCE00104762, r2, 360 s) and **HSCA10480825** (HSCE00104808, g, 180 s). All others with place and edge distance are in `A5_exposures.json`.
Faults: the header map leaves out the lens distortion. SMOKA shows headers for only part of the detectors, so some are placed by the symmetry of the camera. We did not open an account.

## Lists read
CADC 2000 to 2026: only the DECam exposures above, one CFHT exposure in a narrow band (CaHK, 19 April 2026, expected S/N about 1) and an engineering exposure of 27 October 2015 whose place seems to be off the detectors. Legacy Surveys DR10 and DR11, NSC DR2 and the lead's ESO list: nothing more. SMOKA also has 74 short-field TriCCS files of 11 February 2022 (Seimei 3.8 m); the place is 4.5' from the pointing and may be off the detector. Pan-STARRS single warps: expected S/N at most about 4, not opened.
**No image was found before 2015 or after January 2023 that can show A5 at S/N 5 and can be opened here.** The NOIRLab archive could not be searched for DECam exposures after the Legacy tables end.
