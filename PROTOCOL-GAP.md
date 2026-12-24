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
