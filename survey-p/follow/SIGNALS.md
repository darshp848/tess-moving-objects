# Signals followed by the follow-up desk

25 December 2026, 02:18 UTC. AI session; no astronomer has checked this. Nothing was sent to anyone. Rules: `../FOLLOW-RULES.md`. One TESS sector is only a peak. "Open" means not decided.
Images were opened for P1 only (25 December 2026, 02:21 to 02:27 UTC, after the rules and places were pushed).

| Name | Field, range | z | x, y | px/day | V | State | Reason |
|---|---|---|---|---|---|---|---|
| **P1** | S83 1-4 fast | 11.0 | 1540, 144 | 12.5 | 21.8 on the pipeline's scale, 21.3 corrected | open by the rules, but **three deep Mt Lemmon nights inside the sector show nothing**; see below | Point source in TESS, both halves 9.1 and 11.8, all eight parts positive. Matches no list the known-object desk checked; one weak one-night lead (OrbitSift GCP0004) |
| - | S83 1-4 fast | 8.9 | 474, 1287 | 17.9 | 22.6 | not followed | Marked CROSS: a known asteroid gives part of its light. The picture shows the trail of that asteroid in the last part (8.4; the others 1.0 to 3.3), so it is not a clean point |
| P2 | S42 1-2 fast | 8.0 | 1747, 1090 | 16.9 | 21.4 | open, last in line (over 14 px/day) | Halves 4.0 and 8.4, so rule (a) does not apply. The picture shows a chain of blobs beside a scattered-light edge: probably noise, but not proven false |
| - | S42 1-2 fast | 8.0 | 1547, 613 | 10.8 | 21.2 | **false** | Rule (a): first half 2.2. Rule (b): broad patches of scattered light in most parts, no point source |
| P3 | S42 1-2 fast | 7.99 | 1774, 1342 | 11.6 | 22.0 | open, third group (z under 8) | Halves 4.7 and 6.2. A small source in the sum, but uneven: odd bins 6.4, even bins 3.5, and three of eight parts at zero or below 0.3. Not false by the rules |

**Rule (a) is harsh in S42 1-2:** the known object 2014 MA70 (z 10.5) has a first half of 3.0, just at the limit, because scattered light spoils the first half of that sector.

## P1: ground images, 25 December 2026, 02:35 UTC
| Night (2024) | Region usable | S/N 5 at | Highest S/N in the region | S/N P1 should have, G 21.0 to 21.6 | if G is 21.9 |
|---|---|---|---|---|---|
| 9 Sep | 92% | G 22.09 | 3.7 | 14 to 8 | 6.0 |
| 24 Sep | 86% | G 22.24 | 3.2 | 16 to 9 | 6.8 |
| 4 Oct | 97% | G 22.10 | 3.4 | 14 to 8 | 6.0 |

- **Expected brightness.** Ten known objects of tonight come out 0.18 to 0.80 mag fainter in the pipeline than at JPL (middle 0.44). P1 at 21.76 is then V 21.0 to 21.6. In most hits on known objects G lies within 0.2 mag of the JPL V, so G 21.0 to 21.6 is used.
- **What the nights show.** No spot of S/N 5 in the region on any night, before any shape cut matters. On the whole maps (800 x 800 arcsec, about 85% usable, moving with P1) there is one spot of S/N 5.2, 112 arcsec away, on 9 September only.
- **Control.** Okyrhoe (JPL V 21.1, 13.0 px/day, z 17.5, pipeline V 21.3) went through the same steps from its TESS peak: S/N 13.6 and 11.4 on two Mt Lemmon nights and 27.9 on one DECam night, all within 0.25 arcsec of JPL. So the method sees an object of this speed.
- **So:** a steady point source with P1's motion and brightness is very unlikely at the TESS place. What stays possible: a start track that is wrong by far more than for the ten known objects, light much fainter than TESS says, or bad luck with masked spots (8%, 14% and 3% of the region) on all three nights.
- **Label.** The rule for "not supported" asks for S/N 8 or more at the TESS brightness made 0.7 mag fainter (G about 22). The nights reach 5 to 6 there. So the label stays **open**, and P1 is not seen again.
- **9 September first failed** because the star list (Gaia, copy at Harvard) came back empty for two of four images. The same request answered minutes later. An empty list is now asked for again; no other setting was changed. The first run is kept in `P1/look_first_run.json`.
- **Not looked at:** DECam 26 August 2024 (region 141 arcsec, limit 120), ZTF, two Mt Lemmon nights with regions over 120 arcsec.
- **Next:** Sector 70. Box in `P1/box_s0070.json`, written 02:32 UTC before that sector was searched; test in `match.py`.

