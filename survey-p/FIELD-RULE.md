# Rule for choosing fields (session survey-p)

Written 25 December 2026, 00:22 UTC, before any field below was loaded. AI sessions do this work; no astronomer has checked it. Nothing is sent to anyone.
What was looked at to write it: pointings, star counts, known asteroids' speeds, and the footprints of the 167 finished fields on all branches. No pixels.

## A field is taken if
1. **Under 30% of its area lies in a finished field** of any branch (`done_fields.json`) or in a field that this list takes before it. Measured on a grid of 24 x 24 points (`choose.py`, `allsky.py`).
2. **Centre within 30 deg of the ecliptic.**
3. **Not a crowded star field:** at least 15 deg from the galactic plane and fewer than 600 stars brighter than G 15 per square degree (mean over the chip).
4. **Good depth and no asteroid flood:** at least 145 deg from the Sun at mid-sector. Reason: nearer to the Sun, main-belt asteroids slow down into our 6 to 18 px/day window (at 139 deg about 600 to 1,000 catalogued ones per chip, at 150 deg about 30 to 70, at 160 deg and more about none). There the fast search also needs more memory than this machine has (S43 4-3 failed so), and earlier fields far from the point opposite the Sun were shallow or noise-like (S43 4-2, 4-3, S45 4-2, S46 3-2).
5. Sectors 1 to 55 before Sectors 56 and later, whose 200-second frames take about three times as long to load.
Order inside a group: far from the Sun first.

## What this gives
**The four cameras of Sectors 42 to 46 lie along the ecliptic, but only camera 1 and the near half of camera 2 look away from the Sun.** Of the 80 chips, five pass all points, and two of those show the same sky (S42 2-2 and S43 1-3). The southern halves of the strip are 44 to 50% covered by the earlier southern fields.

| Order | Field | Ecliptic lon, lat | Angle to the Sun | Searched before |
|---|---|---|---|---|
| 1 (test) | S42 1-2 | 345, +7 | 172 | 0% |
| 2 | S43 1-3 | 10, +7 | 172 | 6% |
| 3 | S42 1-3 | 332, +7 | 169 | 0% |
| 4 | S42 2-3 | 356, +7 | 163 | 0% |
| | then other sectors, by the same rule | | | |
| 5 | S51 1-3 | 219, +12 | 167 | 0% |
| 6 | S55 1-4 | 332, +12 | 167 | 0% before; S42 1-3 may take part of it, checked again before the start |
| 7 | S51 1-4 | 232, +12 | 167 | 0% |
| 8 | S55 1-3 | 319, +12 | 167 | 0% |
| 9 | S51 1-2 | 218, +24 | 155 | 0% |
| 10 | S51 1-1 | 232, +24 | 155 | 0% |
| 11 | S55 1-1 | 333, +24 | 155 | 0% |
| later | S56 and later, by the same rule | | | |

**If time is left after these:** fields of Sectors 42 to 46 that pass points 2 to 4 and have 30 to 56% of their area already searched (S42 1-1, 1-4, 2-4, S43 1-1, 1-4, 2-3, 2-4, S44 1-2, 1-4), most new area first. This is outside point 1 and will be marked so. They bring half as much sky each, and a second look at the other half.
Any other change of order is written here with time and reason before the field is loaded.

## Test on one field, before the rest
S42 1-2, because five known distant objects are on it. The normal run, then `testfield.py`:
- **Planted objects:** 400 slow and 400 fast ones, V 20.5 to 23, put into the binned images before star subtraction, blind search, found at z 7.5 or more by the rule of `PROTOCOL.md`. **Pass:** half are found at V 21.6 or fainter in the slow range (V50 of all planted ones, rounded to one decimal).
- **Known objects:** those beyond 4.5 au, on the chip 20 days or more, with orbits from more than one season, V up to 21.6. **Pass:** at least half are found. If the slow range has fewer than four, the fast ones are added, and I say so.
- **False signals of z 7.5 or more that pass the cuts:** at most 3 on reversed tracks (fast and slow together), and at most 3 forward ones on shuffled tracks (slow: mean of two orders of the blocks; fast: one order; added together).
If it fails: S43 1-3 gets the same test. If that fails too, Sectors 42 to 46 are dropped, and the fields of other sectors begin with such a test.

## What I expect per field
The 78 survey fields on fresh sky gave 12 objects that match no list and were also seen from the ground (A2, A4, A5, A11, A13, A14, A16, A19, A21, A24, A27, A32), and the 4 test fields two more (A1, A3): 14 in 82, about **0.17 per field**. The 52 repeat fields gave one (A29). So the count 14 against 1 in the task is right, except that two of the 14 come from test fields.
- Per field here: 0.1 to 0.25 such objects, 3 to 6 known distant objects, about one false fast signal and 0.2 false slow ones, and some faint asteroids. So 1 to 3 such objects in ten fields. None at all would happen about one time in five.
- A one-sector signal needs images from the ground or another sector. Near the ecliptic many surveys look, so more of what we find will already be on a list.
- Later sectors (2025 and on) lie close to the dates of Rubin and other new surveys.

Nothing in `search/` is changed; thresholds and cuts are those of `PROTOCOL.md`. The faster code of branch `speed` is not used, since `lead` has not adopted it.

