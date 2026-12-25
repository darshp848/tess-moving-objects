# P1 in TESS Sector 83: second look with separate code

25 December 2026, 03:01 to 03:31 UTC. AI checker session; no astronomer has checked this. Nothing was sent to anyone.
**Status: the light is confirmed in TESS by a second code. It is still one sector, so P1 is a peak, not an object. Three ground nights do not show it.**
Rule set by the task before looking: S/N 8 or more and above all other parallel paths.

**Method** (`tess_check.py`). Rows 100 to 175, columns 1340 to 1734 of the public MAST cube, all 200 s frames, trimmed means in 585 one-hour bins. Star subtraction: pixel median, 5 low-rank parts, background median in 17 x 17 px, all with clipping. Matched filter with the MAST source shape. Not separate from the search: the path (`search/geom.py`, the search's orbit numbers), the source shape (`search/prf.py`), and the TESS pixels themselves.
WCS against 34 Gaia stars near the path: median offset -0.01, +0.04 px, scatter 0.02 px.

## 1. Is it there? Yes
S/N is counted over the scatter of about 2,680 parallel paths 5 to 37 px away. They overlap, so far fewer are independent.

| | S/N | highest other path |
|---|---|---|
| All | **12.4** | 3.9 |
| First, second half | 9.1, 9.1 | 3.9, 4.2 |
| Odd, even hours | 10.9, 10.4 | 4.1, 3.7 |
| Known asteroids V < 20 masked: all | 13.0 | 3.3 |
| Same: halves | 8.1, 10.3 | 3.3, 4.0 |
| Same: eight parts | 4.8 3.8 3.9 5.5 5.8 5.1 4.8 5.1 | 2.8 to 4.0 |
| Same path run backwards | -0.2 | 3.1 |

Without the 58 best and 58 worst hours: 11.5. 80% of the hours are above zero. Parts 4 and 5 without the mask have other paths at 6.3 and 7.1: that is a known asteroid. Part 2 alone is no stronger than its best other path (3.8 against 3.9). Picture: `tess_check.png`.

**Place** (seen from TESS, J2000; error per axis, 1 sigma):

| BTJD | RA | Dec | minus the search track (RA, Dec) |
|---|---|---|---|
| 3563.56 | 1.18207 | +9.62236 | -1.6, -5.0 +- 5.2 arcsec |
| 3571.90 | 0.61832 | +9.40646 | -1.7, -1.1 +- 3.6 |
| 3580.29 | 0.02475 | +9.18809 | -2.2, +0.5 +- 3.7 |

Straight line through eight parts, at start and end: x -0.17 +- 0.31 and -0.05 +- 0.22 px; y -0.17 +- 0.22 and +0.09 +- 0.19 px (1 px is 21 arcsec). **The start track holds within 15 arcsec.** Moved to the Earth by my own step at 8.02 au, it falls 3 to 4 arcsec from `places.json` on 9 September and 6 to 7 on 24 September. 4 October is after the sector and was not tested. The step from TESS to Earth is about 60 arcsec and depends on the fitted distance.

## 2. Width
| | 1 px | 2 px | 3 px | 2 px / 1 px | 3 px / 1 px | chi2 (2 free) |
|---|---|---|---|---|---|---|
| P1, e/s | 0.336 +- 0.028 | 0.632 +- 0.071 | 0.760 +- 0.131 | 1.88 | 2.26 | |
| Injected point | | | | 1.63 | 1.75 | 3.8 |
| Injected, extra FWHM 1 px (21 arcsec) | | | | 1.87 | 2.07 | 0.7 |
| Injected, extra FWHM 2 px | | | | 2.40 | 2.98 | 14.9 |

Injections went in before star subtraction, on six paths. Total light: V 21.5 as a point, 21.2 with extra width 1 px (V - Tmag 0.65, zero point 20.44; the zero point was not tested on a known object).
A point fits. An extra width of about 20 arcsec fits slightly better (less than 2 sigma; small track errors or an imperfect source shape could do the same). 40 arcsec does not fit.
**So a diffuse source is not excluded.** By estimate, a smooth source of V 21.3 and FWHM 5 arcsec loses about 1.7 mag in a star-shaped filter at 2.5 arcsec seeing; at 20 arcsec it has about 28 mag per square arcsec. The Mt Lemmon search for star-shaped spots would miss both. This is a possibility, not evidence for a comet.

## 3. Artefacts
- **Saturn** (V 0.6) is outside the field, 23.4 to 24.2 deg from the camera axis (axis taken as the CCD corner). It moves -14.0, +0.1 px/day against P1's -13.3, +0.9, and is 8.7 au from TESS against P1's fitted 8.0. That is close, but any body near 8 to 9 au moves so. Saturn's path does not fit the eight measured places: shifted, chi2 4385 for 14; also turned and scaled, 754 for 12 (rms 2.4 px). The search orbit gives 9.0 for 16. A mirrored copy also fails (858). The camera's true distortion so far off axis is not modelled, so a distorted reflection is unlikely, not strictly excluded.
- **Neptune** (20.8 deg off axis) moves -5.0 px/day: no match. The Moon moves about 1,000 px/day.
- **Crosstalk.** P1 crosses the output border at column 1536 at about BTJD 3572.2 and keeps its light and course on both sides. A copy of one source would jump there.
- **Asteroids brighter than V 15 on the CCD:** Meliboea 11.8, Amundsenia 13.0, Atami 13.1, Pepita 13.2, Kastalia 14.2, Nanna 14.4, Haapavesi 15.0. In x they move -36 to -45 px/day, against -13. **None mirrors or shifts onto P1's path in any other output** (never within 20 px). Only Amundsenia shares P1's row, for 6 hours.
- **Bad columns, rows, smear:** P1 crosses 330 columns and about 22 rows, and the backward path is empty. A fixed column or row cannot do this.

## 4. Chain of asteroids
Within 2 px of the path, from the list of 3,183: (193613) 2001 CW13, V 16.7, BTJD 3570.5, 2 h. Three more by straight-line motion only (the list has no track for them): (80556) 2000 AB95 V 19.1, 2 h; (147888) 2006 RY30 V 19.1, 1 h; (348079) 2003 WH66 V 20.6, 3 h. The list gives no times for these three here. Together at most 8 of 599 hours. **A chain of catalogued asteroids does not explain P1.**

## What it most likely is
Real light on the detector that moves like a body near 8 au: a peak confirmed in TESS by a second code. No artefact tested explains it. The clash with the three ground nights stays unexplained. Open ways out: a source several arcsec wide, strong change in brightness, an unknown detector or optical effect, or a fault in the ground search.
Not checked: Sector 70, the ground images themselves, a known object of the same speed through this code.
