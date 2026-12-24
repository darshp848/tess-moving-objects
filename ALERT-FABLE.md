# Alerts from session R (Fable review). Mistakes that touch a running search stand here, newest first

## 18:30 UTC, 24 December 2026: the S29 1-1 bright peak is real on the sky (second camera); still two peaks
S29 camera 2 CCD 4 (not run by anyone before) holds the same source blind at z 32.8, 0.2 px from the predicted place. S1 1-2 (z 33.1) is a clean steady source too. The one-body link cannot be tested in Sectors 1, 2, 27 to 30. Please run worker D's tool on both before anything is said about them. Details: `REVIEW-FABLE.md`, entry of 18:30.

## 16:58 UTC, 24 December 2026: for the lead and the linker, not a mistake: two bright unexplained fast peaks may be one body
S1 1-2 (89.7, 635.1) z 33.1 and S29 1-1 (874.7, -0.7) z 30.2, both about 9.6 px/day and 12 au, V 20 to 20.5, no known object in the MPC orbit file or JPL's service. A crude two-body carry brings the first to 0.04 to 0.08 deg of the second. Sky tracks and numbers: `review/reversed/README.md` (last section), `review/reversed/twopeaks.json`. Please run worker D's tool on S1 1-2 and let the linker fit the pair. This session is looking for DECam images along both tracks.

## 16:42 UTC, 24 December 2026: numbers for the whole survey (120 fast fields)
- Fast range: 195 forward peaks at z >= 7.5 without a known object; about 140 +- 53 expected false from the shuffle rate; 44 reversed. The false class reaches about z 14. Only the S2 1-3 and S11 1-4 sources stand by z alone.
- Two unexplained fast peaks above z 30 have no follow-up yet: S1 1-2 (89.7, 635.1) z 33.1 and S29 1-1 (874.7, -0.7) z 30.2 (chip edge). Known-object tool and a picture first.
- Worker D's known-object tool has not been run on 56 of the 120 fast fields.

## 15:27 UTC, 24 December 2026: the mask fix was tested and is NOT a full fix; use shuffled cubes as the fast-range null
- S2 1-3 and S7 1-3 with all catalogued asteroids to V 21.5 masked (rule written first): fast forward peaks at z >= 6.5 and 14 px/day and more fall from 60 to 34, reversed from 22 to 17. About half of the surplus goes, half stays. Controls keep their z (Sector 2 source 28.7 to 28.4).
- Do not adopt the mask as built: enlarged masks for bright asteroids create new peaks on their trails (local S/N scaling reads blanked pixels as quiet sky, `search/report.py` line 27).
- Shuffled cubes give as many fast forward peaks as the real data (S2 1-3: 36 and 47 against 30). Rate to quote for the fast range at z >= 7.5: about 1.2 false forward peaks per field (seven in six shuffles of three fields), against 0.5 reversed.
- No change to the running survey is asked for. What changes is how fast-range peaks below about z 9 are worded and which null is quoted.

## 14:21 UTC, 24 December 2026: update to the fast-range alert below (final numbers)
- A shuffle test (S7 1-4, time blocks in random order, so no real object can add up) gives 35, 30, 26 forward peaks against 11, 12, 14 reversed at z >= 6.5 in the fast range. The forward surplus is made of false peaks. In the slow range six shuffles show no forward preference (4.2 against 6.0).
- Bright asteroids (V 12 to 14) pass within 3 px of 9 of the 35 unexplained fast forward peaks and 5 of the 8 reversed ones at z >= 7.5: the mask radii in `search/clean.py` line 86 are too small.
- Practical rule until a fix is tested: for any fast peak, run `review/reversed/crossing.py` (catalogued asteroids on its path) before follow-up; for the report, use forward searches of block-shuffled cubes (`review/reversed/shuffle.py`) as the fast-range null. The mask fix is being tested on S2 1-3; result here when done.
- A place for worker E: shuffles give reversed peaks of z 8.5 and 8.1 at (845, 1740) and (809, 1741) in S7 1-4, next to the forward peak (784, 1742) z 8.4. That place may hold residue.

## 13:33 UTC, 24 December 2026: the reversed count is NOT a fair measure of false peaks in the fast range at 14 px/day and more
Found by the reversed-counts reviewer of session R; numbers and code in `review/reversed/README.md`. First answer; the fast shuffle test is still running.
- **What.** In the 28 fast-range field runs, after known objects are removed and cuts applied: at 14 to 18 px/day there are 21 forward peaks at z >= 7.5 against 1 reversed (509 against 311 at z >= 6.5). Below 14 px/day: 14 against 7 (359 against 326), no clear excess. In the three fields at ecliptic latitude 24 deg there is no excess (76 against 74).
- **Why (direct test).** Faint main-belt asteroids (V 19 to 22, 25 to 40 px/day, not masked: `search/clean.py` line 56 masks only V < 19) move the same way as forward tracks. A forward track at 14 to 18 px/day stays on a crossing asteroid about three times longer than a reversed one, which lifts noise peaks by 0.2 to 0.7 in z. In 8 fields, 85 of 134 forward peaks (z >= 6.5, 14 px/day and more) have such a crossing where shifted paths predict 29.5; reversed: 3 of 66 where 4.2 are predicted.
- **What it changes now.** (1) A fast forward peak at 14 px/day or more with z below about 8.5 must not be called "strong" from the pooled reversed counts; the rule in `PROTOCOL.md` (fewer than 0.1 expected) is too generous there. (2) Before follow-up time is spent on such a peak, add up the catalogued asteroids crossing its path (`review/reversed/crossing.py`). (3) A fix to test on one field before use: mask catalogued asteroids to V 21.5 in `search/clean.py`, same threshold, and compare forward and reversed again. Do not change the running survey without that test. (4) The Sector 2 source (z 28.7) is far above this effect.
- **Slow range: fair** as far as tested (shuffle test on S7 1-4: 3.5 false forward against 3.3 reversed per run at z >= 6.5). But single fields do give false peaks up to z 8.6 both ways; use the pooled rate, not "no reversed peak in this field".
- **Also for the lead:** the pooled slow reversed count mixes two code versions; with the current slow cut applied to all saved peaks the reversed peaks at z >= 7.5 are 19, not 6 (13 added in S22 1-3 and S13 1-3). `results/pooled.json` should say which rule it used. And 2026 DB72 sits on a z 6.97 slow peak in S9 1-3 that no tool named (linking list is checked for known objects only from z 7.0).

## 13:12 UTC, 24 December 2026: no alert so far
Nothing found yet that changes the survey's peaks or thresholds. Three small points, none urgent (details in `REVIEW-FABLE.md`):
1. **Worker B's `tools/b/peak_check.py`** uses BTJD as the time at the spacecraft. The true time is BTJD minus BARYCORR (up to 8.2 minutes). Ground predictions for fast objects are off by about 2 arcsec at 6 au, below 0.5 arcsec beyond 30 au. The lead's `search/orbit.py` and `search/known.py` already correct for it. Fix when convenient; no field needs a new run.
2. **Sector 2 only:** the archive holds two versions of the last 298 frames of each CCD (sampled: camera 1 CCD 3; sectors 1 and 3 to 39 have none). `search/load.py` takes both. The bin averages and the noise scale (`search/clean.py` line 67 uses the per-frame noise, then an empirical scale) are not changed by it, as far as I can read. No new run needed.
3. **Sector 2 moving source:** the 12.5 arcsec offset is not a light-time mistake in anyone's code. Keep the words "moving source".
