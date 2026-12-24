# Is the reversed count a fair measure of the false forward peaks?

Session R (`fable-review`), independent review, 24 December 2026, 12:25 to about 14:45 UTC.
Status of this file: **first answer (steps 1 to 4 and the slow half of step 5)**. The fast half of the shuffle test and the last crossing numbers are added at the end when they finish.

## Answer in short

- **Slow range (1 to 6 px/day): yes, fair**, as far as I could test. A shuffle test on one field gives the same number of false peaks forward as reversed. The forward excess there is small and is what real distant objects with poor or no orbits would give.
- **Fast range (6 to 18 px/day): no, not fair above about 14 px/day.** There is a class of false forward peaks that the reversed search sees much less: **noise peaks lifted over the threshold by faint main-belt asteroids (V 19 to 22) that cross the track.** Asteroids move the same way as forward tracks, so a forward track at 14 to 18 px/day stays on a crossing asteroid about three times longer than a reversed track does. The reversed count then predicts too few false peaks.
- Size of the effect, all 28 fast field runs, peaks that pass the cuts, known objects removed:

| | forward, no known object | reversed | excess | Poisson error |
|---|---|---|---|---|
| z >= 7.5, all speeds | 35 | 8 | +27 | 6.6 |
| z >= 7.5, below 14 px/day | 14 | 7 | +7 | 4.6 |
| z >= 7.5, 14 px/day and more | 21 | 1 | +20 | 4.7 |
| z >= 6.5, below 14 px/day | 359 | 326 | +33 | 26 |
| z >= 6.5, 14 px/day and more | 509 | 311 | +198 | 29 |

- So: of the 35 unexplained fast forward peaks at z >= 7.5, the reversed count predicts 8 false ones. I think the true number of false ones is much higher, because 21 of the 35 are in the speed band where the asteroid effect acts and where the reversed count (1) is not a valid estimate. Below 14 px/day the picture is 14 forward against 7 reversed, which is consistent with no excess (p = 0.19).
- This does not say that any single peak is false. The Sector 2 peak at z 28.7 (15.6 px/day) is far above anything this effect can make (it adds a few tenths of z per crossing).

## 1. What "reversed" does in the code

`search/stack.py`, `plan()` line 42 (`off *= sign; vel *= sign`), `noise()` line 83, `refine()` lines 100 and 105, `one_tile()` line 129: with `sign = -1` **every pixel offset of the track from its place at the reference time is multiplied by -1**. The track list (`par`, from `geom.tracks`) is the same for both signs.

- Mirrored: the mean velocity, and with it the whole curved shape: the reflex (parallax) of Earth's motion and the 13.7-day wiggle of TESS's own orbit are mirrored too. A reversed track is therefore not a possible orbit. It is not a pure time reversal (that would keep the curvature and flip only the odd terms).
- Not mirrored: the image data, the time order, the cuts, the local S/N, the noise scale (measured again for the reversed tracks of each tile, `one_tile()` lines 122 and 123).
- Trial counts: equal. The same `par` array is used for both signs, `ntrack` is stored once per tile, and all 59 result files have 64 tiles forward and 64 reversed (`table.csv`, column `ntrack_equal`). In my own run of S7 1-4 (slow): 58,392 tracks each way, grid peaks over 6.0: 101 forward, 91 reversed, tracks dropped by refinement (`nout`): 0 and 0, noise scale equal to 1%.
- The forward grid holds only orbits that go east round the Sun (`geom.Tile.grid`, line 106). Seen from TESS near opposition these all move west (retrograde) on the sky; reversed tracks all move east.

**Symmetric under this operation** (so the reversed count measures them): photon and read noise, residue of stars that do not move, variable stars, any residue that drifts by much less than a pixel per day.
**Not symmetric:** anything that really moves west at 1 to 18 px/day, and anything that moves west faster and is partly followed: real distant objects, side lobes of bright known movers, and light of main-belt asteroids crossing the track. Residue that drifts one way at pixels per day (scattered light) would also be asymmetric; the shuffle test (section 5) looks for that.

## 2. Table of all finished fields

