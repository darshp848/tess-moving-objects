# METHODS: tests of other techniques (branch `methods`)

Newest first. Error bars are 1 sigma. Times are UTC, 24 December 2026.

## Table
| # | Technique | Gain or loss | False alarms | Time | Verdict |
|---|---|---|---|---|---|
| 1 | Isolated Tracklet File matching for whole fields | 0.02 to 0.08 usable slow tracklets per field in the same weeks (rule: at least 1) | not reached | 20 s download, 12 s parse | **drop** as a survey tool |

## Plan and rules written before each test
**Test 2, peaks refined per tile** (written 08:40). Sector 19 camera 1 CCD 2, 256 injections of V 21 to 22.5 before star subtraction, plus one V 18.5 injection in half of the tiles. One search with 200 peaks per tile. The results for 12, 24, 50 and 100 follow from the grid rank of each peak, so cube, injections and seed are the same. Keep a larger number if blind recovery at V 21 to 22 rises by more than 2 sigma, or at all with no more reversed peaks above the threshold. Keep masking if it recovers injections in the bright tiles that 200 peaks do not.

**Test 3, rounding and grid step** (written 08:40). First by calculation: for random orbits, the share of the ideal S/N that the best grid track keeps, using the real shift tables. Then by blind recovery. Keep a scheme if it recovers more at equal running time and an equal number of reversed peaks.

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
