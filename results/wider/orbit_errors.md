# Orbit errors against truth (24 December 2026, 17:28 UTC)

**Result: fail, by a small margin.** 81% of the test offsets lie within k times the formal error; the rule in `PLAN.md` allows 55 to 80%. The formal errors are too large.

96 known objects, two TESS peaks each, 48 to set k and 48 to test. Truth: JPL Horizons, 1, 3 and 7 years later.

| Conversion of peaks to tracks | k | Inside, test half | Median offset 1 / 3 / 7 yr, arcsec |
|---|---|---|---|
| `origin/methods` (the planned test) | 0.338 | 117/144 = 81.2%, fail | 42 / 205 / 818 |
| `tools/c`, corrected (second look) | 0.516 | 96/144 = 66.7%, pass | 26 / 120 / 486 |

The second row was run after seeing the first and does not undo the fail. `origin/methods` has an older `from_peak.py` with a known frame error and assumed errors (6 arcsec, 1 arcsec/day).

**Doubts**
- The three times of one object give almost the same number: 48 test values, not 144. One object fewer inside would have passed.
- PLAN.md does not define a two-dimensional error. I chose total offset over total error before the fit. Mahalanobis distance gives 74% (first row).
- Bin times were rebuilt; path ends differ by 0.3 px (median), 5.7 px at most.
- Places are for the Earth's centre, not TESS.
- Peaks far from the known place were never matched: large errors are missing.
- 2014 FY71 (S10 peak 15 arcsec off) is 2.9 formal errors out in the second row.

**For objects in hand**
- Two TESS peaks about two years apart: do not enlarge the formal error. Do not shrink it by k: the test failed, and weak peaks do worse.
- After 3 years, 95% of offsets are within 11 to 14 arcmin.
- Not tested: one sector, neighbouring sectors, orbits with DECam or ZTF places, unknown objects.
