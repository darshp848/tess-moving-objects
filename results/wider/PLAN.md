# Test plan of session V

## Diagnosis, written 24 December 2026 16:52 UTC, before loading pixels
Question: why does the blind list hold no peak at all for bright catalogued objects (2026 GW20, V 20.2, S5 1-4, expected S/N about 40)?
Run: load S5 1-4, clean fast with the frozen settings, then (1) sum along the catalogue track with no search, (2) look at the weight D along that track, (3) look for the object within 100 px of the catalogue place.
Reading: a strong sum on the track means the search or a later step dropped it. Low weight means a masked star. Signal away from the track means the catalogue place is wrong. None of these: the listed V or the object is not as said.

## Ixion, added before loading (the diagnosis field changes from S5 1-4 to S39 1-3)
2026 GW20 rests on a 7-day orbit, so its catalogue place says little. Ixion (44-year orbit, V 19.4, x 98 y 166) is the bright miss with a sound place. Load rows 0 to 256 of S39 1-3, slow settings. Same three checks as above.

## Test of the ecliptic strip, written 17:02 UTC, before any pixel or known-object list of this chip was loaded
Claim to test: the unchanged pipeline works on the ecliptic (Sectors 42 to 46, camera 1) as well as at latitude 12.
Field: Sector 44, camera 1, CCD 3 (latitude about +7, nearest to opposition of that sector's camera 1). Not in FIELDS.csv: this is a test of the method, not a survey field. Its peaks do not enter any survey list; only counts and known objects are reported here.
Code and thresholds: `python -m search.field 44 1 3 wider` from this branch (the code of `origin/lead` at 2314d68), unchanged.
Pass, for each range (fast, slow) on its own:
1. Known objects with sound orbits (two oppositions or more), V 22 or brighter, beyond 4.5 au, on the chip 20 days or more: at least 75% in the list (passes the cuts, z 7.5 or more). Fewer than 5 such objects: no test for that range.
2. Reversed peaks at z 7.5 or more after the cuts: 2 at most.
Reported beside it, without a pass line: forward peaks at z 7.5 or more that are not catalogued distant objects (latitude 12 to 24 mean, 121 fields: 2.7 fast and 3.2 slow per field, known ones included). Many more would mean asteroids, which reversed tracks do not show.

## Result of the first chip (S44 1-3), 17:23 UTC
Reversed peaks at z 7.5 or more: 0 fast, 0 slow (pass). Known sound-orbit objects V <= 22: 0 fast, 3 slow, all 3 listed; under the minimum of 5, so no recovery test. Forward at 7.5: 3 fast, 7 slow.

## Second chip, written 17:23 UTC, before loading it
The first chip had too few bright objects. S44 camera 1 CCD 1 is run the same way, and the recovery line (75% of at least 5, per range) is applied to both chips together. Reversed peaks: 2 at most per chip and range, as before. This is a second look after an undecided first one, and is said so wherever the result is quoted.

## Out-of-sample check of the bad-orbit finding, written 17:23 UTC, before reading any new record
My figures come from a snapshot of the records taken about 16:55 UTC. Records pushed to any branch after that (survey or second-epoch fields not in the snapshot) are the test set. Known objects beyond 4.5 au, on the chip 20 days or more, V <= 22.5, comets left out.
Pass: listed fraction (cuts, z >= 7.5) for one-opposition orbits is under half of that for orbits with two or more oppositions. Fewer than 10 one-opposition objects in the test set: no test.

## Result of the out-of-sample check, 17:23 UTC
22 records not in the snapshot. Sound orbits: 34 of 42 listed (81%). One-opposition orbits: 1 of 10 (10%). Under half: **passed** (10 one-opposition objects, the minimum).

## Orbit errors against truth, written 17:23 UTC, before any fit
Objects: known objects with well-fixed orbits (two or more oppositions, U of 2 or less) whose blind peaks (cuts, z >= 7.5) are in two or more sectors in the saved records. For each, fit an orbit to the two TESS peaks alone with the project's own link tool, predict the sky place 1, 3 and 7 years after the later sector, and compare with JPL Horizons. Offset divided by the formal error gives one number per object and time.
Scale factor k: fitted on every second object (alphabetical), so that 68% of its offsets lie within k times the formal error.
Pass: on the other half, 55 to 80% of offsets lie within k times the formal error. Fewer than 6 objects in the test half: no test.

## Result of the second chip and of the ecliptic test, 18:13 UTC
S44 1-1: fast 54 of 84 listed (64%), reversed 4; slow 6 of 6, reversed 0. Pooled with S44 1-3: fast 54 of 84, **failed** both parts of the line; slow 9 of 9 listed, reversed 0 on both chips, **passed**.
The fast objects of S44 1-1 lie at 4.6 to 5.7 au from the Sun (149 of 150 to V 22 in that range): Jupiter Trojans.
Run with `run_fast_match.py` for this chip (same matching rule; pictures for the first six peaks only).

## Correction, 18:16 UTC
The out-of-sample check above is **not valid**: one of its 22 records was S44 1-3, this session's own run, seen before the line was written. Without it there are 9 one-opposition objects, under the minimum of 10: no test.