## Entry 2, 25 December 2026, 01:21 UTC: the first test failed, and a light check is added
**S42 1-2 failed the test.** Half of the planted slow objects are found only down to V 20.8 (needed: 21.6); even at V 20.5 only 57% are found. All four known slow objects down to V 21.9 and all five fast ones on the chip 19 days or more were found. The planted fast objects and the shuffled tracks were not run any more, because the slow limit already decided it. The reason is scattered light: about a third of the sector is spoilt. So "good depth" cannot be read from the angle to the Sun alone.

**Added point 6:** a field is taken only if at least **75% of 28 frames spread over the sector are clean** (background within 40 e/s of the 10th percentile; `quality.py`, `quality.json`). It looks at the background only and shows no object. Fields of known good depth: S46 1-4 0.82, S44 1-3 0.93. S42 1-2: 0.50. The limit was set after these, and after S43 1-3 (0.82) and S51 (0.21, 0.25), and before any other field was searched.
- **Out:** Sector 51 (0.21 to 0.25), Sector 55 (0.50 to 0.61), Sector 42 (0.50; S42 1-3 was loaded, its background is as bad).
- **Second test field: S43 1-3**, the same test in full.
- **Fields with under 30% searched that pass:** Sectors 82, 83 and 91 (frames of 200 seconds). S83 1-4, S91 2-3, S83 1-3, S91 2-2, S82 1-4, S91 3-1, S82 1-3, S83 1-1, S83 1-2, S82 1-1, each only if its own light check passes.
- **Half-searched fields of Sectors 43 and 44** (45 to 55% searched before; outside point 1, marked so): S43 2-4, S43 1-4, S44 1-4, S43 1-1, S43 2-3, S44 1-2. They take a third of the loading time of a 200-second field and bring half as much sky, so the two kinds cost about the same per square degree. They run in turn, because the search of one can use the time in which the other is loading.
- Order: `ORDER.csv`. S42 1-3 and S42 2-3 come last, if at all.

**Runner.** Fields run through `runfield.py`: the pipeline itself, with one saving outside `search/` (places of the known objects are worked out once per field and not once per peak; 60 of 60 test places equal). The slow half of S42 1-2 was run twice: the first time my runner had let the matrix library use four threads, which can shift the weakest peaks by rounding; that run was thrown away unfinished, before any peak was seen.

**01:21 UTC, before any of them is loaded:** Sector 91 is out (0.61 and 0.71 clean), Sector 70 too (0.71). S70 2-3 passes with 0.75, but shows the sky of S43 1-3.

**01:57 UTC:** the light check was missing for five fields of the list; none of them is loaded yet. All pass: S44 1-2 0.93, S83 1-3 0.96, S82 1-3 0.93, S83 1-2 0.96, S82 1-1 0.89. (S83 1-4 0.96, S83 1-1, S82 1-4 0.86, S43 2-4 0.86, S43 1-4 and 1-1 0.82, S44 1-4 0.93 were checked before.)

## Entry 3, 25 December 2026, 02:24 UTC: Sector 70 as a second look for P1
**S70 1-3 is added next in line**, though its light check is 0.71 (needed 0.75), for two reasons: it holds 44% of the orbits that the track of P1 (S83 1-4) allows, with an expected strength of 8.7, and it shows the sky of S42 1-2, which was spoilt. S70 1-2 holds 48%, but at strength 6.5, right at the limit; it comes only if S70 1-3 leaves the question open and time is left. This differs from the sentence "the one with the largest share" in `FOLLOW-RULES.md`; it was decided before any image of Sector 70 was opened. The region for P1 is written to `follow/P1/` before the field is searched. S70 1-3 counts as a second look, not as a test of the field rule.

**02:36 UTC:** S70 1-3 is taken out again before it was loaded. P1 does not show in Mt Lemmon images of three nights (9 and 24 September, 4 October 2024), which a known object of like brightness and speed passes at S/N 11 to 14. So the main reason is gone, and the field fails the light check.

## Entry 4, 25 December 2026, 02:37 UTC: two fields in the slow range only
S43 2-4 (151 deg from the Sun) gave 10,457 raw fast hits forward against 1,345 reversed: Jupiter Trojans and main-belt asteroids. So point 4 of the rule, with its limit of 145 deg, let such fields in. **S43 2-3 and S44 1-2 (150 to 151 deg) are searched in the slow range only.** The fast range of S43 2-4 is reported, but its unexplained peaks weigh little. The fields at 153 to 154 deg of Sectors 82 and 83 lie at latitude 25, with fewer asteroids, and keep both ranges.
Second saving in `runfield.py`: the removal of duplicates compares each peak with all kept ones in one array step. Same list as the original on 2,478 forward and 1,134 reversed raw peaks of S43 2-4 (`test_dedupe.py`).

**03:31 UTC:** S70 1-3 is put back, after S43 2-3. New reason: a second code finds P1 again in the raw TESS images (S/N 12.4, all parts of the sector; `follow/P1/tess_check.md`), and a source a few arcsec wide, which the ground search for points would miss, is possible. A second sector can tell. The box (`follow/P1/box_s0070.json`) was written at 02:32 UTC and is not changed. The field also shows the sky of S42 1-2 again, which was spoilt; it does not pass the light check (0.71) and is marked so.

**04:25 UTC:** S42 2-2, slow range only, is added after S44 1-2 as a second look for P5 (85% of its orbits; box `follow/P5/box_s0042.json`, written at 04:01 UTC). It lies in the spoilt Sector 42, so a miss says little. S83 1-2 and S82 1-1 are taken off the list: no time.
