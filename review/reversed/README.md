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


---

# Addition, 16:05 to 16:39 UTC: every fast-range forward peak at z >= 7.5 without a known object, all branches

Asked by the session lead for the final report. Branches read at 16:04 UTC (`git fetch`): all that hold field files (lead, survey-b, c, d, e, h, j, m, n, linker and the session branches; each field counted once). `collect.py ... all` -> `table_all.csv` (246 field runs: 120 fast, 126 slow). `peakrows.py` and `survivors.py` -> **`fast_peaks_7.5.csv`, 195 rows**, one per peak, with: field, x, y, speed, z, crossing dose from catalogued faint asteroids within 1.5 px of the path and the mean dose of four shifted paths, the brightest asteroid of V < 17 that passes within 3 px, the share of the signal in the strongest of eight segments, whether worker D's known-object tool was run on the field, the follow-up state, and a worker's note found by text match (automatic; it can pick a wrong line).
State comes from `results/OBJECTS.md` on lead (14:38 UTC), `STATUS.md` on lead (14:50), `SUMMARY-FABLE.md` (15:46), `SUMMARY-G.md` (15:44) and `REVIEW-S11-FABLE.md` on fable-s11. Words: confirmed, linked, known, not seen, none. "none (rejected: ...)" is a peak that a worker has thrown out as residue; "none (open: ...)" is on the lead's list of open peaks.

"Without a known object" here means: not named by `search/known.py`, and not MATCH, NEAR or REPORTED in worker D's tool **where that tool was run. It was not run on 56 of the 120 fast fields**, so some of the 195 may be objects that only D's wider lists hold.

## The 195 in numbers

| | all | below 14 px/day | 14 px/day and more |
|---|---|---|---|
| rows | 195 | 85 | 110 |
| state confirmed / linked / known | 1 / 6 / 1 | 1 / 3 / 1 | 0 / 3 / 0 |
| state not seen | 2 | 0 | 2 |
| rejected by a worker as residue | 26 | 15 | 11 |
| asteroid brighter than V 17 within 3 px | 27 | 12 | 15 |
| one faint-asteroid dose over 0.3 on the path | 58 | 16 | 42 |
| mean dose on the path (shifted paths) | 0.30 (0.16) | 0.19 (0.13) | 0.39 (0.18) |
| strongest segment holds 35% or more | 38 | 15 | 23 |
| state none, not rejected, no bright asteroid | 145 | 60 | 85 |

Of the 195, 153 are between z 7.5 and 9, and 97 of those are at 14 px/day or more.

## Rows with z >= 9 (42 of the 195; all rows are in the CSV)

