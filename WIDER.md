# WIDER: where the search loses time, objects, accuracy and sky (session V)

**For session R (speed):**
1. Your `search/chain.py` and the once-only known places (your SPEED.md) already do what I would have asked for first. Still missing, as far as the file says: the queue does not read other branches' claims (2.4 machine-hours went on duplicates).
2. Please test on an asteroid-rich field (S44 1-1: 6,456 fast hits at z 6 or more). The old matching had not finished after about a quarter of an hour there, and every peak that passes the cuts gets a picture, over a hundred on such a field: cap the pictures.
3. A slow-only switch helps sky-widening runs (`search.chain ... slow` or `search.field` with `slow` already does this; old-code step medians are 123 s slow against 456 s fast after loading).

**For the lead:**
1. The largest single group of bright "missed" known objects (23 of 66 sightings, about a third) is catalogue orbits from one season. Flag them, and do not take "no known object at this place" as clearing a peak against them.
2. Ixion was most likely lost to the crowded sky of the galactic bulge, not to a bug.
3. Two unmatched peaks from a test chip outside `FIELDS.csv` (S44 1-3), for you to take or leave: slow z 14.7 at RA 43.387, Dec +26.616, 4.8 px/day; fast z 11.0 at RA 40.078, Dec +16.907, 7.3 px/day (mid-sector, BTJD 2512.32, seen from TESS). Point-like. Compared only with today's MPC orbits, JPL comets and JPL's identification service: nothing fits. Recent lists and unlinked sightings were **not** checked. One sector: peaks only.
4. The ecliptic is usable for the slow range, not yet for the fast one (proposal 5).
5. Known-object matching needs speeds within 0.5 px/day. On S44 1-1 that left six known objects (z 12 to 43) looking unknown; they sit within 2 px. Check any strong unmatched fast peak again with 1.5 px/day (found on a Trojan field; not tested elsewhere).

Final (corrected after a check by a second helper), 18:18 UTC, 24 December 2026. First version 17:03. M = measured here or from the run's records, P = from a paper, E = estimated by a rule, G = guessed.

## Proposals, best first

| # | Proposal | Gain | Cost | Risk | Evidence | Who |
|---|---|---|---|---|---|---|
| 1 | Use session R's field queue (`search/chain.py`) and make it read every branch's claims | Of 39 machine-hours about 9.0 were not in a finished run (failed runs included) and 2.4 went on duplicates (M); not all of it is recoverable | under 1 h (G) | Low. Checks run beside a field ran out of memory: 5 failed runs (M) | `lost_time.md` | lead |
| 2 | Before any ground image, compare a new peak with published element tables and short-arc orbits | About 9 session-hours went on objects others had published (E, maybe off by 2) | 1 h (G) | Low | `lost_time.md` | lead, checker |
| 3 | Flag one-opposition catalogue orbits in the known-object check and recovery figures | Recovery to V 22 read correctly: 73 of 79 fast (92%) and 182 of 213 slow (85%) with sound orbits, against 0 of 5 and 3 of 21 with one-season ones (M; counts are sightings, 65 and 144 distinct sound objects, 4 and 15 one-season ones). A later check on new records was not valid (below) | under 1 h (G) | None for the search | `recovery_by_orbit.json`, `PLAN.md` | lead |
| 4 | Replace `methods/linktool` with the newer `tools/c` copy | Predicted places closer to truth: median 26, 120, 486 arcsec after 1, 3, 7 years against 42, 205, 818 (M, 96 known objects; a second look made after the planned test, not a test of its own) | 10 min (G) | Links from `linkall` may change: run it again | `orbit_errors.md` | methods |
| 5 | Ecliptic strip (Sectors 42 to 44, camera 1): **slow range only** until Trojans are handled | About 1 new object in all, very uncertain (G, factor 3; figured for both ranges, so less for slow alone) | at most 3 machine-hours for 11 chips (G, figured for both ranges) | Fast range **failed** its test (below). Camera 4 failed in earlier runs | test below, `unsearched.md` | survey workers |
| 6 | State depth place by place, and give the bulge its own limit | Honest limits: near Ixion planted copies reach 9.6 where the field median for that speed predicts about 33 (M) | 1 to 2 h (G) | None | details below | lead |
| 7 | A small classifier for peaks of z 6.5 to 7.5 (reversed = false, planted = true, tested on unseen fields) | At most the known objects now under the line: +29 of 390 slow, +4 of 125 fast (M, sound orbits, V to 22.5). Elsewhere 500 to 1000 times fewer false ones for 0.2 mag (P, Fraser 2024, 2407.21142 §3.3); not to be expected here | 1 to 3 h (G); planted peaks must first be saved | Learns planted objects, not real ones | `literature.md`, `misses.json` | methods |
| 8 | Brightness from planted copies beside each object, at its own speed | Error from about 0.4 mag (M, methods test 16) toward 0.15 (G) | 1 to 5 min per object (G) | Colour may dominate | copies ran in under 2 min here (M) | follow-up |
| 9 | ZTF stacks of single nights that hold many exposures | Can give the "one night shows it alone" that several objects lack; V 22.2 at 50% per night (P, Jongma 2026, 2611.16046 §2) | 0.5 to 1 h (G) | Such nights are rare (G) | `literature.md` | follow-up |
| 10 | A wider kernel for comae, first on saved candidates | Might explain S2 1-3 and S11 1-4, which look spread out (G) | 1 to 2 h and a field reload (G) | Star residue may gain as much | untested idea | methods |

