# SURVEY, worker J (24 December 2026)

Written 18:04 UTC. Pipeline `search/` at commit `0af6b87`, unchanged.

**In short.** 12 survey fields and two second-epoch fields (S47 1-2, S69 1-1) were searched blind, with nothing changed in the search. Results:

1. **Two linked candidates from Sector 20 camera 1 CCD 2.** Record: `results/part-a/checks-j/s20_links.md`.

| | Sectors and z | Orbit (January 2020) | State |
|---|---|---|---|
| **B** (A15 in the lead's list) | S20 9.7, S60 8.9, S47 10.4. The S47 place was pushed at 16:17 UTC; the search of that CCD ended at 16:31 with a peak within 2 px of it | a 63, e 0.57, i 38.5, 28.8 au from the Sun, V about 22.4 | Linked candidate, three TESS sectors, no ground image looked at by me |
| **A** (N1) | S20 13.1, S47 12.0 | a 27.0, e 0.45, i 24.9, 14.9 au, V about 22.2 | Two TESS sectors. Session P found the same pair on its own. The lead reports it seen from the ground; I did not check that |

2. **MIT Candidate-5 is very probably 2025 VS38**, and is seen in a third TESS sector (S69 1-1, z 8.2, inside a box written before the search). The TESS orbit, fitted without 2025 VS38, gives its place of November 2025 to 25 arcsec (1.2 sigma); no other of 10,455 distant objects at JPL is within a degree. The rule was pushed first. One orbit also fits the 14 original positions from Rubin Observatory (station X05) with all three TESS tracks (chi-square 13 for 35). So this candidate, listed without ground confirmation, was seen from the ground in 2025. Credit: Han et al. for the TESS find. Worker B had found it in S2 and S29. Record: `results/part-epoch2/candidate5_is_2025VS38.md`.
3. **TESS TNO-11** (published) seen again in S69 1-1, at the place worker M had predicted.

A third pair from S20 (C: (435.5, 352.7) with S47 1-2 (1208.2, 258.5), slow) is a possible link only: 0.066 chance links expected, over the limit of 0.05, and nothing at its place in S60 1-1.
A and B match nothing in JPL's database, in session K's lists at the S20 places, or among the 19 objects of Han et al. 2026. That does not mean nobody has found them. I sent nothing to anyone.

## Fields, counts, depth

| Field | Part | Fast, forward/reversed at 7.5 | Fast, 50% limit V (scaled) | Slow, forward/reversed at 7.5 | Slow, 50% limit V (scaled) |
|---|---|---|---|---|---|
| S12 1-4 | A | 2/0 | 21.6 | 4/0 | 21.0 |
| S19 1-3 | A | 4/0 | 22.0 | 4/0 | 21.4 |
| S39 1-3 | A | 1/0 | 21.2 | 1/0 | 20.6 |
| S31 1-3 | A | 2/0 | 22.1 | 8/0 | 21.6 |
| S27 1-3 | A | 5/0 | 22.0 | 1/0 | 21.3 |
| S12 1-1 | A | 0/0 | 21.5 | 0/0 | 20.6 |
| S18 1-1 | A | 1/1 | 21.8 | 0/0 | 21.2 |
| S20 1-2 | A | 1/0 | 22.2 | 3/0 | 21.8 |
| S39 1-1 | A | 0/0 | 21.5 | 3/2 | 20.9 |
| S39 1-2 | A | 0/0 | 21.5 | 2/0 | 21.0 |
| S31 1-2 | A | 3/1 | 22.3 | 6/2 | 21.9 |
| S47 1-2 | epoch2 | 0/2 | 22.3 | 2/0 | 21.8 |
| S33 1-1 | C | 3/0 | 22.2 | 5/0 | 21.8 |
| S44 2-3 | epoch2 | not done |  | not done |  |
| S98 1-4 | epoch2 | not done |  | not done |  |
| S69 1-1 | epoch2 | 1/0 | 22.3 | 3/0 | 21.8 |

- **Survey fields, fast: 12 fields**, forward/reversed z 6.5 488/406, z 7 75/43, z 7.5 22/2; of the forward ones at 7.5, 12 match `search/known.py` and 10 do not. Noisy fields: 0. Scaled 50% limit V 21.2 to 22.3, median 22.0. Known objects found at 7.5 or more by V: < 21: 6 of 14, 21 to 21.5: 1 of 1, 21.5 to 22: 2 of 5, 22 to 22.5: 2 of 6.
- **Survey fields, slow: 12 fields**, forward/reversed z 6.5 118/58, z 7 56/12, z 7.5 37/4; of the forward ones at 7.5, 28 match `search/known.py` and 9 do not. Noisy fields: 0. Scaled 50% limit V 20.6 to 21.9, median 21.3. Known objects found at 7.5 or more by V: < 21: 8 of 11, 21 to 21.5: 3 of 5, 21.5 to 22: 8 of 13, 22 to 22.5: 7 of 24.
- **Second-epoch fields, fast: 2 fields**, forward/reversed z 6.5 77/67, z 7 11/5, z 7.5 1/2; of the forward ones at 7.5, 1 match `search/known.py` and 0 do not. Noisy fields: 0. Scaled 50% limit V 22.3 to 22.3, median 22.3. Known objects found at 7.5 or more by V: < 21: 0 of 1, 21.5 to 22: 1 of 1.
- **Second-epoch fields, slow: 2 fields**, forward/reversed z 6.5 17/5, z 7 7/0, z 7.5 5/0; of the forward ones at 7.5, 1 match `search/known.py` and 4 do not. Noisy fields: 0. Scaled 50% limit V 21.8 to 21.8, median 21.8. Known objects found at 7.5 or more by V: < 21: 0 of 1, 22 to 22.5: 1 of 2.

Area: 12 CCDs of about 134 sq deg = about 1608 sq deg of CCD-sectors (12 survey fields; second-epoch fields not counted; overlaps between sectors not removed).

Limits in the table are scaled from the 400 injections of S22 1-4 by each field's depth. They are not measured field by field. The depth comes from two strips of each CCD (rows 512 to 640 and 1408 to 1536), so it says nothing about corners and edges. The slow limit is worse below 2.7 px/day.

**How to read the counts.** Session R has shown that in the fast range the reversed count is too low a measure of false peaks, above all at 14 px/day and more. Its rate from shuffled cubes is about 1.2 false forward peaks per field at z 7.5. Ten fast peaks in my 12 survey fields have no known object. One is link A. That rate would give about 14 false ones, so the other nine are what chance gives, and are not evidence of new objects.
**The slow excess** of forward over reversed peaks is mostly known objects.

## Known objects that were missed (V < 21.5)
- Fast range: four near-Earth asteroids at 1.4 to 1.6 au, which the grid does not hold (it starts at 4.5 au), and four objects that were on the CCD for part of the sector. C/2024 C2 in S47 1-2 was not found; not explained.
- Slow range: **(28978) Ixion, V 19.4, in S39 1-3.** The V 3.0 star Alnasl lies just off that CCD edge, 90 to 200 px from its path. The corner is probably blind; the depth step does not cover it, so this is not tested. 2011 HP83 (V 20.7) reached 6.6 in S39 1-1 and was not seen in S12 1-1. 2013 JW63 (6.8) and 2002 GN32 (nothing) in S12 1-4 are at V 21.5, near the limit of that field.
- So a "50% limit" for a crowded field says little about a single bright object in a bad corner.

## Second-sector tests of single peaks
| Peak | z | Tested in | Share of its orbits | Result |
|---|---|---|---|---|
| S12 1-4 fast (529, 703) | 9.8 | S39 1-1 and 1-2 | 95% | No peak fits one orbit. Expected S/N 8 to 9. Counts mildly against it |
| S12 1-4 slow (917, 1765) | 8.7 | S39 1-4 (worker E), S65 1-3 (lead) | 66%, 59% | No link in either |
| S19 1-3 slow (53, 262) | 10.3 | S44 2-3, slow range | 100% | One peak in the box, but no single orbit fits (probability 0.0002, limit 0.001). Counts against it; the field is full of asteroids |

## Peaks at z >= 7.5 with no match in `search/known.py`, and all reversed peaks

| Field | Range | Search | x | y | BTJD | vx | vy | Delta au | z | V | shape | Known (search/known.py) | List of session K | Picture |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0012_1_4 | fast | fwd | 529.3 | 703.4 | 1639.32 | 9.73 | 3.60 | 13.8 | 9.8 | 21.6 | 0.93 | - | none (JPL sb_ident: nearest (2014 CZ23) at 162 arcsec (more than 3 px)) | Clean point source, odd and even bins agree, growth in both orbits with a pause in the middle; weak in part 1 and 4 of 6 |
| 0012_1_4 | slow | fwd | 917.3 | 1765.0 | 1639.32 | 4.61 | -0.18 | 33.1 | 8.7 | 22.0 | 0.90 | - | weak GCT0301, 2.7 px (also: GCT0409 (weak, 7.9 px), 2026 HT18 (weak, 9.1 px), 2026 HH17 (weak, 19.6 px); JPL sb_ident: nothing within 0.06 deg box) | Clean point source, odd and even bins agree, growth in both orbits |
| 0019_1_3 | fast | fwd | 435.3 | 644.9 | 1828.63 | -15.86 | -0.39 | 8.4 | 8.9 | 21.2 | 0.87 | - | none (JPL sb_ident: nearest (2014 QQ38) at 245 arcsec (more than 3 px)) | Smeared, most signal from two of six parts; asteroids on its path can give 1 to 1.5 of its z (dose 1.1) |
| 0019_1_3 | slow | fwd | 53.1 | 262.4 | 1828.64 | -3.29 | -0.08 | 64.6 | 10.3 | 22.0 | 0.85 | - | weak GCT0438, 12.9 px (JPL sb_ident: nothing within 0.06 deg box) | Point source in most parts, odd and even bins agree, steady growth with a gap in the middle; path crosses a star and starts near x 10 |
| 0031_1_3 | fast | fwd | 197.8 | 1107.4 | 2157.24 | 13.40 | 3.63 | 15.4 | 8.1 | 21.4 | 0.83 | - | none (JPL sb_ident: nothing within 0.06 deg box) | Broad and stretched; asteroids on its path can give about 2 of its z (dose 1.7) |
| 0027_1_3 | fast | fwd | 2034.9 | 755.9 | 2048.46 | 7.73 | -0.28 | 18.3 | 9.1 | 19.7 | 0.88 | - | none (Jupiter 10.7 deg; Saturn 10.31 deg; Pluto 9.48 deg; JPL sb_ident: nearest 21883 (1999 UC25) at 177 arcsec (more than 3 px)) | Residue of a bright asteroid: catalogued objects on its path (dose 168); one step at BTJD 2042 at the CCD edge |
| 0027_1_3 | fast | fwd | 848.9 | 1077.4 | 2048.46 | 17.80 | 1.01 | 4.6 | 7.7 | 22.4 | 0.90 | - | none (crossed by (262) Valda V 15.5 (0.64 px, 0.2 d)) | Residue: bright catalogued asteroid on its path (dose 19), stretched along the motion |
| 0027_1_3 | fast | fwd | 1533.4 | 1954.9 | 2048.46 | 12.07 | -4.37 | 8.5 | 7.6 | 22.9 | 0.92 | - | none | Small point source, weak in single parts; asteroids on its path can give about 2 of its z (dose 1.5) |
| 0018_1_1 | fast | rev | 123.3 | 1587.3 | 1802.85 | -13.39 | 2.27 | 6.6 | 7.6 | 20.4 | 0.81 | - | - |  |
| 0020_1_2 | fast | fwd | 737.8 | 731.7 | 1855.67 | 8.58 | -0.35 | 14.7 | 13.1 | 22.2 | 0.87 | - | none (JPL sb_ident: nothing within 0.06 deg box) | Clean point source in all six parts, odd and even bins agree, straight growth in both orbits. Best peak of this list |
| 0020_1_2 | slow | fwd | 682.8 | 333.8 | 1855.70 | 5.04 | 0.69 | 28.0 | 9.7 | 22.5 | 0.96 | - | none (JPL sb_ident: nothing within 0.06 deg box) | Clean point source, odd and even bins agree, straight growth in both orbits |
| 0020_1_2 | slow | fwd | 435.5 | 352.7 | 1855.70 | 3.31 | -0.07 | 52.5 | 8.5 | 22.7 | 0.93 | - | weak GCT0346, 2.4 px (JPL sb_ident: nothing within 0.06 deg box) | Point source, seen weakly in all six parts, straight growth; even bins stronger than odd (5.8 against 3.6) |
| 0039_1_1 | slow | fwd | 523.0 | -0.7 | 2375.78 | -4.70 | 0.30 | 27.1 | 8.9 | 20.9 | 0.81 | - | weak 2026 GS28, 26.0 px (JPL sb_ident: nothing within 0.06 deg box) | On pixel row 0: edge residue |
| 0039_1_1 | slow | fwd | 1197.7 | 0.8 | 2375.78 | -2.67 | -0.11 | 73.6 | 9.3 | 20.7 | 0.93 | - | none (JPL sb_ident: nearest (2008 BQ58) at 246 arcsec (more than 3 px)) | On pixel row 0: edge residue |
| 0039_1_1 | slow | fwd | 1259.7 | -0.1 | 2375.78 | -1.67 | 0.05 | 88.9 | 8.0 | 21.3 | 0.86 | - | none | On pixel row 0: edge residue |
| 0039_1_1 | slow | rev | 1292.7 | 7.5 | 2375.78 | 3.83 | -0.33 | 51.2 | 7.6 | 20.8 | 0.85 | - | - |  |
| 0039_1_1 | slow | rev | 1433.6 | 2.9 | 2375.78 | 3.17 | -0.12 | 54.2 | 8.1 | 21.0 | 0.87 | - | - |  |
| 0039_1_2 | slow | fwd | 2039.1 | 579.6 | 2375.78 | -1.92 | 0.24 | 81.5 | 8.6 | 22.1 | 0.85 | - | none (JPL sb_ident: nothing within 0.06 deg box) | At the CCD edge (x 2039), on the CCD for half of the sector, on a bright column streak: residue |
| 0031_1_2 | fast | fwd | 399.5 | 1802.5 | 2157.24 | -17.01 | -5.95 | 10.8 | 7.5 | 22.8 | 0.84 | - | none |  |
| 0031_1_2 | fast | rev | 277.8 | 745.7 | 2157.24 | 17.10 | -5.45 | 7.0 | 7.6 | 23.0 | 0.80 | - | - |  |
| 0031_1_2 | slow | fwd | 1091.3 | 2037.1 | 2157.27 | -2.49 | 0.18 | 77.4 | 7.6 | 22.7 | 0.82 | - | none | Near the CCD edge (y 2037), broad streaks in the second half: residue |
| 0031_1_2 | slow | rev | 82.0 | 765.8 | 2157.27 | 3.66 | 0.53 | 38.2 | 7.6 | 22.6 | 0.88 | - | - |  |
| 0031_1_2 | slow | rev | 39.3 | 759.4 | 2157.27 | 5.83 | 1.25 | 22.6 | 8.8 | 22.2 | 0.85 | - | - |  |
| 0047_1_2 | fast | rev | 959.5 | 351.2 | 2593.38 | -18.31 | -0.36 | 10.9 | 7.8 | 22.6 | 0.95 | - | - |  |
| 0047_1_2 | fast | rev | 1532.2 | 875.8 | 2593.38 | -14.56 | 1.62 | 10.8 | 7.5 | 22.6 | 0.93 | - | - |  |
| 0047_1_2 | slow | fwd | 988.6 | 845.9 | 2593.39 | 5.14 | 0.75 | 26.8 | 10.4 | 22.3 | 0.95 | - | none (JPL sb_ident: nothing within 0.06 deg box) | Clean point source, both orbits, odd and even agree. Link B, at the predicted place |
| 0047_1_2 | slow | fwd | 1208.2 | 258.5 | 2593.39 | 3.34 | -0.08 | 47.1 | 7.8 | 22.8 | 0.91 | - | weak GCT0229, 13.2 px | Small point source, odd bins stronger than even. Possible link C |
| 0033_1_1 | fast | fwd | 1708.1 | 1489.9 | 2214.66 | -10.89 | 3.18 | 11.8 | 16.5 | 18.3 | 0.84 | - | none (JPL sb_ident: nearest 749360 (2014 HO171) at 120 arcsec (more than 3 px)) | Long smear along the motion, a third of the signal in one jump at the end of the sector: residue, though no bright catalogued asteroid is on its path (dose 0.27) |
| 0033_1_1 | fast | fwd | 489.5 | 601.3 | 2214.66 | -13.95 | 2.55 | 8.1 | 7.6 | 22.6 | 0.95 | - | none | Small point source close to the threshold, uneven growth |
| 0069_1_1 | slow | fwd | 1719.6 | 1410.6 | 3196.29 | -3.79 | 0.22 | 34.8 | 8.2 | 22.7 | 0.85 | - | not yet | Small point source, both orbits. Third sector of MIT Candidate-5, very probably 2025 VS38 |
| 0069_1_1 | slow | fwd | 1929.7 | 1678.6 | 3196.29 | -5.27 | 0.03 | 23.0 | 7.6 | 22.7 | 0.64 | - | not yet | Small point source with a dark row beside it. TESS TNO-11 |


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
