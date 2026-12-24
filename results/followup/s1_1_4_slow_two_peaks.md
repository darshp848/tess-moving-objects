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

**13:32:** worker M claimed S28 1-4 at 13:27, after this rule was pushed (13:09 by the server clock). I stopped my own run of it before any search. M's peak lists are used for the test.

## Sector 28 camera 1 CCD 4: result (13:54)
Lists from worker M (`origin/survey-m`, `results/part-b/s0028_1_4_slow.json`). Slow range: 5 forward peaks with z >= 6.5 after cuts, no reversed one.

**Peak P: match, and it is GCT0130.** The only peak in P's box is (949.6, 1470.5), z 6.7, 4.42 px/day (Sector 1: 4.41).
- The orbit published for GCT0130 (G. Cerati's list; a 39.203, e 0.2718, i 14.086 deg) has no place along the orbit. I fixed that one number with the Sector 1 peak. The orbit then passes 1.8 px from the Sector 1 peak and predicts Sector 28, two years and about 5 deg later, at (949.0, 1472.5). Measured: (949.6, 1470.5), **2.1 px away**. Predicted V 22.3, speed 4.4 px/day. r 30.8 au in 2018, 31.3 au in 2020.
- The box was 1187 x 48 px. A chance peak within 2.1 px of a place written by another person's orbit is very unlikely.
- The orbit is a two-body path (`code_d/orbit_two_places.py`), good to some arcsec over two years.
- So P is an object **already reported by someone else**, without a designation that we know of. Not our find. It was found blind in both sectors.

**Peak Q: no match.** Nothing with z >= 6.5 in Q's box, although it held 100% of the orbits. 2025 NA550, shifted to fit Q, would be near (608, 1027). Known 2013 MA12 fell from z 8.5 in Sector 1 to 7.2 in Sector 28, so Q would be expected near 7 and could be missed. The identification with 2025 NA550 stays probable, not tested.