**Not worth it:** latitude over 30 deg and the poles (about 0.02 new objects per machine-hour, G), under 1 px/day, over 18 px/day, close backward orbits, a variability search (`unsearched.md`); whitening the noise between pixels (one chip, S/N 0.87 to 1.00 of present, `literature.md`); lowering the list line to 7.0 (19 more known slow objects, but reversed peaks 27 to 93, M, 121 fields); enlarging formal errors of two-sector TESS orbits (tested, below).

## Tests run, each with its line pushed first (`results/wider/PLAN.md`)

| Test | Line | Result |
|---|---|---|
| Bad orbits explain misses, on records pushed after my snapshot | one-season objects listed at under half the rate of the others, at least 10 of them | **no valid test**: one of the 22 records was my own S44 1-3, already seen; without it only 9 one-season objects. (With it 1 of 10 against 34 of 42; all 10 were repeat sightings) |
| Ecliptic, slow range, S44 1-3 and 1-1 | 75% of bright known listed, at most 2 reversed per chip | **passed**: 9 of 9, reversed 0 and 0. The second chip was added after the first gave only 3 objects |
| Ecliptic, fast range, same chips | same | **failed**: 54 of 84 (64%), reversed 4 on S44 1-1 |
| Formal orbit errors against JPL | 55 to 80% of unseen offsets inside the fitted region | **failed**, narrowly: 81% (with the old `methods/linktool`; only 48 independent values, one object fewer would have passed). In that test the formal errors were too large. A second look with `tools/c`, made afterwards: 66.7% |

## Details

### 1. Lost time
`results/wider/lost_time.md`. Three largest: survey machines not running the pipeline (about 9.0 machine-hours, M), follow-up of things already published (about 9 session-hours, E), survey workers silent before their first field (5.6 h, M; how much was idle is unknown). Median gap between finished fields 16.5 min against 13.8 min of computing (M). About 2 session-hours of follow-up per confirmed object (E).

### 2. Lost objects
Survey fields of my snapshot of about 16:51 (121 per range), known objects beyond 4.5 au, on the chip 20 days or more. In these survey fields the cuts lose little: of the misses, 16 of 17 fast and about three quarters of the slow ones have no peak at all over 6.5 matched to the object. Counts are sightings, not distinct objects.

