# METHODS: tests of other techniques (branch `methods`)

Newest first. Error bars are 1 sigma. Times are UTC, 24 December 2026.

## Table
| # | Technique | Gain or loss | False alarms | Time | Verdict |
|---|---|---|---|---|---|
| 2 | Refine 100 grid peaks per tile (12, 24, 50, 100, 200 compared) | blind recovery at 7.5: 120, 135, 146, 151, 151 of 256. 100 against 24: +16, none lost | reversed peaks over 7: 4, 4, 5, 5, 5; over 7.5: 0 for all | a few seconds per tile | **adopt 100** (commit 8be96bd) |
| 1 | Isolated Tracklet File matching for whole fields | 0.02 to 0.08 usable slow tracklets per field in the same weeks (rule: at least 1) | not reached | 20 s download, 12 s parse | **drop** as a survey tool |

## Plan and rules written before each test
**Test 2, peaks refined per tile** (written 08:40). Sector 19 camera 1 CCD 2, 256 injections of V 21 to 22.5 before star subtraction, plus one V 18.5 injection in half of the tiles. One search with 200 peaks per tile. The results for 12, 24, 50 and 100 follow from the grid rank of each peak, so cube, injections and seed are the same. Keep a larger number if blind recovery at V 21 to 22 rises by more than 2 sigma, or at all with no more reversed peaks above the threshold. Keep masking if it recovers injections in the bright tiles that 200 peaks do not.

**Test 3, rounding and grid step** (written 08:40). First by calculation: for random orbits, the share of the ideal S/N that the best grid track keeps, using the real shift tables. Then by blind recovery. Keep a scheme if it recovers more at equal running time and an equal number of reversed peaks.

**Test 4, star subtraction** (written 09:00, idea from the Fable adviser and test 2). 1500 injections of V 21.0 before subtraction, four strips of 128 rows. Vary the spline knots (now 1 day), the number of principal components (now 32), and shrink the spline part per pixel instead of removing it whole. Keep a variant if the median S/N rises by more than 3 sigma with no more noise beyond 4 sigma; then confirm with a blind search and reversed counts before saying "adopt".

## 2. Peaks refined per tile
Sector 19 camera 1 CCD 2, 579 bins. 256 injections with V 21 to 22.5 plus 32 of V 18.5 (one in every second tile), all before star subtraction. Bright tiles and others are counted separately. Cuts as in `search/cuts.py`. One search with 200 peaks, then cut by grid rank.

| Peaks refined | all | V 21-21.5 | 21.5-22 | 22-22.5 | tiles with a bright mover | other tiles | distinct reversed peaks > 6.5 / > 7 / > 7.5 |
|---|---|---|---|---|---|---|---|
| 12 | 120/256 | 81/92 | 33/76 | 6/88 | 50/111 | 70/145 | 43 / 4 / 0 |
| 24 | 135 | 86 | 41 | 8 | 59 | 76 | 51 / 4 / 0 |
| 50 | 146 | 89 | 47 | 10 | 63 | 83 | 68 / 5 / 0 |
| 100 | 151 | 90 | 51 | 10 | 67 | 84 | 71 / 5 / 0 |
| 200 | 151 | 90 | 51 | 10 | 67 | 84 | 76 / 5 / 0 |

At an equal number of reversed peaks (10 per field, threshold 6.84 to 6.89) the recoveries are 125, 140, 151, 157, 159.

**The search is then at its ceiling.** 153 of the 256 injections have S/N 7.5 or more on their true track; the blind search returns 150 of them with 200 peaks. So a better grid or rounding cannot add more than about 2% at this threshold. It can only save time.

**Where the depth goes:** S/N at V 21.5 on the true track is 8.7 at 6 to 8 px/day, 10.1 at 8 to 10, 12.5 at 12 to 14 and 13.6 at 16 to 18. Slow objects lose about 0.5 mag against fast ones. Star subtraction is the likely cause (test 4).

## 1. Isolated Tracklet File
File of 24 December 2026, 08:27: 8.9 million observations; 1,262,522 tracklets since late 2017. A field is a circle with the area of the CCD. Slow means 5.0 to 16.5 arcsec/h with the rate known to 1.5 arcsec/h, at least 3 positions. "Loose" allows 2 positions and a poor rate. "Bright" means reported magnitude under 21.8, or none.

Mean number per field, Sectors 1 to 26:

| Window | all 416 fields, strict | strict and bright | loose and bright | camera 1, loose and bright |
|---|---|---|---|---|
| sector dates only | 0.05 | 0.02 | 0.08 | 0.26 |
| 15 days more on each side | 0.46 | 0.19 | 0.39 | 1.37 |
| 30 days more | 2.64 | 0.50 | 0.91 | 3.35 |

- In the weeks of the sector, 3% of fields hold one strict slow tracklet or more (15% within 15 deg of the ecliptic). The rule was to drop the idea below one per field and month.
- A field-wide match would therefore almost never confirm anything, and gives no reason to lower the threshold from 7.5 to 6.3.
- With wider windows many of the tracklets are main-belt asteroids near their stationary points (not separated here), and the track must be extrapolated.
- Not tested: the chance-match rate and the test on a known Centaur, because the first rule already failed. A look-up for a single good candidate may still be worth it.
- Code: `methods/itf.py`, `methods/itf_stats.py`, `methods/itf_loose.py`; table per field in `methods/itf_fields.csv`.
