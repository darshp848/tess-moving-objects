# For the lead: sky positions in the pipeline are off by up to 5 pixels

Found 24 December 2026, 09:00 UTC, by worker C while testing on Sector 19 camera 1 CCD 2 (commit 3b8663f).

**Cause.** `search/load.py`, `get_wcs`: `w.wcs.crpix[0] -= 44` moves the reference pixel for the linear part only.
astropy keeps a second copy, `w.sip.crpix`, for the distortion terms, and that one is not moved.
The distortion is then evaluated 44 columns away from where it belongs. `prior/full/fetch.py` has the same line.

**Size on S19 1-2** (wrong minus right, pixels, dx and dy). About zero at the centre, 4 px (84 arcsec) in one corner.

| | x = 0 | x = 1024 | x = 2047 |
|---|---|---|---|
| y = 0 | -0.5, -0.3 | 0.9, -0.8 | 3.6, -1.8 |
| y = 1024 | -1.3, 0.2 | 0.0, 0.0 | 2.2, -0.3 |
| y = 2047 | -1.4, 0.2 | -0.6, 0.7 | 1.5, 0.7 |

**Evidence.** Search path minus JPL position, mean over the sector:

| Object | Now | With the fix |
|---|---|---|
| Bienor (S/N 101.7) | 1.19, 0.11 px | 0.02, 0.03 px |
| 2006 UX184 (S/N 7.5) | 0.63, 0.18 px | 0.08, -0.01 px |

**Direct check.** The untouched full-frame WCS at column x + 44 must equal the cropped one at x. For 500 random
points the fixed version agrees with it exactly to rounding; the present version does not (differences up to 107 arcsec against 1e-10 arcsec).

Gaia stars (G 9 to 12.5, about 200 per place), median centroid minus predicted position (dx, dy px):

| Place (x, y) | Now | With the fix |
|---|---|---|
| 1024, 1024 | -0.06, 0.04 | -0.06, 0.04 |
| 1720, 1310 | 0.83, 0.15 | -0.16, 0.07 |
| 300, 1700 | -0.64, -0.05 | 0.42, -0.44 |
| 1950, 150 | not measured | -0.15, 0.09 |

At (300, 1700) the fix does not bring the star centroids to zero. The PRF there may be lopsided, which moves a simple centroid;
that was not checked. The direct check does not depend on it.

**What it changes.** Detection should change little: the scale is wrong by about 0.1 to 0.2%, so a 230 px path is off by
less than half a pixel. That was not measured. Matching with known objects, linking between sectors, orbits
and ground-archive positions do change, most of all near the edges. Known-object lists made with the old
function need to be made again.

**Fix.** `tools/c/fixwcs.py` on branch `survey-c`:
```
s = w.sip
w.sip = Sip(s.a, s.b, s.ap, s.bp, w.wcs.crpix)
```
