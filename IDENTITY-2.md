# Session Q: who else has seen our objects, and A13 from the ground

24 December 2026, branch `identity-2`. Private; nothing was sent to anyone. All times are the machine's clock (UTC). "No match" means: not in the lists named here, on this date.

## Answer
1. **A13 is confirmed from the ground.** It shows alone on nine nights from November 2015 to November 2017 (twelve exposures, S/N 7 to 40) and in ZTF sums of 2019 to 2021 that were predicted before the look. One orbit takes everything: a 68.79 au, e 0.535, i 19.108 deg, q 31.97 au, r about 22.4. No list we have holds it.
2. **A13 is not HSC0857.** At the dates of Giorgi's own eight positions the two are 85 to 87 deg apart. Only the orbit plane is alike.
3. **Two unnamed links are objects of others.** L10 (S7 1-3 with S34 1-4) is **2026 GV20**, L21 (S9 1-3 with S36 1-3) is **2026 DB72**, both reported by Rubin (DB72 with DECam positions of 2020). The credit is theirs.
4. **A2 to A11 and A13: no published object comes within 1.5 deg** of them at its own dates. The only isolated tracklets on their paths are the three already known (A6, A7). A12 stays open against 17 objects, 14 of them only because the fit does not converge.
5. **The task's own rule for A13 (both TESS seasons in ZTF) was not passed:** season 2 has 13 usable images. The confirmation rests on further windows and on single nights, each with a rule pushed first. A second session with its own code finds the same source and orbit.

## Part 1. Identity at other people's dates
Rule: `identity2/RULES-Q.md`, pushed 15:14 before any list was compared.

| List | Objects | Positions |
|---|---|---|
| OrbitSift v6 (22 Dec 2026) | 557 names | 11,014 (4 double entries dropped) |
| Giorgi, Zenodo 25157200, S4 and S5 | 2,201 | 30,887 |
| MPC, a over 5.5 au, short arc or U 6 to 9 | 5,395 | fetched for the survivors |
| MPC isolated tracklets, 1951 to 2026 | 2,491,267 tracklets | 8.8 million |

**Known answers.** The orbit code agrees with JPL Horizons to 0.001 arcsec over 10 years. All four matches of session F survive the screen, and the joint fits repeat F's residuals (TESS at most 3, 10, 9 and 11 arcsec). By the stricter rule here, with 1,000 shifted copies, two are SAME (2026 ES136, 2026 EH139). For 2025 NA550 and 2026 ER137, 22 of 1,000 copies fit as well, so they read NOT DECIDED: a 33-day arc bends that easily. The limits were not changed.

**Results**

| Ours | Theirs | MPC rms alone / joint | TESS largest | Copies as good | Verdict |
|---|---|---|---|---|---|
| L10: S7 1-3 slow (1811, 807) z 6.7 + S34 1-4 slow (121, 762) z 7.4 | 2026 GV20, 8 positions, 7 days | 0.05 / 0.08" | 19" | 0 of 1,000 (3 pass the limits) | SAME |
| L21: S9 1-3 slow (633, 1960) z 7.0 + S36 1-3 slow (1311, 1851) z 6.7 | 2026 DB72, 17 positions, 2020 to 2026 | 0.10 / 0.11" | 16" | 0 of 1,000 (0 pass) | SAME |

- **L10** was checked where neither data set had been (`RULES-GV20.md`, pushed first): ZTF 2021 S/N 14.4 (0 of 2,000 shifted searches as good), ZTF 2019 predicted, S/N 7.6 (1 of 2,000). Confirmed in ZTF sums. The orbit becomes a 47.44, e 0.328, i 10.49; the MPC orbit from 7 days (a 39.2, i 16.4) is 5 deg off in 2019, which is why forward checks missed it.
- **L21:** the MPC orbit alone passes within 15 arcsec of all 18 TESS places. Session `fable-review` had already named the S9 peak, and worker B's file the S36 peak; that the link is this object is added here.
- Both TESS residuals drift through a sector (up to 27 arcsec from end to end). They are weak peaks, and the limit of 21 arcsec is nearly reached.
- **Chance:** 198 copies of our links, turned by 1 to 4 deg around the ecliptic, gave 35 screened pairs and no joint fit inside the limits (`results/chance_links.json`). With 33 groups that is under 0.5 chance matches (95%).
- **The other 24 links of the table have no name:** 21 have nothing in the screen; L01, L03, L08 and L23 had 6 pairs, all DIFFERENT. L08 is probably Candidate-1 of Han et al. (earlier work), which has no printed positions.
- **A12:** its one-sector cloud is degrees wide at other dates. 150 pairs: 133 DIFFERENT, 17 NOT DECIDED. Fourteen of the 17 have long arcs and perihelia beyond 35 au; A12 is at 7 au, so they are very unlikely, but the rule says undecided. 1999 DG8, 2000 YY142 (1 day each) and 2025 BY2 (27 days) cannot be decided.
- **Tracklets:** A6 = C1M76NP; A7 = C1M26YP and LA10352. Nothing else; no lead at 1 deg shifts either.
- **A12, a second tracklet:** P10BVsf (Pan-STARRS, 25 July 2017) also fits TESS alone, but shifted clouds have 0.6 such fits each. No orbit takes TESS, P10IKok and P10BVsf together, so it is a chance neighbour. P10IKok stays the link.

