# Rules for the chip-gap pilot (session X, branch `chip-gap`)

Written 24 December 2026, 15:20 UTC, before any search of real or shuffled data on this branch. Pushed by itself. Nothing below is changed after the real search; a change before it is a dated entry at the end.

**Fields:** Sectors 22 and 23, camera 1, boundary between chips 3 and 4 (ecliptic latitude 11.7 deg). Gap 118 px. Objects move from chip 4 to chip 3, straight across it.

**Search:** the strips of both chips next to the gap are cleaned as in the survey and joined on one pixel grid with the WCS of both. Columns cleaned: 512 per chip, so that whole tracks fit. Searched: tracks whose middle lies within 250 px of the gap on either side or inside the gap. Speeds 6 to 18 px/day, same grid of bound forward orbits, refinement, noise scale and local S/N as `search/` (unchanged). Two differences in the cleaning, fixed now: catalogued asteroids are masked to V 21.5 instead of 19, and with wider radii (table `RAD` in `gap/clean.py`), because `fable-review` showed that their light makes false forward peaks.

**Pass line for a crossing track** (all needed):
1. joined S/N z >= 8.0 after the local scaling;
2. S/N >= 3.0 on each chip by itself, same unit;
3. the survey's cuts (chi-square, S/N without the strongest segment at least 0.65 of the whole, at most one negative segment), but at least 3 filled time segments of 8 instead of 4, because the gap empties up to 5;
4. fewer than 0.1 false ones expected at that line in both sectors together.

**False alarms:** at least 10 block-shuffled copies per sector (8 blocks of time in a new order, no block in place, no neighbours kept, order inside each block kept), searched **forward**, plus the reversed search of the real order. Expected number = the larger of (a) the mean count per copy at the line, (b) an exponential fit to the shuffled counts from z 6.5 up, read at the line. If this is 0.1 or more at z 8.0, the line moves up in steps of 0.25 until it is below 0.1. That is decided from shuffled data only, and pushed before the real search.

**Injections:** 400 crossing tracks per sector (two sets of 200), V 19.5 to 22.5, planted in the images of both chips before star subtraction. Crossing = at least 10% of the time on each chip. Found = a peak that passes the line within 3 px and 0.35 px/day. The same images are also searched one chip at a time with the survey's own rule (z >= 7.5, its cuts, middle of the track on that chip). The gain is the share of crossing tracks found only by the joined search.

**Is it worth it?** The method is called useful if the joined search finds at least 10 percentage points more of the crossing tracks with V 20 to 21.5 than the survey's rule does, or its 50% limit is at least 0.15 mag deeper.

**Known answers:** every catalogued object at 6 to 18 px/day that crosses the boundary and whose expected S/N is 10 or more must come back in the real search. Since there may be none, the join itself is tested on catalogued asteroids that cross the gap, in images cleaned without the asteroid mask: S/N along the JPL or MPC path on each chip, and the offset of the light from that path on each chip (median within 0.5 px).

**Real search:** once per sector, after the numbers above are pushed. What passes: known-object check, picture, raw stack, then a second sector. A track in one sector stays a "track", whatever its S/N. Peaks from z 7 to the line are listed and not followed.

## Entry of 16:03 UTC, 24 December 2026: other boundaries (before any real search, also of the pilot)
Written while the shuffled copies run. No real forward search of a joined field has been made so far.
- **Which:** camera 1, chips 3 and 4, ecliptic latitude 11.7 deg, all with later sectors on the same sky. Order: S8 and S33 because each holds a catalogued object that crosses the gap (below), then S3, S2, S21, S9, S10 (fewest stars). As many as time allows, in this order.
- **Same code, same pass line** as the pilot. If shuffled copies move the pilot's line up, the higher line holds here too.
- **False alarms:** 5 shuffled copies and the reversed search per boundary. The table gives the expected number for each boundary and for all together (mean count and exponential fit of the pooled shuffled peaks). If the sum over the added boundaries is 0.1 or more at the line, the line for them moves up in steps of 0.25 until it is below. Decided from shuffled data, pushed before their real search.
- **Known answers, named now:** comet C/2006 S3 (LONEOS) in S8 (V 20.9 by the catalogue, 12.9 px/day, 46% and 18% of the time on the two chips) and Centaur (281371) 2008 FC76 in S33 (V 20.3, 11.0 px/day, 25% and 36%). Both must come back at their catalogue place (3 px, 0.35 px/day). In the pilot no catalogued object brighter than V 22 crosses at 6 to 18 px/day (checked with `gap/crossers.py`, which lists objects to V 21.8 with at least 10% of the time on each chip), so the pilot has only the asteroid test of the join.
- **No injections** in the added boundaries; the pilot's completeness is not measured there.