| Field | x, y | px/day | z | dose (shifted) | bright asteroid within 3 px | strongest segment | state |
|---|---|---|---|---|---|---|---|
| s0001_1_2 | 89.7, 635.1 | 9.7 | 33.1 | 0.0 (0.01) | none | 0.17 | none |
| s0029_1_1 | 874.7, -0.7 | 9.6 | 30.2 | 0.0 (0.02) | none | 0.23 | none |
| s0002_1_3 | 1545.5, 1356.0 | 15.6 | 28.7 | 0.83 (0.17) | none | 0.15 | linked (S2, S43, S44; STATUS lead) |
| s0011_1_4 | 973.4, 1831.6 | 13.2 | 27.0 | 0.02 (0.11) | none | 0.21 | linked (S11 and S37); review on fable-s11: undecided, not confirmed |
| s0037_1_2 | 375.5, 1525.5 | 12.3 | 23.4 | 0.0 (0.05) | none | 0.17 | linked (second sector of the S11 1-4 object; same caveat) |
| s0028_1_3 | 1479.7, 1957.5 | 8.9 | 14.9 | 0.09 (0.06) | none | 0.19 | none (open: Clean point source. No ZTF image. DECam rule by session G pushed 14:11) |
| s0027_1_4 | 80.4, 1173.7 | 11.8 | 13.7 | 0.0 (0.15) | none | 0.22 | none (rejected: Probably a streak along the detector columns. A source on top of it is) |
| s0020_1_2 | 737.8, 731.7 | 8.6 | 13.1 | 0.03 (0.03) | none | 0.18 | none |
| s0036_1_3 | 767.4, 1158.6 | 14.9 | 12.9 | 0.17 (0.1) | none | 0.43 | not seen (rejected: Broad, dark lobes, uneven. Not seen in 16 ZTF images that would show i) |
| s0020_1_4 | 2037.6, 731.5 | 16.6 | 12.6 | 0.03 (0.23) | (87) Sylvia V 12.3, 0.32 d | 0.39 | none (rejected: Residue of asteroid (87) Sylvia.) |
| s0028_1_3 | 194.3, 1343.6 | 17.9 | 12.2 | 0.02 (0.2) | none | 0.18 | none (open: Clean point source, 17.9 px/day. DECam rule by session G, no result. S) |
| s0032_1_3 | 1499.5, 546.3 | 18.4 | 12.1 | 0.07 (0.04) | (201) Penelope V 12.1, 0.34 d | 0.35 | none (rejected: Residue of (201) Penelope.) |
| s0047_1_1 | 1366.5, 617.3 | 8.5 | 12.0 | 0.11 (0.03) | none | 0.25 | none (open: Not vetted, no picture note, no known-object check on file.) |
| s0036_1_4 | 1707.7, 2035.2 | 14.0 | 11.6 | 0.24 (0.05) | (409) Aspasia V 11.1, 0.14 d | 0.32 | none (rejected: CCD edge, smear, asteroid (409) Aspasia crosses.) |
| s0046_1_4 | 720.6, 975.5 | 8.3 | 11.4 | 0.0 (0.33) | none | 0.23 | none |
| s0019_1_1 | 1839.7, 1506.5 | 17.2 | 11.2 | 0.0 (0.03) | none | 0.17 | none (one sector; ZTF does not decide) |
| s0036_1_4 | 792.1, 791.9 | 11.7 | 10.9 | 0.21 (0.13) | none | 0.22 | none (open: Clean point source. No match in six lists. Ground search running (work) |
| s0011_1_2 | 223.9, 1537.9 | 16.6 | 10.5 | 0.0 (0.04) | none | 0.25 | none |
| s0003_1_2 | 1000.6, 1441.9 | 8.4 | 10.4 | 0.0 (0.02) | none | 0.2 | none |
| s0032_1_3 | 835.7, 556.9 | 12.3 | 10.3 | 0.37 (0.13) | (201) Penelope V 12.1, 0.11 d | 0.34 | none (rejected: Residue of (201) Penelope.) |
| s0006_1_4 | 959.9, 1071.9 | 9.6 | 10.0 | 0.15 (0.13) | none | 0.17 | confirmed (STATUS lead) |
| s0009_1_1 | 313.4, 692.8 | 8.2 | 9.9 | 0.0 (0.02) | none | 0.2 | none |
| s0009_1_4 | 699.8, 810.0 | 12.6 | 9.9 | 0.06 (0.08) | (85) Io V 12.4, 0.23 d | 0.34 | none (rejected: Residue of asteroid (85) Io.) |
| s0003_1_3 | 315.1, 432.0 | 18.2 | 9.8 | 0.37 (0.27) | none | 0.21 | not seen (DECam, worker C) |
| s0012_1_4 | 529.3, 703.4 | 10.4 | 9.8 | 0.0 (0.4) | none | 0.2 | none (open: Clean point source. Session K not run. No follow-up claimed.) |
| s0001_1_2 | 682.5, 604.6 | 6.0 | 9.7 | 0.1 (0.11) | none | 0.16 | none |
| s0017_1_1 | 1156.9, 1519.9 | 7.2 | 9.6 | 0.0 (0.04) | none | 0.21 | none |
| s0018_1_2 | 170.5, 2029.1 | 7.8 | 9.6 | 0.0 (0.02) | none | 0.2 | none |
| s0020_1_4 | 1546.8, 200.2 | 14.4 | 9.5 | 0.21 (0.29) | (363) Padua V 13.0, 0.20 d | 0.41 | none (rejected: Residue of asteroid (363) Padua.) |
| s0032_1_3 | 1044.5, 562.7 | 7.9 | 9.5 | 0.08 (0.2) | (201) Penelope V 12.1, 0.17 d | 0.46 | none (rejected: Residue of (201) Penelope.) |
| s0033_1_4 | 1252.7, 335.0 | 13.9 | 9.5 | 0.3 (0.21) | none | 0.31 | none (rejected: Residue: steps, dark patches, wide.) |
| s0036_1_2 | 886.7, 734.9 | 9.9 | 9.5 | 0.05 (0.01) | none | 0.19 | none (open: Field finished at 14:36. Not vetted, no known-object check yet.) |
| s0046_1_4 | 826.4, 1149.0 | 8.8 | 9.3 | 0.54 (0.4) | none | 0.23 | none |
| s0001_1_3 | 676.8, 1697.3 | 17.0 | 9.1 | 0.0 (0.08) | none | 0.23 | linked (linked candidate (one sector + one night by others)) |
| s0009_1_3 | 767.2, 1800.8 | 11.4 | 9.1 | 0.54 (0.17) | none | 0.57 | none (rejected: Smeared; the signal comes from the last two days.) |
| s0019_1_2 | 848.3, 803.2 | 6.9 | 9.1 | 0.03 (0.0) | none | 0.28 | linked (three sectors; STATUS lead) |
| s0027_1_3 | 2034.9, 755.9 | 7.7 | 9.1 | 0.48 (0.1) | (454) Mathesis V 12.8, 0.14 d | 0.34 | none (rejected: One step beside a bright streak at the CCD edge.) |
| s0034_1_3 | 1074.7, 8.7 | 18.0 | 9.1 | 0.25 (0.06) | none | 0.35 | none (rejected: Star residue at the CCD edge.) |
| s0046_1_4 | 677.8, 1736.9 | 17.5 | 9.1 | 1.76 (0.51) | none | 0.23 | none |
| s0061_1_4 | 2042.7, 1132.9 | 11.8 | 9.1 | 0.17 (0.06) | (732) Tjilaki V 14.1, 0.16 d | 0.35 | none |
| s0001_1_1 | 1338.5, 470.8 | 7.3 | 9.0 | 0.0 (0.01) | none | 0.17 | none |
| s0073_1_4 | 417.7, 1790.3 | 7.3 | 9.0 | 0.01 (0.06) | none | 0.24 | none |

Two rows above 15 have had no follow-up on file in the summaries I was told to read: S1 1-2 (89.7, 635.1), z 33.1 (worker M: unmatched, very bright, leaves the chip) and S29 1-1 (874.7, -0.7), z 30.2 (at the chip edge). They need the known-object tool and a picture before anything is said about them.

A correction to my first report: I wrote that the S7 1-4 slow peak at (784, 1742) "may hold residue" because shuffled data gave peaks near it. `SUMMARY-FABLE.md` now lists it as confirmed from the ground (DECam, three nights passing the rule). The shuffle hint was wrong for that peak.

## Two numbers for the report

**(1) Fast range, 120 fields.**
- Shuffle rate of false forward peaks at z >= 7.5: 7 peaks in 6 shuffles of 3 fields = 1.2 +- 0.4 per field (Poisson error of 7 counts only; three fields cannot show how much it varies from field to field). By speed: 4 below 14 px/day (0.7 +- 0.3 per field), 3 at 14 px/day and more (0.5 +- 0.3).
- Expected false forward peaks in 120 fields: **140 +- 53** (below 14 px/day: 80 +- 40; 14 px/day and more: 60 +- 35).
- Found, forward, no known object: **195** (85 below, 110 at 14 px/day and more). The reversed search found 44 (24 and 20).
- So the shuffle rate accounts for most or all of the 195 within its error; the reversed count accounts for less than a quarter. At 14 px/day and more the count found (110) is above the shuffle expectation (60 +- 35) by 1.4 times its error, which fits a shuffle rate measured on three fields without a Trojan cloud or many bright asteroids.
- The shuffle rate overstates where a bright asteroid trail is in the field (two of the seven shuffled peaks, z 9.8 and 11.9, sit on one such trail), and it was measured on 30-minute sectors only.

**(2) Slow range, 126 field runs.**
- Reversed: 44 peaks at z >= 7.5 = 0.35 per field. (Stored flags; fields run before 10:46 UTC still use the older slow cut, see mistake 4 of the first report.)
- Shuffle: one field only (S7 1-4, six shuffles): 6 forward peaks = 1.0 +- 0.4 per field, and 14 reversed = 2.3 per field. That field has a bright asteroid trail that makes most of them, so I do not take 1.0 as the survey rate.
- Found, forward, no known object: **86.** Expected false ones: 44 +- 7 from the reversed rate (excess 42 +- 11); up to 126 +- 51 if the one-field shuffle rate held everywhere, which I doubt.
- The slow range showed no forward preference in the shuffle test, so the reversed rate is the better estimate there: about half of the 86 are expected to be false, about half real or known only to lists not checked. By z: reversed peaks stop at 8.9; 25 of the 86 forward peaks are at z 9 or more.

## Which named fast-range objects stand on z alone

The false class reaches about z 14 in the fast range: the highest reversed peak in 120 fields is 13.3 (five reversed peaks at 9 or more), shuffled forward peaks reach 9.8 and 11.9, and forward peaks rejected by the workers as residue reach 12.1 to 13.7.

- **S2 1-3, z 28.7:** far above the false class by z alone (twice its highest value); 15.6 px/day, no bright asteroid, dose 0.83 from faint crossings that add at most about 1 to z.
- **S11 1-4, z 27 (and its S37 1-2 peak, z 23.4):** far above the false class by z alone; that makes it a real moving source in each sector, it does not settle what it is (the review on fable-s11 calls it undecided).
- **S28 1-3, z 14.9 (8.9 px/day):** above every false value seen, but only by about one unit, in a 10-minute sector where no shuffle was run: not far enough by z alone; it has in its favour a speed below 14 px/day, no asteroid on the path (dose 0.09) and even segments (strongest 19%).
- **S28 1-3, z 12.2 (17.9 px/day):** not far enough by z alone; it is inside the range of rejected artefacts and in the fast band, though with no asteroid on the path (dose 0.02) and even segments (18%).
- **S19 1-1, z 11.2 (17.2 px/day):** not far enough by z alone, and the weakest of the named ones: fast band, one sector, the second program gives 6.7 to 7.0, ZTF does not decide.
- **S6 1-4, z 10.0 (9.6 px/day):** not far enough by z alone; it stands on the ground confirmation.
- **Peak 2, S19 1-2, z 9.1 (6.9 px/day):** not far enough by z alone; it stands on three TESS sectors and the ZTF sums.
- **S17 1-4 fast, z 8.7 (16.5 px/day):** not far enough by z alone, and it is in the fast band; it stands only on the ZTF stack of one season.

Not checked in this addition: no pixels; the states are copied from the summaries named, not tested; worker notes are matched by text; sectors of 10-minute and 200-second cadence have no shuffle measurement; the 56 fields without worker D's tool.

---

# Addition, 16:40 to 16:55 UTC: the two fast peaks above z 30 without follow-up

Asked by the session lead. From the result files and catalogues only; no image was loaded. Scripts: `twopeaks.py` -> `twopeaks.json`, `link2.py` -> `link2.json`, JPL answers in `sbident_twopeaks.json`.

## Verdicts

- **S1 1-2 (89.7, 635.1), z 33.1: an unexplained bright mover that deserves follow-up now.** Not a known object in the MPC file or at JPL, not residue by the numbers on file, not an edge effect (it leaves the chip, it does not run along the edge).
- **S29 1-1 (874.7, -0.7), z 30.2: an unexplained bright mover that deserves follow-up now.** Same result. It runs along the bottom rows of the chip and dips off it in the middle of the sector, but its numbers are those of a steady point source, and the edge rows do not make such peaks in this pipeline (below).
- **They may be one body.** Same speed (9.7 and 9.6 px/day), same distance (11.7 and 12.3 au from TESS), same brightness (V about 20.1 and 20.5), 25 months apart. A crude two-body test (no fit) finds a bound orbit that carries the Sector 1 track to within 0.04 to 0.08 deg of the Sector 29 track at its start, middle and end. This is a lead, not a link: see the limits below. The linker session should fit it properly.

## Numbers

| | S1 1-2 | S29 1-1 |
|---|---|---|
| z after / before local scaling | 33.1 / 84.1 | 30.2 / 52.5 |
| speed, best distance from TESS | 9.69 px/day, 11.7 au | 9.55 px/day, 12.3 au |
| V from the summed flux (pipeline) | 20.1 | 20.5 |
| S/N in 8 segments | 31.0, 31.6, 30.9, 34.7, 33.3, 36.1, 23.9, 0 | 23.1, 28.1, 20.3, 2.5, 11.8, 23.5, 20.1, 5.6 |
| weight in 8 segments | 81, 74, 79, 73, 75, 83, 45, 0 | 62, 57, 47, 2, 10, 49, 52, 21 |
| on the chip | 83% of the sector (BTJD 1325.3 to 1348.3), then off at x < 0 | 75% (my parabola through start, middle, end); off the bottom edge around mid-sector |
| point-source shape, odd / even bins, first / last half | 0.93; 34.8 / 35.9; 38.1 / 32.4 | 0.95; 33.4 / 32.4; 36.3 / 29.3 |
| crossing dose, faint asteroids within 1.5 px (shifted paths) | 0.00 (0, 0.04, 0, 0) | 0.00 (0.05, 0.01, 0, 0) |
| asteroid brighter than V 17 within 6 px | none | none |
| planets (deg from the track) | Mars 25, Neptune 38, Saturn 50, Jupiter 93 | Neptune 31, Saturn 51, Mars 53, Jupiter 57 |
| ecliptic longitude, latitude | 316.7, -26.5 | 338.5, -29.8 |
| worker D's tool on the field | not run | run: no object |

The segments follow the weights in both. A steady source with the z before local scaling would show 33.6, 32.0, 33.2, 31.9, 32.2, 33.9, 25.0, 0 in S1 1-2 (seen: 31.0, 31.6, 30.9, 34.7, 33.3, 36.1, 23.9, 0) and 23.9, 22.8, 20.7, 4.5, 9.4, 21.3, 21.9, 13.8 in S29 1-1 (seen: 23.1, 28.1, 20.3, 2.5, 11.8, 23.5, 20.1, 5.6; the last segment is low). Neither peak has one dominant segment (strongest share 17% and 23%).

## (1) MPC file, along the whole track (`twopeaks.py`)

MPC orbit file of 24 December 2026 plus the JPL comet list the survey loader reads (3,574 comets), every object on the chip, distance to the peak's path at every 6 hours:
- S1 1-2: no object stays near the path. Smallest median distance over the sector: 102 px (2014 SR404, V 23.9, 44 au, 3.3 px/day). No object is within 5 px for more than 0.25 day (one V 23.8 main-belt asteroid). Nothing in the field moves at 5 to 15 px/day brighter than V 21.4.
- S29 1-1: smallest median distance 82 px ((709354) 2013 AS49, V 20.8, a Trojan at 25.5 px/day). No object within 5 px at any time.
So neither is a catalogued object, and neither is a faster or slower known object followed for part of the sector.

## (2) JPL sb_ident (today; geocentre; box of 0.5 deg half-width; start, middle and end of each track)

- S1 1-2: 4 to 9 asteroids per box after the second pass, nearest 535 to 1153 arcsec away, all at 30 to 41 px/day except 2014 SR404 (823 arcsec away, 3.1 px/day, V 23.9). **No comet in any box.**
- S29 1-1: 6 to 8 asteroids per box, nearest 658 to 870 arcsec away, at 31 to 56 px/day; the slowest in a box are the Trojans (5254) Ulysses (V 16.3, 20.3 px/day, 1405 arcsec away) and 2013 AS49 (19.9 px/day, 1418 arcsec). **No comet in any box.**
The box covers the TESS parallax (at 12 au at most 45 arcsec).

## (3) Edges

Fast range, all 120 fields, peaks that pass the cuts and whose path (start, middle or end) comes within 5 px of a chip edge or leaves the chip:
- Reversed: 541 peaks from z 6.5; 13 at z >= 7.5, 3 at z >= 9, **none at 15 or more**; the highest is 13.3 (S2 1-2, chip corner).
- Forward: 57 at z >= 7.5 and 10 at z >= 15. Of the 16 forward ones at z >= 12, eleven are known objects found blind (comets C/2016 X1, C/2012 K1, C/2014 F3; Centaurs Thereus, 2013 XZ8, 2018 RR2 and others), three are cases already on the lists (S20 1-4 residue of Sylvia, S27 1-4 streak, S28 1-3 at 12.2), and two are these peaks.
- Peaks at the edges that **fail** the cuts reach z of several hundred in both directions (forward 47 and reversed 12 at z >= 15 among those touching an edge). That is what the edge rows produce here: strong tracks that the segment and chi-square cuts throw out. Both peaks pass those cuts (chi-square 1.5 and 14.4 for 7).
So an edge artefact at z 30 that passes the cuts has no example in the reversed searches of 120 fields. The S29 1-1 track at rows 10 to -1 still needs a look at the image; a bright-star bleed or a strap along row 0 is the one thing I cannot rule out from the files. **Not checked.**

## (4) Sky tracks (as seen from TESS; from the ground up to 45 arcsec different; places good to about 20 arcsec)

| | UTC | RA (deg) | Dec (deg) |
|---|---|---|---|
| S1 1-2 start | 2018-07-25 19:30 | 330.2579 | -40.3450 |
| S1 1-2 middle | 2018-08-08 18:00 | 329.4109 | -40.7916 |
| S1 1-2 end on chip | 2018-08-17 19:30 | 328.8121 | -41.0207 |
| S29 1-1 start | 2020-08-26 17:39 | 354.0596 | -35.2861 |
| S29 1-1 middle | 2020-09-08 20:12 | 353.2955 | -35.6046 |
| S29 1-1 end | 2020-09-21 17:39 | 352.4972 | -35.8047 |

**Both lie south of Dec -28** (-40 to -41 and -35 to -36), so ZTF cannot see them. DECam, SkyMapper and VST archives can. At V 20 to 20.5 a single DECam exposure would show it. After 17 August 2018 the first one moves off CCD 2 at x < 0; the neighbouring CCD of Sector 1 may hold the rest of its track.

## The possible link (`link2.py`)

What was done: the sky places at the start and end of the Sector 1 track, every pair of distances from 6 to 30 au, the resulting two-body orbit about the Sun carried 762 days, compared with the three places of the Sector 29 track.
- Best bound orbit: misses of 0.036, 0.050 and 0.079 deg at start, middle and end (7 to 14 px); distance from TESS in Sector 1 11.1 au (the survey fit says 11.7), predicted distance in Sector 29 12.6 au (survey fit 12.3), predicted rate 8.7 px/day (measured on the same three places 9.05). Rough elements: a about 38 au, e about 0.7, i about 28 deg, 12 au from the Sun in 2018. Do not quote these; the method is crude.
- Limits: two free numbers are set against a place on the sky, so a hit in position alone is cheap. Controls with the Sector 29 place moved by 5 and 10 deg in RA: best misses 0.27, 2.0, 3.2 and 4.2 deg; so the hit is better than the controls, but one control comes close. The growth of the miss along the Sector 29 track (0.04 to 0.08 deg) means the predicted motion is not quite the measured one. No error bars were made.
- If it is one body: V 20.1 at 12 au gives H about 9.3, a body of several tens of km or an active one. That such a body is in no list on 24 December 2026 is surprising and is itself a reason for care: check the MPC's recent circulars and the isolated tracklet file (worker D's tool, not run on S1 1-2) before anything else. Its light may be spread out, as for the Sector 11 object; the pipeline's shape number (0.93, 0.95) says point-like at TESS resolution, worker M notes a stretched image with dark lobes for the Sector 1 peak.

