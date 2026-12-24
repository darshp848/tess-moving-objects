# Tool E: test results (24 Dec 2026)

**Blind test, Sector 19 camera 1 CCD 2.** All 64 tiles, 6 to 18 px/day, forward only, 2 h bins, 0.16 px/day step. The peak list was committed before the JPL track was opened. The highest peak was S/N 79.1 at 9.04 px/day, 28 arcsec from the JPL place of (54598) Bienor. The next peak away from Bienor's track was 7.5. That run used a WCS with a fault (see `NOTE-FOR-LEAD-wcs-bug.md`), which explains most of the offset. It is fixed now; the blind search has not been repeated on the fixed code yet.

**Correction, 09:28 UTC.** The first version of this page gave S/N 8.2 for the peak at x 1840, y 1507. That number was not divided by the measured spread of random tracks nearby (1.23), as the lead's `z` is. On the same scale as the lead's it is **6.7**. `check.py` now gives the divided value as `sn`.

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

## Lead's version 2 peaks in Sector 19 camera 1 CCD 2 (10:10 UTC)

Improved code: 3.5 day median windows and cubic interpolation. On 55 injections (T 20.8 to 22.2) this gives 11 to 14% more S/N than before and measures about 75 to 85% of the injected flux (60 to 70% before). Lead values from `results/part-gates/s0019_1_2.json` at b485d0f. The images hold my 120 injections; none of the forward peaks below has one within 10 px of its path. All numbers in `s19-1-2_lead_peaks.json`.

| Peak | Lead z | E S/N |
|---|---|---|
| Bienor (known) | 119.1 | 107.4 |
| 2006 UX184 (known, V 22.0) | 9.9 | 8.9 |
| 848, 803 (peak 2, unmatched) | 9.1 | 7.9 |
| 1754, 1338 | 8.2 | 6.2, most of it in the first quarter; the path passes near Bienor's |
| 1942, 540 | 7.8 | 2.0 |
| 297, 767 | 7.5 | 2.2 |
| three more, 7.0 to 7.1 | 7.0 to 7.1 | 4.2 to 4.6 |
| 12 reversed peaks (cannot be real) | 7.1 to 7.5 | median 4.0, highest 5.6 |

Both codes use the same pixels, so a high E value removes faults of one code. It does not remove chance alignments of real noise, and it is not a second detection.

**Rule for survey peaks, fixed 24 Dec 2026, 10:13 UTC, before any survey field:** E S/N of 6.0 or more, with no quarter holding more than 60% of the summed quarter S/N, is "supported by the separate code". Below 6.0 is "not supported". The 6.0 comes from the 12 reversed peaks above. Injections at T 21.0 to 21.4 (V about 21.7 to 22.0) pass 6.0 in 9 of 12 cases, and at T 21.4 to 21.8 in 3 of 11, so "not supported" does not rule out a faint object.

## Peak 1 again with the improved code (10:32 UTC)

These replace the Sector 19 camera 1 CCD 1 numbers above; the JSON files and pictures in this folder are the new ones.

| Peak | Lead S/N (first version) | E S/N | E reversed |
|---|---|---|---|
| 2007 RG283 (known) | 31.1 | 32.2 | 2.7 |
| 1840, 1507 (peak 1) | 10.5 | 7.0 | 3.1 |
| 433, 210 | 7.6 | 6.8 | 3.9 |
| 1658, 1805 | 7.0 | 5.0 | 3.0 |

Peak 1 passes the 6.0 rule, but so does the weaker peak at 433, 210. My code therefore does not set peak 1 clearly apart from peaks near the lead's threshold. Parallax test: best distance 5 au, S/N 10.7 (not divided) with TESS's orbit in the path, 7.8 without it at that distance, 6.1 at infinite distance.
