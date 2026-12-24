# Independent review of peak 3

Reviewer: separate agent, own code in `/home/user/review2/`. 24 December 2026.

## Predictions written before looking (11:33 UTC, 24 December 2026)

Orbit: my own refit of the 12 positions in `peak3_astrometry.json` (Sun, 8 planets and Pluto from DE440, topocentric, light time). At this time I had seen only image lists (names, dates, depths), no pixels and no catalog rows of these exposures.

| Image (not used in peak3.md) | Mid-exposure UTC | RA | Dec | 1 sigma E x N (") |
|---|---|---|---|---|
| DECam c4d_240401_041621 i 90 s (expnum 1285454, N21) | 2024-04-01 04:17:06 | 203.93345 | +20.77095 | 0.33 x 0.16 |
| DECam c4d_160229_070500 z 80 s | 2016-02-29 07:05:40 | 193.63663 | +25.06068 | 0.09 x 0.06 |
| DECam c4d_150411_040219 z 112 s | 2015-04-11 04:03:15 | 191.48243 | +25.93851 | 0.20 x 0.10 |
| DECam c4d_180213_075320 g 91 s | 2018-02-13 07:54:06 | 196.56438 | +23.79108 | 0.05 x 0.03 |
| DECam c4d_170329_050743 r 54 s | 2017-03-29 05:08:10 | 194.47893 | +24.82801 | 0.04 x 0.03 |

Expected brightness from peak3.md: i 21.8, z 21.5, r 22.3, g 23.2.

**Test A (main, pixels): DECam 2024-04-01 i.** Listed 5-sigma depth 22.99, so expected S/N about 15.
- Pass: a star-like source with S/N >= 5 within 1.2" of the prediction (3 sigma plus 0.2"), i between 21.3 and 22.3, and no source within 1.0" of that place in the Legacy Surveys DR10 catalog or in images of other nights.
- Fail: place is on good pixels and no peak with S/N >= 4 within 1.5".
- No test: place on a gap, bad pixels or a blend with a fixed source.

**Test B (catalog): NOIRLab Source Catalog DR2 single-exposure detections** (a different pipeline from the one used in peak3.md) for the four other exposures above (2015, 2016, 2017, 2018). Expected S/N is only 5 to 8, so one missing row proves little.
- Pass for an exposure: a detection row from that exposure within 1.0" of the prediction, magnitude within 0.6 of expected.
- Overall pass: at least 2 exposures pass. Overall fail: the place lies on a chip in at least 3 exposures and none has a row. Otherwise no decision.
- If pixels are reachable (Legacy viewer "cut" list), the pixel rule of Test A applies with S/N >= 4.

**Test C (consistency):** NSC DR2 rows for the exposures that peak3.md did use must lie within 0.3" of the positions in the table. A row at that place from any other night (2013 to 2019) counts against the claim.
