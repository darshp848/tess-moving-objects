# Can rows of Gaia's on-board log sharpen occultation predictions for known Centaurs?

Session C, 24 December 2026. Done while the linking runs were using the machine; it did not delay them. An occultation is a distant body passing in front of a star. To see it, one must know the path of the shadow on Earth to about the size of the body, here tens to a few hundred km.

**Answer: no, not usefully.** Four objects outside the official tables have their uncertainty cut by half or more. The note asked for at least five. Even those four stay at 830 km or worse.

## What was done
1. Of the known distant objects (Centaurs and others at 5.4 to 30.5 au), 99 have 3 or more rows in the log. 82 of them are in Gaia DR4's official table (`SsoSource`). 17 are not.
2. For these 17: orbit and covariance from JPL. The log rows were added as new measurements, with the errors measured here. The position error on 1 July 2027, seen from Earth's centre, was computed before and after.
3. Errors of a log position, from 790 known objects with 25 rows or more and good orbits: scatter 0.076 arcsec in RA and 0.051 in Dec per row. Offsets that differ from object to object and do not average out: 0.027 and 0.007 arcsec. This includes a common shift of -0.023 arcsec in RA, which could be corrected.

| Object | Rows | Now, mas | With log, mas | Now, km | With log, km |
|---|---|---|---|---|---|
| 2025 GE | 31 | 150 | 58 | 2,140 | 830 |
| 471155 (2010 GF65) | 16 | 1,181 | 342 | 18,080 | 5,240 |
| 2010 BK118 | 8 | 1,329 | 627 | 27,700 | 13,060 |
| 2017 NM2 | 4 | 3,188 | 1,013 | 36,400 | 11,570 |
| 342842 (2008 YB3) | 79 | 118 | 77 | 1,350 | 880 |
| 468861 (2013 LU28) | 77 | 55 | 50 | 465 | 423 |
| the 11 others | 3-22 | 37-447 | 37-319 | 680-8,900 | 630-6,360 |

All values are one standard error along the worst direction. Full table: `gaia/c/occ/occ.csv`.

The three large improvements after 2025 GE are for objects not observed since 2016 or 2017. One new ground observation would do more for them.

## Limits
- Step 3 of the note (check an improved orbit against the official positions) was **not done**, because the first condition failed.
- The effect of a small orbit change was computed with a two-body orbit. The orbit itself differs from the true path by up to 6 arcmin in this approximation. That is fine for error sizes, not for a prediction.
- JPL's stated errors were taken as they are.
- Not checked: whether 2017 NM2 (4 rows) and the other objects with few rows include a chance match.
- Objects with fewer than 3 rows were left out.
