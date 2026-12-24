## Problems
- 15:14 to 15:32 UTC: no field ran. My runner stopped on a file name from another branch and I noticed late.
- S27 1-3: the first try stopped on a reset connection after loading and cleaning; the second went on from there.
- **S44 2-3 is not a finished field.** It lies on the ecliptic. Its fast search left 15,084 forward and 8,666 reversed raw peaks from bright asteroids, and the removal of duplicates was too slow, so I stopped it at 17:15 UTC. The slow list was stopped at the same step at 17:27. Only the box for the S19 peak was looked at, on the raw list.
- S98 1-4 was started and stopped after a minute: 24,162 frames, too long for the time left.
- S39 1-1, slow range: three forward peaks over 7.5 and two reversed ones lie on or near pixel row 0. This is an edge effect that the cuts do not remove.
- I changed the order twice, to reach fields that hold boxes of open peaks sooner. The boxes were written before the fields were loaded, except S47 1-1 and S60 1-1, which others had searched already: there I pushed the box before opening the list.

- **S33 1-1 was searched by three sessions: count it once.** Session P had claimed it at 16:11 UTC. I took it at 16:31, because my runner did not read P's claims file. Worker E ran it again at 17:40. All counts and depths agree exactly in the three runs. S69 1-1, S47 1-2 and the part A fields are on no other claims list.
- S69 1-1 ran with the lead's later `search/` files, because the known-object list of `0af6b87` ends at Sector 55. The search, cuts and report code is byte-identical; `clean.py` differs only in an option that was not used.
- No field was started after 17:28 UTC. All fields of `FIELDS.csv` were claimed by then, and the second-epoch fields left would have ended after 18:45 or lie on the ecliptic.

## Not checked
- No ground images for any peak. No stack with separate code (tool E) for any peak, A and B included.
- Who else has linked 2025 VS38 with Candidate-5: I did not search for that.
- Four short-arc objects with planes like A, B or C: 2011 UU412, 1999 DG8, 2009 JU18, 2009 KT36 (the linker's planet table starts in 2018).
- The joint orbits of A, B and C against SkyDex, GCT and OrbitSift. For C, session K's weak entry GCT0346 is open.
- Electronic copies of bright moving objects (ghosts) for A and B. Three sectors on one orbit speak against a copy for B; nothing was tested.
- Completeness by injection in my own fields, beyond the V = 20.5 depth test.
- Objects that enter late or leave early, orbits nearer than 4.5 au, and backward orbits.
- The pictures of peaks below z 7.5, and of peaks that match a known object.

## Files
`results/part-a/`, `results/part-c/s0033_1_1*`, `results/part-epoch2/`, `STATUS-J.md` (all peaks and notes with times), `tools/j/` (scripts), `results/part-a/checks-j/` (links, boxes, asteroid checks, logs).
