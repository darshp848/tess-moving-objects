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
