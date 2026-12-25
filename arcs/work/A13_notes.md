# A13 in other years: notes of a helper (25 December 2026)

Made by an AI session. No astronomer has checked it. Nothing was sent to anyone.

**Result: no accepted position outside the old list.** No reachable single exposure outside the old arc can show A13 at S/N 5. Exposures that should show it exist (Subaru HSC, 2020 to 2024), but the pixels need an account. We did not open them.

## Worth fetching: Subaru HSC raw images (SMOKA archive, account needed)
Places from the 10 old positions alone. Expected S/N is rough: survey depths from memory, scaled by exposure time.
| Exposure | Middle (UTC) | Band, s | RA, Dec (deg) | 1-sigma error (") | Expected S/N | Place on the camera |
|---|---|---|---|---|---|---|
| HSCE00202256 | 2020-01-03 10:06:52 | g, 50 | 118.06770 +40.82256 | 0.42 x 0.04 | 30 | on, 233 px from an edge |
| HSCE00233656 | 2020-10-23 12:30:57 | z, 80 | 121.43243 +39.86232 | 0.85 x 0.05 | 18 | on, frame HSCA23365621 |
| HSCE00233648 | 2020-10-23 12:23:33 | z, 80 | 121.43240 +39.86228 | 0.85 x 0.05 | 18 | on |
| HSCE00233652 | 2020-10-23 12:27:15 | z, 80 | 121.43241 +39.86230 | 0.85 x 0.05 | 18 | on |
| HSCE00254276 | 2021-02-18 06:01:10 | g, 50 | 119.18276 +40.61604 | 0.73 x 0.06 | 31 | on, 271 px from an edge |
| HSCE00304730 | 2023-03-27 09:10:04 | g, 50 | 123.40514 +39.68742 | 1.80 x 0.10 | 34 | on |
| HSCE00323036 | 2024-04-09 06:30:01 | g, 50 | 125.75508 +39.11411 | 2.56 x 0.11 | 36 | on, frame HSCA32303704 |

Less sure, because the header map leaves out the lens distortion: HSCE00304704 and HSCE00304714 (27 March 2023, 174 and 102 px from an edge), HSCE00233650, HSCE00233654 and HSCE00233926 (23 and 24 October 2020, at the rim of the field). HSCE00349816 (4 January 2025) puts the place 102 px outside a detector, probably in a gap.
Faults: SMOKA shows headers for 64 of 112 detectors only. The others were filled in by the half-turn symmetry of the camera. Seeing and clouds are not known.

## Opened, nothing there
- CFHT u, 18 and 19 January 2018 (2240964, 2241150): highest S/N 2.4 and 1.5 within 1.5"; limits u 22.8 and 23.4. We expect u about 24.5 (a guess from the color), so S/N 1 to 2. This says nothing against the object.
- Bok g, 23 February 2017 (90prime-78070052-CCD4): S/N 2.8 at 0.77", a third of a star's width, so noise. Limit g 22.1. It was taken through cloud (zero point 1.6 mag low). Expected 2.5, not 7.6.

## Not usable
- CFHT r, 22 November 2017: 2229185 has the place in the gap between detector rows, 2229186 has it 223 px outside the nearest detector. The outline at CADC ignores gaps.
- mosaic-64234-CCD2 (too narrow) and 90prime-78320043-CCD1 (width 1.45, limit 1.40) failed rule 2 before and were not used again. Bok g of 6 February 2016 also failed; that of 10 February 2016 misses the detector by 11 to 14 px.
- CFHT CaHK, 2017 and 2018: expected S/N under 1.

## Not reachable
- Bok g raw images of January and April 2015 (7 hold the place): CADC only links to NOIRLab. They are in no Legacy Surveys table (DR6, DR8 to DR11). The Chinese BASS pages need a login or do not answer.

## Lists read, nothing useful
- Pan-STARRS single warps, 2010 to January 2015: 156 hold the place. Best expected S/N 2.5, so none was opened.
- CADC after November 2018: no CFHT image of the place. SDSS: no field at two test places. Euclid DR1: no calibrated image near the path; the nearest raw pointing misses by 0.9 deg.
- Isaac Newton Group (INT, WHT), Keck LRIS, DEIMOS and ESI, Suprime-Cam: no camera image that holds the place. Gemini: CADC list, plus four test places.
- Kiso KWFC, October 2012: 7 images near the place, expected S/N under 1.
- ZTF and PTF: IRSA resets the connection. A single image reaches about r 20.6, so S/N about 1.

## Not searched
Calar Alto (its position service returns the same row for every place), LBT, WIYN, Javalambre.

## Mt Lemmon sums as a test (not accepted: sums of four exposures)
Miss from the orbit of the 10 old positions, east and north:
| Night | S/N | Miss (") | Chi-square for 2 numbers |
|---|---|---|---|
| 2020-12-19 | 6.2 | +1.70, -0.62 | 5.0 |
| 2021-02-15 | 5.8 | +0.56, +0.42 | 2.7 |
| 2024-03-12 | 5.1 | +2.21, -0.10 | 2.5 |

Sum 10.2 for 6 numbers (chance about 12%). All three lie east. One single exposure, the first of 2020-12-19, has S/N 5.8 where about 2 is expected. It is the highest of 163, picked after the fact, and is not claimed.

## Not done
Emptiness on other nights, blend, asteroid time check and chance count: there was no position to test. The program was run on three known CFHT images: S/N 11.8, 40.0 and 41.2, at 0.05", 0.01" and 0.01" from the orbit that was fitted to them.

## Added by the lead session: the Pan-STARRS sum and its doubts
- 61 of 90 images counted, S/N 13.4 where 21 is expected, 0.88 +- 0.09 sigma along the weak direction of the old orbit. Files: `A13_ps1sum.json` (rule as written), `A13_ps1sum_second.json` (outliers cut, chosen afterwards).
- **One clause failed as written:** 2 of 300 control tracks are as high (33.8). With outliers cut the highest is 3.6 and the A13 number does not change.
- The light is 0.64 of the expected, 0.49 mag. The limit was 0.50, so this passed by 0.01.
- It is uneven: 2009 to 2012 gives S/N 4.8 of 11.0 expected, 2013 to January 2015 gives 12.7 of 17.9. The expected light may be too high, or the path drifts off going back. Not settled.
- One image of January 2015 is in the sum, though the rule said 2010 to 2014.
- 40 warps were dropped because the program found too few stars in them.
- Seven nights from November 2013 to January 2015 give S/N 3.3 to 6.3 each. That is the best argument that it is real.
- **Against the three Mt Lemmon nights** (2020 to 2024): alone they ask for 1.1 +- 0.1 sigma in the same direction. But their own misfit is chi-square 17 for 6 numbers; the night of 19 December 2020 misses by 1.05" east. Their stated errors (0.3") look too small. Both are sums, not single images.
