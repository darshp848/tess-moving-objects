# Is the reversed count a fair measure of the false forward peaks?

Session R (`fable-review`), independent review, 24 December 2026, 12:25 to 14:20 UTC. Final version.
Inputs: the result files of `origin/lead`, `survey-b`, `survey-c`, `survey-d`, `survey-e` as read at 12:24 UTC (59 field runs).

## Answer in short

- **Slow range (1 to 6 px/day): fair, as far as tested.** In a shuffle test on one field the forward search gives no more false peaks than the reversed one. The forward excess after known objects (20 against 6 at z >= 7.5) needs no new kind of false peak: about half of the 20 have since been tied by the workers to real objects or to known objects with short arcs.
- **Fast range (6 to 18 px/day): not fair.** The reversed count predicts too few false forward peaks, mostly at 14 px/day and more. The cause is asteroid light. Asteroids move the same way as forward tracks, only faster, so a forward track stays on a crossing asteroid about three times longer than a reversed track. That lifts noise peaks over the threshold in the forward search much more often.
- Numbers, all 28 fast field runs, peaks that pass the cuts, known objects removed:

| | forward, no known object | reversed | excess | Poisson error |
|---|---|---|---|---|
| z >= 7.5, all speeds | 35 | 8 | +27 | 6.6 |
| z >= 7.5, below 14 px/day | 14 | 7 | +7 | 4.6 |
| z >= 7.5, 14 px/day and more | 21 | 1 | +20 | 4.7 |
| z >= 6.5, below 14 px/day | 359 | 326 | +33 | 26 |
| z >= 6.5, 14 px/day and more | 509 | 311 | +198 | 29 |

- **How many of the 35 can be real:** the reversed count says 8 are false and 27 are something else. I think most of the 27 are false too. Reasons: (a) 21 of the 35 are at 14 px/day or more, but only 6 of the 36 known objects found in the same search are (if the 35 had the speeds of the known ones, 21 or more would happen about once in 100 million tries); (b) 9 of the 35 have an asteroid brighter than V 17 within 3 px of the path (0.3 expected by chance): residue of a masked bright asteroid; (c) in the shuffle test, where no real object can add up, the forward search still gives 2.5 times as many peaks as the reversed one, with the same preference for high speed. Below 14 px/day the forward count (14) is not significantly above the reversed one (7).
- What stays possible as real: peaks well above the threshold, or supported from outside. The Sector 2 peak (z 28.7) is far above anything this effect makes. At z 9 and more, without a bright asteroid on the path, there are seven: S2 1-3 (28.7), S30 1-3 (11.6), S19 1-1 (11.2), S6 1-4 (10.0), S3 1-3 (9.8, which worker C did not find in DECam images), S19 1-2 (9.1) and S9 1-3 at (767, 1801) (9.1, with very uneven segments: -6.9, 6.0, 6.7 in the last three).
- **A fair null for the fast range** has to keep the asteroid light. Suggestions are under "What to do".

## 1. What "reversed" does in the code

`search/stack.py`: `plan()` line 42 (`off *= sign; vel *= sign`), `noise()` line 83, `refine()` lines 100 and 105, `one_tile()` line 129. With `sign = -1` **every pixel offset of the track from its place at the reference time is multiplied by -1**. The track list (`par`, from `geom.tracks`) is the same for both signs.

- Mirrored: the mean velocity and the whole curved shape. The reflex (parallax) of Earth's motion and the 13.7-day wiggle from TESS's own orbit are mirrored too, so a reversed track is not a possible orbit. It is not a pure time reversal (that would keep the even terms of the curve).
- Not mirrored: the images, the time order, the cuts, the local S/N. The noise scale is measured again for the reversed tracks of each tile (`one_tile()` lines 122 and 123).
- Trial counts are equal: the same `par` array for both signs; all 59 result files have 64 tiles each way (`table.csv`, column `ntrack_equal`). In my own run of S7 1-4, slow range: 58,392 tracks each way; grid peaks over 6.0: 101 forward, 91 reversed; tracks dropped by refinement (`nout`): 0 and 0; noise scales equal to 1%.
- The forward grid holds only orbits that go east round the Sun (`geom.Tile.grid`, line 106). Near opposition all of them move west on the sky; all reversed tracks move east.

**Symmetric under this operation** (the reversed count measures them): photon and read noise, residue of stars that stay in place, variable stars.
**Not symmetric:** everything that moves west: real objects in the speed window, side lobes of bright known movers, and the light of faster asteroids that cross a track. Residue that drifts one way by pixels per day would also be asymmetric; the shuffle test looks for it.

## 2. Table of all finished fields

