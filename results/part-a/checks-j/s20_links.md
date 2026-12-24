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

One orbit for two sectors is not a sighting from the ground. Nothing has been sent to anyone.

## Orbits and JPL, 16:23 UTC
Heliocentric, ecliptic J2000, epoch JD 2458855.5, median and spread of 200 draws from the joint fit:

| | a | e | i | q | node | arg. of perihelion | r |
|---|---|---|---|---|---|---|---|
| A | 27.0 +- 0.3 | 0.45 +- 0.01 | 24.89 | 14.89 +- 0.04 | 25.6 +- 0.1 | 76 +- 4 | 14.89 +- 0.04 |
| B | 63 +- 4 | 0.56 +- 0.03 | 38.52 +- 0.03 | 27.6 +- 0.6 | 321.48 +- 0.04 | 160 +- 7 | 28.8 +- 0.1 |

JPL small-body database, 24 December 2026: A: no object with a 24 to 31, i 23.5 to 26.3, q 13 to 17. B: one object with a 45 to 90, i 37 to 40, q 25 to 30: 2026 HJ30, whose node is 220 deg, so another orbit.
Not checked with these orbits: SkyDex, GCT, OrbitSift and the other lists of recent reports (session K compared only the S20 tracks with them), Han et al. in their frame.
Chance count for B: 0.042 with the forward peaks of S60 1-1 (the matching peak itself is one of the five with the right speed, so too high), 0 with the reversed ones. Limit 0.05: passes, narrowly.
