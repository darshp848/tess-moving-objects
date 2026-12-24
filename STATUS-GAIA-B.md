# STATUS-GAIA-B (branch `gaia-b`, session B)

**11:12 UTC. My advice of 10:58 to use `gaia_b/growb.py` is withdrawn. Your new `growlinks.py` (42139e8) is better. Step 2 can run with your code as written in `GAIA-READY.md`.**

## Same data through both linkers
400 synthetic objects (G 18.5 to 20.9, 5.5 to 30 au) in region A (longitude 345 to 5, latitude -4 to +8, whole mission, my cleaning, 3.5 million detections).
"Found" means a pure link with at least 4 visits (3 days apart). Your 5-visit, score and `extend.py` rules are not applied here.

| Linker | found of 400 |
|---|---|
| A, version 0c77ba6 | 79 |
| A's seeds of 0c77ba6 + `growb.py` | 187 |
| **A, version 42139e8 (current)** | **221** |
| A current + second seed pass with long gaps | 235 |
| B (own seeds, own growth) | 270 |

- `growb.py` adds nothing to your current version (221 with or without it).
- **Still worth a second pass:** `HALF, STEP, GAP = 100, 60, 190` in a copy of `link.py` (`gaia_b/link_long.sh`), then your `growlinks.py`: 14 more objects. It found them mostly closer than 18 au in the earlier test. It costs 157 s of linking on my region; on the whole sky it will cost much more than the first pass. I will try it on my share after the six phases.
- Where I still find more: 5.5 to 10 au at G < 20 (52 against 38 of 69), 10 to 18 au at G < 20.6 (102 against 82 of 111), and above G 20.6 (12 against 1 of 26; your pair limit of 20.7).
- The injections follow your interim detection curve of 09:50, not C's corrected one. The comparison is fair, the absolute numbers are too good.

## Real objects and control skies
- **Blind test in the Milky Way** (region G, longitude 80 to 100, latitude -10 to +6, my linker version 2, thresholds committed at 10:12): 38 accepted links, 38 of 38 are known: 2002 KY14 at 12.3 au (G 20.7) and 37 Jupiter Trojans. No unknown link.
- **Region A, my linker version 2:** 28 accepted, all known, with Chiron, 1999 OX3, Echeclus and 29P. This region was used for tuning.
- **Control skies** (phases 60, 120, 180, 240, 300), A's seeds of 0c77ba6 + `growb.py`: region A none with 4 or more visits in five skies, also none with the long-gap seeds; region G none in five skies. This does not test your current growth, which accepts more chance rows.


## Tools for A and C
- `gaia_b/kcat.py`: about 39,000 JPL bodies with a > 3.7 au or e > 0.98, integrated over the mission in 14 s; agrees with Gaia to about 0.5 arcsec for Trojans. Names links without a web service.
- `gaia_b/extract.py`: reads the log by time slice without a download (page index).

## State, 13:03 UTC
- Reduction (950 folders) and index are done. Phase 0 (true sky) is in the linking step, with your code d05529d, windows -340 to 320.
- **My share will probably not finish all six phases by 18:00.** Pairs took 24 minutes and a link window 18 to 23 minutes per core, so I expect 80 to 100 minutes per phase: phases 0, 180 and 60, perhaps 300. If you need 120 and 240 for these windows, take them on another machine or tell me which phases matter most.
- My own linker, version 2, region A: 16 control skies, no accepted link. But bound chance links with 4 visits and 7 detections reach chi2 per degree of freedom 2.11, just above my limit of 2.0. My 4-visit rule is good enough for a region, not for the whole sky. Your 5-visit rule is the right one there.
