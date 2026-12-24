# Session B: independent linker and share of the Gaia survey

*Final, 24 December 2026, 17:35 UTC.*

## Answer
- **No unknown object.** Two separate searches of my share, with two different linkers, found only known bodies.
  - A's code on the whole sky: 1,242 tracks pass the basic cuts, all known.
  - My own linker on the band at ecliptic latitude -22 to +26 (all longitudes): 890 accepted links, 688 different small bodies and 7 outer moons, all known.
- **The control skies agree.** None of A's five on this share gives a passing link. My band as a control sky gives 0 accepted links in 72 of 72 boxes.
- **The first versions of the two linkers disagreed clearly.** On the same 400 synthetic objects A's found 79, mine 270. A then changed growth and seeds; the present settings find 235 in that test.
- **They now agree well on real objects.** Of my 688 small bodies, A's final whole-mission table lacks 8. All 8 are at 5.3 to 5.4 au, closer than the 5.5 au limit of the search.

## Side task 1: chance pairs
Each scan was moved by a random 2 to 5 arcmin, so that real pairs break and chance pairs stay. Four moved skies each.

| Field | detections | pairs seen, 1.8 h / 4.2 h | chance pairs, 1.8 h / 4.2 h | density felt, per sq deg and scan |
|---|---|---|---|---|
| Region A, sparse, my cleaning | 3.47 million | 42,658 / 73,645 | 18,384 / 55,188 | 572 |
| R1, A's reduction | 1.09 million | 11,340 / 14,383 | 6,983 / 13,527 | 306 |
| R3, A's reduction | 2.88 million | 85,182 / 223,867 | 75,147 / 223,788 | 723 |

- Region A has 0.021 chance pairs per detection. In R3, 97% of the pairs are chance.
- The 4.2 h pairs are almost all chance in dense sky. The 1.8 h pairs carry most of the real ones.
- "Density felt" is weighted to clumps, so it is higher than the median (112, 112 and 176).
- On region A, A's pair finder gives 96,954 pairs and mine 116,303. The cuts differ (G limit 20.7, exact spacing).

## Side task 2: the linker
Own code: pairs, closed-form distances from two sky motions, orbit fit with Sun and four planets, growth with branches (`gaia_b/`). The first version was written from the task text and had given its first result before I opened A's code. I saw the start of A's `link.py` at about 09:38 UTC and the rest later. My second seed type and version 2 came after that; they follow my own tests and a Fable review.

**Same 400 synthetic objects, G 18.5 to 20.9, 5.5 to 30 au, region A, found with 4 or more visits**

| | A 10:22 | A 11:03 | A 11:03 + long gaps | B |
|---|---|---|---|---|
| all | 79 | 221 | 235 | 270 |

By distance, among the 322 with at least 4 visits and 7 detections (A 11:03 without long gaps, B):

| | 5.5-10 au | 10-18 au | 18-30 au |
|---|---|---|---|
| G 18.5-20 | 38, **52** of 69 | 66, **79** of 85 | 58, **62** of 65 |
| G 20-20.6 | 12, 11 of 19 | 16, **23** of 26 | 30, 31 of 32 |
| G 20.6-20.9 | 0, 0 of 2 | 0, 4 of 9 | 1, 8 of 15 |

How fair is this test?
- Region A is where I tuned my linker. That helps mine.
- A uses only pairs brighter than G 20.7, by choice. That explains the last row.
- "Found" is easier for A: 5 or more correct detections, no chi2 limit. Mine needs 7 detections and chi2 under 2.
- The false-link rates of the two were not matched.
- The detection curve is an early one that is too good. These numbers are not the completeness of the survey.

**Known objects, no positions used**

| Field | accepted by B | known | beyond 5.7 au, Trojans left out |
|---|---|---|---|
| Region A (used for tuning) | 28 | 28 | Chiron, 1999 OX3, Echeclus, 29P |
| Region G, Milky Way, whole mission (blind) | 38 | 38 | 2002 KY14 |
| R1 (blind) | 23 | 23 | none |
| R2, near the Galactic centre, G < 19.3 (blind) | 14 | 14 | Phoebe |
| R3 (blind) | 49 | 49 | Chariklo |

