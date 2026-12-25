# Test of the follow-up program

25 December 2026, 00:23 to 01:50 UTC. AI session; no astronomer has checked this. Nothing was sent to anyone. Rules: `FOLLOW-RULES.md`. Program: `follow.py`, `follow_img.py`; test: `follow_test.py`. Files: `follow/<name>/`.
**In short: two of four known objects are "seen again" by the final program (V 21.7 and 21.8). The two fainter ones (21.9 and 22.1) are not. No empty place gives a false one (8 of 10 places measured, at most three nights each).**

## Known objects
Start track: JPL track seen from TESS, with errors drawn at random of about 5 arcsec, 0.02 px/day and 15% in distance. No real TESS peak was used. JPL was asked again only to compare.

| Test | Object | V | Usable nights | Result | Hits (S/N) | Hits minus JPL, arcsec | Copies as good |
|---|---|---|---|---|---|---|---|
| A | 523794 (2015 RR245) | 21.7 | 4 | seen again | Mt Lemmon 9 Sep (7.6), 28 Oct (6.3) | 0.5, 0.7 | 0 of 200 |
| D | 576357 (2012 PV45) | 21.8 | 5 | seen again | Mt Lemmon 9 Sep (9.0), 10 Sep (8.0), 9 Oct (6.2) | 0.2, 0.4, 0.5 | 0 of 200 |
| C | 579077 (2014 LP28) | 22.1 | 4 | **not seen again**: right places, but chance 0.02, limit 0.01 | DECam 17 Aug (12.4), Mt Lemmon 11 Sep (5.3) | 0.2, 0.2 | 3 of 200 |
| B | 469615 (2004 PT107) | 21.9 | 2 | **missed** | none; S/N 4.0 at the JPL place on both nights | | |

The JPL place lay inside the 95% region for all four on all seven dates checked, 60 days before to 60 days after mid-sector (at 0.1 to 0.95 of the ellipse).

## Empty places
Speed and distance of a test object at a random place, whole chain, **at most three nights each** (the rules allow 14).
- Finished: 1, 2, 4, 5, 6, 7, 8, 9. **"Seen again": 0 of 8.** One of them (7) has a single DECam hit.
- **Not finished: 0 and 3**, both with CFHT nights.
- Empty 1, 5 and 7 were replaced: their first speed and direction allowed no bound orbit, or hardly any, on the chip drawn. The new ones use the chip of the test object.
- Eight empty places can only exclude a false rate above about 30%. The chance for a signal comes from its own 200 copies.

## The program was changed while the known objects were being looked at
So this is a test of whether it works, not a blind measure of how often it finds something.
1. The orbit fit ran to unbound orbits or stopped at the escape speed. It now has a limit there and more starts (C and A were not linked before).
2. The star-shape cut was too strict and threw A away at S/N 7.6. It now allows 1.2 times. **With the strict cut C passed (0 of 200 copies); with the final one it does not (3 of 200).** The final one stays.
3. Fixed stars are now removed at each image's own place. Chip edges get a wider margin. Copies must have the same usable area.
4. The region limit of 120 arcsec was added.

## Archives, 25 December 2026
| Archive | State | In Sectors 42 and 43, within 60 days, region up to 120 arcsec |
|---|---|---|
| Mt Lemmon (CATCH, NASA) | answers | 1 to 6 nights at each of the 14 places; S/N 5 for one night at G 21.2 to 22.3 |
| DECam (Legacy Surveys viewer, DR11) | answers | 1 or 2 nights at some places, i band; S/N 5 at G 22.5 to 23.4 |
| CFHT (CADC) | answers | at some places. One night was measured in an earlier version (S/N 5 at G 24.6, a fifth of the map usable). **Not tested on a known object** |
| ZTF (IRSA) | nearly all requests broken off; one list came through early | about 130 images per place in the list. **The sum was not tested** |
| NOIRLab archive | every request broken off | |
| NOIRLab Data Lab | answers, sometimes overloaded | nothing from these months at the 5 places asked |
| Pan-STARRS | answers | images end in 2015, so not useful within 60 days |

Sectors 51 and 55: not looked at properly. The step for other TESS sectors was run once (empty 3: S70 1-2 with 76% of the orbits, region 2,821 x 86 px).

