# Known-object check of the 64 open signals

Written @TIME@ by a helper of session open-1. No astronomer has checked this work. Nothing was sent to anyone.

**Four of the 64 are objects listed by others: C9, C28, C48 and C69.** A fifth, **C44, was measured by others** (Euclid, November 2023) and lies unlinked and without a name in the MPC tracklet file. For the other 59 no listed object was found in the lists below. That does not mean that nobody knows them.

## The four
| Signal | Object | Credit | Places used | Orbit minus track | Second TESS peak |
|---|---|---|---|---|---|
| C9, S12 1-4, z 8.7 | GCT0301 (a 39.9, e 0.27, i 16.8, r 29.4 au) | G. Cerati, OrbitSift, arXiv 2611.14330v6 | 16 DECam places, March 2013 to 8 June 2019 | at most 8" at the nine points, speed within 0.2"/day | none in the peak lists |
| C28, S35 1-1, z 35 | **DSO0004**, a candidate comet (q 17.89 au, e 1.0001 +- 0.0010, i 55.10, node 170.84, perihelion 30 September 2021) | Frank Liao, SkyDex, public since 17 December 2026; sent to the MPC by the finder, no designation yet | not needed: the same TESS sectors (8, 35) and the same DECam image of 14 February 2019 | all 27 published places inside 4 sigma of our orbit; one place of 14 February 2019 within 1" | their list: sectors 8, 35, 62, 72 |
| C69, S44 1-3, z 14.7 | GCT0044 = 2026 WM7 (a 30.1, e 0.06, i 20.4, r 29.2 au) | J. Jongma and G. Cerati; MPC | 10 DECam places, 2014 to 2018 | at most 4" | S18 1-3 slow (630.5, 922.5), z 7.0, 4" away |
| C48, S29 1-1, z 8.6 | NSC0689 (a 59.4, e 0.42, i 38.0, r 37 au) | F. Giorgi, Zenodo 25157200 | published orbit, 8 detections on 6 nights, 2013 to 2019 | 12" at mid-sector | S2 1-1 slow (883.6, 863.8), z 7.3, 4" away |

For C9, C48 and C69 the orbits were fitted without the TESS track. Three copies of each track moved by 0.5 deg fail (chi2 over 30,000). Brightness agrees: V about 21.8, 21.5 and 22.7 expected, 22.0, 21.9 and 22.7 in TESS. The older note "C48: no match in S2 1-1" (`OBJECTS.md`) does not hold. Doubts: Giorgi marks NSC0689 as weak after an audit; two TESS peaks on its orbit speak for it. The 8-day MPC arc of 2026 WM7 alone proves nothing (it also joins moved tracks); the places of 2014 to 2018 do. States of the three orbits for other dates: `known.json`, key `identified`.