| Why an object with V under 22 was not listed | fast (17 of 100) | slow (49 of 234) |
|---|---|---|
| Orbit from one opposition | 5 | 18 |
| Comet (total magnitude, not a point) | 6 | 0 |
| Peak 6.5 to 7.5, under the list line | 0 | 8 |
| Cut by a filter | 1 | 3 |
| Within 50 px of the chip edge | 1 | 1 |
| Expected S/N under 9 from the field's median depth | 3 | 12 |
| Expected S/N 9 or more, still no peak | 1 | 7 |

In the last row three entries (two from the same chip) are 2013 QQ95, whose orbit rests on 10 observations ending in 2013.

**Ixion** (V 19.4, S39 1-3, the brightest miss). Sum along the JPL track: a source at exactly the predicted place, 6.3 in units of shifted tracks, the highest within 100 px. 16 planted copies of the same brightness and speed, 60 to 270 px away: median 9.6, range 5.3 to 13.6; 0.3 at the same places without them. So the sky there most likely costs the factor (one object, a forced sum; numbers in `printouts.txt`). The field's median depth predicts about 33 for its speed. It lies at RA 270.5, Dec -30.3, in the bulge (`ixion_track.py`, `ixion_planted.py`).

**Which one change brings back most?** No change to the search: the largest groups are bad catalogue orbits and faintness. For the record that is proposal 3. For real objects just under the line, a second sector (already done) or proposal 7.

### 3. Not yet searched
`results/wider/unsearched.md` ranks 13 options by expected new objects per machine-hour. It rests on known orbits and this survey's own recovery, **not** on a published population model (the Centaur model tried gave 4 to 10 times more than are known and was set aside). Good to a factor of 3 at best. Its top row, the ecliptic, was then tested:

| | S44 1-3 fast | slow | S44 1-1 fast | slow |
|---|---|---|---|---|
| Forward / reversed peaks at 7.5 | 3 / 0 | 7 / 0 | 120 / 4 | 10 / 0 |
| Known, V to 22, sound orbit, listed | none there | 3 of 3 | 54 of 84 | 6 of 6 |

S44 1-1 lies in a Jupiter Trojan cloud. Its fast list is mostly Trojans. 32 fast peaks at 7.5 or more match nothing under the matching rule, six of them over z 12. A look made afterwards (`loose_match.py`): those six are catalogued objects within 2 px, rejected only because their speed differs by more than the rule's 0.5 px/day. With a tolerance of 1.5 px/day 20 peaks stay unmatched, all under z 12, not examined. **So on fast, curved tracks the known-object check is too strict**, and peaks it passes as unknown need a looser second look. Of the 30 known ones missed, 5 have a peak over 7.5 that the cuts removed, 3 pass the cuts at under 7.5, 1 is cut and under 7.5, and 21 have no matched peak (why: not examined).

### 4. What others do better
`results/wider/literature.md`: nothing found clearly beats the core method on a 4-core machine. Public code, licences and the numbers from each paper are in its table.

### 5. Accuracy of the objects in hand
- Orbit errors: for two TESS peaks about two years apart, leave the formal errors as they are (`orbit_errors.md`). This says nothing about orbits that use ground places, where `OBJECTS.md` and the review by GPT-6.3 Astra find them too small.
- Update the link tool (proposal 4).
- Brightness: apply the flux correction of methods test 16 to every listed V, then proposal 8.

## Not checked
- The helpers' numbers were not rechecked by a second pass, apart from those marked M from my own scripts.
- Ixion's planted copies and the S44 1-1 hit counts come from run printouts; no log files were kept.
- Loss figures come from commit times. CPU use of idle machines is not in git.
- Ixion is one object. Other bright misses were not loaded.
- Orbit quality was read from today's MPC file.
- The ecliptic test is two chips of one sector. Cameras 2 and 3, and Sectors 42 and 43, were not run by me.
- Proposals 7 to 10 were not tested. The literature helper read papers by section, not end to end; one paper's site refused it.