## Not checked

The pixels of either peak; bright stars, bleed columns or straps along the S29 path; worker D's tool on S1 1-2 (recent reports, isolated tracklets); a proper orbit fit of the pair; any ground archive; whether the neighbouring CCD of Sector 1 or other sectors hold the same source.

---

# Addition, 17:39 to 18:27 UTC: can TESS itself decide on the two bright fast peaks?

Asked by the session lead. Rule first: `bright_rule.txt` (17:39 UTC, before any prediction). Predictions `bright_predict.py` -> `bright_predict.json`. Field runs with the survey's own code `bright_run.py` -> `bright_s0029_2_4.json`, `bright_s0001_1_2.json`, `bright_s0029_1_1.json` and three pictures (`bright_*.png`).

## Verdict, in the project's words

- **Two separate peaks.** No other TESS sector among 1, 2, 27, 28, 29, 30 (cameras 1 and 2) holds the track of the one-body orbit, so TESS cannot test the link in these sectors. It is neither a linked candidate nor dropped.
- **P2 (S29 1-1) is a real source on the sky, not an artefact of the bottom rows of that chip: camera 2 saw it at the same time.** The strip of sky at the bottom edge of S29 camera 1 CCD 1 is also on S29 camera 2 CCD 4. A blind search of that chip finds one forward peak of z 12 or more in the whole field, **z 32.8 at (1184.8, 8.7), 0.2 px from the predicted place, 9.56 px/day (predicted 9.66), V 20.6 (camera 1: 20.5), no known object.** By the rule this is a pass for "P2 continues". It is the same sector and the same weeks, so it adds no second epoch and does not make a link.
- **P1 (S1 1-2):** after it leaves the chip at x < 0 it lands on no camera 1 or 2 chip of Sector 1. No test. Its picture shows a steady bright source.
- Neither is a streak or an edge artefact in the pictures. Both show the dark lobes on either side that the star subtraction leaves around a bright mover.

