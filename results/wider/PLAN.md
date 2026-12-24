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