## Part 2. A13 from the ground
A13 = S20 1-1 slow (1120.4, 1823.7) z 7.3 with S47 1-1 slow (1704.9, 1823.1) z 8.3.

**ZTF difference images** (`identity2/RULES-A13.md`, rule pushed 15:34; pass: S/N 7 in the fit, 5 in a prediction, fewer than 10 of 2,000 shifted searches as good)

| Window | Images | S/N | Shifted: as good, best | Result |
|---|---|---|---|---|
| Season 1, +-45 days of S20, fitted | 97 | 12.3 | 0, 11.3 | passes |
| Season 2, +-45 days of S47, predicted | 13 | 3.9 | 56, 5.6 | **does not pass** |
| 3a, 45 to 130 days either side of S20, predicted | 86 | 10.3 | 0, 5.0 | passes |
| 3b, 232 to 480 days after S20, predicted | 254 | 18.5 | 0, 5.8 | passes |

Windows 3a and 3b were added after the image lists showed how thin season 2 is, before any S/N was computed. The controls P9c0002 and TESS TNO-3 pass season 1 (10.2, 14.9) and also fail season 2.

**Single nights** (`identity2/RULES-A13-SINGLE.md`; rules and places pushed before the pixels; pictures `identity2/results/A13_stamps.png`)

| Night | Telescope, filter | S/N | Magnitude | Place known beforehand to | Passes |
|---|---|---|---|---|---|
| 24 Nov 2015 | Mosaic3 z, twice | 7.1, 13.4 | 22.05, 22.01 | 0.1" (peak seen before: not blind) | yes, second look |
| 26 Jan 2016 | Mosaic3 z | 9.5 | 21.87 | 0.1" | yes, second look |
| 4 Feb 2016 | 90Prime r | 9.2 | 22.26 | 6 x 1" | yes, 0 of 200 shifted regions |
| 13 Feb 2016 | 90Prime r | 11.1 | 22.59 | 6 x 1" | yes, 3 of 200 |
| 3 Feb 2017 | Mosaic3 z | 7.0 | 22.06 | 0.1" | yes, second look |
| 14 Feb 2017 | 90Prime r | 8.8 | 22.55 | 4 x 1" | yes, 0 of 200 |
| 20 Mar 2017 | 90Prime r | 10.7 | 22.56 | 4 x 1" | yes, 0 of 200 |
| 23 Nov 2017 | CFHT r, three times | 14.7, 16.8, 36.9 | 22.56, 22.35, 22.42 | 0.1" | yes |
| 24 Nov 2017 | CFHT r | 40.1 | 22.28 (zero point +-0.2) | 0.1" | yes |

Every place is empty on other nights in at least two images deep enough to show it. 6 Feb 2016 (g) is not deep enough and does not count. In the first, wide look the nights of 24 Nov 2015, 26 Jan 2016 and 3 Feb 2017 did not pass (too many shifted regions, or a star in the region); they pass at the places predicted from the other four nights.

**Orbit** (`identity2/results/A13_orbit_final.json`, barycentric state vector). Heliocentric, JD 2458855.5: a 68.790 +- 0.005 au, e 0.53521 +- 0.00004, i 19.1078, node 27.358, q 31.973 +- 0.001 au, r 37.576 au. Barycentric: a 69.43, e 0.5385, q 32.05. Twelve places: chi-square 6.4 for 24 numbers, largest residual 0.11 arcsec. Without CFHT the orbit agrees within its errors. Errors are formal. Class: trans-Neptunian, perihelion near 32 au. The barycentric a lies near the 7:2 resonance with Neptune (69.4 au); resonance was not computed.
**Colours:** g - r about 0.8 (ZTF), r - z about 0.4; from different nights, no colour terms.
**Known objects with this orbit:** 10,444 MPC orbits with a over 5.5 au (nearest 1.3 deg, another orbit), 2,194 Giorgi orbits (4.1 deg), OrbitSift positions (8.8 deg), all isolated tracklets (none), Han et al. elements (none; Candidate-1 is a southern object).
**Places for January to June 2027:** `identity2/results/A13_places_2027.md` (0.4 x 0.2 arcsec formal; search 10 arcsec around, see the review; r about 22.4).