`table.csv` (built by `collect.py` from the JSON files of `origin/lead`, `survey-b`, `survey-c`, `survey-d`, `survey-e`, read at 12:24 UTC with `git show`): 59 field runs = 28 fast + 31 slow, from 31 CCD-sectors (24 survey fields, 4 gate fields, 3 second-epoch slow runs).
Columns: ecliptic latitude and longitude of the CCD centre, longitude minus the anti-solar point at mid-sector (`dlon_opp`), solar elongation, galactic latitude; counts of peaks at z >= 7.5 and z >= 6.5, forward and reversed: all saved (`raw`), passing the cuts (`good`), forward ones with a known object (`known`), the rest (`unexpl`). Sectors 30 and above have only approximate centres (`FIELDS.csv`), so their geometry columns are not exact or are empty.
A forward peak counts as known if `search/known.py` named it, or worker D's tool gives MATCH, NEAR or REPORTED. WEAK (a poor orbit that fits only after a shift along the orbit) and CROSS are not counted as known.

All survey CCDs are at elongation 166 to 167 deg (ecliptic latitude 11.6 or 11.7 deg north or south, 6 to 7 deg in longitude from the anti-solar point). Three gate fields are at latitude 24 deg, elongation 155 deg.

Sums (`excess.py`):

| Range | Fields | z | forward | known | unexplained | reversed | excess | p (two-sided) |
|---|---|---|---|---|---|---|---|---|
| fast | all 28 | 7.5 | 71 | 36 | 35 | 8 | +27 +- 6.6 | 0.00004 |
| fast | all 28 | 6.5 | 906 | 38 | 868 | 637 | +231 +- 39 | 3e-9 |
| fast | 24 survey | 7.5 | 61 | 33 | 28 | 8 | +20 +- 6.0 | 0.001 |
| fast | lat 12 (25) | 6.5 | 740 | 35 | 705 | 480 | +225 +- 34 | 7e-11 |
| fast | lat 24 (3 gates) | 6.5 | 166 | 3 | 163 | 157 | +6 +- 18 | 0.78 |
| fast | galactic lat under 25 (12) | 6.5 | 356 | 16 | 340 | 285 | +55 +- 25 | 0.03 |
| fast | galactic lat over 25 (16) | 6.5 | 550 | 22 | 528 | 352 | +176 +- 30 | 3e-9 |
| slow | all 31 | 7.5 | 100 | 80 | 20 | 6 | +14 +- 5.1 | 0.009 |
| slow | all 31 | 6.5 | 241 | 97 | 144 | 114 | +30 +- 16 | 0.07 |
| slow | 24 survey | 7.5 | 77 | 64 | 13 | 5 | +8 +- 4.2 | 0.10 |

Known objects explain most of the raw difference: 36 of 71 fast forward peaks and 80 of 100 slow forward peaks at z >= 7.5 are known objects.
Per field nothing stands out at z >= 7.5 (counts are too small). At z >= 6.5, 7 of 93 field tests have p < 0.05 and all 7 have forward larger; 6 of the 7 are fast-range runs.

## 3. What the excess is

**Fast range.** The excess is not spread over the search space. It sits at high speed and in the fields near the ecliptic:
- z >= 6.5, 14 px/day and more: forward 509, reversed 311. Below 14 px/day: 359 and 326.
- z >= 6.5, 14 px/day and more, latitude 12 deg: 433 and 237. Latitude 24 deg (three gate fields only): 76 and 74.
- It is larger in sparse, deep fields (galactic latitude over 25 deg) than in crowded, shallow ones.
- z >= 7.5: 21 of the 35 unexplained forward peaks are at 14 px/day or more, against 1 of 8 reversed.
- Not different between forward and reversed: share of tracks that touch the chip edge (26% and 25% at z >= 7.5; 17% and 15% at 6.5), position relative to the 128-px cleaning blocks (24% and 26% near a border, 23% expected), clumping (31% and 27% have a neighbour within 80 px at z >= 6.5). `clumps.py`.
- The largest segment's share of the signal is a little higher for forward peaks (median 0.257 against 0.244).
- Direction: every forward track is retrograde within a few px/day of the ecliptic by construction, so direction cannot separate real from false. Latitude rates of the unexplained fast peaks reach 3 to 6 px/day (`unexplained_7.5.csv`), which a body at 5 to 8 au can have.