## Entry of 16:31 UTC, 24 December 2026: line for the pilot, before its real search
10 shuffled copies per sector: 43 crossing peaks with z 6.5 or more in 20 copies, the strongest 7.54, none at 7.75 or more. Expected false tracks at z 8.0 in both sectors together: 0 by count, 0.019 by the exponential fit. **The line stays at z 8.0, 3.0 on each chip.** No false peak in 10 copies of the pilot alone only says fewer than 0.3 (95%); the 0.019 rests on the fit.
Injections (800): V 20 to 21.5 found 84.9% joined, 25.9% by the survey's rule.

## Entry of 16:36 UTC, 24 December 2026: two more boundaries
The pilot's real search is done (nothing at the line). There is time for S4 and S17, chips 3 and 4, after the seven named above, same rules. Their images are not loaded yet. The false-alarm sum then covers nine added boundaries.

## Entry of 17:01 UTC, 24 December 2026: known objects are cut out of the shuffled copies of S8 and S33
Before any real search of the added boundaries. The first five copies of S8 hold a crossing peak of z 8.83 at (869, 1412). It lies on the path of the comet C/2006 S3 (S/N 95 along its catalogued path): shuffling puts pieces of one bright moving object together again. That is not a false alarm the real order can make. So the two objects named above as known answers are set to zero within 10 px of their path in the shuffled copies (not in the real data), and the five copies of S8 and S33 are made again with the same block orders. The first results are kept in `results/chip-gap/before_mask/`. Other peaks of these copies stay: 7.98 in S8 and 7.77 in S33 are not on those paths and count as false.

## Entry of 17:36 UTC, 24 December 2026: line for the nine added boundaries, before their real search
45 shuffled copies (5 each of S8, S33, S3, S2, S21, S9, S10, S4, S17): 73 crossing peaks with z 6.5 or more, the strongest 7.98. Expected false tracks in all nine together: at 8.0, 0 by count and 0.122 by the pooled exponential fit; at 8.25, 0 and 0.055. By the rule above **the line for the added boundaries is z 8.25**, 3.0 on each chip. The pilot's line (8.0) and result do not change. Numbers: `results/chip-gap/false_added.json`.

## Entry of 17:43 UTC, 24 December 2026: second group of added boundaries
The nine are done: both named known objects came back, nothing else passed. Written before any image of the next ones is loaded: S1, S18, S5, S20, S7, chips 3 and 4, in this order, as far as time allows (last real search to start by 18:40 UTC). Same rules; the starting line for this group is 8.25, and moves up in steps of 0.25 if the shuffled copies of the group expect 0.1 or more at it. `gap/crossers.py` lists no catalogued crossing object brighter than V 21.8 in them. S35 and S36 do hold one each and are not run, because they take three times as long to load.

## Entry of 18:30 UTC, 24 December 2026: line for the second group, before its real search
25 shuffled copies (5 each of S1, S18, S5, S20, S7): 48 crossing peaks with z 6.5 or more, the strongest 8.32 (S7). Expected at 8.25: 0.2 by count, 0.028 by the fit; at 8.5: 0 and 0.012. The rule takes the larger number, so **the line for this group is z 8.5**. Numbers: `results/chip-gap/false_added2.json`.
