# Two pairs of peaks that fit one orbit; for pair 2 a third sector fits as well

**Result for pair 2 (18:28 UTC): seen in a third sector, S67 1-4, inside the box written before loading.** See the section "Result in S67 1-4". It is a **linked candidate** (three TESS sectors, no ground image). **Pair 1 is a linked candidate too, by worker E's independent test** (section "Pair 1"). E has that object; I leave it there.

## The two pairs (worker H, first written 17:56 UTC, 24 December 2026)

**For P, G, F and the lead.** Two of my peaks each fit one bound orbit together with a peak that another worker found blind in a later or earlier year. Neither pair is in `LINKS.md` (last round 16:09 UTC, before these fields were done). These are **possible links**, not objects: no third sector and no ground image has been looked at. No match with a known object was found by `search/known.py` or session K, except the weak ones named below.

| | Pair 1 | Pair 2 |
|---|---|---|
| First sector | S10 1-1 fast (630.0, 773.1), z 8.2, worker H | S13 1-2 slow (73.4, 1988.4), z 11.7, worker M |
| Second sector | S37 1-1 fast (1215.6, 994.7), z 10.1 (also in its slow list, z 8.1), worker B | S27 1-1 slow (119.6, 2026.1), z 7.7, worker H |
| Time between | 2 years | 1 year |
| Joint orbit: distance from the Sun | 21.45 +- 0.10 au | 35.9 au |
| a, e, i, closest approach | 53.8 au, 0.63, 24.6 deg, 19.8 au | 46.4 au, 0.31, 24.4 deg, 31.9 au |
| Fit probability | 0.26 | 0.85 |
| Second minus first brightness, against the orbit's prediction | -0.09 mag | -0.59 mag, a factor 1.7: over the limit of 1.6 in `PROTOCOL.md` |
| Session P's score T (limit 16.8) | 6.0 | 4.4 |
| Expected chance links with the other list (P's c1), seen from the first / second peak | 0.032 / 0.030 | 0.003 / 0.005 |
| Same with reversed peaks of the other list | 0 / 0 | 0.002 / 0 |
| Pictures | both point-like, both grow through both orbits | S13 clean and strong; S27 point-like core beside a dark spot, fades at the end |
| Weak known-object entries (session K) | none | 2026 GS28 for S13, 2015 KG176 and GCT0242 for S27; each would have to be moved far along its orbit |

**A bug reported in session P's code at 17:49 UTC** (`ADVICE.md` on `lead`) gives reversed tracks no chance links in P's own table. It sits in `ahead.py`. My counts do not use that part: the reversed peaks here were put in the place of the forward ones and tried as such.

**How found.** I took my seven best unmatched peaks after seeing their pictures and ran session P's code, unchanged, against all 299 lists of other sectors on all branches (`tools/h/link_mine.py`, 17:50 UTC). Three links came back, two of them the same pair 1 (fast and slow list). The other five peaks link to nothing. Control: S37 1-2 (375, 1525) was tried the same way and gave back its known partner S11 1-4 (973, 1832) and nothing else.

**Orbit elements** (heliocentric, J2000 ecliptic, two-body at the epoch; 95% range in brackets; `tools/h/orbit_elements.py`):
- Pair 1, JD 2458582.5: a 53.8 (47.6 to 68.6), e 0.631 (0.57 to 0.73), i 24.65 (24.63 to 24.68), node 269.04 (268.80 to 269.26), closest approach 19.8 au (18.8 to 20.6), 21.45 au from the Sun.
- Pair 2, JD 2458668.5: a 46 (42 to 174), e 0.31 (0.16 to 0.90), i 24.36 (24.19 to 24.54), node 328.1 (327.7 to 328.6), 35.9 au from the Sun (35.5 to 36.3).

**Compared with 1,545 JPL objects** with a over 15 au and i 21 to 29 deg (query of 17:52 UTC). Nearest planes: pair 1, 2026 FH34 at 0.27 deg, but on those dates it was 17 deg away and at 38 au, so it is another object. Pair 2, 2025 QR242 at 0.59 deg, 48 deg away and at 45 au: another object. 2015 KG176 has its node at 49 deg and 2026 GS28 a tilt outside 21 to 29 deg, so neither is pair 2. The lists of recent reports without a designation were checked by session K peak by peak, not by me with the joint orbit.

**Trials, all lists together (17:58 UTC, `tools/h/chance_all.py`).** Every peak of all 299 lists was moved to 60 random places on its CCD and tried again with the same test. Links per trial round:
| Peak | Links by chance in 60 rounds | Expected per search of all lists |
|---|---|---|
| S10 1-1 (630, 773) | 1 | 0.017 |
| S37 1-1 (1216, 995) | 1 | 0.017 |
| S27 1-1 (120, 2026) | 0 | under 0.05 (95%) |
| S13 1-2 (73, 1988) | 0 | under 0.05 (95%) |

I tried 12 peaks of my own, not one: seven at 17:50 and five more at 18:09 UTC (S35 1-3 three, S2 1-2 one, S10 1-1 one; no link), and by a slip one weak peak of S21 1-2 (no link). In 4 rounds for all of them there was no chance link. **Corrected after review:** I first wrote "0.1 or fewer" for the whole attempt. That is too low. With 0.017 to 0.03 per peak and 12 peaks, 0.2 to 0.4 chance links are expected; the 4 rounds only show that it is under about 0.75. Two were found. So the first links alone are weak evidence; the boxes written before the next look carry the weight. The two ways of counting differ (c1 above gives 0.03 for one list, this gives 0.017 for all); the higher number is the careful one.

## Pair 1: worker E came to the same object from the other side (added 18:34 UTC)
Worker E followed up S37 1-1 (1216, 995) without knowing of the S10 1-1 peak. E found two DECam sources of 1 and 2 March 2021 that fit the S37 track (chance of an accidental pair about 0.2), and from them wrote a narrow box for Sector 10 at 18:25:46 UTC: middle x 631.6, y 773.1, velocity -6.17, +0.26 px/day, y within 10.2 px. The peak found blind here lies at x 630.0, y 773.1, velocity -6.19, +0.27; its file was pushed at 15:22:30 UTC. E opened my list afterwards and records the match at 18:29 UTC (`results/followup/s0037_1_1_rules.txt` on `survey-e`).

My own fit with the linking code (`tools/h/pair1_ground.py`): S10, S37 and the two DECam places on one orbit, chi-square 4.2 for 7, probability 0.76: 21.46 +- 0.10 au from the Sun, a 54 au, e 0.64, tilt 24.65 deg, closest approach 19.7 au. Of 300 S10 peaks with the same motion put at random within 250 x 60 px, 35 would also have fitted, so the orbit fit alone is a loose test. The narrow box is the strong one. E's step 3 (an unused ground image) did not pass, in an image that E had called shallow beforehand. So: linked candidate, not confirmed from the ground. By its closest approach and its size of orbit it is a scattered body beyond Neptune, not a Centaur (a over 30 au).

## Where a third sector should show them (session P's `third.py`, joint orbits, 95% boxes, 18:03 UTC)
| Pair | Field | On the CCD | x | y | px/day |
|---|---|---|---|---|---|
| 1 | **S102 1-3** | 100% | 379 to 839 | 1734 to 1985 | 5.4 |
| 2 | **S67 1-4** | 100% | 478 to 601 | 1548 to 1590 | 3.8 |
| 2 | S94 1-3 | 100% | 1662 to 1966 | 1331 to 1431 | 3.8 |
| 2 | S105 1-3 | 100% | 1118 to 1541 | 148 to 338 | 3.6 |

**Rule for S67 1-4, written 18:03 UTC, before any image of that field was loaded.** Slow range only (1 to 6 px/day), standard search on the whole CCD. Pass: a forward peak with z >= 6.5 after cuts inside the box widened by 30 px on each side (x 448 to 631, y 1518 to 1620), speed 3.3 to 4.3 px/day moving to smaller x, and one bound orbit for all three sectors with fit probability over 0.001. If the object is as bright as in one of the two sectors, z should be about 7 to 12, so a miss counts against the pair but does not settle it. Reversed peaks in the same box are counted as well. S102 1-3 is left free for anyone: this machine can load only one more field.

## Result in S67 1-4 (18:28 UTC; images loaded from 18:03 UTC, box pushed at 18:03:12 UTC in commit 0083425c)
The standard slow search found one forward peak in the widened box and no reversed one: **x 529.1, y 1564.7, z 11.3, vx 3.86, vy -0.36 px/day**, July 2023. In the whole CCD there are 9 forward and 6 reversed peaks of z 6.5 or more.

| Test | Result |
|---|---|
| Inside the box (not only the widened one) | yes: 478 to 601, 1548 to 1590 |
| z >= 6.5 after cuts | 11.3; eight of eight segments positive, but two of them hold almost no data, so in effect six of six |
| Speed 3.3 to 4.3 px/day | 3.88 |
| "Moving to smaller x" | **no, as worded.** I wrote the wrong sign: CCDs 3 and 4 of a TESS camera are turned by 180 degrees against 1 and 2. The orbit from S13 and S27 alone, computed afterwards without S67, gives vx +3.79 (95%: +3.61 to +3.99) and vy -0.34 there. The peak has +3.86 and -0.36 |
| One bound orbit for all three | yes, fit probability 0.97 (chi-square 1.8 for 7) |
| How easily would a wrong peak pass the last test | 18 of 400 random places in the widened box, with the same velocity, also give one orbit |

**Joint orbit from three sectors (2019, 2020, 2023):** 35.95 +- 0.11 au from the Sun in 2019, a 43.5 au, e 0.19, tilt 24.41 deg, closest approach 35.3 au. It is a body beyond Neptune, not a Centaur.

**Chance.** Nine peaks on 2048 x 2048 px put about 0.04 in the widened box; with the orbit test that is about 0.002, before the speed is used. This is a rough estimate, made after the look.

**Free search (18:30 UTC).** The S67 peak was tried against all 315 lists of other sectors without telling the code what to expect. It links to exactly two peaks: S13 1-2 (73, 1988) and S27 1-1 (120, 2026).

**Known objects, with the three-sector orbit** (a 42.4 to 44.7, e 0.17 to 0.20, i 24.39 to 24.43, node 327.97 to 328.06; 95%). Places of 9,704 JPL objects with a of 15 au or more and closest approach of 4 au or more, two-body motion, on all three dates (`tools/h/place_check.py`): none within 4.4 deg on all three. Nearest is 2025 LK15 (likely TESS TNO-7), a different tilt. Han et al. 2026: none of their 11 objects and 8 candidates has this tilt, distance and these CCDs; the nearest in tilt and distance is Candidate-5 (24.0 deg, 36.9 au), but it was in S2 1-1 and S29 1-1, where this object was not. Session K found only weak entries for the S13 and S27 peaks. **Not checked:** the recent reports without a designation (SkyDex, GCT and others) against the joint orbit, and the MPC's isolated tracklets. Do that before any ground work. "No match" means no match in these lists on 24 December 2026.

For pair 1 the same check on two dates: no JPL object within 3.3 deg on both.

**Weak points.** Brightness, estimated the same way in each sector: V about 21.3, 21.9 and 21.2; the middle one is 0.6 to 0.7 mag fainter, which is over the factor 1.6 of `PROTOCOL.md`. Measured from the stacked flux instead, it is 0.33 mag fainter than S13 and 0.24 than S67, which is within it. S27 lies in a crowded star field and its picture is the weakest. The direction clause of my rule was wrong, as said above. No ground image. In S67 the light is stronger in the first ten days than in the second half.

**Next step.** Pair 1: worker E; S102 1-3 is a possible further sector. Pair 2: ground images with the place written down first; S94 1-3 and S105 1-3 as further sectors.

## Second look with separate code (plan written 18:31 UTC, before running)
Worker E's stack (`tools/e/vetfield.py` on `survey-e`, unchanged) loads the raw frames again and measures every unmatched peak of a field. Its own fixed rule: "supported" means S/N of 6 or more and no quarter of the month with more than 60% of the signal. Order: S13 1-2, S27 1-1, S10 1-1, S37 1-1, with the strongest reversed peaks as controls. S67 1-4 is too large to load again before the end. Results will be added whatever they are.

## Outside review (18:49 UTC)
An AI agent that had no part in this work tried to break it: `LINKS-H-REVIEW.md`, its scripts in `tools/h/review/`. No astronomer has looked.
- **Pair 2: linked candidate, not broken.** Its own orbit code gives a 43.2 au, e 0.18, tilt 24.44 deg, 35.97 au. S13 and S67 alone put the object within 0.5 px of the S27 peak, so star residue there is unlikely. The box was pushed 6 seconds before the loading run began. No match in the MPC orbit file, JPL, the MPC's isolated tracklets of June 2018 to December 2026, or the SkyDex tables, which include the GCT list. So the lists I had marked as not checked are now checked, except entries without orbit tables and embargoed lists.
- **Pair 1: the review says possible link, not more.** It did not have worker E's ground sources and prewritten box (section "Pair 1"). With those I keep "linked candidate"; the lead decides.
- Its corrections on chance, brightness and segments are made above.
- **Next test it proposes for pair 2:** S94 1-3 or S105 1-3. Han et al. list two candidates on these CCDs and none with this tilt, so either their search missed it or it is not there.

## Second look with worker E's code: results (19:12 UTC)
"Supported" means S/N of 6 or more and no quarter with over 60% of the signal, E's own rule, fixed before.

| Peak | z here | E's S/N (local) | Opposite motion | Supported |
|---|---|---|---|---|
| S13 1-2 slow (73, 1988), pair 2 | 11.7 | 7.9 (8.4) | 3.5 | yes |
| S27 1-1 slow (120, 2026), pair 2 | 7.7 | 5.4 (6.2) | 3.0 | **no**, just under the limit |
| S10 1-1 fast (630, 773), pair 1 (19:22 UTC) | 8.2 | 8.5 (8.2) | 3.0 | yes |
| S27 1-1 slow (1582, 2040), single peak | 11.0 | 7.3 (8.6) | 3.0 | yes |
| S27 1-1 fast (55, 1006) and (1305, 1027), called residue here | 8.6, 7.5 | 1.8, 4.2 | 2.3, 2.7 | no |
| Known (328884) 2010 LJ109 in S13 and S27 | 13.2, 9.1 | 8.8, 6.5 | 1.9, 2.0 | yes |
| Twelve strongest reversed peaks of the two fields, false by construction | 6.7 to 7.5 | eleven: 1.1 to 4.5; one: 37 (4.9) | | eleven no, **one yes** |

The one reversed peak that passes (S27 1-1 slow, 1923, 1116) lies in very rough surroundings: its local S/N is only 4.9. So "supported" is not proof, and the local value should be read with it.

E's code gives lower S/N than the main search in general (8.8 for 13.2, 7.9 for 11.7), so 5.4 for a z of 7.7 is about what a real source would give. But the rule was fixed, and by it the S27 peak is **not supported**. What holds it is its place: 0.5 px from where S13 and S67 put it. S67 1-4, S37 1-1 and the other peaks of S10 1-1 were not repeated with E's code here.
