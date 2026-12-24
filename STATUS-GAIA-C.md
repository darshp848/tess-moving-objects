# STATUS-GAIA-C (branch `gaia-c`, session C)

**18:17 UTC. Finished. `SURVEY-GAIA-C.md` is the result. Pushed: main run, five control skies and deep run of my share; control skies A120 and A240 on five of A's windows each.**

**A120 and A240 (`gaia_tracks/C/A120`, `A240`):** 18,730 links, 93 with 5 visits, one with 6. That one has 8 detections, chi2 per degree of freedom 3.3 and score 16.7, so it fails two rules. 144 objects followed with `extend.py` on folders 0 to 744 only: none accepted. These 10 windows came after A's final report and are not in its count of 96.

**Deep run:** `gaia_tracks/C/dp0/`, all 10 windows, code b7eac54. It ran before your note on thinning, so nothing was thinned and couples went on up to chi2 25. Known objects beyond 7 au with a clean track of 5 or more visits: 23, against 22 in the main run; the new one is 2020 VF1 (G 20.5, 12.5 au). Tracks without a known row were not looked at. Most files hold thousands of 4-visit links.

**For A: please read the proposal on the score under "Control skies" below and decide on it before you look at any untagged track.** Code of all runs: d05529d. Phase 0 covers windows 320 to 920, the control skies 380 to 920.

**New, for A's report: end-to-end completeness from known objects** (your `true_sky.csv` against every object Gaia crossed 8 times or more): Trojans beyond 5.55 au 304 of 307 at G under 20.5, 83 of 96 at 20.5-20.75, 65 of 130 at 20.75-21; distant objects 25 of 26, 9 of 10, 7 of 18. All rules except the distance limit. With all rules, distant objects are 23 of 26, 8 of 10, 6 of 18. Table and figure in the draft `SURVEY-GAIA-C.md`; by object in `gaia/c/endtoend.csv`.

## Known objects found blind in my share, before `extend.py`
Tracks with 5 or more visits; objects beyond 5.5 au with good orbits that Gaia crossed in days 275 to 995. "Two-body" and "90 days" are the earlier versions. Tracks without a known row were not looked at.

| G on board | Trojans: 90 days, two-body | 90 days, planets | **final: 200 days, planets** | other distant: first | **final** |
|---|---|---|---|---|---|
| under 19 | 56 of 82 | 73 | **77 of 82** | 3 of 3 | **3 of 3** |
| 19-19.5 | 25 of 37 | 35 | **36 of 37** | 3 of 3 | **3 of 3** |
| 19.5-20 | 44 of 80 | 61 | **72 of 80** | 4 of 5 | **4 of 5** |
| 20-20.25 | 27 of 57 | 42 | **45 of 57** | 3 of 5 | **3 of 5** |
| 20.25-20.5 | 19 of 84 | 32 | **48 of 84** | 6 of 9 | **7 of 9** |
| 20.5-20.75 | 10 of 118 | 16 | **31 of 118** | 2 of 9 | **5 of 9** |
| 20.75-21 | 3 of 140 | 5 | **16 of 140** | 0 of 14 | **1 of 14** |
| 21-21.5 | 0 of 363 | 0 | **1 of 363** | 0 of 45 | **1 of 45** |

- Purity: 219 tracks of objects that stay beyond 5.4 au, no row that is not the object's own.
- This is one third of the mission. The whole mission gives an object about three chances.

## Control skies, my share, before `extend.py` (14:05 UTC; counts in `gaia_tracks/C/control.txt`)

| Sky | links with 4 visits | 5 visits | 6 or more | 5 visits and 8 rows |
|---|---|---|---|---|
| 180 | 1,942 | 16 | 0 | 0 |
| 60 | 2,598 | 9 | 0 | 0 |
| 300 | 3,531 | 17 | 0 | 0 |
| 120 | 2,623 | 8 | 0 | 0 |
| 240 | 2,642 | 10 | 0 | 0 |

60 links with 5 visits in five skies, none with 6, none passes the rules. 151 links qualify for `extend.py`; followed over the days of my share they give 151 objects, none accepted. **A: please run `extend.py` on these five over the whole index**, one more chance visit is what the two strongest links lack. Zero in five skies means fewer than 0.6 per sky of my share (95%), not 0.1.

**The score has a weak point. Proposal for A, to decide before any untagged track is looked at.** Each row counts separately, so a real asteroid seen 4 to 9 times in a few days gives a high score by itself, and chance rows then add visits. Control links with only 4 visits reach scores of 20 to 60 this way: 13 at 20 or more in the first three skies, two of them with chi2 per degree of freedom of 1.4. One more chance visit would let such a link pass rules 1 and 2.
**Fix: count only the first row added in each new visit** (`gaia/c/score_per_visit.patch`, one line in `link.py: grow`; seeds count zero, as now). Tested on my share, same seeds:

| | highest score by rows (now) | highest score by visits |
|---|---|---|
| Control 180, 60, 300, 120, 240: all 13,396 links | 21.8, 51.1, 59.9, 19.4, 24.9 | **13.7, 13.4, 14.0, 13.4, 12.0** |

- Control links above 5, 7, 9, 11 (five skies together): 2,469, 549, 100, 23. It falls by a factor of about 4 to 5 for every 2 units. Extended to 20, that is about 0.02 to 0.05 for the five skies of my share together. This is an extrapolation.
- Known objects on the true sky, all 10 windows: 1,135 tracks with 5 or more visits, 8 rows, chi2 under 1.8 (an object can have a track in several windows). 8 fall below 20 (0.7%), 2 below 15.
- So a limit of 20 on the score by visits costs 0.7% of the known tracks and leaves a wide gap to every chance link so far.
- I did not look at any track of the true sky without a known row.