## A miss and its repair
The run of 25 December, 00:55 UTC, said "nothing" for C28. That was wrong. The orbit of DSO0004 stands only in the text of its SkyDex page, not in a table, and the list builder read tables only. Its TESS places were read as if seen from the Earth (30" off), so the joint fit rejected them. A filter on e of 1 or more would have dropped the orbit as well. The new builder `reported.py` reads tables, JSON, 80-column files and the text of every page, with no filter on e, a or folder. It prints what each source loses and why.

| Source (SkyDex commit 916ff705, 25 December, 02:20 UTC) | Read | Lost, and why |
|---|---|---|
| Orbits: SkyDex, OrbitSift, Giorgi, JPL-only | 8,281 orbits, 2 with e of 1 or more | tables that lack an element, mostly the node: about 48,000 rows, nearly all planets of other stars and double stars |
| Places | 98,000 different ones, 30 from TESS | about 330,000 rows without a time (star lists); pictures, code and PDF files are not read |
| MPCORB | 1,603,986 orbits, none with e of 1 or more | none unreadable |
| JPL comets | 4,099, 2,288 with e of 1 or more | 525 with an epoch over 60 years from 2021 were left out of the place test before; they are in the orbit test now |

All 64 were run again, each with three moved copies. **No further match.** The four come back by themselves (test of the method). Orbit curves within 72" and 4% of motion: 9 rows for the signals (6 belong to C9, C28, C48 and C69), 0, 1 and 1 for the moved copies. The other three are dead ends: two entries are one comet of 1988 (its curve passes C45; it left the inner system long ago), and H500687 (SkyDex, a Trojan-like asteroid) has a curve that passes C64 but was about 50 deg away then. Places within 60" of the cloud in 75 days: C9 and C28 only.

**Pages looked at by hand:** the claim lines of the comet, TESS, DSO, DTN, TMO and P9c pages and of about 120 pages on moving objects that hold no place or no orbit a program can read. Nothing further. Objects given only in pictures or without numbers would be missed. The open requests of the repository could not be read (the service refused). A web search for comets with perihelion beyond 15 au found none; the largest listed is C/2025 D1 at 14.1 au.

**Signals with tight or new orbits, on the repaired lists:**
- C28: no MPC orbit, comet or tracklet on its path from 1999 to 2026 (error 4" to 13"). JPL lists nothing distant within 0.1 deg on six dates from 2019 to 2026.
- C17 and C76: nothing, as before. C73: nothing; the lists of 2022 and later test it weakly.
- C56 and C79: nothing, but their orbits are loose (a degree or more after two years), so only dates near the sector count. NVST7803 and CKB1301 have orbits like that of C56, but lie about 130 deg away from it.
- C39, C70 and C74 have no ground places; orbit clouds only: nothing.
- C25 with its second sector (S46 1-2): nothing. The nearest orbit of any kind is 6.2 arcmin off; SkyBoT gives the nearest at 344". 17 tracklets within 3 years move alike, moved copies give 18 to 31. The orbit is loose (error 17 arcmin in mid-2022, 4 deg in 2024).
- **A9 of this project** (S11 1-4 and S37 1-2, q 16.7 au, i 151): checked on the same repaired lists, because the same fault could have hidden a match. Nothing: no orbit on its own day, no tracklet, no published place (the nearest is 11 arcmin off, a list of stars), no orbit of like shape. It is not DSO0004.

## C25, C35, C39, C44, C50, C54 and C57, checked again with better orbits
Written @TIME@. Program `pin.py`: orbit from the ground or ZTF places and the blind TESS track, then all lists (repaired reported lists, all MPCORB orbits and comets at the date and on their own last day, tracklets of 1995 to 2026, published places), with moved copies. JPL sb_ident and SkyBoT at the dates.

| | C25 | C35 | C39 | C44 |
|---|---|---|---|---|
| Orbit used: a, e, i, r | 14.2, 0.57, 10.94, 6.27 | 29.9, 0.38, 30.11, 18.9 | 24 (22 to 29), 0.54, 21.45, 12.06 | 10.10, 0.468, 21.613, 6.26 |
| Places | S46 (3), Mt Lemmon 5 January 2022, S47 track | ZTF sums, August to December 2019, S17 track; now two CFHT places of August 2020 and July 2022 | TESS S44 to S46, Mt Lemmon 6 January 2022 | ZTF sums, October and November 2020, S31 track, **Euclid November 2023** |
| Error in January 2020 / 2024 / 2026 | 2.8 / 1.3 / 3.0 deg | first 4" / 6' / 13', **now 1" or less from 2019 to 2026** | 1.1 deg / 38' / 2.0 deg | first 22" / 2" / 1', now 2" or less from 2018 to 2026 |
| Nearest catalogue orbit | 5.1', an asteroid at 2.6 au | 7.9', an asteroid | 2.3' in our two-body step; JPL and SkyBoT say 344", an asteroid that moves 4 times faster | 4.8', an asteroid; 2014 SA404 at 40 au is 5' off and much slower |
| Tracklets with a joint orbit (moved copies) | 0 of 27 (0 to 1) | first 1 of 40, chance level; **now 0, and none near the path from 1999 to 2026** | 0 of 60 (0 to 4) | **ELC000Q**, see below; no other |
| Published places | none | none | none that fits | none (nearest 2.6') |
| Result | **nothing** | **nothing** | **nothing** | **measured by others, unlinked** |

**C44 = the isolated tracklets ELC000Q.** 159 places from the Euclid spacecraft (station 273), 21 to 23 November 2023, G 22.6 to 22.9, near RA 150.19, Dec +2.36. They are in the MPC file of tracklets that belong to no known orbit. The credit for these places belongs to those who sent them; the file does not name them. One orbit joins the ZTF places and the TESS track of 2020 with the Euclid places, seen from where Euclid was: chi2 1.7 for 30, Euclid residuals under 0.05". With the Euclid places moved by 0.3 to 3 deg (24 copies) the lowest chi2 is 2,082. The orbit of 2020 alone was 647" off in RA, inside its error of about 26', and less than 0.5" off in Dec. No MPC orbit, comet, reported list or other tracklet fits the joint orbit, so I found no name for it. Doubts: the ZTF places come from a sum of images, not from single images, and the ZTF places used here were taken from one fitted orbit, so the chi2 is too low. State of the joint orbit: `known.json`, key `c44_euclid`.

- **C44, repeated with two DECam places** (orbit the same: a 10.10, e 0.468, i 21.61, q 5.37). Of 2.5 million tracklets from 1999 to 2026, only the three nights of ELC000Q lie in the error region. No other tracklet does, with any motion; ten moved copies give 0 each. No MPC orbit or comet on its own last day, no published place (the nearest, EUCC0014, is 2.6' off), no orbit of like shape.
- **C35, repeated with the CFHT places** (a 29.80, e 0.372, i 30.10, q 18.71). The lists of 2025 and 2026 are now a strong test, and they hold nothing: no orbit on its own last day, no tracklet, no published place (the nearest is 23' off).
- **C57** (S2 1-2; ZTF sum of 2018, S/N 8.4; a 33 (30 to 39), e 0.48, i 19.8, node 75.7, r 19.2 au): nothing listed fits. Nearest orbit 11.5' (an asteroid at 2.5 au), nearest distant one 1.4 deg (a comet at 12 au). JPL on 27 August and 16 September 2018: only asteroids that move 7 times faster, (656466) 95" away and 2022 FV17 181" away; SkyBoT agrees for the second date and failed for the first. Orbits of like plane (2016 GB370, 2026 SE12, 2010 XS58, 2025 NQ669) were 53 deg or more away. Two tracklets could be joined on paper (P10dgZK of 2014, ZTF2WrU of 2023), but they move 500 to 700" a day where the orbit asks for 95 to 160", so they are asteroids. The orbit is loose: 8' in 2020, 31' in 2022, 1.4 deg in 2024, so later lists test it weakly.
- **C50** (S20 1-2; 107 ZTF images on one orbit, S/N 10.6; my fit a 46.6 (46.1 to 47.3), e 0.13 (0.08 to 0.17), i 28.36, node 28.46, r 46.2 au): nothing listed fits. The error is under 4' from 2014 to 2026, so all lists are a fair test. No MPC orbit or comet on its own last day, no tracklet (spacecraft included; moved copies 0), no published place (nearest 40', not a solar system object). Objects of like plane: 2015 GC56 (0.5 deg off), 2025 VK39, 2026 HP21, 2026 GK131, 2009 JU18, 2014 YK50 were 78 to 106 deg away. GCT0183 = 2026 DX92 (i 28.3, node 31.7, a 43) is 1.5 deg off in plane and was near RA 192 in 2022. GCT0655 (i 28.9, node 29.7) has no published place, but its plane is 0.8 deg off, eight times our error, and its curve does not pass the track. JPL and SkyBoT: nothing within 0.1 deg on 12 December 2019; on 25 January 2020 only the asteroid (660111) 173" away, 15 times faster.
- **C50 and Sector 47:** the orbit of 2019 and 2020 passes 23" from the blind peak S47 1-2 slow (1208.2, 258.5), z 7.8, in January 2022; the error there is about 40". Speed and direction agree. One orbit through all: chi2 4.4 for 22 (without the peak 2.2 for 16), a 46.7. Of 200 copies of the peak moved by 0.05 to 1.5 deg the best has chi2 104; none of the other 18 slow peaks of Sector 47 fits. The linker had named this pair before (0.066 by chance), so the peak was not unseen; the ZTF orbit was made without it. Doubt: both the ZTF sum and the peak are sums, not single images.
- **C54** (S6 1-2; ZTF sum of 2018, S/N 8.9; a 62 (59 to 86), i 24.1, node 207.9, r 48.6 au): nothing listed fits. No distant object within 10' of its place. 80 orbits of like plane (3 deg) were tested as whole curves. GCT0156 (a 112, i 23.6, node 206.5) has a curve 20' off with the same distance and motion, but its published places put it near RA 115 in November 2020, over 10 deg ahead: another object. 2026 EX144, EB126, EO140, EA138, ER132 and 2010 VD253 were 40 to 96 deg away. No orbit on its own last day, no published place. Tracklet LA1009 (January 2011) can be joined on paper but moves ten times too fast. The orbit is loose: 3' in 2020, 26' in 2026. JPL and SkyBoT on 26 December 2018: only the asteroid (434487) 182" away, 14 times faster.
- **C54 and Sector 33:** the blind peak S33 1-2 slow (432.0, 1095.6), z 7.8, December 2020, lies 2.4' from the prediction (error 6'), with the same speed and direction. Joint orbit: chi2 2.6 for 20. None of the 18 other peaks of like speed in that sector fits. Weaker than the C50 link: of 200 moved copies the best reach chi2 3.9 and 9.5. Found while all lists were searched, not predicted: a pointer.
- C35 and this project's A7 have like tilts but different planes (node 353 and 300). Except for the two peaks named above, none falls on another peak of z 7 or more of the project's fields with the right motion, so none is one of its A-objects.
- Tracklets from spacecraft are treated by the older programs as seen from the Earth's centre. They were compared again for these and for C17, C28, C73 and C76 with the parallax (for C35, C44, C50, C54 and C57 from the places of the spacecraft printed in the file): only ELC000Q fits. For the other signals a Euclid or other spacecraft tracklet could have been missed.
- C25 and C39 have loose orbits: lists of 2024 and later test them weakly.

## The three signals seen again
Written 25 December 2026, 02:07 UTC; repeated with the repaired lists. C73 (A34), C17 (A33) and C76 (A35) now have ground places on several nights. I fitted each orbit again from those places and the track. **Nothing listed fits any of the three.** That is a statement about these lists on this date, not about priority.

| | C73 (A34) | C17 (A33) | C76 (A35) |
|---|---|---|---|
| Places used | 6, 30 January to 7 February 2021 | 11, October 2018 to March 2019 | 11, June 2019 to September 2024 |
| a, e, i, r (au, deg) | 15.7, 0.676, 19.0, 5.1 | 15.3, 0.583, 20.3, 7.0 | 44.0, 0.373, 19.4, 27.6 |
| Error of the prediction | 45" mid-2020, 2' mid-2021, 9' mid-2022, 28' mid-2026 | 9" in 2021, 15" in 2022, 34" in 2026 | under 0.5" from 2017 to 2026, 6" in 2000 |
| 1. Short-arc orbits and comets on their own last day (222,513 orbits and comet dates): candidates / joint orbit | 93 / 0 (12 moved copies: 50 to 91 / 0) | 0 / 0 | 0 / 0 |
| 2. Tracklets 1995 to 2026 (2,516,921): in the error region / like motion / joint orbit | 58 / 2 / 2 (20 moved copies: 1 to 9 like motion, 1 to 8 joint) | 0 / 0 / 0 | 0 / 0 / 0 |
| 3. Published places of others (86,267) inside 4 sigma | 1, a table of infrared star visits | 0 | 0 |
| 4. Nearest orbit in shape | C/2017 U5: q 4.33 against 5.09, node 163 against 143 | 2025 RY11: e 0.82 against 0.58 | GCT0331: q 24.8 against 27.5, i 21.6 against 19.4 |
| 5. JPL sb_ident, 0.1 deg around, two dates | none; none | 2021 RB4 142" and 2017 VL76 248" away; 645409 127" away | June 2019: nearest 260" away, V 24.0; September 2024: 2025 VE39 291" away, V 23.0 |

- **C73, comets:** all JPL comets with their first and last dates since 1999 (short arcs included) and the MPC comet file (4,681 entries) were compared. None fits. C/2017 U5 is the most alike, but it has another orbit, and JPL lists nothing at the places of C73. The two tracklets that can be joined (P10BNBg, F51, July 2017, and C1E1T35, V00, March 2026) are chance level: moved copies give as many. For C73 the lists of 2022 and later are a weak test, because the error is large. More nights in 2020 or 2021 to 2022 would make it a strong one.
- **C17:** the two tracklets of 2022 that were open are decided: C7EJKV2 is 57 arcmin and P21sbYD 149 arcmin from the place, the error is 16". They belong to something else. The nearest tracklet of any motion is 5 arcmin off and moves like a main-belt asteroid.
- **C76:** the nearest tracklet of any motion is 4.6 arcmin off and moves like an asteroid. **2025 VE39 is another object:** on the days when it was observed (16 to 23 November 2025) JPL puts it 39.9 arcmin from the orbit of C76, whose error there is 0.2". JPL shows it only 4.9 arcmin from C76 in September 2024, with a like motion; that is an extrapolation of an 8-day arc over 14 months, so it does not count. No tracklet of the file lies on this orbit.
- **Well-observed orbits** are covered by JPL (line 5) and by line 1, where all 1.6 million orbits were used. For C17 one asteroid of the main belt (381967) comes within 4 sigma on its last day in 2026; its orbit is well known and is another one; moved copies give 0 to 3 such cases.
- **Tests:** the orbit of GCT0044 from places of 2014 to 2018 gives back 2026 WM7 on its last day in December 2026, 1.2" off. An orbit from two real Subaru tracklets of link S010 finds the third within 1".
- **Not checked:** objects with places held back by OrbitSift (orbit shape only), the MPC confirmation pages, private lists. Tracklets before 1995 are left out.

## Lists, fetched 25 December 2026, 00:22 UTC
MPCORB, DAILY, Distant (1,603,986 orbits); JPL comets (4,099); MPC isolated tracklets (4,634,917 places, 1,239,437 tracklets, May 2018 to today); SkyDex commit 0c0a457c (8,330 tables); OrbitSift v6 (11,018 places, 548 names); Giorgi Table S1 (2,194 orbits with a state); Han et al. 2026 elements (the table of the known-object desk; the paper was not read again).

## What was done
1. Place, speed and direction at mid-sector, seen from TESS, of every distant orbit within 3 deg; all orbits, asteroids too, along the track (worker D's `known.py`). Short-arc orbits are also moved along themselves.
2. Joint orbit through the track (12 or 15" per point) and the observed places of others, planets included: one-opposition objects of MPCORB, OrbitSift, SkyDex, Giorgi. A fit counts if its chance is 0.01 or more, the orbit is bound, and the arc is 4 days or more (shorter arcs join almost any track).
3. Isolated tracklets within 75 days of mid-sector, inside the orbit cloud and with a fitting speed, then the joint fit.
4. For orbits without a published place: the whole curve against the track.

## Tests
- Eight peaks of this survey that are objects of others: seven come back by the joint fit (2025 MT437, 2026 EH139, 2026 GZ20, GCT0130, GCT0088, 2026 XB1 = GCT0204, 2026 ES136). The eighth, TNO-9, has no published place and cannot.
- Tracklets: a made TESS track of a real Subaru link (S010 of the SkyDex list) brings back its three real tracklets.
- A mistake was found and mended: the first run of the tracklet search had a wrong unit of speed, and my planted test had the same mistake. All tracklet numbers here are from the mended run.
- Tracks moved by 0.5 to 3 deg: @C@; numbers in `known.json`, key `moved_controls`. The joint fits were stopped by the time limit after about one moved copy for two thirds of the signals. For Giorgi's list only the three moved copies of C48 were tried.

## Not checked
OrbitSift objects whose places are held back (110; only their curve was compared); TESS objects of Han et al. without places (only distance and tilt, no agreement); tracklets outside 75 days, except for C17, C56, C73 and C76; other private lists; moons of planets only within 6 deg. MPCORB orbits of two or more oppositions with poor orbits were moved along themselves; the extra joint fit for them was not finished (no result is used).

## One line per signal
"Joint fits tried" counts the objects that came near the orbit cloud. V is from TESS.
