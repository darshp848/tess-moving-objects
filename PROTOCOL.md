# PROTOCOL

Version 1, 24 December 2026, 08:45 UTC. Written before any survey field was loaded. Gate fields (S19 1-1, 1-2, 1-4, S23 1-2) were used to build and tune, and count as tuned. Changes are added at the end with date and reason; affected fields are run again.

## What one field run does (`python -m search.field SECTOR CAM CCD PART`)
1. Stream every calibrated frame (`ffic`), drop frames with a quality flag other than stray light, take off a smooth background (32-px cells), average into 1 h bins.
2. Star subtraction in blocks of 128 x 128 px: each pixel's light curve is fitted with splines of 1 day and the 32 strongest principal components of the block, weighted by the noise of each bin. Bins that a component has locked on to (leverage over 0.5) are dropped. Residuals are clipped at 5 sigma. Pixels with residuals that stay correlated in time get less weight.
3. Known asteroids with V < 19 moving faster than 20 px/day are cut out.
4. Matched filter with the TESS PRF, with a variance map.
5. Search: tiles of 256 px, all bound orbits (transverse speed up to 1.26 times the circular speed) moving eastward around the Sun, 5.5 to 30 au from TESS, with mean rate 6 to 18 px/day. Paths are two-body orbits seen from TESS's own position. Speed step 0.14 px/day; distance steps so that the curve is right to 0.8 px. Two-level sum in integers.
6. The 100 highest local peaks per tile are refined with interpolated sums over position, velocity and distance. Radial speed is taken as zero.
7. S/N `z` = weighted sum over its standard deviation, divided by the measured spread of random tracks in the same tile.
8. The same search with every offset reversed in sign (x and y), same cuts, same threshold.

## Cuts (fixed)
With 8 equal time segments, using those that hold over 3% of the weight:
- at least 4 segments used, and at most one of them negative;
- chi-square of the segments about a constant source at most 3.5 per degree of freedom plus 4 (looser for bright sources);
- S/N without the best segment at least 0.65 of the full S/N.
Two peaks that share a path within 6 px at two or more of nine times count once.

## Thresholds (fixed)
- **Candidate list: z >= 7.5 after cuts.** Peaks from 6.5 to 7.5 are saved in the JSON for linking between sectors only.
- A field with more than 10 reversed peaks at z >= 7.5 is called noisy and its candidates are not used.
- Why 7.5: in S19 1-1 the counts after cuts were, forward and reversed, 22 and 15 at 6.75, 6 and 4 at 7.0, 3 and 1 at 7.5, 2 and 0 at 8. One of the three forward peaks at 7.5 is the known Centaur 2007 RG283.

## Completeness
- Full blind test: 400 injections into the binned images before star subtraction, random orbits off the grid, sub-pixel positions, MAST PRF at the true pixel phase, smeared over each bin. Counted as found if the blind search returns a peak within 3 px and 0.35 px/day at z >= 7.5 after cuts.
- Every survey field: 700 injections at V = 20.5 in the images, cleaned in two strips, S/N measured along the true track (`depth.py`). This scales the full blind test to the field.
- V - Tmag = 0.65. T = 20.44 gives 1 e/s.

## What happens to a candidate (z >= 7.5)
1. Known objects: `search/known.py` (all of today's MPC orbits and JPL comets), then worker D's tool with objects announced since November 2026.
2. Picture: point source, steady growth of S/N, odd and even bins, no bright-star or detector-row pattern.
3. Independent stack (worker E) on the same track, from the raw images.
4. Orbit from the track. Other TESS sectors where the object would be on a CCD; ground archives.
5. Fable review.
A peak in one sector stays "a peak". It becomes a "linked candidate" only with a second sector or ground images. Chance: the expected number of false peaks per field at z >= 7.5 is taken from the reversed searches of the whole survey.

## Field order
`FIELDS.csv`: camera 1 only, 20 ecliptic-pointed sectors of 1 to 26, 76 CCD-sectors (80 less the four gate fields). First the CCDs near ecliptic latitude 12 deg, then those near 24 deg, sparse star fields first. No bonus for the Milky Way or the north, because the literature check found no shortage of known Centaurs there.
**Extra fields** when a part is finished: the same CCDs of the southern pass two years later, Sectors 27 to 39, camera 1, CCD 3 and 4 then 1 and 2, sector order. Worker pairs take them as B: odd sectors, C: even sectors.
