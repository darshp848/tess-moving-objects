# PROTOCOL

Version 2, 24 December 2026, 09:20 UTC (version 1: 08:45; the changes follow the G4 review and are listed at the end). Written before any survey field was loaded. Gate fields (S19 1-1, 1-2, 1-4, S23 1-2) were used to build and tune, and count as tuned. Changes are added at the end with date and reason; affected fields are run again.

## What one field run does (`python -m search.field SECTOR CAM CCD PART`)
1. Stream every calibrated frame (`ffic`), drop frames with a quality flag other than stray light, take off a smooth background (32-px cells), average into 1 h bins.
2. Star subtraction in blocks of 128 x 128 px: each pixel's light curve is fitted with splines of 2 days and the 32 strongest principal components of the block, weighted by the noise of each bin. Bins that a component has locked on to (leverage over 0.5) are dropped. Residuals are clipped at 5 sigma. Pixels with residuals that stay correlated in time get less weight.
3. Known asteroids with V < 19 moving faster than 20 px/day are cut out.
4. Matched filter with the TESS PRF, with a variance map.
5. Search: tiles of 256 px. Paths are two-body orbits seen from TESS's own position, 4.5 to 32 au from TESS, mean rate 5.6 to 18.4 px/day (completeness is stated for 6 to 18). Orbits move **forward (eastward) around the Sun**, with a transverse speed up to 1.26 times the circular speed. Backward orbits are not in the grid: beyond about 13 au they are mostly caught by a forward path of a different distance, nearer than that they move faster than 18 px/day and are not searched. Speed step 0.14 px/day; distance steps so that the curve is right to 0.8 px. Two-level sum in integers.
6. Every local peak of the grid stage with S/N 6.0 or more (at most 250 per tile, strongest first) is refined with interpolated sums over mean position, mean velocity and distance. Radial speed is taken as zero. The refinement stays on bound orbits and inside the speed range.
7. S/N `z` = weighted sum over its standard deviation, divided by the measured spread of random tracks in the same tile **at the same speed** (four speed groups, straight-line fit).
8. The same search with every offset reversed in sign (x and y), same cuts, same threshold.

## Cuts (fixed)
With 8 equal time segments:
- at least 4 segments hold over 3% of the weight each, and at most one of those is negative;
- chi-square of all segments about a constant source at most 3.5 per degree of freedom plus 4 (ten times that above z 25, where small errors of the model count more than noise);
- S/N without the segment that adds most at least 0.65 of the full S/N.
**Local S/N:** for every peak with z >= 6.3 that passes, the stacked surroundings (25 x 25 px along the same path, centre left out) are measured. Where they are rougher than the tile's random tracks by more than 15%, z is divided by the excess. All thresholds refer to this z.
Tracks that refinement moved out of the speed range or to an unbound path are dropped and counted (`nout`). Duplicates are removed after the cuts: two peaks that share a path within 6 px at two or more of nine times count once, and a peak that passes the cuts is never removed by one that fails them.

## Thresholds
Gate counts with the final cuts, z >= 6.5 / 7 / 7.25 / 7.5: S19 1-2 forward 54 / 6 / 3 / 3 and reversed 33 / 8 / 3 / 0 (the three forward ones are Bienor, 2006 UX184 and one unexplained peak); S23 1-2 forward 62 / 11 / 7 / 2 and reversed 67 / 8 / 2 / 0.
- **Follow-up list: z >= 7.5 after cuts.** Most entries near 7.5 are expected to be false. Every one gets a known-object check and a picture.
- **Weight as a single-sector peak:** given by the pooled reversed counts of the whole survey at the same z. A forward peak is called "strong" only if the pooled reversed searches have fewer than 0.1 peaks per survey expected at its z (fit of an exponential to the pooled reversed counts from 6.5 up).
- **Linking list: z >= 6.5 after cuts.** Pairs from two sectors are linked with worker C's tool and its four fixed conditions (fit probability over 0.001, e < 1, 5 to 150 au). Chance rate: the same number of pairs made from reversed peaks, with both velocities turned round, and forward peaks shifted by 100 px. A link counts only if fewer than 0.1 such chance links are expected.
- A field with more than 10 reversed peaks at z >= 7.5 is flagged `noisy` and its candidates are not used.
- The reversed search is a fair null for noise and star residuals. It is not one for real moving objects: faint asteroids move the forward way and add only to the forward count. The known-object check has to carry that part.

