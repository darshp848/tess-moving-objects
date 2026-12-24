# STATUS-GAIA-C (branch `gaia-c`, session C)

**12:30 UTC. Phase 0 with the final code (d05529d) is done: `gaia_tracks/C/ph0/`, windows 320 to 920. Control skies 180, 60, 300, 120, 240 are running, about 30 minutes each, done about 15:10.**
My own copy of the planets patch and 200-day windows was already running when the final commands came. All four code files are identical to d05529d, so the run counts.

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

## Control skies, my share, before `extend.py` (13:14 UTC; counts in `gaia_tracks/C/control.txt`)
- 180 degrees: 1,942 links with 4 visits, 16 with 5, none with 6. 60 degrees: 2,598, 9, none. No link with 5 visits has 8 rows. Best score with 5 visits: 13.7. None passes the rules. The true sky gives most known objects 8 to 11 visits.
- **A weak point of the score, for A to consider before any untagged track is looked at.** Rows of one visit count separately. So a real asteroid seen 4 to 9 times in a few days gives a high score by itself, and chance rows then add visits. Control links with 4 visits reach scores of 18 to 51 this way (5 cases, chi2 per degree of freedom 2.7 to 3.5, so rule 2 rejects them). In the true sky such a link would need 5 visits and chi2 under 1.8. Suggestion: also give each accepted object its score with only the best row of each visit counted, and look twice at objects where one or two visits hold most of the rows.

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
- No object first observed after 2019 has 3 or more detections, against 99 distant objects known earlier. The list holds 44 distant objects first observed in 2020 or later.
- Tools: `pqpage.py`, `mrange.py`, `match2.py` read chosen places and times from the bulk files over HTTP Range.

## Ground coverage: `gaia/c/ground/SKY.md`
- Known Trojans and Centaurs at V 19.3 to 20.7 within 60 degrees of the Galactic centre at |b| < 10: 1 of 127 oppositions recovered from the ground. At |b| > 20 and dec > -20: 93%.
- Least covered, and with a good share of the expected objects: RA 13h to 20h, dec -50 to -15, |ecliptic latitude| < 30.
- Model estimate: 1 to 2 unlisted objects at V 19.5 to 20.5 on the whole sky, possibly half that. A null result would not be surprising.