## Step 1: where the orbits fall (three places: start, middle, end of the sector; px)

Orbits from `review/bright2/tess_orbits.json`; TESS position from JPL (-95); WCS from one SPOC frame per CCD. Checked: all 8 CCDs of cameras 1 and 2 in Sectors 1, 2, 27, 28, 29 and 30. Only these come on a chip:

| Orbit | Field | On chip | px/day | Start | Middle | End |
|---|---|---|---|---|---|---|
| one body | S1 1-2 (the peak itself) | 82% | 9.73 | 222, 662 | 90, 634 | -43, 629 |
| one body | S29 1-1 (the peak itself) | 84% | 9.55 | 1001, 10 | 874, -1 | 752, 10 |
| one body | **S29 2-4** | 84% | 9.67 | 1059, 1 | 1185, 9 | 1309, -6 |
| S29 alone | S29 2-4 | 82% | 9.66 | 1059, 1 | 1185, 9 | 1309, -6 |
| S1 alone | S28 2-3 | 100% | 8.98 | 89, 110 | 199, 133 | 313, 137 |
| S29 alone | S1 1-2 | 100% | 7.46 | 1550, 258 | 1450, 245 | 1343, 248 |

- The one-body orbit is on no chip of cameras 1 and 2 in Sectors 2, 27, 28 and 30. Cameras 3 and 4 were not computed (they look 30 deg and more further south).
- The neighbouring CCDs of Sector 1 do not receive the S1 track after it leaves CCD 2.
- The last two rows carry an orbit from one sector over two years. Such an orbit is not fixed well enough for that (the S29-alone fit is hyperbolic), and the rule gives them no error box. For the record: S1 1-2 has no forward peak of z 12 or more except P1, so nothing strong sits at (1450, 245). S28 2-3 was not run.

