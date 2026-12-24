## Main results
Hand-written, details and rules in `STATUS-P.md`. "No match" means the lists of session K, 3,117 recent reports by orbit, and Han et al. 2026. It does not mean that nobody has found it: objects seen for a few days only are far from their listed places in other years, so N1 to N5, N8, N9 and A13 were also compared with 7,780 distant objects of the MPC file on the date each was last observed: no match (`STATUS-P.md`). Comets and objects last seen before 2018 were not compared in this way. Nothing was sent to anyone. All checks were made by AI sessions.

**Objects linked over several sectors, no identification so far**
| | Sectors and z | Orbit | State |
|---|---|---|---|
| **N3** | S9 1-3 (8.5), S36 1-2 (9.5), S64 2-4 (13.9) | a 20.7, e 0.35, i 45.9, q 13.5 au, Centaur | Linked candidate, three sectors. S64 lies in a box written before loading. Chi-square 0.95 for 7 |
| **N4** | S20 1-2 (9.7), S47 1-2 (10.4), S60 1-1 (8.9) | a 63, e 0.57, i 38.5, q 27.3 | Linked candidate, three sectors. S47 lies in a 9 x 7 px box written before it was searched (worker J, who also found the link) |
| **N5** | S1 1-1 (9.0), S28 1-2 (8.1), S69 1-4 (8.8) | a 22.3, e 0.33, i 30.1, q 14.9, Centaur | Linked candidate, three sectors. The S69 place was not pushed before the look |
| **N8** | S28 1-1 (18.1), S68 1-2 (20.2), S96 1-1 (11.1) | near-parabolic, i 27.0, q 22.8, r 24 | Linked candidate, three sectors. Worker M's find |
| **N9** | S9 1-1 (9.9), S35 2-3 (11.3), S62 2-4 (16.6) | backward: i 108.2, q 20.1, e 0.92, r 25 | Linked candidate, three sectors. Worker N's find; S62 at the place written before loading |
| **N1** | S20 1-2 (13.1), S47 1-1 (12.0) | a 27.1, e 0.45, i 24.9, q 14.9, Centaur | Two sectors, T 1.0, equal brightness. Linked candidate in the rounds of 16:09, 17:23 and 18:05 UTC. In the last round, with 317 lists, 0.5 null links in list (b) are as good, which is exactly the limit, so the table below says "possible link" for it. No third CCD holds it for a whole sector |
| **N2** | S6 1-2 (8.5), S34 1-3 (8.1), S45 4-2 forced (5.1) | a 12.2, e 0.37, i 19.8, q 7.7, Centaur | Linked candidate, two sectors, support in a third (not seen in S46 3-2, which is too shallow to tell) |

Orbits and places by date for ground work: `results/part-linker/orbits.json`, `ephem_N1.csv` and so on.

**MIT Candidate-5 (Han et al. 2026) is very probably 2025 VS38.** Both their signals (S2 1-1 z 8.6, S29 1-1 z 7.7) come out blind with our code, and S69 1-1 (z 8.2), which they do not list, shows it in a box written before. One orbit for all three: a 44.0, e 0.16, i 24.05, r 37.0 au. Carried to November 2025 it passes 26 arcsec from the ground positions of 2025 VS38 (1-sigma ellipse 21 x 7 arcsec). They could not confirm it from the ground. Not checked: a joint fit with those ground positions, and whether somebody has said so already.

**N1 to N9 are peaks in TESS images only.** No image from the ground was looked at here, and a verdict in the table can change by one step between rounds, because the null lists grow with every field.

**Links that turned out to be objects of others:** TESS TNO-3, TNO-4, TNO-8, TNO-9, MIT Candidate-5 = 2025 VS38 (above) and probably Candidate-1, P9c0002, 2026 XB1, 2025 MT437. **Links confirmed from the ground by other sessions here:** peaks 3 and 4, S17 1-3, S6 1-4, S7 1-4. That so many of the best links are real is the main evidence that the linker works.