## P4 and P5: written 25 December 2026, 03:22 UTC, before any image was opened
| Name | Field, range | z | x, y | px/day | V pipeline (likely V) | From TESS alone | Picture |
|---|---|---|---|---|---|---|---|
| P4 | S83 1-3 slow | 8.5 | 2014, 1917 | 3.4 | 23.0 (22.2 to 22.8) | 41 to 58 au, tilt not measured | small point, both halves 6.2 and 5.7; seven of eight parts positive, the first is off the chip |
| P5 | S83 1-4 slow | 7.7 | 1675, 526 | 3.6 | 22.8 (22.0 to 22.6) | 38 to 55 au, tilt not measured | small point, steady growth |

Likely V: the pipeline value less 0.18 to 0.80 mag, the spread on ten known objects of this night. Places: `P4/places.json`, `P5/places.json`.
**Expected S/N of one night before looking**, from the depth of earlier nights of the same cameras (S/N 5 at G 22.0 to 22.2 for Mt Lemmon, 23.1 to 23.3 for one DECam i image under a clear sky), with G equal to V: 
- P4: Mt Lemmon 2.4 to 5; DECam 6 to 14.
- P5: Mt Lemmon 2.9 to 6; DECam 8 to 17.
So Mt Lemmon alone will probably not reach S/N 5 on two nights. No spot there means little. The DECam night is the real test. The sum over all nights is support only.

**P4, round 2, written 03:39 UTC before its images were opened.** Places: `P4r2/places.json`. 13 Mt Lemmon nights hold the region, 2023-09-16 to 2025-10-18. If P4 has G 22.6 as in the DECam image, each night gives S/N 2 to 4, so hardly any reaches 5 alone. All 13 added along one orbit should give about 8 to 11. **The fair test is that sum against shifted copies**; it is support, not "seen again".

## P4: result, 25 December 2026, 04:01 UTC
**State at that time (see round 3 below for the later one): strong evidence from the ground for one slow object, not called "seen again".** It rests on one good DECam spot and on many weak Mt Lemmon nights, not on two clear nights.

**Round 1** (within 60 days, region from TESS alone): DECam 26 August 2024, S/N 8.0, G 22.6 (expected 6 to 14), inside the region. By itself that means little: 0.64 such spots are expected in the region by chance. Mt Lemmon: four nights, no spot of S/N 5.
Along the orbit through the DECam spot the four Mt Lemmon nights add up to S/N 6.8 (cloud read coarsely) to 8.0. Of 1000 sets with the nights shifted apart 1 does as well as 6.8; of 24 shifted places none as well as 8.0. **This test was thought of after the spot was seen.**

**Round 2, a prediction** (places in `P4r2/places.json`, written before the images were opened; 13 Mt Lemmon nights, September 2023 to October 2025). Night after night, nearest region first; a night joins the orbit only after it was tested (`chain.py`, `P4r2/chain.json`):

| Night | Region, arcsec (half axes) | S/N | Share of other places as good |
|---|---|---|---|
| 2024-11-23 | 6.7 x 3.3 | 4.2 | 0.002 |
| 2024-12-13 | 2.8 x 1.6 | 2.0 (shallow night) | 0.18 |
| 2024-12-24 | 4.4 x 1.8 | 4.2 | 0.001 |
| 2023-12-17 | 14.8 x 3.7 | 4.0 | 0.012 |
| 2023-12-05 | 1.3 x 1.1 | 4.7 | 0.001 |
| 2023-11-05 | 1.3 x 0.9 | 4.2 | 0.001 |
| 2023-10-11 | 2.5 x 0.8 | 5.6 | 0.001 |
| 2023-09-16 | 2.3 x 0.7 | 4.9 | 0.001 |
| 2025-10-18 | 5.0 x 1.0 | 3.5 | 0.005 |
| 2025-10-15 | 5.1 x 1.0 | 5.0 | 0.001 |
| 2025-06-20 | 1.8 x 0.6 | 2.7 (shallow night) | 0.044 |