## Review of A13 by a second session (Fable, own code, 24 December 2026)
**Verdict: holds with limits.** Code and numbers: `identity2/review/`. It is an AI session like this one; no astronomer has looked.
- It fetched all twelve exposures itself: S/N 6 to 38 at the stated places, within 0.2 arcsec, star-like, and under S/N 2 there on another night (14 Feb 2017: checked in the catalogue only). All mid-times agree with the headers.
- **Ground positions alone** (no ZTF, no TESS) give one orbit: a 68.755 +- 0.039, e 0.5349 +- 0.0004, i 19.1078, q 31.980 +- 0.007, rms 0.04 arcsec, equal to the orbit here within 1 sigma. Each night left out is predicted within 0.11 arcsec, 24 Nov 2015 within 0.27 (error 0.37).
- JPL's position service: no known object other than main-belt asteroids was found within 0.1 deg on two nights; main-belt asteroids were not searched.
- **Its corrections, accepted:** only four nights passed the wide, blind rule; the other five passed at places pushed beforehand. The 08:41 exposure of 24 Nov 2015 is also not really blind, since the 08:47 peak at the same place had been seen. For 26 Jan 2016 it measures a width of 0.60 of the stars (0.82 here; the rule's floor is 0.7), so that night is the weakest. The 24 Nov 2017 place needs the cubic tie. The errors for 2027 rest on ZTF: the ground positions alone give 7 arcsec and lie 6 arcsec away, so **search 10 arcsec around the 2027 places**.
- **One point does not hold:** a TESS offset of 15 arcsec north. The places it was given were midpoints of straight lines through a curved path (my mistake). Against the curved tracks A13 is off by 4 and 1 arcsec on average, 9.8 at most.
- It did not test ZTF, the shifted regions, the planted sources or the brightness.

**TESS places against ground orbits** (`identity2/results/tess_minus_ground.txt`), 15 tracks of nine objects (A2 to A7, A10, A11, A13): median offset +0.3 E, -0.7 N, spread 2.1 and 2.5, largest single place 12.8 arcsec; drifts through a sector up to 17 arcsec are normal. This answers session F's open point about drifts. The limit of 21 arcsec is generous; L10 (19) and L21 (16) lie above anything in this sample, but their peaks are weaker (z 6.7 to 7.4). The ground orbits were partly fitted with TESS, so for some this is not an independent test.

## The other unnamed links in ZTF
One rule for the batch, pushed 16:40 (`identity2/RULES-LINKS-ZTF.md`). IRSA was slow, so 6 of 22 links were reached.

| Link | TESS z | ZTF S/N | Shifted as good | Expected at r 22.5 | Verdict |
|---|---|---|---|---|---|
| L09 S9 1-3 (1667, 1818) + S36 1-2 (887, 735) | 8.5, 9.5 | - | - | - | not tested: 10 and 14 images |
| L02 S8 1-4 (894, 249) + S36 1-2 (1675, 142) | 7.4, 6.8 | 5.0 | 608 of 2,000 | 5.5 | no decision |
| L01 S7 1-4 (301, 25) + S73 1-4 (1694, 877) | 8.1, 6.8 | 4.3 | 1,441 | 7.3 | no decision |
| L14 S18 1-3 (642, 1103) + S73 1-4 (594, 1625) | 6.9, 7.0 | 5.4 | 502 | 11.6 | not seen |
| L13 S9 1-4 (184, 50) + S23 1-3 (1045, 196) | 7.2, 6.6 | 5.5 | 171 | 5.7 | no decision |
| L25 S7 1-4 (203, 1012) + S34 1-4 (1331, 1023) | 6.7, 6.6 | 7.7 | 0 | 8.5 | passed the fit, then failed both predictions (5.4 with 49 as good; 3.0 with 923): most likely chance |

L09 has the strongest peaks of the links still open. It needs images other than ZTF.

## Next steps
- The owner decides whether anything about A13 is sent anywhere. Before that: an astronomer's look, and the newest MPC files on that day.
- L09 in other archives, with a rule of its own. The 16 links not reached, when IRSA is quick again.
- Known-object checks of the linking list should compare at the published dates; that is how GV20 was found.
- `OBJECTS.md` on `lead`: A13 becomes "confirmed from the ground"; add L10 = 2026 GV20 and L21 = 2026 DB72 to group B.

## Slips and limits
- Window 3a was run once with 49 of 89 images missing (S/N 5.4). Nothing was changed because of it, and the code now refuses incomplete windows.
- The CFHT star tie was changed after the look, from one shift to a cubic fit. It moves the 24 Nov 2017 place by 0.27 arcsec onto the orbit. The passes used the original tie.
- Early joint fits ran while child processes shared one open planet file. All were run again after the repair with the same numbers.
- For a short time 12 requests ran in parallel to IRSA instead of 4; corrected at once.
- CDS VizieR was down; the Harvard mirror gave the Gaia and Pan-STARRS stars.
- Not checked: embargoed lists, the 110 held-back OrbitSift objects beyond what session K did, SkyDex pages of today (the site asks for a browser check), MPEC texts, objects announced after the MPC files of 24 December.
