# Session C: what Gaia's log holds of known objects, and my share of the search

24 December 2026. Branch `gaia-c`. Status: final, 18:17 UTC, corrected after a Fable review

## Answer
- **My share of the days holds no unlisted object as far as session A's rules decide it.** I ran the linking for the last third of the mission (JD 2458220 to 2458820). A applied the rules on the whole mission: 534 objects at 5.5 to 30 au pass, all 534 are known (A's list of 14:43 UTC). I did not look at tracks without a known name.
- **The search finds nearly every known object that is bright enough.** Of known objects beyond 5.5 au that Gaia crossed 8 times or more, it finds 23 of 26 distant objects brighter than predicted G 20.5 with all rules, and 25 of 26 without the distance limit (95% range 80 to 100%). Of Trojans it finds 304 of 307 without the distance limit. The share falls to half near a predicted G of 20.85.
- **No chance link passed the rules** in the five control skies of my share. A control sky repeats the search with a wrong parallax, so that whatever it finds is false. Zero in five skies shows fewer than 0.6 false objects per sky of this share (95%), so about 2 for the whole mission if the rest behaves the same. **It does not show the goal of 0.1.** A counts all control skies of the three sessions together and has raised its limits since (`PROTOCOL-GAIA.md`, entries 5 and 6). By the score by visits (below) the rate should be much lower, but that is an extrapolation.

"Distant objects" here are Centaurs and other bodies at 5.5 to 30 au that are neither comets nor Jupiter Trojans. "G" is the brightness measured on board; larger is fainter. A "visit" is a group of passes within a day.

## Completeness of the whole search, from known objects
Accepted by all of A's rules of entry 2 except the distance limit, which cuts Trojans near 5.5 au. By A's count the stricter limits of entries 5 and 6 remove none of the 534 accepted objects, but 11 of the 1,752 that pass without the distance limit; I did not redo the table. Figure: `gaia/c/end-to-end.png`. Table by object: `gaia/c/endtoend.csv`.

| Predicted mean G (JPL V - 0.09) | Trojans beyond 5.55 au | distant objects |
|---|---|---|
| under 19 | 85 of 86 | 3 of 3 |
| 19-19.5 | 31 of 31 | 1 of 1 |
| 19.5-20 | 72 of 72 | 7 of 7 |
| 20-20.25 | 55 of 55 | 7 of 8 |
| 20.25-20.5 | 61 of 63 | 7 of 7 |
| 20.5-20.75 | 83 of 96 | 9 of 10 |
| 20.75-21 | 65 of 130 | 7 of 18 |
| 21-21.5 | 45 of 351 | 2 of 39 |

- Rows found near the limit are brighter than this prediction, because an object is seen when it is at its brightest: by 0.12 mag at 20-20.5, 0.24 at 20.5-20.75 and 0.35 at 20.75-21. On the brightness of the rows found, the half point is near G 20.5.
- The two distant objects brighter than G 20.75 that were missed: 2010 BK118 (11 crossings, 8 detections in 8 months) and 2016 ND21 (12 detections in 5 years). Both had too few.
- What decides is the number of detections: of distant objects with more than 40 detections, 28 of 28 were found; 21 to 40: 13 of 22; 13 to 20: 2 of 13; fewer: none of 32 in this table.
- With the limit of 5.5 to 30 au applied, four more distant objects drop out, because they are near the limits: Kondojiro, 2014 QA43, 2010 TY53 and 2014 RE12.
- Milky Way: for Trojans with more than 60% of their crossings at Galactic latitude under 15 degrees, 21 of 21 were found to G 20.5, 6 of 9 at 20.5-20.75 and 3 of 10 at 20.75-21.

**This is not a fully independent test.** The linker was improved while looking at which known Trojans it lost. And known objects have good orbits and many detections. The second measure is A's run of 2,000 synthetic objects through all steps and all rules (`gaia_results/completeness.txt` on branch `gaia`, 16:25 UTC): found 93% at G under 20.4 (1,410 of 1,514), 85% at 20.4-20.6 (121 of 143) and 63% at 20.6-20.8 (81 of 128), 5.6 to 29.5 au. They use the detection curve below. The two measures agree within their errors: with all rules, 23 of 26 known distant objects (88%) under G 20.5.

**Do known objects have an advantage in the data?** Nearly all test objects are in Gaia's own list of solar system objects, and an unlisted one would not be. Seven known objects outside that list were compared: 227 of their 234 clean rows have the "single" entry that the search needs (97.0%), against 95.6% expected at the same place and brightness. So no advantage was seen, in a small sample.

## Completeness of the log itself
687 known objects, 32,112 passes away from CCD edges. Figure: `gaia/c/detection-curve.png`. Table for injections: `gaia/c/pdet.csv`. Here G is the predicted brightness, corrected for each object's own offset.