0.001 is the smallest share this test can give. All eleven together: 3 in 10^16 as a formal number. **Control:** the same chain moved by 60 arcsec, four times: no night joins, combined chance 0.07 to 0.4. The other two nights could not be used (stars, edge).
- **Not evidence:** the sum over nights in `P4r2/leave_one_out.txt` (S/N 14.5 for 15 Mt Lemmon nights). It is biased, because each place was first chosen as the brightest spot of its region. Use the DECam-only orbit below in its place.
- **One orbit** takes all: chi-square 11 for 24 free numbers, largest ground residual 0.9 arcsec. a 41.62 (41.59 to 41.65) au, e 0.082 (0.078 to 0.086), tilt 31.04 deg, q 38.2 au, node 321.8, 44.2 au from the Sun in September 2024. Brightness: G 22.6 in the DECam image, 22.3 in the mean of Mt Lemmon.
- **Known?** Nothing in the MPC orbit file of 25 December 2026 has this tilt, node and size (nearest: 2026 DT92, a 43.6, e 0.23, tilt 32.3). No tracklet within 1 arcmin of the path in the MPC file of isolated tracklets, 2016 to 2022. The published lists (OrbitSift, SkyDex, Giorgi) were checked only by the known-object desk with the loose TESS orbit. **They must be checked again with this orbit.**

**What is weak**
- By the letter of the rules two nights pass all cuts: DECam 8.0 and Mt Lemmon 15 October 2025 with 5.04, just at the limit. The spot of 5.6 on 11 October 2023 fails a cut of the spot list. The case is the sum, not these two.
- Three faint peaks (S/N 4.4 to 5.0) were used to narrow the region before round 2, and two rules were added for round 2 before its images were opened.
- The full round-2 run with 200 copies was stopped before its end. There is no `look.json` for it; the chain and its control replace it.
- One program only. Motion inside a night was not tested.

**Next test then: Sector 56, camera 1, CCD 3** (September 2022). **Done since by the second program: not passed.** S/N 2.3 at the fixed place, where that program expected 4.5; 15 of 348 other places are as high. What was written here before it: With this orbit P4 enters the chip at x 2047 on about BTJD 2834.8 and runs to x 1987, y 1737 at the end, so it is on the chip for two thirds of the sector. The place is known to 0.1 px. Expected z about 7 at one fixed place. A sum along the predicted path is better than a blind search. It is not on 1-4. No other sector from 1 to 111 holds it.
Older DECam images may show it too; that would be a third round and needs a new rule.

## P5: result, same time
**Open, weak support.** Region from TESS alone; five Mt Lemmon nights usable. The DECam image of 26 August 2024 has no usable image of another night to compare with, so it does not count.
- One spot of S/N 5.4 (30 October 2024, G 21.9), and the other nights do not follow it: 48 of 288 shifted places do as well. Probably chance.
- Best sum along any orbit of the TESS cloud: S/N 8.5, on a different orbit. Expected for G 22.2 to 22.5: 8 to 10. Of 300 sets with the nights shifted apart, 2 do as well. So there may be something, but no night shows it.
- Round 2 is not done: its rule needs a spot that the other nights support.
- **Second sector:** S42 2-2 holds 85% of the orbits (band x about 1718 to 1730, 105 px wide, y 953 to 2043, 3.1 to 3.7 px/day, expected z 7.5). S56 1-4 holds 40% (71 px wide, 3.6 to 4.2 px/day, expected z 8). Boxes: `P5/box_s0042.json`, `P5/box_s0056.json`.