Direct test (`crossing.py`, `cross_summary.py`): for every fast peak I added up the time that catalogued, unmasked asteroids (MPC file of 24 December 2026, V < 22.5) spend within 1.5 px of the peak's path, weighted by flux ("dose", in units of a V = 20.5 source for one day; z gained is about 1.3 times the dose). The control is the same path moved by 100 and 200 px.
First 8 fields (Sectors 2 to 7), peaks at z >= 6.5 and 14 px/day or more, known objects left out:
- **forward: 85 of 134 peaks have one asteroid crossing with dose over 0.15; the shifted paths predict 29.5. Excess 55.**
- reversed: 3 of 66; shifted paths predict 4.2. No excess.
- The forward-minus-reversed difference in the number of peaks in these fields and speeds is 134 - 66 = 68. So the crossings account for most of it.
- Shifted forward paths meet such a crossing 22% of the time, shifted reversed paths 8%: the forward search is exposed about three times more, as the relative speeds predict (an asteroid at 35 px/day passes a forward track at 17 px/day with 18 px/day, a reversed one with 52 px/day).
(Numbers for all 27 fields are in section 7.)

Why the cuts do not stop it: one crossing adds only 0.2 to 0.7 to z, in one of eight segments. But the number of noise peaks falls by a factor of about 3 for every 0.25 in z (z 6.5 to 6.75: 539 forward; 6.75 to 7: 186; 7 to 7.25: 73), so a small lift for a share of the forward tracks gives many more peaks over a fixed threshold. The noise scale does not absorb it, because it is a median-based spread (`stack.noise()`, line 87), which ignores a tail.

What this predicts, and what was seen: forward-only false peaks at the fast end, near the ecliptic, more in deep fields. Worker C's S3 1-3 peak (z 9.8, 18.2 px/day) was not seen in two DECam images that were deep enough, "cause not found". It is of this class by speed; I did not test that peak alone.

**Slow range.** The excess after known objects is 20 against 6 at z >= 7.5 (13 against 5 in the survey fields). Of the 20, the workers' own follow-up has by now tied several to real objects: S19 1-4 (72, 1900) and S23 1-2 (729, 253) are the lead's peaks 4 and 3 (seen from the ground), S17 1-3 (956, 1607) was seen in ZTF by worker B, S3 1-3 (374, 1776) is worker C's linked candidate, S7 1-4 (336, 1813) is probably TESS TNO-8 of Han et al., and 9 of the 20 have a WEAK match (a known object with a short arc that fits after a shift along its orbit). Others were judged residue by the workers (S30 1-3 pair, S4 1-3) or not seen in ZTF (S2 1-3 at 1623, 1512). So the slow excess needs no new class of false peak. No asteroid moves at 1 to 6 px/day in these fields (section 4), and the crossing effect is weak there because the relative speed is 30 px/day or more both ways.

## 4. Main-belt asteroids by calculation

`asteroids.py`, all 27 fields of Sectors 2 to 30: MPC orbit file of 24 December 2026 (1.5 million orbits), carried to mid-sector by the survey's loader, then my own two-body paths, TESS position from JPL (-95), pixel positions every 6 hours. Check of the chain: 34 fast and 69 slow peaks that the survey calls known lie within 0.4 to 2 px (median over the sector) of my computed place for the same object.

Objects on the CCD for at least half the sector, V < 21.5 (V < 22.5 in brackets), by mean rate (`asteroid_counts.csv`):
- **1 to 6 px/day: 0 to 4 (0 to 9) per field, all distant objects** (beyond Jupiter). No main-belt asteroid, Hilda or Trojan.
- **6 to 18 px/day: 0 to 2 (1 to 6) per field**: Centaurs, and in 8 fields one near-Earth or Mars-crossing asteroid passing through the window. No Hilda, no Trojan.
- 18 to 22 px/day: 0 to 2, except S9 1-3 (11 objects, 9 of them Trojans), S9 1-4 (4 Trojans) and S30 1-3 (5). These fields look into a Trojan cloud.
- 22 to 32 px/day: 1 to 206 per field, Hildas and outer main belt; Trojans in S9 1-3 (76), S9 1-4 (30) and S30 1-3 (180). The two fields with the most Trojans just above the window, S30 1-3 and S9 1-3, have the largest fast excess at z >= 6.5 (47 forward against 16 reversed, and 40 against 19). A Trojan at 20 to 25 px/day passes a forward track at 17 px/day slowly, so it lifts it for longer than a main-belt asteroid does.

So the brief's worry about main-belt asteroids near a stationary point does not apply: at elongation 155 to 167 deg nothing in the main belt is near a turning point. The slowest group is Hildas at 22 px/day and more.