`table.csv` (`collect.py`): 59 field runs = 28 fast + 31 slow, from 31 CCD-sectors (24 survey fields, 4 gate fields, 3 second-epoch slow runs).
Columns: ecliptic latitude and longitude of the CCD centre, longitude minus the anti-solar point at mid-sector (`dlon_opp`), solar elongation, galactic latitude; counts at z >= 7.5 and z >= 6.5, forward and reversed: all saved peaks (`raw`), peaks passing the cuts (`good`), forward ones with a known object (`known`), the rest (`unexpl`). For Sectors 30 and above the centres are approximate or missing (`FIELDS.csv`).
A forward peak counts as known if `search/known.py` named it or worker D's tool gives MATCH, NEAR or REPORTED. WEAK (a short-arc object that fits only after a shift along its orbit) and CROSS are not counted as known.

All survey CCDs sit at elongation 166 to 167 deg (ecliptic latitude 11.6 or 11.7 deg north or south, 6 to 7 deg in longitude from the anti-solar point). Three gate fields are at latitude 24 deg, elongation 155 deg.

Sums (`excess.py`):

| Range | Fields | z | forward | known | unexplained | reversed | excess | p (two-sided) |
|---|---|---|---|---|---|---|---|---|
| fast | all 28 | 7.5 | 71 | 36 | 35 | 8 | +27 +- 6.6 | 0.00004 |
| fast | all 28 | 6.5 | 906 | 38 | 868 | 637 | +231 +- 39 | 3e-9 |
| fast | 24 survey | 7.5 | 61 | 33 | 28 | 8 | +20 +- 6.0 | 0.001 |
| fast | latitude 12 (25) | 6.5 | 740 | 35 | 705 | 480 | +225 +- 34 | 7e-11 |
| fast | latitude 24 (3 gates) | 6.5 | 166 | 3 | 163 | 157 | +6 +- 18 | 0.78 |
| fast | galactic latitude under 25 (12) | 6.5 | 356 | 16 | 340 | 285 | +55 +- 25 | 0.03 |
| fast | galactic latitude over 25 (16) | 6.5 | 550 | 22 | 528 | 352 | +176 +- 30 | 3e-9 |
| slow | all 31 | 7.5 | 100 | 80 | 20 | 6 | +14 +- 5.1 | 0.009 |
| slow | all 31 | 6.5 | 241 | 97 | 144 | 114 | +30 +- 16 | 0.07 |
| slow | 24 survey | 7.5 | 77 | 64 | 13 | 5 | +8 +- 4.2 | 0.10 |

Known objects explain most of the raw difference: 36 of 71 fast and 80 of 100 slow forward peaks at z >= 7.5 are known objects. After removing them the excess is **not** consistent with zero in the fast range, summed over the latitude-12 fields. It is consistent with zero in the three latitude-24 fields. Per field the counts at 7.5 are too small to say anything; at 6.5, 7 of 93 field tests have p < 0.05, all 7 with forward larger, 6 of them fast.

## 3. What the excess is

### Fast range

Where it sits:
- Speed: z >= 6.5 at 14 px/day and more: forward 509, reversed 311. Below 14: 359 and 326. At 14 px/day and more the forward to reversed ratio grows with z: 309 to 208 at 6.5 to 6.75, 50 to 22 at 7 to 7.25, 19 to 3 at 7.25 to 7.5, 21 to 1 above 7.5.
- Latitude: 14 px/day and more, latitude 12 deg: 433 and 237. Latitude 24 deg (three gate fields): 76 and 74. Asteroids are much rarer there.
- Larger in sparse, deep fields than in crowded, shallow ones.
- The two fields that look into a Trojan cloud have the largest excess at 6.5 (S30 1-3: 47 against 16; S9 1-3: 40 against 19).
- No difference between forward and reversed in: share of tracks touching the chip edge (26% and 25% at 7.5; 17% and 15% at 6.5), position relative to the 128-px cleaning blocks (24% and 26% near a border, 23% expected), clumping (31% and 27% with a neighbour within 80 px). `clumps.py`.
- Direction says nothing: the forward grid allows only retrograde motion near the ecliptic. Best distances of the unexplained peaks at 14 px/day and more are 4.6 to 12.5 au, as the speed dictates.
- Speeds of real objects: of the 36 known objects found at z >= 7.5, 30 are below 14 px/day. Of the 35 unexplained peaks, 14 are.

Test 1, faint asteroids (`crossing.py`, `cross_summary.py`). For every fast peak I added up the time that catalogued asteroids (MPC file of 24 December 2026, V < 22.5, not masked by the cleaning) spend within 1.5 px of the peak's path, weighted by flux: "dose", in units of a V = 20.5 source for one day. A dose of 0.15 is about 0.2 in z. Control: the same path moved by 100 and 200 px. All 28 fields, z >= 6.5, known objects left out:

| | peaks | with one crossing of dose > 0.15 | expected from shifted paths | excess |
|---|---|---|---|---|
| forward, 14 px/day and more | 509 | 232 | 98 | +134 |
| forward, below 14 px/day | 359 | 110 | 56 | +54 |
| reversed, 14 px/day and more | 311 | 22 | 22 | 0 |
| reversed, below 14 px/day | 326 | 41 | 29 | +12 |