## P4, linked candidate, round 3: old DECam images, 25 December 2026, 04:25 UTC
**P4 is a linked candidate: one moving source in single DECam images of 2015, 2017 and 2024, on one orbit with the TESS track.** Limits: one TESS sector only; TESS Sector 56 did not pass (S/N 2.3 where 4.5 was expected, `P4second/result.md`); round 1 is the weak link, because its sum test was made after its spot was seen; no astronomer has checked it. A second program finds the same light in the same images, and a reviewer could not break it (`P4review.md`). The count on shifted copies is below.
Rule and places were on `origin/survey-p` before an image was opened: `P4r3/places.json` (04:12 UTC) for 2016 and 2017, `P4r3/places_b.json` (04:21 UTC) for 2015. Program `round3.py`. Picture: `P4r3/P4_decam_2017.png`.

| Image | Counts by the rule | Region (half axes, arcsec) | Spots expected by chance | Result | Miss from the written place, E and N, arcsec |
|---|---|---|---|---|---|
| 2017-07-21 r, 72 s | yes | 39 x 5 | 0.10 | **S/N 12.0**, G 22.3 | 4.0, 2.2 |
| 2017-07-21 g, 148 s | no (expected S/N 5.7, needed 6) | 39 x 5 | 0.04 | S/N 14.6, G 21.8 | 4.0, 2.5 |
| 2017-07-25 r, 52 s | yes | 40 x 5 | 0.003 | **S/N 9.2**, G 22.5 | 3.8, 2.3 |
| 2017-08-21 r, 109 s | yes | 41 x 5 | 0.11 | **S/N 9.8**, G 22.2 | 4.0, 2.5 |
| 2017-08-22 r, 46 s | no (35% usable) | 41 x 5 | | the place is masked here (the second program measures S/N 14.3) | |
| 2016-08-11 z, 120 s | no (expected 5.6) | 54 x 6 | 0.6 | highest S/N 5.0, not a hit | |
| 2016-08-11 g; 2017-07-25 g | no | | | the brightness scale failed its test (star colours in g); not measured | |
| 2015-10-29 z, 143 s (step b) | yes | 3.5 x 0.5 | 0.002 | **S/N 6.3**, G 22.9 | 0.3, 0.3 |

- **All images that count have a hit: four nights of four.** The chance of the three nights of step a by accident is the product of the three numbers, 0.00004; with 2015 it is 1 in 10^7. The three nights of 2017 miss the written place by the same 4 arcsec, as one orbit error would, while the object moved by half a degree between the first and the last.
- **One orbit** through TESS and 17 ground places, 2015 to 2025: chi-square 15.6 for 34 free numbers, largest ground residual 1.1 arcsec (Mt Lemmon), DECam at most 0.23 arcsec. a 41.615 +- 0.005 au, e 0.0813 +- 0.0001, tilt 31.044 deg, q 38.23 au, node 321.816, argument of perihelion 254.4 deg, 44.19 au from the Sun in September 2024 (heliocentric; `P4r3/orbit.json`, positions in `P4r3/ground_all.json`).
- **DECam alone** (reviewer): one orbit through the five DECam places of 2015 to 2024, without TESS and Mt Lemmon, has chi-square 1.7 for 4 free numbers and a largest residual of 0.18 arcsec: a 41.609 au, e 0.0812, tilt 31.044 deg. The second program finds a 41.612 au from seven DECam places. It also finds P4 on 22 August 2017 (S/N 14.3), the night that was masked here.
- **Cross-check:** an orbit from TESS and the four DECam nights of 2017 and 2024 alone predicts the 11 Mt Lemmon places within its error (up to 8.5 arcsec, region up to 20 arcsec long).
- **Nothing fixed at the hits:** no Gaia star within 27 arcsec, and the images of other dates are empty there. Pan-STARRS has only single, unmeasured detections closer than 3 arcsec; a star of r 21.6 lies 3.4 arcsec from the place of 25 July 2017 and shows as a second source in the picture. The Legacy Surveys catalogue could not be read for these places.
- **Motion inside a night (Mt Lemmon):** 15 nights together, three or four images each, 0.3 to 1.2 arcsec of motion. The sum is best at 0.9 times the predicted motion. Moving is better than fixed by 10 in chi-square (3 sigma) and better than moving backwards by 41 (`P4r3/motion.json`). DECam has one usable image in most nights; the pair of 21 July 2017 is 2 minutes apart, too short.
- **Known?** SkyBoT (IMCE) lists no known object at the place on three of these dates. The MPC orbit file has nothing like it. The published lists were checked again with this orbit at 04:26 to 04:31 UTC: no match (`P4known.md`).
- **Not looked at:** six CFHT images in u and CaHK (too shallow), SDSS and Pan-STARRS single images, Subaru HSC (account), the NOIRLab archive (does not answer).

