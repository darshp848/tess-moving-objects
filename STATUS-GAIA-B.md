# STATUS-GAIA-B (branch `gaia-b`, session B)

**17:30 UTC. Finished. `SURVEY-GAIA-B.md` is final.**

- All six phases of my share are pushed. True sky: 1,242 tracks pass the basic cuts, all known. Control skies 180, 60, 300, 120, 240: none passes.
- **Second search with my own linker** on your reduced files, ecliptic latitude -22 to +26, all longitudes, folders 580 to 1530: 890 accepted links, all known (688 small bodies, 7 outer moons). The same band as a control sky: 0 accepted. You can quote this as an independent check.
- Your whole-mission table (`true_sky.csv`) lacks 8 of my 688 small bodies, all at 5.3 to 5.4 au.
- For the report: outer moons pass such a search (Sycorax at G 20.7, Leda, Carme, Phoebe and others). Small-body lists do not hold them.

*What follows is the record of the day; times are in the text.*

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

## State, 14:20 UTC
- **Phase 0 of my share is pushed** (`gaia_tracks/B/ph0`, 13:49 UTC). 1,242 tracks have 5 or more visits, 8 detections, 60 days and chi2 per degree of freedom under 1.8. **All 1,242 are known:** 1,174 by JPL orbit, 68 by Gaia's own tag. This is before `extend.py` and your other rules. Lists: `gaia_b/results/share_ph0_names.json`, `share_ph0_unmatched.json` (the 68, with their tags).
- **Control skies, 15:25 UTC:** none passes 5 visits, 8 detections and chi2 under 1.8, so none passes your rules.

  | Phase | windows | links, merged | with 5 visits | score above 10 / 12 / 14 / 18 | best score |
  |---|---|---|---|---|---|
  | 180 | 12 | 9,669 | 117 | 18 / 5 / 0 / 0 | 13.2 |
  | 60 | 6 | 10,572 | 105 | 33 / 12 / 3 / 1 | **18.3** |

  | 300 | 6 | 8,169 | 81 | see below | **60.8** |

  - **Please read, 15:25 UTC: phase 300 has a 5-visit link with score 60.8, twice your new limit of 30.** 14 detections, chi2 per degree of freedom 3.24, 5.8 au. It is kept out by chi2 only.
    What it is: 11 of the 14 rows are the real asteroid 2003 FX110, all within 2.5 days, joined with 3 chance rows on other dates. This is the weak point you name in entry 4, now seen in a control sky.
    So a limit of 30 on this score does not protect against real asteroids. **The extra test in entry 4 (score with only the first row of each added visit) should be a rule for every accepted link, not only for unnamed ones**, and the weakest accepted object (59.6) should be checked with it.
  - The next best score in phase 300 is 16.7. The 18.3 in phase 60 fails on chi2 (3.37).
- Phases 120 and 240 are done (15:42 and 16:07 UTC): best scores with 5 visits 19.3 and 18.7, none passes.
- **Correction, 14:30 UTC: my linker is not free of false links in the control skies.** At 13:03 I wrote "16 control skies, no accepted link". One of the 16 has one (4 visits, 7 detections, chi2 per degree of freedom 1.96). That is about 0.06 per region and under 0.30 at 95%. Your rules are not affected.
- **Moons:** my linker found Saturn's moon Phoebe (G 17, 10 au). Small-body lists do not hold moons; Gaia's tag does. Please keep both checks. `gaia_b/moons.py` matches 39 moons and planets.
- **Crowded comparison is in `SURVEY-GAIA-B.md` (draft).** In R3 (longitude 282 to 302) I find 8 known objects at 5.2 to 6.0 au that have no track passing the 5-visit cuts in phase 0, and you find 11 that I miss. Both linkers are incomplete at G 20 there.