- So about two thirds of the forward surplus at 14 px/day and more (198 peaks) sit on a catalogued asteroid crossing that a random forward path would not have. Reversed peaks at those speeds show none.
- Shifted forward paths meet such a crossing 19% of the time (14 px/day and more), shifted reversed paths 7%. The forward search is exposed about three times more, as the relative speeds predict: an asteroid at 35 px/day passes a forward track of 17 px/day at 18 px/day, a reversed one at 52 px/day.
- Why the cuts do not stop it: one crossing adds a few tenths of z in one of eight segments. The number of noise peaks falls by a factor of about 3 for every 0.25 in z, so a small lift for a fifth of the forward tracks gives many more peaks over a fixed threshold. The noise scale does not absorb it: it is a median-based spread (`stack.noise()`, line 87) and ignores a tail.

Test 2, z >= 7.5 only, bright asteroids included, radius 3 px (`CROSS_RAD=3 CROSS_ALL=1`, `cross3_summary.py`):
- **An asteroid brighter than V 17 passes within 3 px of the path for 9 of the 35 unexplained forward peaks and for 5 of the 8 reversed peaks.** Shifted paths: 0.3 expected. These are residue of bright asteroids that `clean.py` masks with too small a radius (forward: Sylvia V 12.3, Io 12.4, Tergeste 12.2, Lumen 12.9, Padua 13.0, Thusnelda 13.3, Fringilla 13.6, Graff 16.2, 2001 QQ31 16.8; reversed: Coelestina 12.9, Io 12.4, Muonio 13.5, Josephina 13.8, comet 60P 15.6). Workers C, D and E had flagged most of them as CROSS or residue.
- Without them: **26 forward against 3 reversed** (14 px/day and more: 14 against 0; below: 12 against 3).
- Faint asteroids at z >= 7.5: 6 of the 35 forward peaks have a single crossing with dose over 0.3 within 1.5 px (1.8 expected), none of the 8 reversed. One of the 6 is the Sector 2 peak, where a crossing does not matter, and one has a bright asteroid as well. One more peak (S13 1-3, x 1868, y -1) runs along comet 350P/McNaught (V 20.8, 27.5 px/day) for half a day.
- So at z >= 7.5 I can point to an asteroid for 9 (bright) and about 5 more (faint) of the 35. For the rest the evidence is statistical: the speed pattern and the shuffle test.

Test 3, shuffle test, section 5: forward 30 per run against reversed 12 with no real object possible.

### Slow range

After known objects: 20 forward against 6 reversed at z >= 7.5 (13 against 5 in the survey fields); 144 against 114 at 6.5. The 20 move at 2.9 to 6.4 px/day, 23 to 54 au, V 22.2 to 22.8 (three brighter ones, V 20.7 to 21.2, were judged residue by the workers).
What the workers have found since, for the 20: seen from the ground or in ZTF: S19 1-4 (72, 1900), S23 1-2 (729, 253), S17 1-3 (956, 1607); linked to a second sector: S3 1-3 (374, 1776); probably TESS TNO-8 of Han et al.: S7 1-4 (336, 1813); 9 have a WEAK match with a short-arc object; judged residue or not seen: S30 1-3 pair, S4 1-3, S2 1-3 (1623, 1512). I did not check these verdicts.
The asteroid effect is weak in this range by calculation: the relative speed is 25 px/day or more for forward and 31 or more for reversed tracks, so the two are exposed nearly alike. I did not run the crossing test for slow peaks.

## 4. Main-belt asteroids by calculation

`asteroids.py`, 27 fields (Sectors 2 to 30): MPC orbit file of 24 December 2026 (1.5 million orbits), carried to mid-sector by the survey's loader (`search/known.py`, n-body), then my own two-body paths, TESS position from JPL (-95), pixel places every 6 hours. Check of the chain: 34 fast and 69 slow peaks that the survey calls known lie within 0.4 to 2 px (median over the sector) of my place for the same object.

Objects on the CCD for at least half the sector, V < 21.5 (V < 22.5 in brackets), by mean rate (`asteroid_counts.csv`):
- **1 to 6 px/day: 0 to 4 (0 to 9) per field, all beyond Jupiter.** No main-belt asteroid, Hilda or Trojan.
- **6 to 18 px/day: 0 to 2 (1 to 6) per field:** Centaurs and comets, and in 8 fields one near-Earth or Mars-crossing asteroid. No Hilda, no Trojan.
- 18 to 22 px/day: 0 to 2, except S9 1-3 (11 objects, 9 of them Trojans), S9 1-4 (4 Trojans) and S30 1-3 (5).
- 22 to 32 px/day: 1 to 206 per field: Hildas and outer main belt; Trojans in S9 1-3 (76), S9 1-4 (30) and S30 1-3 (180).

So the worry about main-belt asteroids near a turning point does not apply to these fields: at elongation 155 to 167 deg nothing in the main belt is near one. The slowest groups are Trojans (from about 19 px/day) and Hildas (from 22).

