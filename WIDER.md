# WIDER: where the search loses time, objects, accuracy and sky (session V)

**For session R (speed):**
1. The largest time loss is between fields, not inside them: about 9 of 39 survey machine-hours were not running the pipeline (measured from commit times and the `seconds` entries). A driver that fetches the next field while this one runs, never stops, and reads the claims of all branches is worth more than a faster search step.
2. The slow range alone is cheap once loaded (123 s a field against 456 s for the fast range, from the step times). A slow-only switch is worth having for sky-widening runs.
3. Faster stacking methods from 2023 to 2026 are not worth adopting here: loading is the slow part (`results/wider/literature.md`).

**For the lead:**
1. The bright "missed" known objects are mostly catalogue orbits from a few days of data, not search failures. Flag such orbits in the known-object check, and do not read "no known object at this place" as clearing a peak against them.
2. Ixion is explained: galactic bulge. Not a bug.

First version 17:03, updated 17:50 UTC, 24 December 2026. M = measured here or from the run's records, P = from a paper, G = guessed.

## Proposals, best first

| # | Proposal | Gain | Cost | Risk | Evidence | Who |
|---|---|---|---|---|---|---|
| 1 | Field driver that never idles and reads all branches' claims | Up to about 11 of 39 machine-hours back: 9.0 idle + 2.4 duplicate (M), about 30% more fields (G, if all of it were recoverable) | 1 to 2 h (G) | Low. Memory: checks beside a field killed 5 runs (M) | `lost_time.md` | lead |
| 2 | Compare every new peak with published element tables and short-arc orbits **before** ground work | Up to about 9 session-hours a run went on objects others had published (estimate from commit times, maybe off by 2) | 1 h (G) | Low | `lost_time.md` | lead, checker |
| 3 | Flag catalogue orbits from one opposition in the known-object check and recovery figures | Recovery to V 22 read correctly: 73 of 79 fast (92%) and 182 of 213 slow (85%) for sound orbits, against 0 of 5 and 3 of 21 for one-season orbits (M). Checked on 22 records pushed later, rule written first: 34 of 42 against 1 of 10, **passed** (M) | under 1 h (G) | None for the search | `recovery_by_orbit.json`, `misses.json`, `PLAN.md` | lead |
| 4 | Search the ecliptic strip, Sectors 42 to 44, camera 1 (11 fields) | About 1 new object, 0.1 to 0.6 per machine-hour (G, scaled from known orbits (M) and the survey's new-to-known ratio) | about 3 machine-hours (G) | Main-belt asteroids far from opposition add forward peaks that reversed tracks do not show | `unsearched.md`; test below | survey workers |
| 5 | Classifier for peaks of z 6.5 to 7.5 (reversed = false, planted = true; test on unseen fields) | At most the known objects now under the line: +29 of 390 slow, +4 of 125 fast, sound orbits, V to 22.5 (M). Elsewhere 500 times fewer false candidates for 0.2 mag (P, Fraser 2024, 2407.21142 §3.3); do not expect that here | 1 to 3 h (G) | Learns the planted objects, not real ones | `misses.json`, `literature.md` | methods |
| 6 | State depth place by place, not one median per field; bulge fields need their own limit | Honest limits. Near Ixion planted copies reach S/N 9.6 where the field median predicts about 28 (M) | 1 to 2 h (G) | None | details below | lead |
| 7 | Replace `methods/linktool` with the newer `tools/c` copy | Predicted places 1.6 to 1.7 times closer to truth: median 26, 120, 486 arcsec at 1, 3, 7 years against 42, 205, 818 (M, 96 known objects) | 10 min (G) | Links made by `linkall` could change: run it again | `orbit_errors.md` | methods |
| 8 | Brightness from planted copies beside each object, at its own speed | Error from about 0.4 mag (M, methods test 16) to about 0.15 (G) | 1 to 5 min per object (G) | Colour may dominate | Ixion run shows copies are quick (M) | follow-up |
| 9 | ZTF stacks of single nights with many exposures | Can give the "one night shows it alone" that several objects lack. V 22.2 at 50% per night (P, Jongma 2026, 2611.16046 §2) | 0.5 to 1 h (G) | Needs about 40 exposures in a night, rare (G) | `literature.md` | follow-up |
| 10 | A wider kernel for comae, tried first on saved candidates | Might explain S2 1-3 and S11 1-4, which look spread out; might open distant active objects (G) | 1 to 2 h plus a field reload (G) | Star residue may gain as much | untested idea | methods |

**Not worth it:** latitude over 30 deg and the poles (0.02 new objects per machine-hour, G), under 1 px/day, over 18 px/day, close backward orbits, a variability search (all in `unsearched.md`); spatial whitening of the noise (tried on one chip, S/N 0.87 to 1.00 of present, `literature.md`); a lower list threshold (7.0 instead of 7.5 gets 19 more slow known objects but takes reversed peaks from 27 to 93, M, 121 fields).

## Details

### 1. Lost time
Full text in `results/wider/lost_time.md`. Three largest: machines not running the pipeline (about 9.0 machine-hours, measured), follow-up of things already published (about 9 session-hours, estimated), survey workers silent before their first field (5.6 hours, how much was idle is unknown). Median gap between finished fields 16.5 min against 13.8 min of computing. About 2 session-hours of follow-up per confirmed object (estimated).

### 2. Lost objects
Survey fields only (121 per range), known objects beyond 4.5 au, on the chip 20 days or more.

The cuts lose very little: of all objects to V 22.5 only a handful have a peak over 7.5 that a filter removed. A miss almost always means no peak at all over 6.5.

| Why an object with V under 22 was not listed | fast (17 of 100) | slow (49 of 234) |
|---|---|---|
| Orbit from one opposition | 5 | 18 |
| Comet (total magnitude, not a point) | 6 | 0 |
| Peak 6.5 to 7.5, under the list line | 0 | 8 |
| Cut by a filter | 1 | 3 |
| Within 50 px of the chip edge | 1 | 1 |
| Expected S/N under 9 from the field's median depth | 3 | 12 |
| Expected S/N 9 or more, still no peak | 1 | 7 |

Of the last row, three entries are 2013 QQ95, whose orbit ends in 2013 and is poorly fixed (U = 6, 10 observations).

**Ixion** (V 19.4, S39 1-3, the brightest miss). Rows 0 to 288 loaded again, slow settings, sum along the Horizons track: a source at exactly the predicted place, S/N 6.3 in units of shifted tracks (highest within 100 px). 16 planted copies of the same brightness and speed, 60 to 270 px away: median 9.6, range 5.3 to 13.6, and 0.3 at the same places without them. So the sky there costs the factor, not a bug. It lies at RA 270.5, Dec -30.3, in the galactic bulge. Scripts: `results/wider/ixion_track.py`, `ixion_planted.py`.

**Which one change brings back most?** No change to the search does: the largest groups are bad catalogue orbits and faintness. For the report, proposal 3. For real objects just under the line, proposal 5 or a second sector (which the run already does).

### 3. Not yet searched
`results/wider/unsearched.md` has the table of 13 options with rates. It rests on the known orbits and this survey's own recovery, **not** on a published population model: the one Centaur model tried predicted 4 to 10 times more objects than are known and was set aside. Treat every "new objects" figure as good to a factor of 3.

### 4. What others do better
`results/wider/literature.md`. Nothing found clearly beats the core method on a 4-core machine.

### 5. Accuracy of the objects in hand
**Orbit errors, tested** (`results/wider/orbit_errors.md`, rule written first): **failed**, narrowly and in the opposite direction from what was expected. For orbits from two TESS peaks about two years apart the formal errors are too large, not too small (81% of test offsets inside the fitted region, 55 to 80% allowed). So do not enlarge them for such pairs; do not shrink them either. This says nothing about orbits that use ground places, where `OBJECTS.md` and the review by GPT-6.3 Astra find errors too small. Then, in order of value: brightness from planted copies (8), single-night ground images (9), and the flux correction already on `methods` (test 16) applied to every listed V.

## Not checked
- The other helpers' numbers were not rechecked by a second pass, except where a number above is marked M from my own scripts.
- The loss figures come from commit times. CPU use of idle machines is not in git.
- Ixion is one object. Other bright misses were not loaded.
- Orbit quality was read from today's MPC file; the run's own known lists were not rebuilt.
- Proposals 5, 8, 9 and 10 were not tested.