Cross-match with generous tolerance (same object: median distance under 10 px over the sector; or part of the track: within 5 px for 1.5 days or more and velocity within 4 px/day), all saved peaks at z >= 6.5:
- **One forward peak that passes the cuts is a known object that the survey did not name: S9 1-3 slow, (633.2, 1959.9), z 6.97 = 2026 DB72** (V 22.6, 38.3 au, median distance 1.0 px). It is below 7.0, where worker D's tool is not run, and `search/known.py` did not match it.
- S9 1-3 fast, (1307, 323), z 6.61, 16.2 px/day: follows comet 60P/Tsuchinshan 2 (V 15.6, 31 px/day) for 2.3 days. Residue of the comet. The reversed peak of z 9.3 at (1363, 319) is flagged with the same comet by worker D.
- No unexplained forward peak at z >= 7.5 is a catalogued asteroid or follows one.
- Among peaks that **fail** the cuts, 24 fast forward peaks at z >= 7.5 follow part of a known mover's track (side lobes), against none reversed. The cuts remove them, so they are in no count.

## 5. Shuffle test on one field (Sector 7 camera 1 CCD 4)

`shuffle.py`. Full run of the survey code from the archive images; then the cleaned cubes are cut into the 8 time segments, the segments are put in a random new order (none in its place, no two neighbours kept together), and the same forward and reversed searches run again. Real month-long motion no longer adds up; a drift inside a few days would.
My unshuffled run gives the same peaks as worker E's file to two decimals (plus one forward peak at z 6.56 that passes only the newer slow cut; E ran the older commit).

Slow range, peaks passing the cuts at z >= 6.5 / 7.0 / 7.5:

| Run | forward | reversed |
|---|---|---|
| original | 9 / 4 / 4 (one is known) | 3 / 1 / 1 |
| shuffle 1 | 4 / 3 / 2 | 7 / 3 / 3 |
| shuffle 2 | 3 / 2 / 0 | 5 / 0 / 0 |
| shuffle 3 | 5 / 1 / 0 | 4 / 1 / 0 |
| shuffle 4 | 0 / 0 / 0 | 2 / 1 / 1 |
| shuffle 5 | 2 / 2 / 1 | 2 / 0 / 0 |
| shuffle 6 | 7 / 3 / 2 | 0 / 0 / 0 |
| mean of 6 shuffles | 3.5 / 1.8 / 0.8 | 3.3 / 0.8 / 0.7 |

- Shuffled forward (3.5 per run at 6.5) equals shuffled reversed (3.3) and the original reversed (3). **In the slow range of this field the reversed count is a fair estimate of the false forward peaks.**
- The original forward count (9, one known) is above that: about 5 more than expected at 6.5, and 3 unexplained at 7.5 where 0.8 are expected (chance of 3 or more: 5%).
- False peaks do reach 7.5 to 8.6 in single shuffles, forward and reversed. One spot, (58, 371), gives a peak in the original reversed run (8.0), in shuffle 1 forward (8.1) and in shuffle 4 reversed (8.6): residue that stays in place. So "no reversed peak over 7.5 in this field" is not a safe statement about one field; use the pooled rate.
- The shuffles still hold pieces of real bright objects, so they can only overstate the false rate.

Fast range: see section 7.

## 6. Other checks

- **Threshold fixed beforehand:** yes. z >= 7.5 is in the first committed `PROTOCOL.md` (3b8663f, 08:41 UTC). The first survey field files were committed from 10:49 UTC. The cuts changed after 08:41 (local S/N at 10:02, bound orbits at 10:14, slow segment test at 10:46), all before or during the first survey fields, and each is written in the protocol.
- **Injections:** `search/inject.py` puts in forward orbits only (line 22; `backward=True` exists for a separate test). Recovery is counted with the forward search. Nothing in the injection results tests whether noise is the same forward and reversed, so they say nothing on this question. The asteroid effect lifts noise peaks; it does not change the recovery of real sources.

## Mistakes and weak points found