## Step 2: the one test field, S29 camera 2 CCD 4

Not run by any worker before (all branches checked at 17:41 UTC). Survey code, fast range, forward and reversed, cuts and local S/N unchanged; 3,635 frames, 10-minute cadence.

| | Predicted (S29 alone; one body) | Found, blind |
|---|---|---|
| place at mid-sector | 1184.6, 8.7; 1185.3, 8.9 | **1184.8, 8.7** |
| first and last place | 1059, 1 and 1309, -6 | 1059.3, 1.3 and 1307.9, -5.5 |
| speed | 9.66; 9.67 px/day | 9.56 px/day (vx 9.56, vy -0.25) |
| z after / before local scaling | at least 20 expected | **32.8 / 65.9** |
| V, shape | 20.5 on camera 1 | 20.6, 0.95 |
| segments | | 27.8, 30.9, 27.1, 9.1, 20.9, 31.5, 21.5, 0 (weights 75, 70, 73, 24, 54, 75, 57, 0) |
| best distance | 12.3 au (camera 1 fit) | 12.7 au |
| known object (`search/known.py`) | | none |

Controls:
- Forward peaks of z 12 or more in the whole field: one, this one. Forward peaks at z 7.5 or more: two (the other: z 8.7 at (957, 8), 11.2 px/day). Reversed peaks at 7.5 or more: none. Counts at 6.5: 89 forward, 66 reversed.
- Reversed peaks within 200 px of the place: seven, all between z 6.0 and 6.4; the nearest is 50 px away.
- Chance: with one peak of z 12 or more in the field and a box of 15 px radius, the chance of a strong peak falling in the box by accident is about 2 in 10,000.
- The two cameras are separate optics and detectors. A bleed column, a strap, a ghost or a row effect on camera 1 CCD 1 cannot put a moving source at the matching sky place on camera 2 with the same brightness.
Result by the rule: **PASS for "P2 continues"** (within 15 px: 0.2 px; speed within 0.3 px/day: 0.10; z 32.8; no known object).
What it does not give: a second epoch. The same body in the same four weeks, seen twice.