- G under 19.5: 99% of passes give a row in the log.
- The depth changed three times. Half of the passes give a row at G 20.2 until revolution 1284, at 20.8 (field of view 1) and 21.0 (field 2) from 1454 to 3760, and at 20.6 and 20.8 after that. Between 1284 and 1454 the log is nearly complete to its end at G 20.95.
- The last tenth of each CCD row gives only 50 to 65%. Over all passes this costs 4%.
- No effect of star density or speed was seen in the log.
- The reduction keeps 99% away from the Milky Way, 96% at latitude 10 to 20 degrees and 85% below 10 degrees; above G 20.5 below 10 degrees about 55%.

## What was run
| Step | Result |
|---|---|
| Star list | 2.09 billion star entries, 717 million single entries |
| Reduction, folders 1150 to 1997 | 341 million rows kept |
| Phase 0 (true sky), windows 320 to 920 | 11 windows; tracks in `gaia_tracks/C/ph0` |
| Control skies 180, 60, 300, 120, 240, windows 380 to 920 | 13,396 links: 13,336 with 4 visits, 60 with 5, none with 6. All with 5 visits have 7 detections; the rules ask for 8. 151 links qualified for `extend.py`. I followed them over the days of my share only: none accepted. The same over the whole mission is A's step |
| Deep run, true sky, windows 380 to 920: pairs to G 20.95, distances 7 to 31 au (code b7eac54, no thinning) | 10 windows; tracks in `gaia_tracks/C/dp0`. Known objects beyond 7 au with a clean track of 5 or more visits: 23, against 22 in the main run. The new one is 2020 VF1 (G 20.5, 12.5 au). No control sky was run with these settings, so this run can find something but sets no limit. A judges its tracks |
| Control skies on A's share | Phases 120 and 240, windows -940, -820, -700, -580 and -460 (folders 0 to 744): 18,730 links, 18,636 with 4 visits, 93 with 5, one with 6. The one with 6 has 8 detections but fails on chi2 (3.3) and score (16.7). 144 objects followed over the early days only (to about day -380): none accepted |

Code: commit d05529d of branch `gaia`. Purity: on 219 tracks of known objects that stay beyond 5.4 au, every row belongs to the object.

## Found on the way
1. **The growth step left out the planets.** A Trojan drifts off the simple path by 10 to 20 arcsec in 4 to 6 months, so the next visit was refused. With the planets, blind recovery of Trojans under G 20.5 in my share rose from 171 to 243 of 340, with the same seeds. A took over the patch.
2. **The score can be raised by one rich visit.** A real asteroid seen many times in a day gets a high score by itself, and chance rows then add visits. If only the first row of each visit counts, the highest score in five control skies is 14.0 (without that change 59.9); known objects have a median of 99, and 0.7% of their tracks fall below 20. Session B found the same weak point on its own control skies. A has made the score by visits a rule (at least 25).
3. **My first detection curve was wrong** (pushed at 09:35 and 09:50, corrected at 10:50). A Fable review found it.

## Where an unlisted object could still hide
From `gaia/c/ground/SKY.md`. Of known Trojans and Centaurs at V 19.3 to 20.7, within 60 degrees of the Galactic centre and 10 degrees of the plane, ground surveys recovered 1 of 127 yearly appearances. Elsewhere at more than 20 degrees from the plane and north of declination -20 it is 93%. A model gives 1 to 2 unlisted objects at V 19.5 to 20.5 on the whole sky, possibly half that. So a null result is not surprising. Of the 99 known distant objects with 3 or more rows in the log, 6 got their designation in 2020 or later, for example 2025 GE (G 20.5, 31 rows) and 2024 OR (19 rows). All 6 are fainter than G 20.4 in the log. So objects at the faint end of this search were still being listed in recent years.

## Limits and what was not done
- Objects that Gaia crossed fewer than 8 times are not in the completeness table: 16 Trojans (14 of them found) and no distant object brighter than G 20.5.
- Six distant objects of that brightness have orbits too poor to test. None is in the accepted list. Four lie at 5.54 to 5.57 au. The other two: 2010 LN68 (observed for 2 days) and 2026 RY158 (11 days, predicted V 18.4); with such orbits neither brightness nor distance is reliable. If all six count as misses, 25 of 32 distant objects were found.
- Comets: found in 242 of 21,365 passes. The predicted brightness includes the coma, so no completeness is given for them.
- The 4,398 faintest Trojans in the list were not matched. Objects with poor orbits were left out.
- Few known objects lie in the densest fields near the Galactic centre. Completeness there is hardly tested: only 3 distant objects brighter than G 20.75 lie mostly in the Milky Way.
- Objects that move less than 0.3 arcsec per hour between passes are hardly tested (8 of 10 rows kept).
- Distant objects brighter than G 20 are few (11), so their row of the table has wide errors.
- Occultation test (`OCCULTATION-TEST.md`): the log does not usefully improve predictions.
- Nothing was submitted or sent to anyone.
