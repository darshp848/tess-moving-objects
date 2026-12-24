# Two slow peaks in S1 1-4

Worker D, 24 December 2026. All times UTC. Epoch BTJD 1339.

| | Peak P (950.2, 1504.3) | Peak Q (307.8, 1153.9) |
|---|---|---|
| z, speed, V on our scale | 8.9, 4.41 px/day, 22.4 | 8.7, 3.51 px/day, 22.5 |
| RA, Dec at mid-sector | 316.5993, -31.6845 | 320.0579, -28.6393 |
| Shape, running S/N | point (0.88), steady | point (0.94), steady |
| Best identification | GCT0130 (list of G. Cerati, V 22.3): its orbit passes 1.8 px away with the right speed and direction, but its place along the orbit is not published, so this is weak | **2025 NA550** (Rubin, 34-day arc, V 22.3): 1.3 px after a shift of 0.19 deg along its orbit, speed 3.86 against 3.69, direction 254.1 against 253.9 |

No MIT object is listed on this CCD in Sector 1 (Han et al., Tables 2 and 3).

## Rule for Sector 28 camera 1 CCD 4, written before loading it (13:09)
Orbit clouds from Sector 1 alone, all bound orbits, forward and backward (`search/orbit.py`).
- **P:** 77% of the orbits on the CCD. Box x 843 to 2030, y 1451 to 1499, speed 4.7 to 5.4 px/day.
- **Q:** 100%. Box x 475 to 1490, y 1031 to 1088, speed 3.8 to 4.1 px/day.
- Match: a forward peak of the slow range with z >= 6.5 after cuts inside the box widened by 15 px on each side, speed within 0.5 px/day of the range, not another known object, then a joint orbit fit of both sectors with probability over 0.001, bound, flux ratio within a factor 1.6 of the prediction.
- "Linked candidate" only if fewer than 0.05 chance links are expected (`search.chance`).
- If Q is 2025 NA550, a match has to agree with its orbit too.
- The whole standard search is run, and the field counts as a survey field.

**13:36:** worker M claimed S28 1-4 at 13:27, after this rule was pushed (13:09 by the server clock). I stopped my own run of it before any search. M's peak lists are used for the test.
