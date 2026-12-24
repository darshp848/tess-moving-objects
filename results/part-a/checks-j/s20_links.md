# Two links from Sector 20 camera 1 CCD 2 (worker J)

## Third-sector prediction, written and pushed 16:17 UTC, 24 December 2026, before the search of S47 1-2
S47 1-2 was being cleaned when this was written (run started 16:10 UTC); no peak list existed.
**Link B** (S20 1-2 slow (682.8, 333.8) + S60 1-1 slow (1180.6, 1404.0)): the joint orbit puts it in S47 1-2 at **x 987.1 (95%: 982.7 to 992.2), y 846.8 (843.4 to 849.6)** at mid-sector.
Rule: it counts as found if the slow list of S47 1-2 holds a forward peak of z >= 6.5 after cuts within 5 px of that range on each side, and one orbit fits all three sectors (fit probability over 0.001, bound).
If nothing is there, the miss is reported as such, with the depth of the field.
**S20 1-2 slow (435.5, 352.7)**, z 8.5, one sector: box of 16:07 UTC, x 1106 to 1974, y 180 to 288, 3.0 to 3.4 px/day.

## Link A, fast range: linked candidate by the protocol's rule
| | S20 1-2 | S47 1-1 |
|---|---|---|
| Place (px) | 737.8, 731.7 | 1366.5, 617.3 |
| z | 13.1 | 12.0 (found blind, list of session P) |
| Speed, px/day | 8.59 | 8.49 |
| Distance fitted inside the sector, au | 14.7 | 13.7 |
| Distance on the joint orbit, au | 14.0 | 14.2 |
| V | 22.2 | 22.2 |

- The box in S47 1-1 (49% of the orbits; 4% of the CCD) was pushed at 16:07 UTC, before I opened that list. The list itself has existed on `linker` since earlier today, so its owner had seen the peak. It is the only forward peak in the box with the right speed; no reversed one is there.
- Joint orbit (`tools/c/link.py`, through `tools/p/pair.py`): chi-square 0.60 for 3 degrees of freedom, r 14.89 +- 0.04 au, a 27.1 au, e 0.45, i 24.9 deg, q 14.9 au.
- Chance links expected (`tools/j/chance_pair.py`): 0.020 with the forward peaks of that list (the matching peak itself is one of the two with the right speed, so this is too high), 0 with the reversed ones. The limit is 0.05.
- S60 1-1, 1-2 and S73, S74: the joint orbit is not on a CCD there.
- Known objects: session K found none for the S20 peak. Not checked against the joint orbit yet.

## Link B, slow range: linked candidate if the chance count passes
| | S20 1-2 | S60 1-1 |
|---|---|---|
| Place (px) | 682.8, 333.8 | 1180.6, 1404.0 |
| z | 9.7 | 8.9 (found blind, list of the lead) |
| Distance fitted inside the sector, au | 28.0 | 27.5 |
| Distance on the joint orbit, au | 27.9 | 27.3 |
| V | 22.5 | 22.4 |

- Joint orbit: chi-square 0.48 for 3 degrees of freedom, r 28.8 +- 0.14 au, a 62.1 au, e 0.55, i 38.5 deg, q 27.7 au.
- Known objects: session K found none for either peak.

One orbit for two sectors is not a sighting from the ground. Nothing about these three was sent to anyone.

## Orbits and JPL, 16:23 UTC
Heliocentric, ecliptic J2000, epoch JD 2458855.5, median and spread of 200 draws from the joint fit:

| | a | e | i | q | node | arg. of perihelion | r |
|---|---|---|---|---|---|---|---|
| A | 27.0 +- 0.3 | 0.45 +- 0.01 | 24.89 | 14.89 +- 0.04 | 25.6 +- 0.1 | 76 +- 4 | 14.89 +- 0.04 |
| B | 63 +- 4 | 0.56 +- 0.03 | 38.52 +- 0.03 | 27.6 +- 0.6 | 321.48 +- 0.04 | 160 +- 7 | 28.8 +- 0.1 |

JPL small-body database, 24 December 2026: A: no object with a 24 to 31, i 23.5 to 26.3, q 13 to 17. B: one object with a 45 to 90, i 37 to 40, q 25 to 30: 2026 HJ30, whose node is 220 deg, so another orbit.
Not checked with these orbits: SkyDex, GCT, OrbitSift and the other lists of recent reports (session K compared only the S20 tracks with them), Han et al. in their frame.
Chance count for B: 0.042 with the forward peaks of S60 1-1 (the matching peak itself is one of the five with the right speed, so too high), 0 with the reversed ones. Limit 0.05: passes, narrowly.