Cross-match with generous tolerance (same object: median distance under 10 px over the sector; part of a track: within 5 px for 1.5 days or more, velocity within 4 px/day), all saved peaks from z 6.5 (`asteroid_matches.csv`):
- **One forward peak that passes the cuts is a known object the survey did not name: S9 1-3 slow, (633.2, 1959.9), z 6.97 = 2026 DB72** (V 22.6, 38.3 au, median distance 1.0 px).
- S9 1-3 fast, (1307, 323), z 6.61, 16.2 px/day: runs along comet 60P/Tsuchinshan 2 (V 15.6, 31 px/day) for 2.3 days. Residue of the comet.
- No unexplained forward peak at z >= 7.5 is a catalogued object or follows one for 1.5 days.
- Among peaks that **fail** the cuts, 24 fast forward peaks at z >= 7.5 follow part of a known mover's track (side lobes); no reversed one does. The cuts remove them, so they are in no count.

## 5. Shuffle test on one field (Sector 7 camera 1 CCD 4)

`shuffle.py`, results in `shuffle_s0007_1_4.json`. Full run of the survey code from the archive images. Then the cleaned cubes are cut into 8 blocks with equal numbers of bins, the blocks are put in a random new order (none in its place, no two neighbours kept together), and the same forward and reversed searches and cuts run again. A source moving for a month no longer adds up. Anything that moves one way for a few days is still there.
My unshuffled run gives worker E's peaks to two decimals (fast: 21 forward and 15 reversed at 6.5, the same; slow: one more forward peak at z 6.56, which passes only the newer slow cut; E ran the older commit).

Peaks passing the cuts at z >= 6.5 / 7.0 / 7.5:

| Run | slow forward | slow reversed | fast forward (of these at 14 px/day and more) | fast reversed (same) |
|---|---|---|---|---|
| original | 9 / 4 / 4, one known | 3 / 1 / 1 | 21 / 4 / 4, one known (9) | 15 / 2 / 0 (10) |
| shuffle 1 | 4 / 3 / 1 | 4 / 2 / 2 | 35 / 3 / 1 (24) | 11 / 1 / 0 (3) |
| shuffle 2 | 3 / 1 / 1 | 5 / 2 / 1 | 30 / 3 / 0 (12) | 12 / 0 / 0 (6) |
| shuffle 3 | 6 / 1 / 1 | 5 / 2 / 2 | 26 / 3 / 1 (16) | 14 / 2 / 0 (6) |
| shuffle 4 | 4 / 0 / 0 | 7 / 4 / 4 | | |
| shuffle 5 | 2 / 1 / 1 | 8 / 3 / 3 | | |
| shuffle 6 | 6 / 3 / 2 | 7 / 2 / 2 | | |
| mean of shuffles | 4.2 / 1.5 / 1.0 | 6.0 / 2.5 / 2.3 | 30.3 / 3.0 / 0.7 | 12.3 / 1.0 / 0 |

**Slow range.** Shuffled forward (4.2 per run at 6.5) is not above shuffled reversed (6.0) or the original reversed count (3). Nothing in this field prefers the forward direction once month-long motion is broken. The original forward count (9, one known) is higher: about 4 more than the shuffles give at 6.5, and 3 unexplained at 7.5 where the shuffles give 1.0 forward.
- The shuffles overstate the false rate. Their peaks gather on the path of one bright asteroid across the chip (y 290 to 380; the spot (58, 371) of the original reversed peak belongs to it) and at the chip edge. Shuffling brings pieces of such a trail together that the real time order keeps apart.
- One point for worker E: the shuffles give reversed peaks of z 8.5 and 8.1 at (845, 1740) and (809, 1741), close to the forward peak (784, 1742), z 8.4, that E lists as "second choice for TNO-8". A place that gives peaks in shuffled data may hold residue. That peak needs a look at the star image before it is used. The peak at (336, 1813), z 11.3, has no such companion.

**Fast range.** Shuffled forward: 91 peaks in three runs; shuffled reversed: 37. With no real object able to add up, the forward search still finds 2.5 times as many peaks as the reversed one, and 52 of the 91 are at 14 px/day and more against 15 of 37. None of the shuffled forward peaks lies on the track of the one bright known object of the field, and 7 of 91 lie on the bright asteroid's trail. **So the forward surplus of the fast range is made by something that moves forward for hours to days and is not an object in the window: asteroid light.** The original forward count of this field (21, one known) is below the shuffled forward mean (30), so it needs no real object at all.
- The shuffle overstates here too (pieces of trails), so 30 is an upper estimate of the false forward rate at 6.5 in this field, and 12 to 15 (reversed) is a lower one.
- At z >= 7.5 the shuffles give 2 forward peaks in three runs (0.7 per run) and no reversed one; the original has 3 unexplained forward peaks.

First design, kept for the record in `shuffle_s0007_1_4_first_design.json`: blocks of equal time. Blocks beside the orbit gap have fewer bins, so some bins were used twice, which raised all counts (fast shuffle: 48 forward, 25 reversed). Not used.

