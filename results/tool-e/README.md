# Tool E: test results (24 Dec 2026)

**Blind test, Sector 19 camera 1 CCD 2.** All 64 tiles, 6 to 18 px/day, forward only, 2 h bins, 0.16 px/day step. The peak list was committed before the JPL track was opened. The highest peak was S/N 79.1 at 9.04 px/day, 28 arcsec from the JPL place of (54598) Bienor. The next peak away from Bienor's track was 7.5. That run used a WCS with a fault (see `NOTE-FOR-LEAD-wcs-bug.md`), which explains most of the offset. It is fixed now; the blind search has not been repeated on the fixed code yet.

**Correction, 09:35 UTC.** The first version of this page gave S/N 8.2 for the peak at x 1840, y 1507. That number was not divided by the measured spread of random tracks nearby (1.23), as the lead's `z` is. On the same scale as the lead's it is **6.7**. `check.py` now gives the divided value as `sn`.

**Peaks from the lead's list, Sector 19 camera 1 CCD 1**, checked with the fixed WCS near the lead's position only (not blind). Lead values are from `results/gates/s0019_1_1_fast.txt` (first version of the lead's code).

| Peak (x, y, px/day) | Lead S/N | E S/N | Before division | Reversed, same box |
|---|---|---|---|---|
| 1027, 1162, 8.7: 2007 RG283, known | 31.1 | 25.9 | 30.2 | 2.8 |
| 1840, 1507, 17.2: unmatched | 10.5 | 6.7 | 8.2 | 4.3 |
| 433, 210, 16.4 | 7.6 | 6.1 | 7.3 | 3.6 |
| 1658, 1805, 16.0 | 7.0 | 6.0 | 7.6 | 3.9 |

On the known object this code gives 0.83 of the lead's S/N, so about 8.8 was expected for the unmatched peak. It gives 6.7, little above two peaks that the lead's list ranks near its noise. This is weak support. Both codes use the same pixels, so agreement would not have been independent evidence in any case.

**Parallax test** (`tools/e/parallax.py`). S/N (not divided) against the assumed distance, with position and mean rate free. The second value leaves out the part of the path that comes from TESS's own orbit.

| Peak | Best distance, au | S/N full | S/N at that distance without TESS orbit | S/N, infinite distance |
|---|---|---|---|---|
| 2007 RG283 | 14 | 33.9 | 31.8 | 19.4 |
| 1840, 1507 | 5 | 8.9 | 7.1 | 4.7 |
| 433, 210 | 7 | 7.5 | 7.9 | 4.5 |
| 1658, 1805 | 7 | 8.5 | 8.6 | 6.5 |
| 742, 272 | 8.5 | 6.5 | 5.5 | 4.7 |
| 923, 335 | 7 | 5.4 | 4.5 | 4.4 |

The unmatched peak gains 1.8 from the TESS part. The four weaker peaks gain -0.4 to +0.9. All these peaks were picked by a search that already assumes such paths, so some preference is expected from noise. Two more peaks (1905, 693 and 1637, 1742) did not show a clear maximum. Four comparison peaks are too few to give a probability.