1. **`PROTOCOL.md`, "Thresholds", last line** ("The reversed search is a fair null for noise and star residuals ... faint asteroids move the forward way and add only to the forward count. The known-object check has to carry that part"). The known-object check cannot carry it. It finds objects in the speed window. The excess comes from asteroids faster than the window that only cross a track for a few hours and lift a noise peak; `tools/d` reports a crossing only for V < 17 (class CROSS), and the ones that matter are V 19 to 22. Consequence: the rule two lines above (a forward peak is "strong" if the pooled reversed counts expect fewer than 0.1 at its z) is too generous for the fast range at 14 px/day and more.
2. **`search/clean.py` line 56** masks known asteroids only if V < 19 (and faster than 20 px/day). Asteroids of V 19 to 21.5 stay in the cube. One at V 19.5 has about 3.5 sigma per bin and pixel, below the 5 sigma clip (line 14, `clip=5.`). This is the source of the effect. A fix to test: mask to V 21 or 21.5 (their paths are known to a pixel), or count a peak only after the bins within 2 px of any catalogued asteroid are left out of its sum.
3. **`search/known.py` line 508** (`match`, `tol_px=6, tol_v=0.5`, position at the reference time only) missed 2026 DB72 on a z 6.97 slow peak in S9 1-3; worker D's tool, which would find it, is run only from z 7.0 (`tools/d/field_check.py` line 18, default `zmin = 7.`). Worker E reports the same kind of miss (2025 NP607). For the linking list (z >= 6.5) the known-object check is therefore incomplete.
4. **Mixed code versions in the pooled slow counts.** Fields run at 35ee0c5 keep the old slow segment test in their JSON `good` flags; later ones use 0af6b87. With the current test applied to all saved peaks (`recut.py`; the peaks that pass only now have no local S/N scaling) the slow counts at z >= 7.5 become forward 106 (stored: 100) and **reversed 19 (stored: 6)**. The 13 added reversed peaks are in S22 1-3 (9) and S13 1-3 (4), in the patches the workers describe as residue. S22 1-3 slow then has 10 reversed peaks at 7.5, one short of the `noisy` flag. `results/pooled.json` and any statement of the pooled slow reversed rate should say which rule was used; the fair way is to run those fields again or apply the local scaling to the added peaks.
5. **Double archive files in Sector 2** (reported by the session lead, confirmed): `search/load.py`, `frames()`, line 52, takes every key ending in `ffic.fits`. For S2 1-3 the archive lists 1543 keys, 298 of them a second copy of an exposure (names one second apart, 13 to 19 September 2018, days 21.2 to 27.4 of the sector); the field JSON says `frames: 1543`. **Among the 31 CCD-sectors surveyed so far only Sector 2 has doubles** (`doubles.py`, `doubles.csv`, keys listed only). Effect, from the code: both copies are averaged into the same 1 h bin (`one_bin`, line 95: `acc / m`), so the bin holds the same photons as a bin of two frames. Its noise is not assumed from the frame count: `load.py` line 96 stores the median single-frame noise (no division by the number of frames), and `clean.block()` (lines 47 to 49) then measures the spread of every bin from its own residuals and rescales it. `stack.noise()` measures the z unit from random tracks. So the doubles **do not change the weights or the z scale**; the last 6 days are neither over- nor under-weighted beyond what their real noise gives. What is wrong is only the frame count in the JSON and `meta.json`. Not checked on pixels: whether the two copies differ enough (different pipeline versions) to matter; an average of the two is harmless either way.
6. **`search/report.py` line 46**: known objects are matched for forward peaks only. A reversed peak on the residue of a bright mover is not flagged by the lead's code (worker D's tool does flag CROSS for both).

## What was not checked

- The crossing test uses catalogued asteroids only. Unknown ones fainter than about V 21.5 add to the same effect and are not counted. I did not rerun a field with the asteroids masked, which would be the direct proof and the test of the fix.
- Scattered light and pointing drift in the fast range: covered only by the fast shuffle test on one field (section 7).
- Latitude 24 deg rests on three gate fields, which were used for tuning.
- Hildas and Trojans fainter than the catalogue; Trojan fields other than Sector 9.
- No image of any peak was looked at by me. The workers' verdicts quoted above are theirs.
- `ANSWER-FROM-ASTRA.md`: none asked for. `CORRECTIONS.md` on `checker` read at 12:24 UTC (round 10); nothing there bears on this question except round 9 (corner peaks fail the cuts both ways), which agrees with my edge numbers.
- Sectors 30, 50, 59, 73: geometry columns are approximate or empty.

## Files

- `collect.py` -> `table.csv` (and the peak list outside the repository); `excess.py` (sums and Poisson tests); `unexplained.py` -> `unexplained_7.5.csv`; `clumps.py`; `recut.py`.
- `asteroids.py`, `ast_summary.py` -> `asteroid_counts.csv`, `asteroid_matches.csv`; `crossing.py`, `cross_summary.py`.
- `shuffle.py` -> `shuffle_s0007_1_4.json`; `doubles.py` -> `doubles.csv`.
- Downloads and intermediate files: `/home/user/work-r/reversed/` (MPC orbit file, JSON exports, logs). The field run wrote `data/s0007_1_4/` and `known/s0007_c1_ccd4.json` inside the repository tree; both paths are in `.gitignore`.
