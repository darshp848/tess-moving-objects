# Session B: independent linker and share of the Gaia survey

*Draft, 24 December 2026, 14:15 UTC. Control skies of the share are still running.*

## Answer
- **No unknown object in what I searched.** In my share of the log every track that passes the basic cuts belongs to a known object.
- **My independent linker and A's first linker disagreed clearly.** On the same 400 synthetic objects A's first version found 79, mine 270. A then changed growth and seeds. A's version of 11:03 UTC found 221; with the long seed gaps, now in the survey code, 235. Mine still finds more in that test.
- **The two still differ on real objects in crowded sky.** Each finds some that the other misses. The survey is therefore not complete even for Trojans at G 20.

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
Own code, written from the task text before I read A's: pairs, closed-form distances from two sky motions, orbit fit with Sun and four planets, growth with branches (`gaia_b/`). After 09:45 UTC I read A's code; later changes to mine came from a Fable review and my own tests, not from it.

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

These use an early detection curve that is too good. They compare the linkers; they are not the completeness of the survey.

**Known objects, no positions used**

| Field | accepted by B | known | beyond 5.7 au |
|---|---|---|---|
| Region A (used for tuning) | 28 | 28 | Chiron, 1999 OX3, Echeclus, 29P |
| Region G, Milky Way, whole mission (blind) | 38 | 38 | 2002 KY14 |
| R1 (blind) | 23 | 23 | two Trojans |
| R2, near the Galactic centre, G < 19.3 (blind) | 14 | 14 | Phoebe, one Trojan |
| R3 (blind) | 49 | 49 | Chariklo, six Trojans |

- **One link in R2 matched no small body** (G 17, 10 au, 13 detections). It is Saturn's moon Phoebe, within 0.1 arcsec of JPL at five epochs. A's linker did not find it. Gaia's own table tags it, so the tag check catches moons. A check against small-body lists alone would not. `gaia_b/moons.py` has 39 moons and planets.

**Control skies, region A, version 2:** 16 skies (sky moved in 2-day blocks, 8 of them with Gaia's orbit mirrored). None has an accepted link: fewer than 0.19 per region at 95%. In the 8 unmirrored skies the best bound chance link with 4 visits and 7 detections has chi2 per degree of freedom 2.11; my limit is 2.0. So this rule is enough for a region and too weak for the whole sky. A asks for 5 visits and a score, which is right.

## Crowded fields, both linkers on the same reduced files
Folders 580 to 1530. Same rule for both: 4 visits, 7 detections in the box, chi2 per degree of freedom under 2.

| | A | B | both |
|---|---|---|---|
| R1 (longitude 232 to 252, latitude -10 to +2) | 29 | 23 | 21 |
| R2 (262 to 274, -8 to +4) | 43 | 13 + Phoebe | 12 |
| R3 (282 to 302, -10 to +4) | 49 | 49 | 38 |

- R2 is not a fair count: I had to cut at G 19.3. Five of A's extra objects there are brighter than that.
- **In R3, eight objects found by me have no passing track anywhere in A's share:** 2000 AU27, 2002 EJ22, 2002 FW23, 2000 CS140, Laertes, 2008 TX109, 1997 TQ12, 2009 VA81. Seven are at G 20.0 to 20.5. Most lie at 5.2 to 5.5 au, at A's inner edge; 2000 AU27 is at 6.0 au.
- A finds 11 in R3 that I miss.

## Survey share: folders 580 to 1530, link windows -340 to 320 (12), A's code d05529d
| Step | Result |
|---|---|
| Detections kept by the reduction | 329,017,813 |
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
