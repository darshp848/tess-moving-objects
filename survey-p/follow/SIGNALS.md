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
