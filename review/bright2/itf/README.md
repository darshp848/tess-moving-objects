# Unlinked MPC observations near the two bright fast-range peaks (S1 1-2 and S29)

Session R subagent, 24 December 2026, 18:28 to 18:35 UTC. Private; nothing sent to anyone. Scripts: `scan.py`, `check_and_jpl.py`; results: `itf_scan.json`, `check_and_jpl.json`, `context_counts.json`.

File searched: MPC Isolated Tracklet File `itf.txt.gz`, fetched 24 December 2026 14:27 UTC (Last-Modified 13:27 UTC, 129,027,827 bytes). 3,563,559 observations from 2010 on with declination between -75 and 0 were read. No magnitude cut was applied in the search.

## Answer

**For both peaks: none found.** The file of that date holds no unlinked observation by others on either track, and nothing whose motion fits the one-body orbit. This says little: the file is thin in that part of the sky (see "How much the null means").

## (1) Sector dates plus or minus 30 days

Track: the one-sector orbit of `../tess_orbits.json` seen from the geocentre with my own ephemeris. It reproduces the six TESS places given by the lead to 2" to 25" (`check_and_jpl.json`).

| Peak | Window | Within 3' of the track | Within 10' | Within 1 deg | Same strip moved by 1 to 3 deg (8 strips), within 3' |
|---|---|---|---|---|---|
| S1 1-2 | 2018-06-25 to 2018-09-21 | **0** | 0 | 0 | 0 in each |
| S29 | 2020-07-27 to 2020-10-22 | **0** | 0 | 0 | 0 in each |

So there is nothing to list by station, date, magnitude or motion.

## (2) One-body orbit S1+S29, 2010 to 2026

Strip: half-width 2' plus 1.5' per year from the nearer sector, at most 20', across and along the orbit's place at each time. A tracklet "fits" if its rate is within 20% and its direction within 15 deg of the orbit's motion.

- In the strip: 6 observations in 2 tracklets, both from F51 (Pan-STARRS1): `P11Yr4x`, 2024-09-09, 4 observations, mag 22.1 to 22.3, 290" from the orbit, moving 3.8 times faster than the orbit; `P12g9xI`, 2025-10-01, 2 observations, mag 21.5, 568" away, 3.9 times faster. **Neither fits the motion.** At those rates they are main-belt asteroids.
- By chance, from 8 shifted strips: 6.1 observations, 1.6 tracklets, 0 with fitting motion. The strip holds what chance gives.
- The one-body orbit is only a lead (chi-square 5.6 for the six TESS places, residuals up to 34"), and my strip width is a guess. If the true orbit leaves the strip, this search does not see it.

## (3) Catalogued objects by elements (JPL small-body database, asked 24 December 2026, 18:29 UTC)

Constraint a 20 to 30 au, q 10 to 14 au, i 24 to 32 deg: 8 objects (499522, 672844, 781835, 887065, 2022 QK32, 2023 JX34, 2023 XQ45, 2024 XC48). Places from JPL Horizons (geocentre) at mid-sector, 2018-08-08 and 2020-09-08: **none within 2 deg of either track.** The nearest is 2022 QK32, 28.5 and 29.0 deg away. The MPC orbit file was not asked.

## How much the null means

- In the two windows the file holds 86 and 82 unlinked observations within 5 deg of the track's middle (558 and 958 within 10 deg), nearly all from F51, W84 and Q62. That is about one per square degree in three months. A 3' circle would hold 0.01 by chance.
- The tracks are at declination -35 to -41. Pan-STARRS does not go that far south, and the peaks are V 20.1 and 20.5. So few stations could have left an unlinked observation there, and an object that was detected and linked by the MPC would not be in this file at all.
- Not done: the MPC orbit file by position, SkyBoT, JPL identification by position at the sector dates (the lead's other work may hold it), the one-sector orbits beyond 30 days, any search north of declination 0.
