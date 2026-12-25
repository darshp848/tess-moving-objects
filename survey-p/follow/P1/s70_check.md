# P1 in Sector 70, camera 1 CCD 3: second program

25 December 2026, 05:32 to 05:45 UTC. AI checker session; no astronomer has checked this. Nothing was sent to anyone. Rule: `s70_rule.md`; code: `s70_check.py`; picture: `s70_check.png`.
**Result: the Sector 70 peak passes the rule, by a small margin (S/N 7.3, needed 7). My places in both sectors fit one bound orbit. P1 is a linked candidate from TESS alone. The three ground nights of 2024 still show nothing at its brightness (`wide_check.md`).**
**Shared with the first program:** the path, the source shape, and the choice of this peak out of many in the field. The reader, star subtraction, places and orbit fit are mine.

## The signal
535 usable 1 h bins. S/N over the scatter of about 2,730 overlapping shifted paths.

| | S/N | highest shifted path |
|---|---|---|
| **Main number, no masks** | **7.3** | 3.8 |
| First, second half | 4.1, 6.5 | 5.7, 4.0 |
| Odd, even hours | 6.4, 6.5 | 3.3, 3.6 |
| Known asteroids V < 20.5 masked | 7.8 | 4.1 |
| Same: halves | 4.7, 6.9 | 6.4, 3.8 |
| Without the best and worst tenth of the hours | 6.1 | 3.7 |
| Same path run backwards | -0.6 | 3.9 |
| 2 low-rank parts, information only | 5.4 | 5.1 |
| 10 low-rank parts, information only | 8.4 | 3.2 |

- **Weak points.** With the ordinary standard deviation instead of the robust scatter the main number is 6.8, under 7. The first half alone does not stand above its shifted paths. The result depends on the star subtraction (5.4 to 8.4).
- Eight parts: 0.9 5.5 3.1 1.2 4.3 2.7 5.1 1.1, all positive. Parts 1, 4 and 8 are noisy: scattered light and bright column stripes.
- P1 moves almost along the columns here. A column fault would give a stripe; the sum shows a compact spot.
- Light 0.63 e/s, against 0.73 to 0.78 in Sector 83.
- Plate solution: 63 Gaia stars, median offset 0.00, +0.01 px, scatter 0.03 px.

## Artefacts and known asteroids
- **Chain:** of 5,434 listed asteroids one comes within 2 px: (796819) 2010 TC6, V 20.5, 4 of 612 hours, by straight-line motion. A chain of listed asteroids, Trojans included, does not explain it.
- **Crosstalk:** 31 listed bodies are brighter than V 16. None follows a shifted or mirrored copy of the path; the most is 2 hours (Wadhwa, V 14.9).
- **Saturn:** in about 18 days P1 moves -0.98, -0.48 deg and Saturn -0.91, -0.33 deg. The difference is about 27 px, so P1 is not a shifted copy of Saturn. Turned or scaled copies were not tested here (they failed in Sector 83).

## Places, seen from TESS (J2000)
| BTJD | RA | Dec | error per axis, arcsec | S/N |
|---|---|---|---|---|
| 3212.1257 | 343.68902 | +1.23554 | 7.0 | 4.0 |
| 3222.0200 | 343.12539 | +0.96494 | 6.0 | 4.0 |
| 3230.0758 | 342.70961 | +0.75319 | 5.5 | 4.6 |

## One orbit from my six places (three here, three in Sector 83)
Chi2 1.9 for 6 free numbers (chance 0.93); largest miss 4.2 arcsec. All 16 starts end on the same orbit, and the walk found no unbound one. Heliocentric; ranges are 95%.

| | this program | first program |
|---|---|---|
| a, au | 19.6 (17.4 to 23.4) | 19.3 |
| e | 0.57 (0.50 to 0.66) | 0.57 |
| i, deg | 7.55 (7.53 to 7.58) | 7.56 |
| q, au | 8.33 (7.95 to 8.68) | 8.37 |
| r, au | 8.92 (8.91 to 8.93) on 31 March 2024 | 9.21 (date not checked) |

The good fit shows that the two signals can be one body. It does not prove it: this peak was picked because it links, and I did not test how often another peak in this crowded field would.

## Open
The missing light on the ground. The two-sector orbit gives a much better place for the ground nights than Sector 83 alone; they should be measured again on it. Not checked: lists of known objects with this orbit.