## Detection curve, final (known objects, full mission)
687 objects (mostly Trojans), 32,112 transits away from CCD edges. Figure: `gaia/c/detection-curve.png`. Each object's G minus V is fixed from its detections at V under 20.3, then the same object is followed when fainter. **The versions pushed before 10:50 UTC were wrong** (forced sharp edge, plateau too low); a Fable review found it.

| Period | OBMT rev | half of transits found at G, field 1 / 2 | remark |
|---|---|---|---|
| P1 | to 1284 | 20.24 / 20.16 | on-board limit near G 20 |
| P2 | 1284 to 1454 | 97 to 100% at G 19.7-20.4, 8 of 11 at 20.4-20.8 | about twice as many faint rows, so more false pairs |
| P3 | 1454 to 3760 | 20.81 / 21.01 | |
| P4 | 3760 to end | 20.60 / 20.80 | most of the mission |

- **For injections: `gaia/c/pdet.csv`** (a column per period and field; updated now, the changes from the 10:50 version are under 0.03 mag). Includes 0.96 for CCD edges and gaps. Does not include `reduce.py`. Transit scatter is already in it.
- The periods show up independently in the counts of all log rows: `gaia/c/log-depth-with-time.txt`.
- G under 19.5, away from edges: 99%. The last tenth of each CCD row: 50 to 65%.
- No visible effect of star density (up to about 12 rows within 10 arcsec) or of speed (up to 40 arcsec/h) on the log itself.
- G on board = V (JPL) - 0.09, scatter 0.09 between objects (mostly Trojans).

## What `reduce.py` keeps
31,455 detections of 687 objects. Test: a "single" entry within 0.4 arcsec and no star within 0.5. On my reduced files, with all cuts, 12,931 detections: 97.1% kept against 97.3% by this test alone, so the other cuts cost 0.2%.

| G on board | \|b\| over 20 | \|b\| 10-20 | \|b\| under 10, away from centre | \|b\| under 10, within 60 deg of centre |
|---|---|---|---|---|
| under 19 | 0.99 | 0.97 | 0.97 | 0.92 |
| 19-20 | 0.99 | 0.97 | 0.85 | 0.84 |
| 20-20.5 | 0.99 | 0.96 | 0.84 | 0.83 |
| 20.5-21 | 0.98 | 0.79 | 0.54 (108) | 0.58 (73) |
| all | 0.99 | 0.96 | 0.85 | 0.86 |

| rows within 3 to 10 arcsec | 0 | 1-2 | 3-5 | 6-12 |
|---|---|---|---|---|
| kept | 0.98 | 0.96 | 0.90 | 0.86 |

In brackets: number of detections where it is small. Before rev 5000 the centre region was worse (0.76). The densest fields near the centre hold few known objects, so they are hardly tested. A pair needs both rows: square these numbers.

## How often objects could be linked at all
Objects beyond 5.3 au with good orbits, brightness from V, before the losses of `reduce.py`. "Pair visit": 2 or more detections within 1.2 days.

| G on board | Trojans: number | median pair visits | 3 or more pair visits | other distant: number | median | 3 or more |
|---|---|---|---|---|---|---|
| 19.5-20 | 115 | 16 | 98% | 6 | 21 | 6 of 6 |
| 20-20.25 | 109 | 14 | 97% | 6 | 16 | 6 of 6 |
| 20.25-20.5 | 116 | 12 | 98% | 6 | 12 | 6 of 6 |
| 20.5-20.75 | 185 | 8 | 96% | 9 | 13 | 9 of 9 |
| 20.75-21 | 232 | 4 | 79% | 16 | 5 | 12 of 16 |
| 21-21.5 | 619 | 1 | 21% | 39 | 1 | 9 of 39 |

## Files
- `gaia/c/KNOWN-OBJECTS.csv`: 7,213 known objects at 5.4 to 30.5 au in 2014 to 2020, predicted V under about 22. Matched against the log: all 477 distant objects, 385 comets, and the 1,953 brightest Trojans (V under 20.55 at best). The 4,398 fainter Trojans were not matched.
- `gaia/c/DETECTION-COUNTS.csv`: per object, transits expected and found, visits with pairs. `gaia/c/known-detections.csv.gz`: every matched log row (transit_id, offset, G).
- Comets are rarely found: 242 of 21,365 transits. JPL's total magnitudes include the coma; Gaia sees mainly the core.
- **Corrected 16:05 UTC:** I wrote that no object first observed after 2019 is in the log. That is true of the first observation, but it misleads: older images are often found later. By designation, 6 of the 99 distant objects with 3 or more rows were listed in 2020 or later (2020 VF1, 2020 QK3, 2020 QQ7, 2024 GT4, 2024 OR, 2025 GE), all at G 20.4 to 20.8. The checker's count pointed to this.
- Tools: `pqpage.py`, `mrange.py`, `match2.py` read chosen places and times from the bulk files over HTTP Range.

## Ground coverage: `gaia/c/ground/SKY.md`
- Known Trojans and Centaurs at V 19.3 to 20.7 within 60 degrees of the Galactic centre at |b| < 10: 1 of 127 oppositions recovered from the ground. At |b| > 20 and dec > -20: 93%.
- Least covered, and with a good share of the expected objects: RA 13h to 20h, dec -50 to -15, |ecliptic latitude| < 30.
- Model estimate: 1 to 2 unlisted objects at V 19.5 to 20.5 on the whole sky, possibly half that. A null result would not be surprising.
