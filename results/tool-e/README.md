# Tool E: test results (24 Dec 2026)

**Blind test, Sector 19 camera 1 CCD 2.** All 64 tiles, 6 to 18 px/day, forward only, 2 h bins, 0.16 px/day step. The peak list was committed before the JPL track was opened. The highest peak was S/N 79.1 at 9.04 px/day, 28 arcsec from the JPL place of (54598) Bienor. The next peak away from Bienor's track was 7.5. That run used a WCS with a fault (see `NOTE-FOR-LEAD-wcs-bug.md`), which explains most of the offset. It is fixed now; the blind search has not been repeated on the fixed code yet.

**Peaks from the lead's list, Sector 19 camera 1 CCD 1**, checked with the fixed WCS, near the lead's position only (not blind):

| Peak | Lead S/N | E S/N | E S/N against the 25 px stamp | Four quarters | Reversed, same box | Flux e/s |
|---|---|---|---|---|---|---|
| 2007 RG283 (known) | 31.1 | 30.2 | 18.5 | 16.3, 15.0, 13.8, 15.2 | 3.2 | 1.07 |
| x 1840, y 1507, 17.2 px/day | 10.5 | 8.2 | 5.5 | 2.3, 6.3, 2.8, 4.9 | 5.3 | 0.34 (T about 21.6) |

The second one is a peak in one sector. The separate code sees it, but both codes use the same pixels, so this does not show that it is real. Its S/N here is lower than the lead's, and the reversed control in the same small box reaches 5.3. The stamp shows a point-like peak on a background that is not flat. Known objects were not checked by this tool.