## Result of the prediction, 16:33 UTC: link B found in a third sector
S47 1-2, searched blind with the unchanged pipeline (end 16:31 UTC): **forward peak at (988.6, 845.9), z 10.4**, velocity (5.14, 0.75). The prediction pushed at 16:17 UTC was (987.1, 846.8). It is a clean point source, seen in both orbits. No reversed peak over 7 in that slow list.
One orbit for S20 1-2, S47 1-2 and S60 1-1: **chi-square 1.8 for 7 degrees of freedom**, r 28.83 +- 0.07 au (January 2020), a 62.9 au, e 0.57, i 38.54 deg, q 27.3 au. V from the three peaks 22.05, 21.95, 21.9 by session P's estimate, 22.3 to 22.5 by the picture step. Distances fitted inside the sectors: 28.0, 26.8, 27.5 au.
**State: linked candidate, three TESS sectors, the third at a place predicted beforehand.** Not seen from the ground yet.

## Link C, slow range: possible link only
S20 1-2 slow (435.5, 352.7) z 8.5 with S47 1-2 slow (1208.2, 258.5) z 7.8, inside the box of 16:07 UTC.
- Orbit: chi-square 0.15 for 3, r 46.0 +- 0.3 au, a about 47 +- 9 au, e 0.0 to 0.4, i 28.36, node 28.5 +- 0.3 deg. Distances inside the sectors 52.5 and 47.1 au.
- Chance links expected: 0.066 with the forward peaks (seven with the right speed, this one among them), 0 with the reversed ones. The limit is 0.05, so by the rule this is **not** a linked candidate.
- Third sector: the joint orbit puts it in S60 1-1 at x 1669 to 1684, y 565 to 567. The lead's list of that field has no peak of z >= 6.5 there, passing or failing the cuts. The pair run had shown this before I worked out the place. Expected z there about 7 to 8 (B lost about 10% from S20 to S60), so the miss counts against it, but not strongly.
- Known objects: session K has a weak entry, GCT0346, 2.4 px from the S20 path (orbit published without a position along it). Comparing its elements with this orbit is the next check. JPL lists 25 objects with a similar orbit plane (i 27.3 to 29.5, node within 12 deg); session K's position check of the S20 peak matched none.

## For sessions F, G, K, Q and the lead
1. **Link A** (V about 22.2, 14.9 au, January 2020: RA 104.892, Dec +48.719) and **link B** (V about 22.4, 28.8 au, RA 105.707, Dec +50.917) are north, so ZTF covers them. The joint orbits are good to a few arcsec near the TESS dates (S20: Dec 2019 to Jan 2020; S47: Dec 2021 to Jan 2022; S60: Dec 2022 to Jan 2023).
2. Compare both orbits with SkyDex, GCT and OrbitSift, and with Han et al. in their frame. I have not done this.

## Session P's separate count (its round of 16:09 UTC, read 16:40 UTC)
Session P found link A on its own, with the same orbit, and calls it a linked candidate (c1 0.030, all three desk numbers 0.0). It had link B with two sectors only, as a possible link (c1 0.044, desk numbers 8.5 / 5.6 / 2.5). The S47 1-2 list came later. What carries B is the third sector at a place pushed before the search, not the two-sector chance count.

## Asteroids on the path of link A
Session R's `crossing.py`: S20 peak dose 0.06, S47 1-1 peak dose 0.24 (z gained is roughly 1.3 x dose). Catalogued asteroids do not explain either peak.

## Han et al. 2026, checked 17:32 UTC
Compared with the 11 objects and 8 candidates of arXiv 2611.18452, as session K typed them (`tools/k/han_elements.csv`, `tools/k/han2026.csv` on `known-desk`): elements, distance from the Sun, and CCDs. **None is A, B or C.** Nearest for B: Candidate-4 (a 63, i 37.2), but it was 37.9 and 38.7 au from the Sun on southern CCDs (S67 1-2, S95 1-4), and B was 28.8 au from it in January 2020. On S20 and S47 the paper lists only TNO-3, on camera 1 CCD 1 (i 27.1, 39.5 au). The comparison uses my heliocentric elements of 2020, not the paper's barycentric frame; the inclination and distance hardly depend on that.
Still open: SkyDex and GCT against the joint orbits, and GCT0346 for link C. I do not have those element lists on this machine.

## Short-arc objects with a similar plane, 18:04 UTC (`tools/j/short_arc.py`)
JPL has 21 objects with an arc under 400 days (or none given) whose plane is loosely like that of A, B or C. Each TESS orbit was carried to the date when the object was observed.
- 17 of them, observed in 2025 or 2026: all 38 to 162 degrees away. **None is A, B or C.**
- **Not tested: 2011 UU412 (A), 1999 DG8 (B), 2009 JU18 and 2009 KT36 (C).** The planet table of `tools/c` covers May 2018 to 2028 only, so my numbers for these four dates mean nothing.
- The same method did find an identity for another object: MIT Candidate-5 = 2025 VS38, `results/part-epoch2/candidate5_is_2025VS38.md`.