## Completeness
- Full blind test: 400 injections into the binned images before star subtraction, random bound orbits off the grid, 6 to 18 px/day, sub-pixel positions, MAST PRF at the true pixel phase, smeared over each bin. Counted as found if the final list (after cuts and removal of duplicates) holds a peak within 3 px and 0.35 px/day at z >= 7.5. All injections on the CCD at mid-sector count; the figure for tracks that stay on the CCD at least 70% of the time is given separately.
- Every survey field: 700 injections at V = 20.5 in the images, cleaned in two strips, S/N measured along the true track (`depth.py`). This scales the full blind test to the field.
- Reported by speed (6 to 10, 10 to 14, 14 to 18 px/day), because slow objects lose more to the star subtraction.
- It covers objects that are on the CCD at mid-sector. Objects that enter later or leave earlier are neither searched nor counted.
- It is for forward orbits. A small extra set of backward orbits is measured separately in one gate field.
- Injections share the PRF model, the orbit limits and the WCS with the search. Known objects are the only outside check; every field lists the known ones and whether they were found.
- V - Tmag = 0.65. T = 20.44 gives 1 e/s.

## What happens to a candidate (z >= 7.5)
1. Known objects: `search/known.py` (all of today's MPC orbits and JPL comets), then worker D's tool with objects announced since November 2026.
2. Picture: point source, steady growth of S/N, odd and even bins, no bright-star or detector-row pattern.
3. Independent stack (worker E) on the same track, from the raw images.
4. Orbit from the track. Other TESS sectors where the object would be on a CCD; ground archives.
5. Fable review.
A peak in one sector stays "a peak". It becomes a "linked candidate" only with a second sector or ground images. Chance: the expected number of false peaks per field at z >= 7.5 is taken from the reversed searches of the whole survey.

## Field order
`FIELDS.csv`, 128 CCD-sectors of camera 1, in four groups: (1) ecliptic latitude about 12 deg, Sectors 1 to 23; (2) the same southern CCDs two years later, Sectors 27 to 39, because a peak in one sector stays a peak without a second epoch; (3) latitude about 24 deg, Sectors 1 to 23; (4) latitude 24 deg, two years later. Inside a group: sparse star fields first. No bonus for the Milky Way or the north. The coordinates given for Sectors 27 to 39 are those of the sector 26 earlier and are only close.
- Part A: one machine. Parts B and C: two machines each, from both ends **of each group**: B and C go first to last, D and E last to first inside the group, and move to the next group only when the group is finished.
- A pair that has finished its part takes part A from the last field to the first.
- No fields outside this list.

## Second-epoch runs for the two gate-field peaks (written 09:45 UTC, before loading them)
Peak 1 = S19 1-1 (1840, 1507). Peak 2 = S19 1-2 (848, 803). Predictions from their orbit samples:
- Peak 2: Sector 73 1-4 (74% of the allowed orbits) and Sector 59 1-1 (58%), expected S/N about 7 to 8.
- Peak 1: Sector 48 1-3 (85 to 90%), expected S/N about 4.5. A miss there says nothing.
- Peak 3 = S23 1-2 (729, 253), slow. Written 10:30 UTC before loading: **S50 1-2**, 91% of allowed orbits, box x 1097 to 2021, y 138 to 227 (95%), 979 x 42 px along a narrow band, speed 3.6 to 4.2 px/day, expected z about 10.
- Peak 4 = S19 1-4 (72, 1900), slow. Written 10:30 UTC before loading: **S59 1-4**, 92%, box x 106 to 1615, y 1546 to 1614, 1817 x 61 px, speed 3.6 to 4.2 px/day, expected z about 9.5. Then S73 1-3 (77%), x 110 to 2021, y 1520 to 1675.
- For peaks 3 and 4 the slow search is used. Match: a forward peak with z >= 6.5 after cuts inside the box widened by 15 px on each side and with a speed within 0.5 px/day of the range given. Then the joint orbit fit decides.
Rule: the standard search runs on the whole CCD. All forward peaks with z >= 6.5 after cuts that lie in the region holding the central 99% of allowed orbits (position, and speed within 0.5 px/day of an allowed orbit there) go to a joint orbit fit of both sectors. The chance rate is measured with the reversed peaks of the same CCD and with forward peaks moved by 100 to 400 px. The result is a "linked candidate" only if the joint fit is acceptable (probability over 0.001, bound, flux ratio within a factor 1.6 of the prediction) and fewer than 0.05 chance links are expected.

## Slow range, 1 to 6 px/day
The same code with 3 h bins, splines of 9 days, 16 components, 20 to 160 au (`mode slow`). It has its own reversed counts and its own list. It is a second pass after the fast range and does not hold it up. Threshold 7.5, from its own gate counts: no reversed peak at 7.5 or more after cuts in S23 1-2, S19 1-1, S19 1-4 and S50 1-2.
Injections (S23 1-2, 400): the search saw 90 to 98% of objects brighter than V 21.5, but the segment test of the fast range rejected about a quarter of them. Below 2.7 px/day the depth is worse (50% near V 21.5) than at 2.7 to 6 px/day (V 22.1).

## Changes from version 1
- Noise scale by speed, refinement at constant mean velocity, every grid peak over 6.0 refined, search edges widened to 5.6 and 18.4 px/day and 4.5 au: all from the G4 review, before any survey field.
- Bins with wide tails in a block (more than 1% of filtered pixels beyond 4 sigma, and more than 3 times the usual share of that block) are dropped there: scattered light at orbit ends put single bins of S/N 9 into tracks.
- Cuts before removal of duplicates; tracks outside the range dropped; completeness from the final list (second outside review).
- Local S/N and a stricter segment test (10:00 UTC): in S23 1-2 reversed peaks over 7.5 gathered around one bright area (15 before, 0 after; forward 8 before, 2 after). Applied the same way to forward, reversed and injected peaks.
- Refinement kept on bound orbits (10:15 UTC): before, about half of the slow-range peaks, TESS TNO-5 among them, were walked to an unbound path and then dropped. In the slow range the weight for correlated residuals uses medians; before, Makemake suppressed itself.
- Wording on backward orbits corrected (found by the checker).
- Splines 1 to 2 days: injections of V 20.5 (S/N at 6 to 10, 10 to 14, 14 to 18 px/day): S19 1-2 25.1, 32.7, 36.3 became 27.0, 32.5, 34.9; S23 1-2 25.1, 34.1, 37.8 became 32.5, 39.7, 41.4.
- Sky positions: the SIP reference pixel was not moved with the trimmed columns (up to 4 px near the edges). Found by workers C and E.
- **10:50 UTC, slow range only:** the chi-square of the segments allows each segment a 30% model error (`cuts.good`, mode slow). Recovery of V 20.5 to 21 rises from 68% to 92%, 21 to 21.5 from 81% to 88%, fainter unchanged; the number of passing peaks at 7.5 is unchanged, forward and reversed, in the four slow fields run so far (S23 1-2, S19 1-1, S19 1-4, S50 1-2). Fields already run need no new search: apply the new test to the peaks in their JSON files (all with z >= 6.5 are there, with segments). Peaks that pass only now have no local scaling and are marked so.
