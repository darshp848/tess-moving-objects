# C78: places in other TESS sectors, written before those frames were opened

No astronomer has checked this work. Nothing was sent to anyone. C78 is an open signal, not a confirmed object.

## Sector 70 camera 4 CCD 2, written 2026-12-25 01:18:17 UTC
Orbit: `open/code/orbfit.py` through the TESS track of the signal (S71 2-4, S/N 8.1) and 2 ground places (fit chance 0.15). Other TESS sectors were not used. Bundle: 5013 bound orbits drawn from the errors of the fit.

| BTJD (spacecraft) | RA, 0.5 / 50 / 99.5% | Dec | x px | y px | share on the chip |
|---|---|---|---|---|---|
| 3208.85 | 61.1423 / 61.1783 / 61.2137 | 8.4556 / 8.4652 / 8.4745 | 1946.5 / 1949.5 / 1952.5 | 1927.9 / 1933.7 / 1939.3 | 1.00 |
| 3221.08 | 61.0024 / 61.0222 / 61.0418 | 8.2952 / 8.3026 / 8.3097 | 1971.0 / 1973.0 / 1975.1 | 1898.2 / 1901.3 / 1904.3 | 1.00 |
| 3233.32 | 60.7731 / 60.7821 / 60.7912 | 8.1313 / 8.1361 / 8.1407 | 1993.1 / 1994.3 / 1995.5 | 1853.0 / 1854.4 / 1855.7 | 1.00 |

Size at mid-sector (survey's region tool): 6 x 0.1 px, speed 3.2 px/day, expected V 22.55.
**Rule.** Survey cleaning, 3 h bins. S/N = best constant-flux sum over the bundle, unit from moved bundles. Pass: S/N at least 6, at most 1 in 100 of at least 300 moved bundles as high, one orbit through the track of the signal, the ground places and this track with a chance of at least 0.01, V within 1.0 mag of the expected value. Moving stars of V 22.55 and of V 23.05 are planted in the raw binned frames at 20 or more moved places each. A miss counts against the signal only if 95% of the fainter ones come back at S/N 5 or more and at least 95% of the bundle lies on good pixels.
