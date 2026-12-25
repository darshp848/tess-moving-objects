# C28: places in other TESS sectors, written before those frames were opened

No astronomer has checked this work. Nothing was sent to anyone. C28 is an open signal, not a confirmed object.

## Sector 8 camera 2 CCD 4, written 2026-12-25 02:05:10 UTC
Orbit: `open/code/orbfit.py` through the TESS track of the signal (S35 1-1, S/N 35.0) and 1 ground places (fit chance 0.37). Other TESS sectors were not used. Bundle: 4905 orbits drawn from the errors of the fit (bound; for C28 up to 1.2 times the escape energy).

| BTJD (spacecraft) | RA, 0.5 / 50 / 99.5% | Dec | x px | y px | share on the chip |
|---|---|---|---|---|---|
| 1517.85 | 128.5316 / 133.6466 / 137.5825 | -21.9503 / -21.1268 / -20.2075 | -308.2 / 303.3 / 1111.1 | 1037.5 / 1228.4 / 1476.2 | 0.84 |
| 1529.68 | 128.0380 / 133.1568 / 137.1187 | -21.6365 / -20.8231 / -19.9005 | -223.9 / 394.8 / 1210.9 | 1021.7 / 1208.5 / 1450.7 | 0.91 |
| 1541.50 | 127.6119 / 132.7224 / 136.6841 | -21.2556 / -20.4458 / -19.4968 | -139.7 / 483.8 / 1307.5 | 994.1 / 1175.0 / 1408.1 | 0.96 |

Size at mid-sector (survey's region tool): 713 x 145.2 px, speed 7.4 px/day, expected V 20.79.
**Rule.** Survey cleaning, 3 h bins. S/N = best constant-flux sum over the bundle, unit from moved bundles. Pass: S/N at least 6, at most 1 in 100 of at least 300 moved bundles as high, one orbit through the track of the signal, the ground places and this track with a chance of at least 0.01, V within 1.0 mag of the expected value. Moving stars of V 20.79 and of V 21.29 are planted in the raw binned frames at 20 or more moved places each. A miss counts against the signal only if 95% of the fainter ones come back at S/N 5 or more and at least 95% of the bundle lies on good pixels.
Why this sector: S62 1-3 (0.98 on the chip, V 20.6) and S72 4-2 (1.00, box twice as large) hold as much of the region, but Sector 8 has 30 minute frames and loads five times faster. If the source is there, S62 1-3 is the next test, with a small box. The bundle is searched with 40,000 orbits and a peak is then followed with finer ones; the chance is counted for the coarse search. A spread-out picture is noted, it is no reason to reject.