## Weak points
- Limit near V 21.8 for two Mt Lemmon nights. Fainter objects need DECam or CFHT.
- One DECam image has 20 to 107 spots of S/N 5 on its map, probably asteroids and cosmic rays. Its hits say little alone (in C, 87 of 200 copies had at least one hit).
- The orbit from two nights stays loose; e is not measured.
- Not in the program, to be done by hand: round 2, the match with a peak in a second TESS sector, the extra image asked for when all hits are single images, and the "false" and "not supported" labels.
- About one minute per night while the search runs.

## Second test, 25 December 2026, 01:56 to 02:18 UTC: real TESS peaks of known objects, repaired chance count
Start: only the track of the blind search of tonight. Images as in the rules. These numbers were made before point 5 of the rule change (start track moved by at most 3 arcsec here) and were not run again.

| Peak | Object | z | JPL minus our place at mid-sector, arcsec | JPL place in units of the 95% region, day -60 to +60 | Result | Hits minus JPL, arcsec |
|---|---|---|---|---|---|---|
| S42 1-2 slow | 523724 (2014 MA70), V 21.4 | 10.5 | 3.6 | 0.32 to 0.88 | passes the rules, 3 nights (DECam S/N 12.3, Mt Lemmon 8.4 and 8.0) | 0.1, 0.3, 0.1 |
| S43 1-3 slow | 501581 (2014 OB394), V 21.7 | 9.0 | 2.5 | 0.22 to 0.80 | passes the rules, 4 nights (Mt Lemmon S/N 8.2, 6.8, 6.4, 6.9) | 0.1, 0.4, 1.2, 0.4 |
| S42 1-2 slow | 469615 (2004 PT107), V 21.9 | 7.6 | 1.9 | 0.17 to 0.80 | missed: two nights, no spot of S/N 5 in the region | |

- **The start error of 8 arcsec at three points holds on these three slow peaks.** All 21 places lie inside the region. No fast peak was tested.
- The JPL places lie to the same side of the middle on all three, growing to 0.8 of the region at 60 days. The prior (all bound orbits alike) causes this; it is safe but not sharp.
- **Independent copies are few:** 3 for MA70, 18 for OB394, 20 for PT107, because one night has a region of 66 to 75 arcsec. So the chance comes from the model (`FOLLOW-RULES.md`, change of 25 December), 0.0002 for MA70 and 0.00003 for OB394, not from a count.
- The four JPL-track tests and the empty places above used the old count of copies that overlap. Their chances (0 of 200, 3 of 200) are **not** valid as 1-in-100 statements. They were not run again.
- **The reviewer's doubts were right** on the copies. On the other nights: a fixed source is also subtracted, so it seldom reaches S/N 5 at all; the depth is now required anyway.

## Archives for the 2024 fields (S82 1-4, S83 1-3 and 1-4), asked at nine places
Mt Lemmon 3 to 7 nights within 60 days. DECam images in the viewer (DR11) from August and September 2024 at seven of the nine places. No CFHT MegaCam image.

## Third test, 25 December 2026, 02:26 to 02:35 UTC
- **Start track of ten known objects found tonight, 3.5 to 13 px/day** (with point 5 of the rule change): the JPL place lies 1.9 to 9.1 arcsec from ours at mid-sector, and inside the 95% region at all five dates from 20 days before to 20 days after (0.02 to 0.70 of it). So the 8 arcsec error also holds for fast peaks up to 13 px/day.
- **All ten are off to the north**, by 1.9 to 9.1 arcsec (middle 3.6). Not explained; the region covers it.
- **Fast control:** Okyrhoe (V 21.1, 13.0 px/day) passes the rules with three nights, 0 of 103 independent copies as good, hits within 0.25 arcsec of JPL (at most five nights allowed).
- **Second-sector match (`follow/match.py`)** on made-up S70 peaks: 12 orbits drawn from the P1 cloud, with errors of 0.17 px, 0.014 px/day, 10% in distance and 0.15 mag. All 12 are in the box and 10 link. The two lost ones fail the orbit fit. The noise peaks of S83 1-4, used as if they were S70, give 0 links; 0 expected by chance.

## Fourth test, 25 December 2026, 04:49 UTC: `match.py` on a real pair of sectors
Start: 2003 OP32 as found in S83 1-3 (z 35). Box in S42 1-2, three years earlier, then the match with the blind peaks of that field (the filter for known objects switched off for this test only). Five of its peaks lie in the box; only the right one has an allowed speed, and it links (z 18.0, fit probability 1.00, brightness ratio 1.07, tilt 27.07 deg). Chance links expected: 0 in 15,600 tries with other peaks. OP32 is far brighter than P1, P5 or P6, so this shows that the program works, not how deep it goes.