**Mask test** (`maskrun.py`, `mask_s0007_1_4.json`): same field, fast range, every catalogued asteroid brighter than V 21.5 and faster than 18.5 px/day set to zero within 4.5 px (4,856 objects, 6.2% of the pixels per bin), then the same search. Forward 18 / 5 / 4, reversed 22 / 5 / 2 (before: 21 / 4 / 4 and 15 / 2 / 0). **This says little:** this field had no forward surplus at 14 px/day and more to begin with (9 against 10), and the reversed count rose, with new peaks on the bright asteroid's trail (my guess: the local-S/N scaling sees smoother surroundings once pixels are zeroed; not checked). The test should be repeated on a field with a clear surplus (S2 1-3, S7 1-3, S9 1-3) before masking is adopted as a fix.

## 6. Other checks

- **Threshold fixed beforehand:** yes. z >= 7.5 is in the first committed `PROTOCOL.md` (3b8663f, 08:41 UTC); the first survey field files were committed from 10:49 UTC. Cuts changed after 08:41 (local S/N 10:02, bound orbits 10:14, slow segment test 10:46); each is recorded in the protocol, and the last one reached some fields only as a recut (mistake 4).
- **Injections:** `search/inject.py` puts in forward orbits only (line 22; `backward=True` is for a separate test), and recovery is counted in the forward search. They do not test whether noise behaves alike in both directions, so they say nothing on this question.
- **Double archive files** (asked by the session lead): mistake 5.

## Mistakes and weak points, with file and line

1. **`PROTOCOL.md`, section "Thresholds", last bullet** ("The reversed search is a fair null for noise and star residuals ... faint asteroids move the forward way and add only to the forward count. The known-object check has to carry that part"). The known-object check cannot carry it: it finds objects inside the speed window. The surplus comes from asteroids faster than the window that cross a track for a few hours. `tools/d` reports a crossing only for V < 17 (class CROSS); the ones that make the bulk are V 19 to 22. Consequence: the rule in the same section, "a forward peak is strong only if the pooled reversed searches expect fewer than 0.1 peaks at its z", understates the false rate in the fast range, by a factor that grows with z (about 1.5 at 6.5, 6 at 7.25 to 7.5, at 14 px/day and more).
2. **`search/clean.py` line 56** masks known asteroids only if V < 19 (and faster than 20 px/day). Asteroids of V 19 to 21.5 stay in the cube; one of V 19.5 has about 3.5 sigma per bin and pixel, under the 5 sigma clip (line 14, `clip=5.`). This is the source of the faint-asteroid effect.
3. **`search/clean.py` line 86**, mask radius: 12 px for V < 10, 8 px for V < 13, 5 px for V < 15, 3.6 px for V < 17, 2.6 px fainter. Too small for the bright ones: 9 of 35 unexplained forward and 5 of 8 reversed fast peaks at z >= 7.5 lie within 3 px of the path of an asteroid brighter than V 17; eleven of the fourteen asteroids are V 12.2 to 13.8. So most reversed peaks at 7.5 are asteroid residue as well, and the reversed count is not a count of noise peaks.
4. **Mixed code versions in the pooled slow counts.** Fields run at 35ee0c5 keep the old slow segment test in their JSON `good` flags; later fields use 0af6b87. With the current test (`search/cuts.py` line 17) applied to all saved peaks (`recut.py`; peaks that pass only now have no local S/N scaling) the slow counts at z >= 7.5 become forward 106 (stored: 100) and **reversed 19 (stored: 6)**. The 13 added reversed peaks are in S22 1-3 (9) and S13 1-3 (4), in the patches workers C and E call residue. S22 1-3 slow then has 10 reversed peaks at 7.5, one short of the `noisy` flag. `results/pooled.json` should say which rule each field used; the clean way is to rerun those fields or apply the local scaling to the added peaks.
5. **Double archive files, Sector 2** (found by the session lead, confirmed here). `search/load.py`, `frames()`, line 52, takes every key ending in `ffic.fits`. For S2 1-3 the archive lists 1543 keys; 298 are a second copy of an exposure (names one second apart, days 21.2 to 27.4 of the sector), and the field JSON says `frames: 1543`. **Of the 31 CCD-sectors searched so far only Sector 2 has doubles** (`doubles.py`, `doubles.csv`; keys listed, no images read). Effect, from the code: both copies are averaged into the same 1 h bin (`one_bin`, line 95, `acc / m`), so the bin holds the photons of two frames. The noise of a bin is not derived from the number of frames: line 96 stores the median single-frame noise without dividing by the count; `clean.block()` (lines 47 to 49) then measures each bin's spread from its own residuals and rescales it; `stack.noise()` sets the z unit from random tracks. So the doubles **do not change the weights or the z scale**, and they add no false peaks in either direction. Wrong is only the frame count in `meta.json` and the field JSON. Not checked on pixels: how much the two copies differ.
6. **`search/known.py` line 508** (`match`: 6 px and 0.5 px/day at the reference time) missed 2026 DB72 on a z 6.97 slow peak in S9 1-3. Worker D's tool, which would find it, runs only from z 7.0 (`tools/d/field_check.py` line 18, default `zmin = 7.`). Worker E reports the same kind of miss (2025 NP607). The known-object check of the linking list (z 6.5 to 7) is therefore incomplete.
7. **`search/report.py` line 46**: known objects are matched for forward peaks only, so the lead's code does not flag a reversed peak on the residue of a bright mover (worker D's tool does).
8. **The shuffle test is not a clean null either** (my own tool): it keeps asteroid light, which is wanted, but it also joins pieces of bright trails. Treat its counts as upper estimates.