### Count on shifted copies for round 3, 25 December 2026, 04:52 to 04:58 UTC
Plan written before (`P4r3/copies_rule.md`), numbers in `P4r3/copies.json`, program `copies.py`. The whole search of round 3 (three r images of 21 and 25 July and 21 August 2017, same regions, same steps, one orbit with TESS and the 12 places of 2023 to 2025) was moved to other parts of the same exposures.

| | Copies |
|---|---|
| Independent copies that could be used (129 on the same chips, 150 on a second chip of each exposure) | 279 |
| with a spot of S/N 5 on one night | 18 |
| with spots on two or three nights | **0** |
| with two or three nights linked on one orbit | **0** |

**Chance: 1 in 280 (0.0036) at most, under the limit of 1 in 100.** 0.0036 is the smallest number that 279 copies can give. The real place, sent through the same code, has all three nights on one orbit (S/N 12.9, 10.4 and 9.2). No region touches another or the real one on any night. Step b (2015) was not needed for any copy, so the 2015 hit is not part of this number.
- **What the number does not hold:** it was counted after the result was known. It covers round 3 only. Rounds 1 and 2 supplied the orbit; if they had been wrong, round 3 would have found nothing.
- **With this, the points of `tasks/open.md`, step 5, are met as far as this desk can tell:** single images of more than two nights at S/N 5 or more, one orbit with the first sector, nothing there on other dates, chance under 1 in 100 on shifted copies. The word is for the lead and the reviewer to decide. Until then: linked candidate.

## P5, same time
**No round 2.** Its only spot (30 October 2024, S/N 5.4) is not supported: on the orbit through it three deeper nights should show S/N 6 to 7 and give about 2. So there is no start that keeps the rules. P5 stays open, with weak support from the sum (2 of 300). The next test is a second TESS sector (S42 2-2).

## Fast leftovers and false ones, 25 December 2026, 04:30 UTC
No ground image was opened for any of these. Halves are z in the first and second half of the sector.

| Name | Field, range | z | x, y | px/day | Halves | State | Reason |
|---|---|---|---|---|---|---|---|
| P6 | S83 1-4 fast | 7.98 | 358, 552 | 11.0 | 5.8, 5.8 | **open, first for round 1** | Small point beside a dark band; all eight parts positive (1.9 to 3.8); odd and even bins alike. No asteroid light. Two reverse leads with one-day arcs fit badly (chi-square 23 and 31) |
| P7 | S43 1-1 fast | 8.35 | 427, 1231 | 15.1 | 5.6, 7.4 | open, last group (over 14 px/day) | Not false by the rules, but doubtful: a dark hole of a star lies beside it in two parts, and two other parts show a broad streak, not a point |
| P8 | S44 1-4 fast | 8.08 | 1380, 307 | 16.0 | 5.2, 5.7 | open, last group (over 14 px/day) | Not false by the rules, but doubtful: streaks along the motion and dark star holes in several parts; one bin near S/N 8 at the start |
| - | S43 1-1 slow | 7.8 | 793, 256 | 5.6 | 7.4, 1.9 | **false** | Rule (a): second half 1.9. The signal stops after one third of the sector, in a bright patch |
| - | S43 2-3 slow | 7.8 | 1994, 868 | 2.1 | 6.2, 4.6 | **false** | Rule (b): broad residue along the chip edge, no point; a reversed peak lies beside it |
| - | S43 2-3 slow | 7.6 | 1996, 825 | 2.4 | 5.3, 5.2 | **false** | Rule (b): same edge residue; odd bins 3.3, even bins 9.3 |

