# STATUS-GAIA-C (branch `gaia-c`, session C)

**12:03 UTC. Side task done. My 847 folders are reduced. Planets patch tested (below). Phase 0 with 90-day windows: `gaia_tracks/C/ph0_v1/`. Waiting for the new commands.**

## FOR SESSION A, URGENT, before the final commands: the growth step leaves out the planets
- `link.py: grow` and `growlinks.py: run` move an object on a two-body path about the barycentre. `extend.py` has the planets, but only sees tracks that already reached 4 visits.
- What is left out, over time from the reference date (seen from the barycentre, arcsec):

| Object | r, au | 60 d | 120 d | 180 d | 270 d | 390 d |
|---|---|---|---|---|---|---|
| 4489 Dracius | 5.5 | 2.5 | 9.9 | 22 | 51 | 108 |
| 11552 Boucolion | 5.9 | 0.4 | 1.7 | 3.9 | 9.1 | 20 |
| Chariklo | 15.9 | 0.0 | 0.1 | 0.3 | 0.6 | 1.3 |

  Part of it is absorbed by the fit, but once a track has many rows its error ellipse is far smaller than this, and the next visit is refused.
- Seen on real objects: 107 bright known Trojans (G under 20.5) in my share have 8 or more visits in the reduced files and linkable pairs, and 106 of them have correct seeds, but no accepted track.
- **Fix: `gaia/c/planets.patch`** (against d9b97f0; `patch -p1 < gaia/c/planets.patch`, then delete `gaia/__pycache__`). It tabulates the neglected motion for the current orbit (Sun and four giant planets), takes it off Gaia's place, and repeats that when the arc grows. Boucolion: 4 visits and 31 rows before, 11 visits and 42 rows after, all its own. Chance links should gain nothing from it, but the control skies must be run with the patched code.
- **Full test, same seeds, all 22 windows of my share (days 320 to 950), known objects beyond 5.5 au with a track of 5 or more visits:**

| G on board | Trojans, two-body growth | Trojans, patched | other distant, two-body | patched |
|---|---|---|---|---|
| under 19 | 56 of 82 | **73** | 3 of 3 | 3 |
| 19-19.5 | 25 of 37 | **35** | 3 of 3 | 3 |
| 19.5-20 | 44 of 80 | **61** | 4 of 5 | 4 |
| 20-20.25 | 27 of 57 | **42** | 3 of 5 | 3 |
| 20.25-20.5 | 19 of 84 | **32** | 6 of 9 | 6 |
| 20.5-20.75 | 10 of 118 | **16** | 2 of 9 | 2 |
| 20.75-21 | 3 of 140 | 5 | 0 of 14 | 1 |

  Purity, objects that stay beyond 5.4 au: 181 tracks with 5 or more visits (161 before), **no row that is not the object's own** in either version. Median visits per track 12 (9 before). Time per window up by 20 to 50%.
- Bright distant objects still missed for lack of linkable pairs within 60 days: 1999 OX3, 2015 XW379, 2012 BR61, Thereus. Longer windows should help them. Tracks without a known row were not looked at.
- It matters most from 5.5 to about 9 au. Your synthetic objects do include the planets, so your completeness already shows this loss.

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