## What to do (suggestions, not done here)

- For the fast range, estimate false forward peaks from **forward searches of block-shuffled cubes** (three or more shuffles per field, about 4 minutes each once the cube is cleaned), not from the reversed count. Report both.
- Raise the mask radius for asteroids brighter than V 15, and test masking down to V 21 on a field with a clear surplus. Compare forward, reversed and injection recovery before and after.
- Until then: treat fast forward peaks below about z 9 at 14 px/day and more as not supported by the reversed count, and run `crossing.py` (or worker D's tool with the CROSS limit at V 21.5) on every candidate.

## What was not checked

- No image of any peak was looked at. Worker verdicts quoted above are theirs.
- The crossing test uses catalogued asteroids only, within 1.5 px (3 px in the second pass). Fainter and uncatalogued ones are not counted.
- The mask test was run on one field without a surplus; the fix is not proven.
- Shuffle test: one field (galactic latitude 14 deg), three fast and six slow shuffles. Not repeated on a sparse field or at latitude 24 deg.
- Latitude 24 deg rests on the three gate fields, which were used for tuning.
- Scattered light and pointing drift were not tested apart from asteroids. In the slow range the shuffle shows no forward preference, which argues against them there. In the fast range the crossing result is tied to catalogued asteroid positions, which scattered light cannot imitate; a further forward-moving residue beside it is not excluded.
- The slow-range crossing test was not run.
- The geometry columns of Sectors 30, 50, 59 and 73.
- `CORRECTIONS.md` on `checker` was read at 12:24 UTC (round 10) and at 14:20 UTC (round 15); nothing in rounds 11 to 15 is about the reversed counts. Its round 9 (corner peaks fail the cuts in both directions) agrees with the edge numbers here.

## Files

- `collect.py` -> `table.csv`; `excess.py` (sums, Poisson tests, speed split); `unexplained.py` -> `unexplained_7.5.csv`; `clumps.py`; `recut.py`.
- `asteroids.py`, `ast_summary.py` -> `asteroid_counts.csv`, `asteroid_matches.csv`; `crossing.py`, `cross_summary.py`, `cross3_summary.py`.
- `shuffle.py` -> `shuffle_s0007_1_4.json` (and `..._first_design.json`); `maskrun.py` -> `mask_s0007_1_4.json`; `doubles.py` -> `doubles.csv`.
- Outside the repository, `/home/user/work-r/reversed/`: MPC orbit file and cache, JSON exports of the branches, the peak list (`peaks.json`), crossing results, logs.
- The field run wrote `known/s0007_c1_ccd4.json` (in `.gitignore`). `data/s0007_1_4/` was removed after the run.

---

# Addition, 14:22 to 15:25 UTC: mask test on two fields with a clear surplus

Asked by the session lead after the report above. Rule written first: `mask_rule.txt` (14:22 UTC, before S2 1-3 was loaded). Driver `maskfield.py`, summary `maskfield_summary.py`, results `maskfield_s0002_1_3.json` and `maskfield_s0007_1_3.json`. Fast range only, 3 cores.

## Verdict under the rule: NOT working as a full fix. About half of the surplus goes away.

- Masking every catalogued asteroid brighter than V 21.5 removes **55% of the forward surplus** at z >= 6.5 and 14 px/day and more (two fields together: forward minus reversed 38 before, 17 after). The forward count there falls from 60 to 34, the reversed one from 22 to 17. The forward count stays above the reversed one by more than the Poisson error in both fields, so condition (a) fails.
- The controls survive: the S2 source keeps z 28.7 to 28.4 (-1%); 2018 RR2 goes from 25.8 to 27.5 (+6%; before local scaling 29.2 and 29.2).
- The enlarged masks around bright asteroids do harm as I built them (zeroing after the matched filter): new peaks appear along the trail of a bright asteroid. In S2 1-3 the forward count at z >= 7.5 rose from 1 to 6, and 3 of the 5 new peaks lie on the trail of (237) Coelestina (V 12.9, 20 px mask). Reason, seen in the numbers: the local-S/N scaling (`search/report.py`, `localise()`, line 27) measures the roughness of the stacked surroundings; zeroed pixels look smooth, so the scaling no longer pulls these peaks down (their z equals the value before scaling).
- **The second null agrees with the first report:** in block-shuffled cubes of both fields the forward search at 14 px/day and more finds as many peaks as in the real data or more (S2 1-3: 36 and 47 against 30; S7 1-3: 33 against 30), while the reversed search finds 10 to 12, as in the real data. So the whole forward count at these speeds needs no real object, and the shuffled forward search, not the reversed one, measures the false rate.

## Counts

Peaks that pass the cuts; forward peaks named by `search/known.py` left out. Each cell: below 14 px/day / 14 px/day and more.
My "before" runs reproduce the workers' files (S2 1-3: the same 44 forward and 21 reversed peaks as worker B, to two decimals in z; S7 1-3: 34 and 20 as worker D).

**S2 1-3** (6,324 objects masked, 8.5% of the pixels per bin)

| Run | forward z >= 6.5 | reversed z >= 6.5 | forward z >= 7.5 | reversed z >= 7.5 |
|---|---|---|---|---|
| before | 8 / 30 | 11 / 10 | 0 / 1 | 1 / 0 |
| after, rule mask (V < 21.5, bright radii enlarged) | 14 / 16 | 8 / 8 | 3 / 3 | 2 / 1 |
| after, faint only (V 15 to 21.5; post hoc) | 9 / 15 | 6 / 8 | 0 / 3 | 1 / 0 |
| shuffle 1 (no mask) | 12 / 36 | 5 / 12 | 3 / 0 | 1 / 0 |
| shuffle 2 (no mask) | 14 / 47 | 9 / 10 | 1 / 1 | 2 / 0 |

Controls: source at (1545.5, 1356.0): z 28.66 before, 28.39 after (both masks). (606653) 2018 RR2: 25.81 before, 27.46 after (before local scaling: 29.21 and 29.16). The other known objects of the field: P/2012 B1 11.6 to 11.7, 2018 PR175 11.0 to 14.5 (before scaling 14.2 to 14.7), 2020 RR5 13.9 to 13.4, 2019 TG3 13.0 to 12.6, 2012 RQ22 7.8 to 8.1.
Rule: (a) after masking F = 16, R = 8 at 14 px/day and more; difference 8, Poisson error 4.9: **fails**. (b) reversed, all speeds: 21 to 16, -24%: **fails** the 10% line, but the change is 5 with a Poisson error of 6, so this is not evidence of a change. (c) both controls within 10%: **passes**. Surplus at 14 px/day and more: 20 before, 8 after: **60% went away**.

**S7 1-3** (4,786 objects masked, 6.4% of the pixels per bin; no asteroid brighter than V 13 here)

| Run | forward z >= 6.5 | reversed z >= 6.5 | forward z >= 7.5 | reversed z >= 7.5 |
|---|---|---|---|---|
| before | 4 / 30 | 8 / 12 | 1 / 2 | 1 / 0 |
| after, rule mask | 8 / 18 | 12 / 9 | 2 / 1 | 0 / 0 |
| after, faint only (post hoc) | 7 / 17 | 8 / 8 | 1 / 0 | 0 / 0 |
| shuffle 1 (no mask) | 10 / 33 | 16 / 12 | 0 / 0 | 0 / 0 |

Control (not named in the rule; the only strong source of the field): the peak at (1910.4, 1125.2), which worker D ties to 2026 EH139: z 10.58 before, 10.03 after (-5%). `search/known.py` does not name it, so it is inside the forward counts below 14 px/day in every row.
Rule: (a) F = 18, R = 9; difference 9, Poisson error 5.2: **fails**. (b) reversed 20 to 21, +5%: passes. (c) control -5%: passes. Surplus 18 before, 9 after: **50% went away**. The two forward peaks at z >= 7.5 and 14 px/day and more that the workers called star residue and a crossing of Thusnelda are gone after the faint-only mask and one is left after the rule mask.

**Both fields together, z >= 6.5, 14 px/day and more:** forward 60, reversed 22 before; 34 and 17 after the rule mask (surplus 38 to 17, 55% gone); 32 and 16 after the faint-only mask (surplus 38 to 16, 58% gone). After masking almost all peaks are different ones (S2 1-3: 6 of 38 forward and 3 of 21 reversed peaks stay in place), so the before and after counts are nearly independent samples: the forward drop is 26 +- 10, the reversed drop 5 +- 6.

## What this shows and what it does not

- Shown: taking out catalogued asteroid light lowers the forward count at high speed by about 43% (60 to 34) and leaves the reversed count unchanged within its error. That is the direct test the first report lacked, and it agrees with the crossing statistics there (about two thirds of the surplus sat on a catalogued crossing).
- Not shown: that masking to V 21.5 makes forward equal reversed. About half of the surplus is left (34 against 17, 2.4 times the Poisson error). I did not test where it comes from. Candidates: asteroids of V 21.5 to 23 (catalogued ones to V 22.5 were in the crossing test but not in the mask), uncatalogued ones, and light beyond the 4.5 px mask radius.
- The post hoc split (mask without the enlarged bright radii) gives the same reduction at 14 px/day and more and avoids the trail peaks. It was chosen after seeing the first result, so it is a description, not a test.
- One peak to note in S2 1-3: (1522, 1089), 17.7 px/day, z 7.35 before, 8.07 and 7.85 after the two masks. It is the only unexplained peak that stays in place and grows. One sector, still a peak; it should get the usual checks.
- Not done: S9 1-3; injections with the mask (the loss of depth from 6 to 9% masked pixels is not measured; the known objects lose or gain a few percent); masking inside `search/clean.py` before the star subtraction, which is where a real fix belongs; a `localise()` that ignores masked pixels.

## Advice

1. For the fast range, state the false rate from **forward searches of block-shuffled cubes**. In the three fields tried (S7 1-4, S2 1-3, S7 1-3; six shuffles) it gives 26 to 61 forward peaks per field at z >= 6.5 where the reversed search gives 11 to 28, and at z >= 7.5 seven forward peaks in six shuffles (1.2 per field) against three reversed (0.5 per field). It overstates somewhat (it joins pieces of bright trails).
2. Do not adopt the mask of this test as it is. If asteroids are masked, mask them in `clean.py`, keep the bright radii as a separate change, and make the local-S/N measure skip pixels without weight. Then repeat this test with injections.
3. The statements of the first report stand: fast forward peaks near the threshold at 14 px/day and more are not supported by the reversed count.

---

# Addition, 15:27 to 15:31 UTC: the S2 1-3 peak at (1522, 1089)

Asked by the session lead. Light work only; the cubes of S2 1-3 were already deleted, so nothing was stacked again.

**Plain answer: it looks like one more peak of the false class, not a case for follow-up of its own.** I flagged it because it stayed in place and grew after masking. That was too strong: all five weak forward peaks that stayed in place after masking grew by 0.2 to 0.7 (7.16 to 7.40, 6.82 to 7.37, 6.69 to 7.12, 6.67 to 7.34, and this one 7.35 to 8.07 or 7.85). Peaks that fell dropped out of the list, so growth among the survivors is a selection effect.

What the files say (worker B's `s0002_1_3.json` and `s0002_1_3_known.json`, my crossing and mask files):
- Track: x 1522.0, y 1089.2 at BTJD 1367.82; RA 352.7061, Dec -16.2963; 17.67, 0.94 px/day (17.7 px/day, at the fast edge of the window; 18.6 units of 21 arcsec/day on the sky toward position angle 241 by worker D's tool); best distance 5.3 au from TESS (close to the near edge of the grid, 4.5 au). It crosses 480 px of the chip and stays on it.
- **Per-segment S/N before masking: 3.1, 2.0, 1.3, 3.0, 1.9, 1.2, 6.2, 0.1** (weights 73, 21, 8, 34, 60, 29, 40, 8). All positive, but one segment carries most of it: z 7.35 with it, 5.1 without (`rest`). Halves 4.9 and 5.2. That is the pattern of a noise track with one lift, not of a steady source (a steady source of z 7.35 would give about 3.8, 2.0, 1.3, 2.6, 3.5, 2.4, 2.8, 1.3).
- Per-segment S/N after masking: **not available.** `maskfield.py` did not save segments and the cube is gone. So I cannot say whether the seventh segment still dominates after the mask.
- It is below 7.5 in the survey run, so there is no picture of it (`vet` is empty). Nobody has looked at it.
- A second forward peak, z 6.67, 16.5 px/day, lies 27 px away at (1525, 1117) before masking and is gone after. Two peaks with different speeds in one spot point to a disturbed patch.
- Shuffles: none at this place (nearest: (1561, 1051), z 6.8, in shuffle 1).
- **Crossing dose** from catalogued asteroids within 1.5 px of the path: 0.17 (one crossing: (159720) 2003 AJ90, V 19.9, 43.7 px/day, 0.10 day). Shifted paths: 0.12, 0.38, 0.36, 0.17. Ordinary; a dose of 0.17 is about 0.2 in z. So the catalogue does not explain the strong seventh segment, and masking it would not be expected to lower z much, which fits.
- **Known objects:** none. My generous cross-match with the MPC file of 24 December 2026 has no object on or along the track; the field has no catalogued object at 18 to 22 px/day at all. Worker D's tool: no object, no reported object, no unlinked tracklet. **JPL sb_ident** (today, geocentre, 2018-09-06 07:37:36 UTC, 0.25 deg half-width, which covers the TESS parallax of at most 0.03 deg at 5 au): 12 asteroids, the nearest 455 arcsec away, all moving 35 to 45 px/day; no comet. No match. Result saved outside the repository (`/home/user/work-r/reversed/sbident_s2_1522_1089.json`).
- If it were real: about 6.3 au from the Sun, V about 22.3 by the z scale of the field (not measured), so H about 14.7. A second sector: **skipped.** `search/orbit.py` `predict()` needs the orbit sample from `posterior()`, which needs the cube.

What would settle it cheaply, if someone has the S2 1-3 cube again: the standard picture (`vet.picture`) and worker E's independent stack on this track; and the segments after masking. Without those, treat it as it is: a z 7.35 peak (below the follow-up threshold) at 17.7 px/day, in the speed band where the forward search has a surplus of false peaks.

Not checked: the pixels; the star image along the path; the after-mask segments; any other sector or ground archive.