**P6, P8 and P7, round 1, written 04:40 UTC before their images were opened.** Places in `P6/`, `P8/`, `P7/places.json`. Only Mt Lemmon nights have a region under 120 arcsec. Expected S/N of one night of usual depth (G 22.1), for the pipeline V less 0.18 to 0.80 mag:
- P6 (V 21.8 to 22.4; 9 to 16 au): 4 to 7. Nights 9 and 24 September and 5 October 2024. The DECam pair of 24 August has a region of 154 arcsec and is not opened. S70 1-3 holds 70% of the orbits; box in `P6/box_s0070.json`, written before that sector was searched.
- P8 (V 20.9 to 21.5; 11 to 15 au, backward or steep orbit): 9 to 16. Four nights, 7 October to 14 November 2021.
- P7 (V 21.4 to 22.1; 5.0 to 6.0 au, tilt 8 deg, so like a Jupiter Trojan): 5 to 10. Nights 10 September and 10 October 2021.

### Result of round 1 for P6, P8 and P7, 04:47 UTC
**None is seen again. All three stay open.** Expected S/N is for the likely V given above.

| Name | Night | Region usable | S/N 5 at | Highest S/N in the region | Expected |
|---|---|---|---|---|---|
| P6 | 2024-09-09 | 93% | G 22.15 | 4.8 | 4 to 7 |
| P6 | 2024-10-05 | 83% | G 21.93 | 3.4 | 3 to 6 |
| P6 | 2024-09-24 | 0% (chip edge) | | | |
| P8 | 2021-10-07 | 94% | G 21.84 | 3.3 | 7 to 13 |
| P8 | 2021-10-28 | 99% | G 22.09 | 2.4 | 9 to 16 |
| P8 | 2021-11-09 | 93% | G 22.25 | 3.8 | 10 to 18 |
| P8 | 2021-11-14 | 87% | G 22.07 | 3.6 | 9 to 15 |
| P7 | 2021-09-10, 2021-10-10 | 0% (chip edge) | | | 4 to 7 |

- **P6: weak hint, no more.** The two nights add up to S/N 5.8 along one orbit (expected 5.5 to 7.3 for G 22.2 to 22.5). Of 300 sets with the nights shifted apart 8 do as well. No spot reaches 5, so there is no round 2. **Sector 70 is the next test.**
- **P8: probably not real.** Four good nights show nothing where S/N 7 to 18 is expected. The best sum, 5.4, is matched by 77 of 300 shifted sets. The label stays open, because "not supported" asks for S/N 8 at 0.7 mag fainter, and the nights reach 5 to 7 there. S42 4-2 and S43 2-1 hold all its orbits in a small region.
- **P7: not tested.** Both Mt Lemmon nights with a small region have its place off the chip. No DECam or CFHT image within 60 days. S42 3-2 holds all its orbits in a region of 12 x 4 px.
- ZTF was not asked again for these three; earlier in the night IRSA broke off nearly every request.

## P5 in Sector 42, camera 2, CCD 2: 25 December 2026, 05:06 UTC
**No link, and the test says little.** `match.py` by the rule written before (box of 03:23 UTC): the field's slow search has one forward peak over z 6.5 that is not a known object, and it is not in the box. One reversed peak lies in the box with a wrong speed. Chance links expected: 0. File: `P5/match_s0042_2_2.json`.
**The sector is far shallower than the box assumed.** At 2.7 to 4.3 px/day a planted object of V 20.5 has S/N 15 there and 37 in S83 1-4. So P5 (z 7.7) would have z of about 3 there, not 7.5. The known object 2015 RR245 (V 21.8) is not found in this field either. P5 stays open.
**The "strength" that `follow.py cloud` prints for other sectors allows only for distance and phase, not for the depth of the field.** Read all such numbers above as upper limits, those for P1 and P6 in Sector 70 too.

## P1 and P6 in Sector 70, and P1 round 2: 25 December 2026, 05:40 UTC
**P1 links two TESS sectors, but no ground image shows it, not even a DECam image that should show it at S/N 31 to 54. The two results contradict each other. P1 is a TESS link with a failed ground test, not a confirmed object.**

