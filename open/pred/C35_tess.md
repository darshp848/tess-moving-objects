# C35: places in other TESS sectors, written before those frames were opened

No astronomer has checked this work. Nothing was sent to anyone. C35 is an open signal, not a confirmed object.

## Sector 58 camera 1 CCD 2, written 2026-12-25 03:31:54 UTC
Orbit: `open/code/orbfit.py` through the TESS track of the signal (S17 1-1, S/N 9.6) and 8 places computed from the ZTF orbit (`open/pred/C35_orbit.json`, 142 images, S/N 23; not 8 measured places: their error of 0.25 arcsec is set so that the element errors of that orbit come back) (fit chance 1.00). Other TESS sectors were not used. Bundle: 6001 orbits drawn from the errors of the fit (bound; for C28 up to 1.2 times the escape energy).

| BTJD (spacecraft) | RA, 0.5 / 50 / 99.5% | Dec | x px | y px | share on the chip |
|---|---|---|---|---|---|
| 2882.82 | 35.8685 / 35.8959 / 35.9245 | 42.4584 / 42.4732 / 42.4883 | 133.1 / 137.5 / 141.5 | 878.9 / 880.2 / 881.5 | 1.00 |
| 2896.19 | 35.1594 / 35.1863 / 35.2140 | 42.3307 / 42.3456 / 42.3609 | 224.8 / 229.1 / 233.0 | 863.4 / 864.8 / 866.1 | 1.00 |
| 2909.55 | 34.4993 / 34.5252 / 34.5519 | 42.1345 / 42.1494 / 42.1646 | 315.7 / 319.8 / 323.7 | 860.6 / 862.0 / 863.3 | 1.00 |

Size at mid-sector (survey's region tool): 7 x 1.4 px, speed 6.4 px/day, expected V 22.44.
**Rule.** Survey cleaning, 3 h bins. S/N = best constant-flux sum over the bundle, unit from moved bundles. Pass: S/N at least 6, at most 1 in 100 of at least 300 moved bundles as high, one orbit through the track of the signal, the ground places and this track with a chance of at least 0.01, V within 1.0 mag of the expected value. Moving stars of V 22.44 and of V 22.94 are planted in the raw binned frames at 20 or more moved places each. A miss counts against the signal only if 95% of the fainter ones come back at S/N 5 or more and at least 95% of the bundle lies on good pixels.

## Sector 85 camera 1 CCD 1, written 2026-12-25 03:32:01 UTC
Orbit: `open/code/orbfit.py` through the TESS track of the signal (S17 1-1, S/N 9.6) and 8 places computed from the ZTF orbit (`open/pred/C35_orbit.json`, 142 images, S/N 23; not 8 measured places: their error of 0.25 arcsec is set so that the element errors of that orbit come back) (fit chance 1.00). Other TESS sectors were not used. Bundle: 6001 orbits drawn from the errors of the fit (bound; for C28 up to 1.2 times the escape energy).

| BTJD (spacecraft) | RA, 0.5 / 50 / 99.5% | Dec | x px | y px | share on the chip |
|---|---|---|---|---|---|
| 3611.05 | 47.3982 / 47.4762 / 47.5566 | 47.7996 / 47.8308 / 47.8617 | 107.2 / 118.4 / 129.4 | 384.8 / 388.6 / 392.4 | 1.00 |
| 3623.30 | 46.7080 / 46.7848 / 46.8639 | 47.7770 / 47.8089 / 47.8405 | 191.9 / 202.9 / 213.7 | 371.2 / 375.0 / 379.0 | 1.00 |
| 3635.54 | 46.0109 / 46.0861 / 46.1638 | 47.6828 / 47.7152 / 47.7472 | 280.6 / 291.5 / 302.0 | 369.6 / 373.4 / 377.4 | 1.00 |

Size at mid-sector (survey's region tool): 16 x 2.3 px, speed 6.9 px/day, expected V 22.59.
**Rule.** Survey cleaning, 3 h bins. S/N = best constant-flux sum over the bundle, unit from moved bundles. Pass: S/N at least 6, at most 1 in 100 of at least 300 moved bundles as high, one orbit through the track of the signal, the ground places and this track with a chance of at least 0.01, V within 1.0 mag of the expected value. Moving stars of V 22.59 and of V 23.09 are planted in the raw binned frames at 20 or more moved places each. A miss counts against the signal only if 95% of the fainter ones come back at S/N 5 or more and at least 95% of the bundle lies on good pixels.

Order: S58 1-2 is the test, because its box is the smallest (7 x 1.4 px) and the object is brightest there. S85 1-1 (16 x 2.3 px) is a further test and is reported whatever it gives. No other sector holds the object (S57 and S84 do not).