## Step 3: the pictures (the survey's `vet.picture`)

- **S1 1-2, P1** (`bright_s0001_1_2_90_635.png`; my rerun gives the same peak as worker M's file, z 33.1): a bright compact source at the centre in the full sum, in odd and even bins and in each of the five sixths of the sector in which it is on the chip (29.7, 29.3, 32.7, 34.5, 28.9); the last sixth is empty because the source has left the chip. Running S/N rises steadily. S/N per bin 2 to 5 throughout, no single strong bins. Dark lobes on both sides along the track, as the cleaning leaves around bright movers. The core has a faint one-sided extension of a few pixels (toward upper left in the stamp). I cannot tell from the picture whether that is the camera's point-spread function at this place, the cleaning, or spread-out light. **A clean, steady source; not a streak; not an edge artefact.**
- **S29 2-4, P2 on camera 2** (`bright_s0029_2_4_1185_9.png`): the same look: compact core in all, odd, even and every sixth (25.0, 27.3, 15.5, 22.5, 25.8, 6.0; the low ones are where the track is at or below the chip edge), steady rise with a flat stretch while it is off the chip, dark side lobes, slightly elongated core. **A clean, steady source.**
- **S29 1-1, P2 on camera 1:** see the last lines of this section.

## What stands now

- P1: one sector, z 33.1, steady, no known object in the MPC file or at JPL. Still "a peak".
- P2: one sector, two cameras, z 30.2 and 32.8, steady, no known object. Still "a peak", but no longer open to the edge-artefact objection.
- One body: possible by the six TESS places (the measurer's fit: chi-square 5.6 for 12 numbers), not testable with these TESS sectors, and the 2019 DECam image leans against it as fitted. Open.
- Not done: sectors beyond 30 and cameras 3 and 4 for the one-body orbit (later southern cycles: Sectors 61 to 69 and 87 to 96 would be the next places to predict); S28 2-3; worker D's tool on any of these fields; any error ellipse for the orbits.

**S29 1-1, P2 on camera 1** (`bright_s0029_1_1_875_-1.png`; added 18:27 UTC; my rerun gives the same peak as worker B's file, z 30.2 at (874.7, -0.7), 9.55 px/day, the only forward peak of z 12 or more in the field): a compact, round source in the full sum, in odd and even bins (32.0 and 31.0) and in every sixth (22.6, 25.3, 9.3, 15.0, 20.9, 11.8; the third and fourth are where the track dips below the chip edge). Running S/N rises steadily with a flat stretch while the source is off the chip. Dark side lobes as in the other two pictures. No streak along the rows, no step at the edge. In the last two days the S/N per bin falls to about zero and below; I did not find out why (the end of an orbit, where scattered light is common, is my guess; not checked). **A clean, steady source; not an edge artefact.**

Summary of the three pictures: the same kind of source in all three, bright, compact, steady through the sector, with the side lobes of the star subtraction. Worker M's "stretched image with dark lobes" in Sector 1 is what the picture shows: the lobes are the cleaning; the slight stretch of the core is there in Sector 1 and on camera 2 in Sector 29, less on camera 1. Whether the light is truly spread out needs a comparison with a star or a known object at the same chip place, which was not done.

Machine: the three field directories under `data/` were removed after the runs. Finished 18:27 UTC.