- **One link in R2 matched no small body** (G 17, 10 au, 13 detections). It is Saturn's moon Phoebe, within 0.1 arcsec of JPL at five epochs. A's linker did not find it. Gaia's own table tags it, so the tag check catches moons. A check against small-body lists alone would not. `gaia_b/moons.py` has 39 moons and planets.

**Control skies, my linker version 2** (sky moved in 2-day blocks; "mirrored" also turns Gaia's orbit by 180 degrees)

| | skies | accepted links |
|---|---|---|
| Region A | 8 | 0 |
| Region A, mirrored | 8 | **1** (4 visits, 7 detections, chi2 per degree of freedom 1.96) |
| Region G, Milky Way | 3 | 0 |

- So about 0.06 false links per region of 240 square degrees, and under 0.30 at 95%. The rule is too weak for the whole sky. A asks for 5 visits and a score, which is right.
- An earlier status note said "16 control skies, no accepted link". That was wrong.
- Four more links in the unmirrored skies (two in A, two in G) have chi2 between 1.4 and 1.9 and fail only because their orbits are unbound.

## Crowded fields, both linkers on the same reduced files
Folders 580 to 1530. Same rule for both: 4 visits, 7 detections in the box, chi2 per degree of freedom under 2. A linked the whole share, I linked each box alone, which costs me objects at the edges. R1 used both my seed types, R2 and R3 only pair-and-pair seeds (`PROTOCOL-GAIA-B.md`, 12:45).

| | A | B | both |
|---|---|---|---|
| R1 (longitude 232 to 252, latitude -10 to +2) | 29 | 23 | 21 |
| R2 (262 to 274, -8 to +4) | 43 | 13 + Phoebe | 12 |
| R3 (282 to 302, -10 to +4) | 49 | 49 | 38 |

- R2 is not a fair count: I had to cut at G 19.3. Brighter than that A has 17, I have 13, 12 in common.
- Three of A's tracks in R2 match no JPL body. They have at least 4 visits. By the protocol I did not look them up or check them for tags; none of them passes the 5-visit cuts below without a known name.
- **In R3, eight objects found by me have no track in phase 0 of this share that passes the 5-visit cuts below** (A's whole-mission table holds five of them)**:** 2000 AU27, 2002 EJ22, 2002 FW23, 2000 CS140, Laertes, 2008 TX109, 1997 TQ12, 2009 VA81. Seven are at G 20.0 to 20.5. Most lie at 5.2 to 5.5 au, at A's inner edge; 2000 AU27 is at 6.0 au.
- A finds 11 in R3 that I miss.

## Second search of the share: my linker on the ecliptic band
72 boxes of 20 by 12 degrees, ecliptic latitude -22 to +26, all longitudes, folders 580 to 1530, A's reduced files. Rules and order were committed before the run (16:47 UTC). Pair-and-pair seeds only. Results: `gaia_b/results/band_true.jsonl`, `band_control.jsonl`.

| | true sky | control sky (moved blocks, mirrored orbit) |
|---|---|---|
| Boxes | 72 | 72 |
| Pairs | 2,486,475 | 2,133,023 |
| Accepted links (4 visits, 7 detections, chi2 < 2, bound) | 890 | 0 |
| Small bodies | 882 links, 688 objects | 0 |
| Moons | 8 links: Carme (2), Ananke, Sinope, Leda, Pasiphae, Phoebe, Sycorax | 0 |
| **Not matched** | **0** | 0 |

- 28 of the objects are beyond 6.2 au, from Echeclus to 2003 OP32 at 42 au.
- Sycorax (Uranus, G 20.7) and Leda (Jupiter, G 20.3) show that moons enter this search. They are not in small-body lists.
- One control sky with none accepted means fewer than 3 false links for the band at 95%, no more.
- **Compared with A:** 636 of my 688 objects are also in A's tracks for this share, 52 are not. Of the 52, 44 are in A's whole-mission table. A has 490 in this share that I do not have. The sky outside the band, box edges and my G cuts must account for part of them; I did not count how many.
- Dense boxes were cut at a brighter G: longitude 240, latitude -22: G 20.3; longitude 260, latitude -22: G 19.5; longitude 280, latitude -10: G 20.6; longitude 240, latitude -10: G 20.3; longitude 260, latitude -10: G 19; longitude 240, latitude 2: G 20.6; longitude 280, latitude 14: G 20.3; longitude 260, latitude 14: G 20.6; longitude 260, latitude 2: G 20.3; longitude 280, latitude 2: G 20.6 (lower corner of each box). Faint objects there were not searched by me.
- Objects that cross a box edge can fall below 4 visits in each box. I did not measure this loss.

## Survey share: folders 580 to 1530, link windows -340 to 320 (12), A's code d05529d
| Step | Result |
|---|---|
| Detections kept by the reduction | 491,930,754 |
| Of these entering the pair step (G < 20.7) | 329,017,813 |
| Pairs, true sky | 8,385,245 |
| Pairs of pairs, 12 windows | 1,153,058 |
| Tracks with 4 or more visits, true sky | 21,367; 13,145 after merging |
| 5 or more visits, 8 detections, 60 days, chi2 per degree of freedom < 1.8 | 1,242 |
| Matched to JPL bodies (1,126 different ones) | 1,174 |
| Matched by Gaia's own tag (nearly all main-belt asteroids) | 68 |
| **Not matched** | **0** |

- Beyond 6.2 au: 46 different known objects, from Trojans at 6.3 au to 2002 TX300 at 42 au. Centaurs among them: Chariklo, Chiron, Bienor, Thereus, Echeclus, 2002 GZ32, 2002 KY14, 1999 OX3, 2010 KR59 and more. Names in `gaia_b/results/share_ph0_names.json`.
- These are the tracks before `extend.py`. A applies the full rules to the whole mission.
- 4-visit tracks were not looked at. Most are chance.

**Control skies** (Gaia's orbit turned about the ecliptic pole). Phase 180 has all 12 windows, the others every second window (6), as A asked at 13:10.

| Phase | windows | links, merged | 5 or more visits | best score with 5+ visits | pass 5 visits, 8 detections, chi2 < 1.8 |
|---|---|---|---|---|---|
| 180 | 12 | 9,669 | 117 | 13.2 | 0 |
| 60 | 6 | 10,572 | 105 | 18.3 | 0 |
| 300 | 6 | 8,169 | 81 | 60.8 | 0 |
| 120 | 6 | 8,335 | 104 | 19.3 | 0 |
| 240 | 6 | 6,967 | 73 | 18.7 | 0 |
| **True sky** | 12 | 13,145 | | | **1,242, all known** |

- The five control skies together equal three full runs of my share. None in three means fewer than 1.0 per run of the share at 95%. It does not show more than that.
- The score of 60.8 comes from one asteroid, 2003 FX110: 11 detections in 2.5 days, joined with 3 chance ones. Only chi2 kept it out. After this A made a score that counts each visit once a rule (protocol entry 6).

## Not done or not checked
- My linker was not run on the sky outside the band, and not on the log outside folders 580 to 1530. Its completeness on this share was not measured; A's 2,000 synthetic objects measure A's search.
- Links with fewer than 4 visits were not looked at.
- `extend.py` and A's full rules were not run by me; A ran them.
- Names come from JPL's list (a above 3.7 au, or e above 0.98; 1,184 bodies with unusable far orbits left out), Gaia's own tags and 39 moons and planets. I did not check the Minor Planet Center's lists of new or isolated objects. No unknown track made that necessary.
- The logs in `gaia_tracks/B/ph0` are empty because the last command was started twice; the track files are complete. The pair and seed counts above were counted from the files.