**The link** (`P1/match_s0070_1_3.json`, rule and box written at 02:32, before the sector was searched): S70 1-3 fast (706.3, 1273.3), z 11.5, clean point, halves 7.2 and 8.7. Joint orbit with S83 1-4 (z 11.0): fit probability 0.91, brightness ratio 0.92, 0 links expected by chance in over 60,000 tries with other peaks. a 19.3 (17.3 to 23.3) au, e 0.57 (0.50 to 0.66), tilt 7.56 deg, q 8.4 (7.9 to 8.7) au, 9.2 au from the Sun in October 2023. No similar orbit in the MPC file.

**Ground** (`P1r2/`; rule and places on origin at 05:34:57, images opened after 05:35; the three nights of 2024 at Mt Lemmon had been seen before):

| Night | Region, arcsec | Usable | S/N 5 at G | Expected S/N, G 21.6 to 21.0 | Highest S/N |
|---|---|---|---|---|---|
| **DECam i, 2024-08-26** | 29 x 18 | 77% | 23.6 | **31 to 54** | **3.6** |
| Mt Lemmon 2023-09-19 | 30 x 15 | 86% | 22.1 | 8 to 14 | 2.6 |
| 2023-10-15 | 21 x 14 | 91% | 21.3 (shallow, does not count) | 4 to 6 | 2.8 |
| 2023-11-06 | 47 x 14 | 99% | 22.1 | 8 to 13 | 2.9 |
| 2023-11-07 | 50 x 14 | 92% | 22.1 | 8 to 13 | 3.7 |
| 2024-09-09 | 20 x 15 | 93% | 22.1 | 8 to 14 | 3.3 |
| 2024-09-24 | 16 x 15 | 86% | 22.2 | 9 to 16 | 2.8 |
| 2024-10-04 | 30 x 16 | 97% | 22.1 | 8 to 14 | 3.3 |

- **By the rule it does not show:** six nights count, have 80% or more of the region usable, and have no spot of S/N 4. No hit, so no shifted copies were needed.
- **Each TESS peak alone fails too** (`each_sector_alone.json`): in the region of the S83 track alone and of the S70 track alone there is no spot of the right brightness either. In the wide S83-only region on the DECam image the one spot has G 23.5. So a wrong link of two real point sources does not explain it.
- **As a wide source:** single nights show nothing, but they are not deep for this (limit G 19.9 to 21.1 for a glow within 5 arcsec, 19.0 to 20.3 within 10). All eight nights added along one orbit (thought of afterwards, `wide_sum.json`): 5 arcsec S/N 3.2 where 5.7 to 9.9 is expected, 133 of 500 shifted sets as good; 10 arcsec S/N 1.7 where 2.6 to 4.5 is expected, 367 of 500 as good. **A point and a glow within about 5 arcsec are unlikely. A fainter glow spread over 10 arcsec or more, without a core, is not excluded.** TESS pixels are 21 arcsec wide and would not see the difference.

**What could it be? Open.** (a) A very spread-out comet. (b) Something inside TESS. P1 moves much like Saturn, which stands 22 deg away in S83 and 17 deg in S70, outside the camera: 1.80 against 1.84 deg in S83, but 1.53 against 1.26 deg in S70. So it is no simple copy of Saturn's motion; any body at 8 to 9 au moves alike. (c) An error of the star solution in S83 1-4: no known object was found on that chip to check it. In S70 1-3, 61 known objects lie 0.2 px (middle) from their places, and P1 fails there as well.

**Best next test: Sector 55, camera 1, CCD 4.** It is the only other sector that holds the orbit, for the whole sector: at mid-sector x 922 to 1201, y 31 to 61, moving about 13 px/day, in a band about 2 px wide close to the lower edge. Places at nine times and 300 orbits: `P1r2/tess_places.json`. A TESS signal there would mean that the light is real, whatever its form.

**P6: no link in S70 1-3.** No peak in its box has a speed that fits; 0.03 chance links expected. That chip held 74% of its orbits. P6 stays open, with less support.

**P1 in Sector 55, 25 December 2026, 06:05 UTC:** targeted sum along the band not passed (S/N 2.2, needed 5), but only 1.7 was to be expected there, so it says nothing either way (`P1r2/s55.md`). P1 stays a two-sector TESS link that the ground does not show.
