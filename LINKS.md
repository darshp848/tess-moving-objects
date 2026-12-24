# Links between sectors (session P, round of 18:45 UTC, 24 December 2026)

Rules: `PROTOCOL-P.md`; version 2 since 13:40 UTC, version 3 (strength of the peaks) since 14:40 UTC. A link is two TESS peaks that one bound orbit can join. It is not a discovery, and "no match" only covers the lists named by the field owners and by session K.

**State:** 317 peak lists from 162 CCD-sectors; 9628 forward peaks at z >= 6.5 (708 of them known or reported objects) and 6022 reversed. Lists with more than 10 reversed peaks at 7.5 (`noisy`) count nowhere: none so far. Pairs without a known object: 12017248 forward, 3771119 reversed.

## Main results
Hand-written, details and rules in `STATUS-P.md`. "No match" means the lists of session K, 3,117 recent reports by orbit, and Han et al. 2026. It does not mean that nobody has found it: objects seen for a few days only are far from their listed places in other years, so N1 to N5, N8, N9 and A13 were also compared with 7,780 distant objects of the MPC file on the date each was last observed: no match (`STATUS-P.md`). Comets and objects last seen before 2018 were not compared in this way. Nothing was sent to anyone. All checks were made by AI sessions.

**Objects linked over several sectors, no identification so far**
| Object (number in the lead's `OBJECTS.md`) | Sectors and z | Orbit | State from TESS | From the ground, by other sessions (lead's list, 18:55 UTC) |
|---|---|---|---|---|
| **N3** (A16) | S9 1-3 (8.5), S36 1-2 (9.5), S64 2-4 (13.9) | a 20.7, e 0.35, i 45.9, q 13.5 au, Centaur | Linked candidate, three sectors. S64 lies in a box written before loading. Chi-square 0.95 for 7 | No ground image looked at |
| **N4** (A15) | S20 1-2 (9.7), S47 1-2 (10.4), S60 1-1 (8.9) | a 63, e 0.57, i 38.5, q 27.3 | Linked candidate, three sectors. S47 lies in a 9 x 7 px box written before it was searched (worker J, who also found the link) | No ground image looked at |
| **N5** (A24) | S1 1-1 (9.0), S28 1-2 (8.1), S69 1-4 (8.8) | a 22.3, e 0.33, i 30.1, q 14.9, Centaur | Linked candidate, three sectors. The S69 place was not pushed before the look | **Confirmed from the ground**, reviewed by one AI session |
| **N8** (A18) | S28 1-1 (18.1), S68 1-2 (20.2), S96 1-1 (11.1) | near-parabolic, i 27.0, q 22.8, r 24 | Linked candidate, three sectors. Worker M's find | **Counts against it:** eleven DECam images that should show a star-like object show none |
| **N9** (A19) | S9 1-1 (9.9), S35 2-3 (11.3), S62 2-4 (16.6), S89 2-1 (14.7) | backward: i 108.2, q 20.1, e 0.92, r 25 | Linked candidate, four sectors, chi-square 1.9 for 11. Worker N's find; S62 and S89 at places written before loading | **Confirmed from the ground** (three DECam nights, worker E), not reviewed |
| **N1** (A14) | S20 1-2 (13.1), S47 1-1 (12.0) | a 27.1, e 0.45, i 24.9, q 14.9, Centaur | Two sectors, T 1.0, equal brightness. Linked candidate in the rounds of 16:09, 17:23 and 18:05 UTC. In the last round, with 317 lists, 0.5 null links in list (b) are as good, which is exactly the limit, so the table below says "possible link" for it. No third CCD holds it for a whole sector | **Confirmed from the ground**, reviewed by one AI session; two of eleven tests failed |
| **N2** (A17) | S6 1-2 (8.5), S34 1-3 (8.1), S45 4-2 forced (5.1) | a 12.2, e 0.37, i 19.8, q 7.7, Centaur | Linked candidate, two sectors, support in a third (not seen in S46 3-2, which is too shallow to tell) | Others have measured it, if the link holds; ground support found with hindsight |

Orbits and places by date for ground work: `results/part-linker/orbits.json`, `ephem_N1.csv` and so on.

**MIT Candidate-5 (Han et al. 2026) is very probably 2025 VS38.** Both their signals (S2 1-1 z 8.6, S29 1-1 z 7.7) come out blind with our code, and S69 1-1 (z 8.2), which they do not list, shows it in a box written before. One orbit for all three: a 44.0, e 0.16, i 24.05, r 37.0 au. Carried to November 2025 it passes 26 arcsec from the ground positions of 2025 VS38 (1-sigma ellipse 21 x 7 arcsec). They could not confirm it from the ground. Not checked: a joint fit with those ground positions, and whether somebody has said so already.

This desk looked at TESS peaks only; the last column is the work of others. A verdict in the table can change by one step between rounds, because the null lists grow with every field.

**Links that turned out to be objects of others:** TESS TNO-3, TNO-4, TNO-8, TNO-9, MIT Candidate-5 = 2025 VS38 (above) and probably Candidate-1, P9c0002, 2026 XB1, 2025 MT437. **Links confirmed from the ground by other sessions here:** peaks 3 and 4, S17 1-3, S6 1-4, S7 1-4, S20 1-1 (A13), N1, N5, N9 and S10 1-1 with S37 1-1 (1216, 995). That so many of the best links are real is the main evidence that the linker works.

## Links without a known object, c3 below 0.01
| First peak | Second peak | z | Speed px/day | Orbit from the two lines | T (limit 16.8) | dV | c1 | c2 | c3 | desk (a) / (a2) / (b) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| s28-1-1-slow-526-1089 | s68-1-2-slow-630-923 | 18.1, 20.2 | 5.30, 4.97 | r 24.2 +- 0.1, a 1488.6, e 0.98, i 27.0, q 22.8 | 6.8 | -0.29 | 0.013 +- 0.002 | 0.04 | under 0.00001 | 0.0 / 0.0 / 0.0 | **linked candidate** |
| s11-1-4-fast-973-1832 | s37-1-2-fast-375-1525 | 27.0, 23.4 | 13.24, 12.26 | r 17.5 +- 0.0, a 9197.0, e 1.00, i 151.4, q 16.7 | 6.5 | +0.13 | 0.011 +- 0.003 | 0.01 | under 0.00001 | 0.0 / 0.0 / 0.0 | **linked candidate** |
| s28-1-1-slow-526-1089 | s96-1-1-slow-651-733 | 18.1, 11.1 | 5.30, 4.90 | r 24.1 +- 0.1, a 1231.7, e 0.98, i 27.0, q 22.8 | 5.7 | -0.22 | 0.024 +- 0.004 | 0.04 | under 0.00001 | 0.0 / 0.0 / 0.0 | **linked candidate** |
| s35-2-3-fast-1375-540 | s62-2-4-fast-371-1676 | 11.3, 16.6 | 8.61, 8.84 | r 23.7 +- 0.1, a 249.2, e 0.92, i 108.3, q 20.1 | 0.6 | -0.03 | 0.006 +- 0.002 | 0.01 | under 0.00001 | 0.0 / 0.0 / 0.0 | **linked candidate** |
| s9-1-1-fast-313-693 | s62-2-4-fast-371-1676 | 9.9, 16.6 | 8.15, 8.84 | r 25.1 +- 0.1, a 232.2, e 0.91, i 108.2, q 20.1 | 1.5 | -0.02 | 0.020 +- 0.004 | 0.05 | under 0.00001 | 0.0 / 0.0 / 0.0 | **linked candidate** |
| s9-1-3-fast-1667-1818 | s64-2-4-fast-1791-829 | 8.5, 13.9 | 9.40, 9.69 | r 15.8 +- 0.0, a 20.7, e 0.35, i 45.9, q 13.5 | 1.1 | -0.22 | 0.120 +- 0.022 | 0.21 | under 0.00001 | 0.0 / 0.0 / 0.0 | **linked candidate** |
| s9-1-1-fast-313-693 | s35-2-3-fast-1375-540 | 9.9, 11.3 | 8.15, 8.61 | r 25.1 +- 0.1, a 231.3, e 0.91, i 108.2, q 20.1 | 1.9 | +0.00 | 0.039 +- 0.007 | 0.05 | under 0.00001 | 0.0 / 0.0 / 0.0 | **linked candidate** |
| s68-1-2-slow-630-923 | s96-1-1-slow-651-733 | 20.2, 11.1 | 4.97, 4.90 | r 25.8 +- 0.1, a 1166.3, e 0.98, i 27.1, q 23.2 | 1.6 | +0.08 | 0.009 +- 0.002 | 0.01 | under 0.00001 | 0.0 / 0.0 / 0.0 | **linked candidate** |
| s1-1-2-fast-90-635 | s29-1-1-fast-875--1 | 33.1, 30.2 | 9.69, 9.55 | r 12.2 +- 0.0, a 25.0, e 0.52, i 27.8, q 12.0 | 3.1 | +0.41 | 0.002 +- 0.001 | 0.00 | under 0.00001 | 0.0 / 0.0 / 0.0 | **linked candidate** |
| s68-1-2-slow-665-1479 | s95-1-2-slow-1748-1374 | 14.9, 13.4 | 3.39, 3.54 | r 42.3 +- 0.2, a 42.3, e 0.15, i 22.7, q 36.1 | 1.8 | +0.28 | 0.012 +- 0.002 | 0.01 | under 0.00001 | 0.0 / 0.0 / 0.0 | **linked candidate** |
| s1-1-1-fast-1339-471 | s28-1-2-fast-127-1046 | 9.0, 8.1 | 7.35, 7.60 | r 18.5 +- 0.1, a 22.7, e 0.36, i 30.1, q 14.6 | 1.4 | +0.18 | 0.028 +- 0.005 | 0.11 | under 0.00001 | 0.0 / 0.0 / 0.0 | **linked candidate** |
| s6-1-2-fast-203-1339 | s34-1-3-fast-286-1829 | 8.5, 8.1 | 14.47, 15.38 | r 8.0 +- 0.0, a 12.2, e 0.37, i 19.8, q 7.7 | 7.3 | +0.55 | 0.021 +- 0.004 | 0.02 | under 0.00001 | 0.0 / 0.0 / 0.0 | **linked candidate** |
| s28-1-3-fast-1480-1957 | s69-1-1-fast-2012-107 | 14.9, 7.2 | 8.91, 7.90 | r 15.0 +- 0.0, a 176.3, e 0.92, i 41.3, q 14.4 | 8.2 | +0.38 | 0.018 +- 0.003 | 0.02 | under 0.00001 | 0.0 / 0.0 / 0.0 | **linked candidate** |
| s13-1-2-slow-73-1988 | s27-1-1-slow-120-2026 | 11.7, 7.7 | 3.85, 4.05 | r 35.9 +- 0.2, a 46.4, e 0.31, i 24.4, q 31.9 | 4.4 | +0.59 | 0.002 +- 0.000 | 0.00 | under 0.00001 | 0.0 / 0.0 / 0.0 | **linked candidate** |
| s17-1-3-slow-956-1607 | s43-1-2-fast-1753-329 | 8.6, 7.8 | 6.29, 6.05 | r 23.5 +- 0.1, a 33.8, e 0.38, i 38.7, q 20.8 | 2.5 | +0.29 | 0.023 +- 0.004 | 0.06 | under 0.00001 | 0.0 / 0.0 / 0.5 | possible link |
| s20-1-2-fast-738-732 | s47-1-1-fast-1367-617 | 13.1, 12.0 | 8.59, 8.49 | r 14.9 +- 0.0, a 27.1, e 0.45, i 24.9, q 14.9 | 1.0 | +0.01 | 0.030 +- 0.006 | 0.08 | under 0.00001 | 0.0 / 0.0 / 0.5 | possible link |
| s6-1-4-fast-960-1072 | s46-1-4-fast-721-976 | 10.0, 11.4 | 9.60, 8.27 | r 13.9 +- 0.0, a 20.1, e 0.34, i 19.0, q 13.2 | 4.9 | +0.17 | 0.012 +- 0.006 | 0.13 | under 0.00001 | 0.0 / 0.0 / 0.5 | possible link |
| s36-1-2-fast-887-735 | s64-2-4-fast-1791-829 | 9.5, 13.9 | 9.89, 9.69 | r 14.9 +- 0.0, a 20.6, e 0.35, i 46.0, q 13.5 | 1.5 | -0.16 | 0.022 +- 0.005 | 0.02 | under 0.00001 | 0.0 / 0.0 / 0.5 | possible link |
| s6-1-4-fast-960-1072 | s43-4-3-slow-1145-495 | 10.0, 7.0 | 9.60, 1.33 | r 17.1 +- 0.1, a 10.9, e 0.57, i 43.7, q 4.7 | 8.7 | -0.68 | 0.033 +- 0.006 | 0.07 | under 0.00001 | 0.0 / 0.0 / 0.8 | possible link |
| s1-1-1-fast-810-795 | s44-1-1-fast-987-478 | 8.2, 7.0 | 17.91, 17.44 | r 6.4 +- 0.0, a 8.9, e 0.42, i 24.3, q 5.1 | 15.6 | +0.53 | 0.124 +- 0.062 | 0.12 | under 0.00001 | 0.0 / 0.0 / 0.8 | possible link |
| s47-1-2-slow-989-846 | s60-1-1-slow-1181-1404 | 10.4, 8.9 | 5.20, 5.11 | r 28.2 +- 0.1, a 58.4, e 0.52, i 38.5, q 28.2 | 0.8 | -0.04 | 0.011 +- 0.002 | 0.01 | under 0.00001 | 0.0 / 0.0 / 1.0 | possible link |
| s7-1-4-fast-301-25 | s73-1-4-fast-1694-877 | 8.1, 6.8 | 10.46, 12.75 | r 21.5 +- 0.0, a 584.1, e 0.97, i 138.3, q 18.3 | 4.7 | ? | 0.048 +- 0.016 | 0.05 | under 0.00001 | 2.0 / 0.0 / 1.5 | possible link |
| s10-1-1-fast-630-773 | s37-1-1-slow-1215-995 | 8.2, 8.1 | 6.20, 6.23 | r 21.5 +- 0.1, a 54.9, e 0.64, i 24.7, q 19.7 | 7.2 | +0.42 | 0.028 +- 0.005 | 0.06 | under 0.00001 | 2.0 / 0.0 / 1.5 | possible link |
| s6-1-4-fast-960-1072 | s33-1-3-fast-1412-169 | 10.0, 6.7 | 9.60, 9.99 | r 13.9 +- 0.0, a 20.0, e 0.34, i 18.9, q 13.3 | 11.3 | +0.64 | 0.031 +- 0.006 | 0.11 | under 0.00001 | 2.0 / 0.5 / 2.0 | possible link |
| s10-1-1-fast-630-773 | s37-1-1-fast-1216-995 | 8.2, 10.1 | 6.20, 6.22 | r 21.5 +- 0.1, a 53.8, e 0.63, i 24.6, q 19.8 | 6.0 | -0.09 | 0.033 +- 0.006 | 0.06 | under 0.00001 | 2.0 / 0.5 / 2.0 | possible link |
| s1-1-2-fast-683-605 | s28-1-2-slow-756-1702 | 9.7, 7.2 | 6.01, 5.74 | r 24.8 +- 0.1, a 681.1, e 0.97, i 56.2, q 23.0 | 8.3 | +0.70 | 0.015 +- 0.003 | 0.02 | under 0.00001 | 2.0 / 0.5 / 2.0 | possible link |
| s13-1-3-slow-869-1928 | s27-1-4-slow-740-1969 | 8.7, 10.6 | 4.06, 3.97 | r 33.8 +- 0.2, a 60.2, e 0.49, i 18.6, q 30.6 | 2.0 | -0.29 | 0.004 +- 0.001 | 0.00 | under 0.00001 | 2.0 / 3.2 / 2.5 | possible link |
| s17-1-3-slow-956-1607 | s43-1-2-slow-1753-329 | 8.6, 8.0 | 6.29, 6.05 | r 23.5 +- 0.1, a 33.9, e 0.39, i 38.7, q 20.8 | 0.5 | +0.04 | 0.050 +- 0.009 | 0.08 | under 0.00001 | 2.0 / 4.0 / 2.8 | possible link |
| s7-1-2-fast-303-888 | s34-1-2-slow-178-945 | 8.8, 6.6 | 5.73, 5.57 | r 24.6 +- 0.1, a 31.5, e 0.36, i 24.1, q 20.2 | 3.5 | +0.40 | 0.020 +- 0.004 | 0.02 | under 0.00001 | 2.0 / 5.4 / 2.8 | possible link |
| s6-1-2-slow-548-1259 | s33-1-1-slow-1762-1448 | 11.6, 7.2 | 3.71, 3.72 | r 45.2 +- 0.3, a 26.9, e 0.73, i 56.7, q 7.3 | 11.8 | +1.00 | 0.015 +- 0.003 | 0.02 | under 0.00001 | 2.0 / 5.4 / 2.8 | possible link |
| s1-1-1-fast-1339-471 | s69-1-4-fast-1066-1675 | 9.0, 8.8 | 7.35, 8.38 | r 18.5 +- 0.1, a 22.4, e 0.34, i 30.1, q 14.9 | 5.7 | +0.26 | 0.070 +- 0.013 | 0.13 | under 0.00001 | 2.0 / 5.4 / 3.0 | possible link |
| s20-1-2-slow-683-334 | s47-1-2-slow-989-846 | 9.7, 10.4 | 5.09, 5.20 | r 28.8 +- 0.1, a 64.9, e 0.59, i 38.6, q 26.8 | 0.3 | +0.01 | 0.027 +- 0.005 | 0.08 | under 0.00001 | 2.0 / 5.4 / 3.5 | possible link |
| s5-1-1-fast-530-910 | s46-1-4-fast-473-1194 | 7.2, 7.0 | 17.50, 15.26 | r 7.6 +- 0.0, a 7.2, e 0.08, i 24.9, q 6.6 | 7.4 | +0.03 | 0.274 +- 0.194 | 0.29 | under 0.00001 | 2.0 / 5.4 / 3.8 | possible link |
| s4-1-3-fast-803-91 | s32-1-2-fast-1181-1078 | 6.7, 7.5 | 14.08, 14.95 | r 10.0 +- 0.0, a 30.9, e 0.76, i 29.0, q 7.5 | 15.9 | +0.90 | 0.011 +- 0.003 | 0.17 | under 0.00001 | 2.0 / 5.4 / 4.0 | possible link |
| s6-1-2-slow-1123-1111 | s33-1-2-slow-432-1096 | 8.2, 7.8 | 3.10, 3.00 | r 48.4 +- 0.2, a 1109.1, e 0.97, i 24.2, q 28.9 | 3.6 | +0.02 | 0.041 +- 0.008 | 0.04 | under 0.00001 | 9.1 / 6.3 / 5.0 | possible link |
| s1-1-2-slow-682-604 | s28-1-2-slow-756-1702 | 10.1, 7.2 | 6.01, 5.74 | r 24.8 +- 0.1, a 582.9, e 0.96, i 56.2, q 23.0 | 5.5 | +0.53 | 0.030 +- 0.006 | 0.03 | under 0.00001 | 9.1 / 7.2 / 5.5 | possible link |
| s68-1-2-slow-1076-1387 | s96-1-1-slow-218-1429 | 9.9, 7.3 | 3.17, 3.35 | r 46.2 +- 0.2, a 802.1, e 0.97, i 23.4, q 22.9 | 7.2 | +0.57 | 0.011 +- 0.002 | 0.01 | under 0.00001 | 9.1 / 7.2 / 5.5 | possible link |
| s19-1-2-fast-848-803 | s73-1-4-fast-418-1790 | 9.1, 9.0 | 6.93, 7.29 | r 20.6 +- 0.1, a 27.5, e 0.35, i 31.5, q 17.8 | 8.0 | +0.55 | 0.165 +- 0.030 | 0.17 | under 0.00001 | 9.1 / 7.2 / 5.5 | possible link |
| s8-1-4-fast-894-249 | s36-1-2-fast-1675-142 | 7.4, 6.8 | 18.11, 15.28 | r 6.9 +- 0.0, a 19.7, e 0.65, i 28.8, q 6.9 | 14.8 | -0.22 | 0.022 +- 0.006 | 0.07 | under 0.00001 | 9.1 / 7.2 / 5.8 | possible link |
| s33-1-3-fast-1513-463 | s46-1-4-fast-826-1149 | 6.8, 9.3 | 10.74, 8.77 | r 12.3 +- 0.0, a 20.4, e 0.42, i 22.0, q 11.9 | 9.7 | -0.51 | 0.006 +- 0.004 | 0.01 | under 0.00001 | 9.1 / 9.0 / 5.8 | possible link |
| s9-1-3-fast-1667-1818 | s36-1-2-fast-887-735 | 8.5, 9.5 | 9.40, 9.89 | r 15.8 +- 0.0, a 20.6, e 0.35, i 45.9, q 13.5 | 0.9 | -0.06 | 0.079 +- 0.014 | 0.20 | under 0.00001 | 9.1 / 9.0 / 5.8 | possible link |
| s2-1-3-fast-772-1438 | s44-1-1-fast-1821-732 | 7.0, 7.0 | 18.10, 15.25 | r 6.6 +- 0.0, a 6.6, e 0.02, i 12.5, q 6.5 | 13.7 | -0.27 | 0.241 +- 0.139 | 0.24 | under 0.00001 | 16.2 / 13.0 / 6.5 | possible link |
| s28-1-2-fast-127-1046 | s69-1-4-fast-1066-1675 | 8.1, 8.8 | 7.60, 8.38 | r 17.5 +- 0.1, a 22.2, e 0.33, i 30.1, q 15.0 | 4.4 | +0.08 | 0.040 +- 0.007 | 0.04 | under 0.00001 | 16.2 / 13.0 / 7.2 | possible link |
| s27-1-3-fast-315-1573 | s68-1-2-fast-1525-1221 | 6.9, 7.0 | 14.61, 14.03 | r 10.3 +- 0.0, a 7.2, e 0.47, i 27.8, q 3.8 | 16.5 | +0.16 | 0.087 +- 0.062 | 0.25 | under 0.00001 | 26.8 / 16.2 / 8.0 | possible link |
| s5-1-1-slow-697-1203 | s32-1-1-slow-696-1275 | 8.8, 8.7 | 4.80, 4.85 | r 29.8 +- 0.2, a 40.6, e 0.30, i 22.5, q 28.2 | 2.2 | -0.07 | 0.025 +- 0.005 | 0.03 | under 0.00001 | 26.8 / 17.0 / 9.0 | possible link |
| s2-1-4-fast-628-1469 | s31-1-2-fast-458-1379 | 6.9, 7.0 | 18.19, 17.53 | r 5.9 +- 0.0, a 9.3, e 0.38, i 19.2, q 5.8 | 12.1 | -0.29 | 0.035 +- 0.012 | 0.03 | under 0.00001 | 26.8 / 17.9 / 9.0 | possible link |
| s2-1-4-fast-179-1990 | s44-1-1-fast-1647-1736 | 6.9, 7.0 | 17.78, 17.80 | r 6.9 +- 0.0, a 6.2, e 0.15, i 15.2, q 5.3 | 14.1 | +0.56 | 0.000 +- 0.000 | 0.00 | 0.00001 | 26.8 / 19.7 / 9.2 | possible link |
| s1-1-2-fast-990-761 | s43-1-2-fast-1734-1813 | 6.8, 7.1 | 17.79, 17.85 | r 6.9 +- 0.0, a 8.4, e 0.17, i 32.5, q 6.9 | 8.4 | ? | 0.163 +- 0.062 | 0.16 | 0.00001 | 26.8 / 19.7 / 9.2 | possible link |
| s1-1-2-fast-211-561 | s44-1-1-fast-661-600 | 6.7, 7.2 | 15.22, 15.20 | r 7.2 +- 0.0, a 17.7, e 0.68, i 25.3, q 5.7 | 11.2 | +0.40 | 0.175 +- 0.088 | 0.18 | 0.00001 | 26.8 / 21.5 / 9.8 | possible link |
| s11-1-1-slow-1894-1620 | s38-1-1-slow-1888-1399 | 7.2, 8.2 | 4.84, 4.86 | r 27.9 +- 0.2, a 39.8, e 0.32, i 24.2, q 27.2 | 1.1 | -0.08 | 0.029 +- 0.005 | 0.03 | 0.00001 | 26.8 / 22.3 / 10.8 | possible link |
| s5-1-2-fast-1830-561 | s46-1-4-fast-1336-1197 | 6.5, 7.4 | 14.84, 13.47 | r 9.8 +- 0.0, a 8.6, e 0.21, i 31.5, q 6.8 | 10.0 | +0.16 | 0.000 +- 0.000 | 0.02 | 0.00001 | 26.8 / 23.2 / 10.8 | possible link |
| s20-1-2-slow-683-334 | s60-1-1-slow-1181-1404 | 9.7, 8.9 | 5.09, 5.11 | r 28.8 +- 0.1, a 62.2, e 0.56, i 38.5, q 27.7 | 0.5 | -0.03 | 0.044 +- 0.008 | 0.07 | 0.00001 | 30.3 / 25.0 / 10.8 | possible link |
| s2-1-1-fast-1572-1349 | s59-1-2-fast-378-1387 | 6.6, 7.3 | 16.48, 16.51 | r 7.1 +- 0.0, a 10.2, e 0.36, i 26.3, q 6.5 | 1.5 | ? | 0.289 +- 0.053 | 0.84 | 0.00001 | 30.3 / 25.0 / 10.8 | possible link |
| s4-1-2-fast-692-1699 | s59-1-2-fast-363-248 | 6.6, 7.2 | 14.78, 14.40 | r 10.5 +- 0.0, a 24.7, e 0.59, i 57.2, q 10.2 | 6.6 | ? | 0.172 +- 0.031 | 0.17 | 0.00001 | 33.8 / 25.0 / 11.0 | possible link |
| s4-1-1-fast-1274-1656 | s73-1-4-fast-1694-877 | 7.0, 6.8 | 15.51, 12.75 | r 7.8 +- 0.0, a 13.3, e 0.44, i 26.9, q 7.5 | 13.5 | ? | 0.075 +- 0.028 | 0.37 | 0.00001 | 40.9 / 25.9 / 12.0 | possible link |
| s3-1-3-fast-1315-1828 | s44-1-1-fast-1563-1021 | 6.7, 7.1 | 12.70, 11.37 | r 9.6 +- 0.0, a 12.3, e 0.26, i 19.3, q 9.2 | 11.2 | -0.12 | 0.079 +- 0.056 | 0.08 | 0.00002 | 40.9 / 30.3 / 13.0 | possible link |
| s4-1-2-fast-1449-281 | s46-1-4-fast-1094-953 | 7.0, 6.7 | 14.13, 12.72 | r 8.1 +- 0.0, a 16.5, e 0.53, i 25.6, q 7.7 | 4.9 | -0.15 | 0.549 +- 0.388 | 0.55 | 0.00002 | 40.9 / 32.1 / 13.2 | possible link |
| s44-1-1-fast-2037-1436 | s86-1-3-fast-1787-1715 | 7.0, 6.7 | 13.95, 10.29 | r 9.9 +- 0.0, a 33.1, e 0.85, i 46.5, q 4.9 | 14.6 | ? | 0.130 +- 0.024 | 0.13 | 0.00002 | 40.9 / 33.8 / 13.8 | possible link |
| s13-1-2-fast-464-788 | s27-1-3-fast-1533-1955 | 6.8, 7.6 | 11.65, 12.83 | r 10.3 +- 0.0, a 63.3, e 0.86, i 35.2, q 8.9 | 5.3 | +0.31 | 0.012 +- 0.002 | 0.01 | 0.00002 | 44.4 / 35.6 / 15.2 | possible link |
| s33-1-3-fast-1412-169 | s46-1-4-fast-721-976 | 6.7, 11.4 | 9.99, 8.27 | r 13.4 +- 0.1, a 20.1, e 0.34, i 19.0, q 13.2 | 4.1 | -0.47 | 0.006 +- 0.004 | 0.01 | 0.00002 | 44.4 / 35.6 / 15.2 | possible link |
| s7-1-2-slow-303-888 | s34-1-2-slow-178-945 | 8.5, 6.6 | 5.72, 5.57 | r 24.6 +- 0.1, a 31.2, e 0.34, i 24.1, q 20.5 | 1.3 | +0.19 | 0.021 +- 0.004 | 0.02 | 0.00002 | 44.4 / 36.5 / 15.5 | possible link |
| s20-1-2-fast-612-1785 | s95-1-2-fast-1627-171 | 7.0, 6.7 | 16.71, 16.31 | r 8.5 +- 0.0, a 32.9, e 0.91, i 26.9, q 3.1 | 8.2 | -0.06 | 0.000 +- 0.000 | 0.00 | 0.00002 | 55.0 / 39.1 / 15.8 | possible link |
| s7-1-4-slow-784-1742 | s34-1-4-slow-1667-1962 | 8.4, 8.2 | 3.35, 3.42 | r 45.4 +- 0.3, a 46.9, e 0.04, i 30.9, q 45.2 | 2.2 | +0.22 | 0.027 +- 0.005 | 0.14 | 0.00002 | 55.0 / 40.9 / 16.0 | possible link |
| s13-1-4-fast-664-1856 | s96-1-1-fast-1690-1578 | 7.1, 6.5 | 10.67, 9.28 | r 11.1 +- 0.0, a 17.3, e 0.37, i 21.5, q 10.9 | 9.8 | +0.09 | 0.088 +- 0.027 | 0.09 | 0.00003 | 72.7 / 44.4 / 16.5 | possible link |
| s20-1-2-slow-435-353 | s47-1-2-slow-1208-258 | 8.5, 7.8 | 3.31, 3.35 | r 46.0 +- 0.3, a 47.2, e 0.20, i 28.4, q 37.7 | 1.0 | +0.07 | 0.061 +- 0.011 | 0.06 | 0.00003 | 79.7 / 44.4 / 16.8 | possible link |
| s8-1-1-fast-869-567 | s37-1-1-fast-321-1394 | 6.5, 7.1 | 13.35, 14.05 | r 7.8 +- 0.0, a 94.0, e 0.92, i 24.3, q 7.3 | 3.6 | +0.16 | 0.051 +- 0.009 | 0.09 | 0.00003 | 79.7 / 51.5 / 18.8 | possible link |
| s34-1-4-slow-1667-1962 | s61-1-4-slow-1960-1877 | 8.2, 6.8 | 3.42, 3.46 | r 45.5 +- 0.3, a 48.6, e 0.19, i 30.8, q 39.4 | 1.8 | ? | 0.036 +- 0.007 | 0.04 | 0.00004 | 79.7 / 54.1 / 19.2 | possible link |
| s23-1-4-fast-1100-1872 | s95-1-2-fast-1451-1247 | 6.5, 7.0 | 13.76, 13.57 | r 8.5 +- 0.0, a 24.6, e 0.74, i 21.3, q 6.5 | 10.0 | +0.18 | 0.069 +- 0.026 | 0.07 | 0.00004 | 79.7 / 55.9 / 19.2 | possible link |
| s1-1-2-slow-1612-1786 | s28-1-2-fast-2040-1543 | 7.8, 6.9 | 5.45, 5.63 | r 24.9 +- 0.1, a 38.7, e 0.37, i 21.6, q 24.3 | 10.2 | +0.15 | 0.012 +- 0.003 | 0.36 | 0.00004 | 79.7 / 55.9 / 19.2 | possible link |
| s17-1-3-fast-956-1607 | s43-1-2-fast-1753-329 | 6.5, 7.8 | 6.31, 6.05 | r 23.4 +- 0.1, a 34.7, e 0.42, i 38.7, q 20.2 | 2.3 | +0.25 | 0.029 +- 0.005 | 0.08 | 0.00004 | 79.7 / 55.9 / 20.0 | possible link |
| s11-1-1-fast-1436-825 | s65-1-3-fast-68-1740 | 7.0, 6.5 | 12.31, 13.33 | r 11.8 +- 0.0, a 7.9, e 0.49, i 26.3, q 4.0 | 6.9 | ? | 0.169 +- 0.064 | 0.21 | 0.00005 | 83.3 / 57.7 / 20.0 | possible link |
| s3-1-4-fast-1121-1552 | s31-1-2-fast-778-984 | 6.5, 7.0 | 17.31, 16.29 | r 7.0 +- 0.0, a 8.2, e 0.16, i 21.9, q 6.9 | 7.5 | -0.23 | 0.133 +- 0.024 | 0.20 | 0.00005 | 83.3 / 57.7 / 20.0 | possible link |
| s20-1-1-slow-1120-1824 | s47-1-1-slow-1705-1823 | 7.3, 8.3 | 3.85, 3.84 | r 37.3 +- 0.4, a 57.5, e 0.39, i 19.1, q 35.1 | 0.8 | -0.17 | 0.034 +- 0.006 | 0.04 | 0.00005 | 83.3 / 58.5 / 20.0 | possible link |
| s1-1-2-slow-1612-1786 | s28-1-2-slow-2039-1543 | 7.8, 7.5 | 5.45, 5.52 | r 24.8 +- 0.1, a 41.2, e 0.41, i 21.7, q 24.4 | 4.6 | +0.25 | 0.014 +- 0.003 | 0.36 | 0.00005 | 83.3 / 58.5 / 20.5 | possible link |
| s10-1-1-slow-630-773 | s37-1-1-fast-1216-995 | 7.0, 10.1 | 6.21, 6.22 | r 21.4 +- 0.2, a 51.8, e 0.61, i 24.6, q 20.0 | 5.8 | -0.49 | 0.040 +- 0.007 | 0.07 | 0.00006 | 83.3 / 58.5 / 20.8 | possible link |
| s19-1-4-slow-72-1900 | s73-1-3-slow-1918-1537 | 9.8, 8.5 | 4.08, 4.09 | r 35.3 +- 0.2, a 39.2, e 0.10, i 16.8, q 35.3 | 2.6 | +0.38 | 0.048 +- 0.009 | 0.05 | 0.00006 | 83.3 / 58.5 / 20.8 | possible link |
| s18-1-3-slow-631-923 | s44-1-3-slow-525-1282 | 7.0, 14.7 | 5.11, 4.80 | r 29.3 +- 0.2, a 29.9, e 0.07, i 20.4, q 27.8 | 1.2 | -0.19 | 0.023 +- 0.004 | 0.02 | 0.00006 | 83.3 / 58.5 / 20.8 | possible link |
| s2-1-1-slow-1870-1615 | s29-1-1-slow-1954-1554 | 7.5, 8.0 | 3.82, 3.83 | r 36.6 +- 0.4, a 40.4, e 0.10, i 21.3, q 36.5 | 4.8 | -0.24 | 0.045 +- 0.008 | 0.15 | 0.00006 | 83.3 / 58.5 / 21.0 | possible link |
| s23-1-2-slow-729-253 | s50-1-2-slow-1306-212 | 10.2, 6.7 | 3.50, 3.59 | r 42.4 +- 0.3, a 50.2, e 0.33, i 27.9, q 33.6 | 2.4 | +0.47 | 0.027 +- 0.005 | 0.03 | 0.00007 | 83.3 / 58.5 / 21.0 | possible link |
| s2-1-1-slow-884-864 | s29-1-1-slow-984-528 | 7.3, 8.6 | 3.88, 3.98 | r 37.3 +- 0.4, a 92.7, e 0.67, i 37.9, q 30.5 | 4.3 | -0.23 | 0.032 +- 0.006 | 0.19 | 0.00008 | 83.3 / 58.5 / 21.2 | possible link |
| s10-1-1-slow-630-773 | s37-1-1-slow-1215-995 | 7.0, 8.1 | 6.21, 6.23 | r 21.4 +- 0.2, a 52.9, e 0.63, i 24.6, q 19.8 | 2.5 | +0.02 | 0.063 +- 0.012 | 0.10 | 0.00008 | 83.3 / 58.5 / 21.2 | possible link |
| s28-1-2-slow-2039-1543 | s69-1-1-slow-1930-1679 | 7.5, 7.6 | 5.52, 5.27 | r 25.1 +- 0.1, a 40.8, e 0.39, i 21.6, q 24.8 | 4.3 | +0.14 | 0.032 +- 0.006 | 0.14 | 0.00009 | 83.3 / 58.5 / 21.2 | possible link |
| s5-1-2-fast-759-697 | s32-1-2-fast-815-1533 | 6.8, 8.3 | 7.55, 7.81 | r 20.8 +- 0.1, a 17.9, e 0.36, i 46.7, q 11.4 | 2.4 | -0.03 | 0.089 +- 0.016 | 0.09 | 0.00010 | 83.3 / 58.5 / 21.2 | possible link |
| s38-1-3-slow-1092-1090 | s65-1-3-slow-1371-1118 | 7.5, 7.8 | 4.66, 4.72 | r 30.8 +- 0.3, a 39.3, e 0.42, i 23.8, q 22.7 | 2.1 | -0.20 | 0.029 +- 0.005 | 0.03 | 0.00010 | 83.3 / 58.5 / 21.2 | possible link |
| s8-1-2-fast-1052-70 | s35-1-3-fast-1513-1605 | 7.6, 6.6 | 11.98, 10.68 | r 15.0 +- 0.0, a 32.6, e 0.58, i 74.9, q 13.6 | 13.5 | -0.30 | 0.021 +- 0.004 | 0.03 | 0.00012 | 83.3 / 58.5 / 21.5 | possible link |
| s17-1-1-fast-811-131 | s46-1-4-fast-1460-1415 | 6.8, 7.2 | 16.42, 16.52 | r 5.7 +- 0.0, a 141.4, e 0.96, i 26.7, q 5.3 | 10.2 | -0.46 | 0.082 +- 0.025 | 0.12 | 0.00013 | 83.3 / 58.5 / 22.0 | possible link |
| s2-1-1-slow-583-792 | s29-1-1-slow-963-653 | 7.9, 6.7 | 4.42, 4.40 | r 31.3 +- 0.2, a 55.2, e 0.44, i 26.9, q 31.2 | 0.6 | +0.02 | 0.031 +- 0.006 | 0.17 | 0.00014 | 83.3 / 58.5 / 22.2 | possible link |
| s1-1-2-slow-1612-1786 | s69-1-1-slow-1930-1679 | 7.8, 7.6 | 5.45, 5.27 | r 24.9 +- 0.1, a 39.3, e 0.37, i 21.6, q 24.8 | 2.1 | +0.40 | 0.043 +- 0.008 | 0.35 | 0.00015 | 83.3 / 58.5 / 22.5 | possible link |
| s2-1-4-fast-492-1932 | s46-1-4-fast-428-1755 | 6.9, 7.3 | 18.24, 16.33 | r 6.4 +- 0.0, a 11.0, e 0.59, i 20.4, q 4.5 | 15.9 | +0.66 | 0.055 +- 0.039 | 0.05 | 0.00016 | 83.3 / 58.5 / 23.2 | possible link |
| s17-1-3-fast-956-1607 | s43-1-2-slow-1753-329 | 6.5, 8.0 | 6.31, 6.05 | r 23.4 +- 0.1, a 34.9, e 0.42, i 38.7, q 20.2 | 0.4 | +0.01 | 0.054 +- 0.010 | 0.09 | 0.00020 | 83.3 / 58.5 / 23.8 | possible link |
| s28-1-2-fast-2040-1543 | s69-1-1-slow-1930-1679 | 6.9, 7.6 | 5.63, 5.27 | r 24.6 +- 0.2, a 39.3, e 0.38, i 21.6, q 24.3 | 9.9 | +0.24 | 0.062 +- 0.011 | 0.21 | 0.00022 | 83.3 / 58.5 / 23.8 | possible link |
| s9-1-1-fast-1657-1234 | s37-1-1-fast-714-1575 | 6.6, 7.2 | 14.09, 13.64 | r 8.9 +- 0.0, a 9.1, e 0.15, i 20.6, q 7.7 | 6.3 | -0.37 | 0.070 +- 0.013 | 0.07 | 0.00024 | 83.3 / 58.5 / 24.2 | possible link |
| s7-1-4-slow-784-1742 | s61-1-4-slow-1960-1877 | 8.4, 6.8 | 3.35, 3.46 | r 45.3 +- 0.3, a 47.2, e 0.05, i 30.9, q 44.9 | 0.4 | ? | 0.097 +- 0.018 | 0.11 | 0.00032 | 83.3 / 58.5 / 27.5 | possible link |
| s29-1-1-slow-1028-1056 | s69-1-1-slow-1944-1396 | 7.6, 6.7 | 4.22, 4.07 | r 35.8 +- 0.2, a 26.6, e 0.47, i 23.5, q 14.2 | 12.8 | +0.05 | 0.042 +- 0.008 | 0.04 | 0.00032 | 83.3 / 58.5 / 27.5 | possible link |
| s7-1-3-slow-1811-807 | s34-1-4-slow-121-762 | 6.8, 7.4 | 4.44, 4.45 | r 31.9 +- 0.3, a 47.2, e 0.33, i 10.5, q 31.8 | 7.9 | -0.13 | 0.037 +- 0.007 | 0.04 | 0.00035 | 83.3 / 58.5 / 28.2 | possible link |
| s28-1-3-fast-1175-1544 | s59-1-2-fast-735-1140 | 7.4, 6.8 | 18.32, 17.62 | r 5.5 +- 0.0, a 108.1, e 0.96, i 21.2, q 4.3 | 12.1 | ? | 0.045 +- 0.009 | 0.05 | 0.00041 | 83.3 / 58.5 / 30.5 | possible link |
| s9-1-1-fast-1259-1041 | s37-1-1-fast-725-873 | 7.1, 6.7 | 14.35, 14.03 | r 8.8 +- 0.0, a 9.0, e 0.07, i 22.6, q 8.3 | 14.8 | -0.05 | 0.082 +- 0.015 | 0.09 | 0.00042 | 83.3 / 58.5 / 30.5 | possible link |
| s7-1-4-slow-137-1866 | s61-1-4-slow-1369-1881 | 6.7, 10.2 | 3.78, 3.60 | r 40.8 +- 0.4, a 59.1, e 0.74, i 27.5, q 15.4 | 14.7 | -0.52 | 0.314 +- 0.057 | 0.32 | 0.00053 | 83.3 / 58.5 / 32.0 | possible link |
| s32-1-1-fast-404-1080 | s73-1-4-fast-207-1921 | 7.1, 6.9 | 18.11, 17.69 | r 9.1 +- 0.0, a 12.0, e 0.26, i 55.1, q 8.8 | 14.9 | ? | 0.092 +- 0.019 | 0.09 | 0.00054 | 83.3 / 58.5 / 32.0 | possible link |
| s9-1-4-fast-58-1806 | s36-1-1-fast-467-512 | 7.5, 6.5 | 11.80, 11.79 | r 16.1 +- 0.0, a 15.3, e 0.26, i 99.3, q 11.3 | 10.4 | +0.08 | 0.115 +- 0.021 | 0.21 | 0.00061 | 83.3 / 58.5 / 32.8 | possible link |
| s5-1-3-fast-1358-1925 | s48-1-2-fast-1696-671 | 7.2, 6.8 | 15.51, 16.68 | r 8.3 +- 0.0, a 19.5, e 0.64, i 33.1, q 7.0 | 10.5 | +0.62 | 0.039 +- 0.008 | 0.70 | 0.00066 | 83.3 / 58.5 / 33.8 | possible link |
| s5-1-4-slow-926-477 | s32-1-4-slow-1381-718 | 7.1, 6.7 | 4.02, 4.00 | r 38.0 +- 0.4, a 40.1, e 0.25, i 26.6, q 30.1 | 5.4 | -0.02 | 0.047 +- 0.009 | 0.15 | 0.00068 | 83.3 / 58.5 / 33.8 | possible link |
| s27-1-4-fast-121-1613 | s96-1-1-fast-1897-764 | 7.1, 6.9 | 16.44, 16.17 | r 8.7 +- 0.0, a 6.2, e 0.56, i 25.1, q 2.7 | 6.4 | +0.18 | 0.112 +- 0.024 | 0.11 | 0.00074 | 83.3 / 58.5 / 34.2 | possible link |
| s7-1-2-fast-601-1033 | s35-1-3-fast-1077-1312 | 7.3, 6.5 | 15.46, 16.95 | r 8.2 +- 0.0, a 8.6, e 0.18, i 23.6, q 7.1 | 14.9 | +0.40 | 0.066 +- 0.014 | 0.15 | 0.00086 | 83.3 / 58.5 / 34.5 | possible link |
| s9-1-4-fast-184-50 | s23-1-3-fast-1045-196 | 7.2, 6.5 | 17.24, 15.39 | r 8.0 +- 0.0, a 29.2, e 0.74, i 36.3, q 7.6 | 10.3 | -0.54 | 0.028 +- 0.005 | 0.04 | 0.00090 | 83.3 / 58.5 / 34.5 | possible link |
| s1-1-2-fast-672-1292 | s31-1-1-fast-830-1170 | 6.7, 7.0 | 16.30, 17.95 | r 6.5 +- 0.0, a 16.6, e 0.66, i 24.0, q 5.7 | 7.6 | +0.51 | 0.111 +- 0.020 | 0.20 | 0.00096 | 83.3 / 58.5 / 35.0 | possible link |
| s18-1-3-fast-642-1103 | s73-1-4-fast-594-1625 | 6.9, 7.0 | 17.37, 15.51 | r 8.0 +- 0.0, a 6.6, e 0.38, i 15.0, q 4.1 | 1.0 | ? | 0.304 +- 0.055 | 0.30 | 0.00098 | 83.3 / 58.5 / 35.5 | possible link |
| s5-1-2-slow-1249-1495 | s32-1-2-slow-822-1719 | 7.1, 6.5 | 4.62, 4.20 | r 33.9 +- 0.2, a 876.9, e 0.99, i 30.2, q 11.8 | 14.2 | -0.15 | 0.017 +- 0.003 | 0.02 | 0.00100 | 83.3 / 58.5 / 35.8 | possible link |
| s10-1-4-fast-1616-1907 | s36-1-2-fast-1315-732 | 7.1, 6.7 | 14.06, 12.63 | r 13.7 +- 0.0, a 11.6, e 0.63, i 100.0, q 4.3 | 4.8 | -0.22 | 0.077 +- 0.014 | 0.13 | 0.00105 | 83.3 / 58.5 / 36.8 | possible link |
| s4-1-3-fast-1102-1168 | s59-1-2-fast-812-1236 | 6.6, 7.0 | 16.11, 12.15 | r 9.6 +- 0.0, a 15.8, e 0.46, i 51.5, q 8.6 | 12.8 | ? | 0.146 +- 0.034 | 0.15 | 0.00121 | 83.3 / 58.5 / 38.8 | possible link |
| s21-1-4-fast-1375-340 | s65-1-3-fast-285-1713 | 7.0, 6.7 | 18.09, 15.01 | r 5.6 +- 0.0, a 24.8, e 0.79, i 14.9, q 5.2 | 9.3 | ? | 0.099 +- 0.018 | 0.10 | 0.00128 | 83.3 / 58.5 / 39.0 | possible link |
| s4-1-3-fast-1708-1451 | s59-1-2-fast-812-1236 | 6.6, 7.0 | 15.78, 12.15 | r 9.5 +- 0.0, a 17.6, e 0.49, i 49.7, q 8.9 | 6.9 | ? | 0.107 +- 0.031 | 0.11 | 0.00158 | 83.3 / 58.5 / 40.8 | possible link |
| s2-1-1-slow-703-1736 | s69-1-4-slow-379-1709 | 6.6, 7.9 | 3.72, 3.70 | r 39.4 +- 0.4, a 40.3, e 0.06, i 27.4, q 37.8 | 4.4 | -0.59 | 0.239 +- 0.044 | 0.24 | 0.00188 | 83.3 / 58.5 / 41.2 | possible link |
| s1-1-3-fast-70-1682 | s31-1-1-fast-550-544 | 7.0, 6.6 | 17.72, 16.32 | r 6.5 +- 0.0, a 15.7, e 0.61, i 23.1, q 6.1 | 10.5 | +0.08 | 0.258 +- 0.047 | 0.31 | 0.00280 | 83.3 / 58.5 / 44.2 | possible link |

- s68-1-2-slow-665-1479 with s95-1-2-slow-1748-1374: very probably **TESS TNO-4** again (r 42.3 au, i 22.7; worker M).
- s13-1-2-slow-73-1988 with s27-1-1-slow-120-2026: session K has 2015 KG176 as a weak entry 0.1 px from the second peak. Compare before calling it unidentified.
- s28-1-3-fast-1480-1957 with s69-1-1-fast-2012-107: not looked at further; T 8.2.
- **c1**: chance links expected for this first peak with the unmatched peaks of this second list, in practice with the partner itself. **c2**: the same summed over all lists it was tried against. 
- **c3**: chance links expected in an average list on that CCD with peaks at least as strong as these two. Where no random place linked, the value of one hit is given, which is an upper limit. **desk**: how many links with a c3 this small the null lists give over all pairs tried: (a) reversed lists, (a2) reversed lists at random places, (b) forward lists at random places.
- s28-1-1-slow-526-1089 with s68-1-2-slow-630-923: pictures `results/part-b/s0028_1_1_slow_fwd1.png` on `survey-m`; `results/part-epoch2/s0068_1_2_slow_fwd1.png` on `survey-m`. **N8 in `STATUS-P.md`: three sectors** (worker M's pair E).
- s11-1-4-fast-973-1832 with s37-1-2-fast-375-1525: pictures `results/part-c/s0011_1_4_fast_fwd1.png` on `survey-e`; `results/part-c/s0037_1_2_fast_fwd1.png` on `survey-e`. Backward orbit, eccentricity close to 1, perihelion 16.7 au. Box written 13:02 UTC, before worker N loaded S37 1-2. A forced sum at the predicted place in S100 1-2 shows no source: 0.11 to 0.15 +- 0.04 e/s where 0.30 is expected at the larger distance of 2026 (about 4 sigma low; `STATUS-P.md`, with a correction). This does not break the link. Session `fable-s11` makes the deciding test in S100 and S101.
- s28-1-1-slow-526-1089 with s96-1-1-slow-651-733: pictures `results/part-b/s0028_1_1_slow_fwd1.png` on `survey-m`; `results/part-epoch2/s0096_1_1_slow_fwd1.png` on `survey-m`. **N8 in `STATUS-P.md`: three sectors** (worker M's pair E).
- s35-2-3-fast-1375-540 with s62-2-4-fast-371-1676: pictures `results/part-epoch2/s0035_2_3_fast_fwd1.png` on `survey-n`; `results/part-epoch2/s0062_2_4_fast_fwd1.png` on `survey-n`. **N9 in `STATUS-P.md`: three sectors, backward orbit** (worker N).
- s9-1-1-fast-313-693 with s62-2-4-fast-371-1676: pictures `results/part-c/s0009_1_1_fast_fwd1.png` on `survey-e`; `results/part-epoch2/s0062_2_4_fast_fwd1.png` on `survey-n`. **N9 in `STATUS-P.md`: three sectors, backward orbit** (worker N).
- s9-1-3-fast-1667-1818 with s64-2-4-fast-1791-829: pictures `results/part-masktest/s0009_1_3_fast_fwd1.png` on `lead`; `results/part-p/s0064_2_4_fast_fwd2.png` on `HEAD`. N3, see `STATUS-P.md`.
- s9-1-1-fast-313-693 with s35-2-3-fast-1375-540: pictures `results/part-c/s0009_1_1_fast_fwd1.png` on `survey-e`; `results/part-epoch2/s0035_2_3_fast_fwd1.png` on `survey-n`. **N9 in `STATUS-P.md`: three sectors, backward orbit** (worker N).
- s68-1-2-slow-630-923 with s96-1-1-slow-651-733: pictures `results/part-epoch2/s0068_1_2_slow_fwd1.png` on `survey-m`; `results/part-epoch2/s0096_1_1_slow_fwd1.png` on `survey-m`. **N8 in `STATUS-P.md`: three sectors** (worker M's pair E).
- s1-1-2-fast-90-635 with s29-1-1-fast-875--1: pictures `results/part-b/s0001_1_2_fast_fwd1.png` on `survey-m`; `results/part-b/s0029_1_1_fast_fwd1.png` on `survey-b`. N6 in `STATUS-P.md`; worker B has it. Both at a CCD edge.
- s68-1-2-slow-665-1479 with s95-1-2-slow-1748-1374: pictures `results/part-epoch2/s0068_1_2_slow_fwd2.png` on `survey-m`; `results/part-epoch2/s0095_1_2_slow_fwd1.png` on `survey-m`.
- s1-1-1-fast-1339-471 with s28-1-2-fast-127-1046: pictures `results/part-b/s0001_1_1_fast_fwd4.png` on `survey-m`; `results/part-b/s0028_1_2_fast_fwd3.png` on `survey-m`. **N5 in `STATUS-P.md`: three sectors on one orbit.**
- s6-1-2-fast-203-1339 with s34-1-3-fast-286-1829: pictures `results/part-c/s0006_1_2_fast_fwd1.png` on `survey-e`; `results/part-c/s0034_1_3_fast_fwd4.png` on `survey-c`. **N2 in `STATUS-P.md`.** A forced sum in S45 4-2 at the predicted place gives S/N 5.1 (0 of 400 controls).
- s28-1-3-fast-1480-1957 with s69-1-1-fast-2012-107: pictures `results/part-b/s0028_1_3_fast_fwd1.png` on `survey-b`; no picture (z < 7.5).
- s13-1-2-slow-73-1988 with s27-1-1-slow-120-2026: pictures `results/part-b/s0013_1_2_slow_fwd1.png` on `survey-m`; `results/part-a/s0027_1_1_slow_fwd2.png` on `survey-h`.
- s17-1-3-slow-956-1607 with s43-1-2-fast-1753-329: pictures `results/part-b/s0017_1_3_slow_fwd2.png` on `survey-b`; `results/part-epoch2/s0043_1_2_fast_fwd4.png` on `lead`. **Confirmed from the ground** (lead's `STATUS.md`, 14:50 UTC): a 33.3, e 0.36, i 38.7 there, a 33.9, e 0.39, i 38.7 from the two TESS lines alone. The same object is in the fast and the slow list of both fields, so it appears up to four times here.
- s20-1-2-fast-738-732 with s47-1-1-fast-1367-617: pictures `results/part-a/s0020_1_2_fast_fwd1.png` on `survey-j`; `results/part-p/s0047_1_1_fast_fwd1.png` on `HEAD`. **N1 in `STATUS-P.md`. Handed to F and G: ground images.**
- s6-1-4-fast-960-1072 with s46-1-4-fast-721-976: pictures `results/part-d/s0006_1_4_fast_fwd2.png` on `survey-d`; `results/part-d/s0046_1_4_fast_fwd3.png` on `survey-d`.
- s36-1-2-fast-887-735 with s64-2-4-fast-1791-829: pictures `results/part-b/s0036_1_2_fast_fwd1.png` on `survey-m`; `results/part-p/s0064_2_4_fast_fwd2.png` on `HEAD`. N3, see `STATUS-P.md`.
- s6-1-4-fast-960-1072 with s43-4-3-slow-1145-495: pictures `results/part-d/s0006_1_4_fast_fwd2.png` on `survey-d`; no picture (z < 7.5).
- s1-1-1-fast-810-795 with s44-1-1-fast-987-478: pictures `results/part-b/s0001_1_1_fast_fwd5.png` on `survey-m`; no picture (z < 7.5).
- s47-1-2-slow-989-846 with s60-1-1-slow-1181-1404: pictures `results/part-epoch2/s0047_1_2_slow_fwd1.png` on `survey-j`; `results/part-epoch2/s0060_1_1_slow_fwd2.png` on `lead`. N4, see `STATUS-P.md`.
- s7-1-4-fast-301-25 with s73-1-4-fast-1694-877: pictures `results/part-c/s0007_1_4_fast_fwd2.png` on `survey-e`; no picture (z < 7.5). Weak: nearly unbound backward orbit and no brightness check.
- s10-1-1-fast-630-773 with s37-1-1-slow-1215-995: pictures `results/part-a/s0010_1_1_fast_fwd2.png` on `survey-h`; `results/part-b/s0037_1_1_slow_fwd1.png` on `survey-b`.
- s6-1-4-fast-960-1072 with s33-1-3-fast-1412-169: pictures `results/part-d/s0006_1_4_fast_fwd2.png` on `survey-d`; no picture (z < 7.5). **Confirmed from the ground** (lead's `STATUS.md`, 14:50 UTC): a 20.3, e 0.35, i 19.0 there, a 20.0, e 0.34, i 18.9 from the two TESS lines alone. The S33 peak is weak (z 6.7), but it lies on that orbit.
- s10-1-1-fast-630-773 with s37-1-1-fast-1216-995: pictures `results/part-a/s0010_1_1_fast_fwd2.png` on `survey-h`; `results/part-b/s0037_1_1_fast_fwd3.png` on `survey-b`.
- s1-1-2-fast-683-605 with s28-1-2-slow-756-1702: pictures `results/part-b/s0001_1_2_fast_fwd2.png` on `survey-m`; no picture (z < 7.5).
- s13-1-3-slow-869-1928 with s27-1-4-slow-740-1969: pictures `results/part-c/s0013_1_3_slow_fwd1.png` on `survey-e`; `results/part-b/s0027_1_4_slow_fwd3.png` on `survey-m`. **Probably Candidate-1 of Han et al. 2026 (MIT)**, by the lead's comparison of 14:00 UTC (`ADVICE.md`), so not our find. **Seen from the ground by session G on images of 2018, 2019 and 2022** (`results/followup/s0013_1_3_869_1928.md` on `fable-followup-2`). The box for Sector 27 was written at 13:02 UTC, before worker M claimed the field at 13:13. G's orbit, which does not use Sector 27, puts the object 1 arcsec from this peak (`tools/p/orbit_at_peak.py`). For the lead and G: Sector 27 adds 13 months of TESS arc.
- s17-1-3-slow-956-1607 with s43-1-2-slow-1753-329: pictures `results/part-b/s0017_1_3_slow_fwd2.png` on `survey-b`; `results/part-epoch2/s0043_1_2_slow_fwd1.png` on `lead`. **Confirmed from the ground** (lead's `STATUS.md`, 14:50 UTC): a 33.3, e 0.36, i 38.7 there, a 33.9, e 0.39, i 38.7 from the two TESS lines alone. The same object is in the fast and the slow list of both fields, so it appears up to four times here.
- s7-1-2-fast-303-888 with s34-1-2-slow-178-945: pictures `results/part-c/s0007_1_2_fast_fwd2.png` on `survey-e`; no picture (z < 7.5).
- s6-1-2-slow-548-1259 with s33-1-1-slow-1762-1448: pictures `results/part-c/s0006_1_2_slow_fwd1.png` on `survey-e`; no picture (z < 7.5).
- s1-1-1-fast-1339-471 with s69-1-4-fast-1066-1675: pictures `results/part-b/s0001_1_1_fast_fwd4.png` on `survey-m`; `results/part-epoch2/s0069_1_4_fast_fwd2.png` on `survey-m`. **N5 in `STATUS-P.md`: three sectors on one orbit.**
- s20-1-2-slow-683-334 with s47-1-2-slow-989-846: pictures `results/part-a/s0020_1_2_slow_fwd1.png` on `survey-j`; `results/part-epoch2/s0047_1_2_slow_fwd1.png` on `survey-j`. N4, see `STATUS-P.md`.
- s5-1-1-fast-530-910 with s46-1-4-fast-473-1194: pictures no picture (z < 7.5); no picture (z < 7.5).
- s4-1-3-fast-803-91 with s32-1-2-fast-1181-1078: pictures no picture (z < 7.5); `results/part-d/s0032_1_2_fast_fwd9.png` on `survey-d`.
- s6-1-2-slow-1123-1111 with s33-1-2-slow-432-1096: pictures `results/part-c/s0006_1_2_slow_fwd2.png` on `survey-e`; `results/part-b/s0033_1_2_slow_fwd2.png` on `survey-b`.
- s1-1-2-slow-682-604 with s28-1-2-slow-756-1702: pictures `results/part-b/s0001_1_2_slow_fwd2.png` on `survey-m`; no picture (z < 7.5).
- s68-1-2-slow-1076-1387 with s96-1-1-slow-218-1429: pictures `results/part-epoch2/s0068_1_2_slow_fwd3.png` on `survey-m`; no picture (z < 7.5).
- s19-1-2-fast-848-803 with s73-1-4-fast-418-1790: pictures `results/part-gates/s0019_1_2_fast_fwd3.png` on `lead`; `results/part-epoch2/s0073_1_4_fast_fwd1.png` on `lead`.
- s8-1-4-fast-894-249 with s36-1-2-fast-1675-142: pictures no picture (z < 7.5); no picture (z < 7.5).
- s33-1-3-fast-1513-463 with s46-1-4-fast-826-1149: pictures no picture (z < 7.5); `results/part-d/s0046_1_4_fast_fwd4.png` on `survey-d`.
- s9-1-3-fast-1667-1818 with s36-1-2-fast-887-735: pictures `results/part-masktest/s0009_1_3_fast_fwd1.png` on `lead`; `results/part-b/s0036_1_2_fast_fwd1.png` on `survey-m`. **N3 in `STATUS-P.md`: three sectors.** S64 2-4 shows it at z 13.9, 4 px from the centre of the box written before loading; one orbit fits all three (chi-square 0.95 for 7). Handed to F and G.
- s2-1-3-fast-772-1438 with s44-1-1-fast-1821-732: pictures no picture (z < 7.5); no picture (z < 7.5).
- s28-1-2-fast-127-1046 with s69-1-4-fast-1066-1675: pictures `results/part-b/s0028_1_2_fast_fwd3.png` on `survey-m`; `results/part-epoch2/s0069_1_4_fast_fwd2.png` on `survey-m`. **N5 in `STATUS-P.md`: three sectors on one orbit.**
- s27-1-3-fast-315-1573 with s68-1-2-fast-1525-1221: pictures no picture (z < 7.5); no picture (z < 7.5).
- s5-1-1-slow-697-1203 with s32-1-1-slow-696-1275: pictures `results/part-c/s0005_1_1_slow_fwd5.png` on `survey-e`; `results/part-b/s0032_1_1_slow_fwd7.png` on `survey-n`.
- s2-1-4-fast-628-1469 with s31-1-2-fast-458-1379: pictures no picture (z < 7.5); no picture (z < 7.5).
- s2-1-4-fast-179-1990 with s44-1-1-fast-1647-1736: pictures no picture (z < 7.5); no picture (z < 7.5).
- s1-1-2-fast-990-761 with s43-1-2-fast-1734-1813: pictures no picture (z < 7.5); no picture (z < 7.5).
- s1-1-2-fast-211-561 with s44-1-1-fast-661-600: pictures no picture (z < 7.5); no picture (z < 7.5).
- s11-1-1-slow-1894-1620 with s38-1-1-slow-1888-1399: pictures no picture (z < 7.5); `results/part-d/s0038_1_1_slow_fwd4.png` on `survey-d`. N7 in `STATUS-P.md`: not found in S65 1-1, but the expected z there was only about 6.7. No support, not excluded.
- s5-1-2-fast-1830-561 with s46-1-4-fast-1336-1197: pictures no picture (z < 7.5); no picture (z < 7.5).
- s20-1-2-slow-683-334 with s60-1-1-slow-1181-1404: pictures `results/part-a/s0020_1_2_slow_fwd1.png` on `survey-j`; `results/part-epoch2/s0060_1_1_slow_fwd2.png` on `lead`. **N4 in `STATUS-P.md`: three sectors.** S47 1-2 shows it at z 10.4, 2 px from the place written before (worker J's field). Handed to F and G.
- s2-1-1-fast-1572-1349 with s59-1-2-fast-378-1387: pictures no picture (z < 7.5); no picture (z < 7.5).
- s4-1-2-fast-692-1699 with s59-1-2-fast-363-248: pictures no picture (z < 7.5); no picture (z < 7.5).
- s4-1-1-fast-1274-1656 with s73-1-4-fast-1694-877: pictures no picture (z < 7.5); no picture (z < 7.5).
- s3-1-3-fast-1315-1828 with s44-1-1-fast-1563-1021: pictures no picture (z < 7.5); no picture (z < 7.5).
- s4-1-2-fast-1449-281 with s46-1-4-fast-1094-953: pictures no picture (z < 7.5); no picture (z < 7.5).
- s44-1-1-fast-2037-1436 with s86-1-3-fast-1787-1715: pictures no picture (z < 7.5); no picture (z < 7.5).
- s13-1-2-fast-464-788 with s27-1-3-fast-1533-1955: pictures no picture (z < 7.5); `results/part-a/s0027_1_3_fast_fwd5.png` on `survey-j`.
- s33-1-3-fast-1412-169 with s46-1-4-fast-721-976: pictures no picture (z < 7.5); `results/part-d/s0046_1_4_fast_fwd3.png` on `survey-d`.
- s7-1-2-slow-303-888 with s34-1-2-slow-178-945: pictures `results/part-c/s0007_1_2_slow_fwd4.png` on `survey-e`; no picture (z < 7.5).
- s20-1-2-fast-612-1785 with s95-1-2-fast-1627-171: pictures no picture (z < 7.5); no picture (z < 7.5).
- s7-1-4-slow-784-1742 with s34-1-4-slow-1667-1962: pictures `results/part-c/s0007_1_4_slow_fwd2.png` on `survey-e`; `results/part-c/s0034_1_4_slow_fwd2.png` on `survey-c`. **Confirmed from the ground** (lead's `STATUS.md`, 14:50 UTC): a 47.6, e 0.06, i 30.9 there, a 47.0, e 0.05, i 30.9 from the two TESS lines alone. **Third TESS sector:** z 6.8 in S61 1-4, 1.2 px from the place written before the field was looked at.
- s13-1-4-fast-664-1856 with s96-1-1-fast-1690-1578: pictures no picture (z < 7.5); no picture (z < 7.5).
- s20-1-2-slow-435-353 with s47-1-2-slow-1208-258: pictures `results/part-a/s0020_1_2_slow_fwd3.png` on `survey-j`; `results/part-epoch2/s0047_1_2_slow_fwd2.png` on `survey-j`.
- s8-1-1-fast-869-567 with s37-1-1-fast-321-1394: pictures no picture (z < 7.5); no picture (z < 7.5).
- s34-1-4-slow-1667-1962 with s61-1-4-slow-1960-1877: pictures `results/part-c/s0034_1_4_slow_fwd2.png` on `survey-c`; no picture (z < 7.5).
- s23-1-4-fast-1100-1872 with s95-1-2-fast-1451-1247: pictures no picture (z < 7.5); no picture (z < 7.5).
- s1-1-2-slow-1612-1786 with s28-1-2-fast-2040-1543: pictures `results/part-b/s0001_1_2_slow_fwd4.png` on `survey-m`; no picture (z < 7.5).
- s17-1-3-fast-956-1607 with s43-1-2-fast-1753-329: pictures no picture (z < 7.5); `results/part-epoch2/s0043_1_2_fast_fwd4.png` on `lead`. **Confirmed from the ground** (lead's `STATUS.md`, 14:50 UTC): a 33.3, e 0.36, i 38.7 there, a 33.9, e 0.39, i 38.7 from the two TESS lines alone. The same object is in the fast and the slow list of both fields, so it appears up to four times here.
- s11-1-1-fast-1436-825 with s65-1-3-fast-68-1740: pictures no picture (z < 7.5); no picture (z < 7.5).
- s3-1-4-fast-1121-1552 with s31-1-2-fast-778-984: pictures no picture (z < 7.5); no picture (z < 7.5).
- s20-1-1-slow-1120-1824 with s47-1-1-slow-1705-1823: pictures no picture (z < 7.5); `results/part-p/s0047_1_1_slow_fwd4.png` on `HEAD`. Not identified so far; HSC0857 has the same orbit plane but another distance and brightness as listed. Details in `STATUS-P.md`. **Handed to K for the known-object check and to F or G for ground images.** Positions in all sectors: only these two CCDs hold it.
- s1-1-2-slow-1612-1786 with s28-1-2-slow-2039-1543: pictures `results/part-b/s0001_1_2_slow_fwd4.png` on `survey-m`; `results/part-b/s0028_1_2_slow_fwd1.png` on `survey-m`.
- s10-1-1-slow-630-773 with s37-1-1-fast-1216-995: pictures no picture (z < 7.5); `results/part-b/s0037_1_1_fast_fwd3.png` on `survey-b`.
- s19-1-4-slow-72-1900 with s73-1-3-slow-1918-1537: pictures `results/part-gates/s0019_1_4_slow_fwd4.png` on `lead`; `results/part-epoch2/s0073_1_3_slow_fwd3.png` on `lead`. Peak 4 of the lead, confirmed from the ground.
- s18-1-3-slow-631-923 with s44-1-3-slow-525-1282: pictures no picture (z < 7.5); `results/part-wider/s0044_1_3_slow_fwd3.png` on `wider`.
- s2-1-1-slow-1870-1615 with s29-1-1-slow-1954-1554: pictures no picture (z < 7.5); `results/part-b/s0029_1_1_slow_fwd2.png` on `survey-b`.
- s23-1-2-slow-729-253 with s50-1-2-slow-1306-212: pictures `results/part-gates/s0023_1_2_slow_fwd2.png` on `lead`; no picture (z < 7.5). Peak 3 of the lead, confirmed from the ground.
- s2-1-1-slow-884-864 with s29-1-1-slow-984-528: pictures no picture (z < 7.5); `results/part-b/s0029_1_1_slow_fwd1.png` on `survey-b`.
- s10-1-1-slow-630-773 with s37-1-1-slow-1215-995: pictures no picture (z < 7.5); `results/part-b/s0037_1_1_slow_fwd1.png` on `survey-b`.
- s28-1-2-slow-2039-1543 with s69-1-1-slow-1930-1679: pictures `results/part-b/s0028_1_2_slow_fwd1.png` on `survey-m`; `results/part-epoch2/s0069_1_1_slow_fwd3.png` on `survey-j`.
- s5-1-2-fast-759-697 with s32-1-2-fast-815-1533: pictures no picture (z < 7.5); `results/part-d/s0032_1_2_fast_fwd3.png` on `survey-d`.
- s38-1-3-slow-1092-1090 with s65-1-3-slow-1371-1118: pictures no picture (z < 7.5); `results/part-epoch2/s0065_1_3_slow_fwd2.png` on `lead`.
- s8-1-2-fast-1052-70 with s35-1-3-fast-1513-1605: pictures `results/part-c/s0008_1_2_fast_fwd5.png` on `survey-e`; no picture (z < 7.5).
- s17-1-1-fast-811-131 with s46-1-4-fast-1460-1415: pictures no picture (z < 7.5); no picture (z < 7.5).
- s2-1-1-slow-583-792 with s29-1-1-slow-963-653: pictures `results/part-b/s0002_1_1_slow_fwd2.png` on `survey-b`; no picture (z < 7.5).
- s1-1-2-slow-1612-1786 with s69-1-1-slow-1930-1679: pictures `results/part-b/s0001_1_2_slow_fwd4.png` on `survey-m`; `results/part-epoch2/s0069_1_1_slow_fwd3.png` on `survey-j`.
- s2-1-4-fast-492-1932 with s46-1-4-fast-428-1755: pictures no picture (z < 7.5); no picture (z < 7.5).
- s17-1-3-fast-956-1607 with s43-1-2-slow-1753-329: pictures no picture (z < 7.5); `results/part-epoch2/s0043_1_2_slow_fwd1.png` on `lead`. **Confirmed from the ground** (lead's `STATUS.md`, 14:50 UTC): a 33.3, e 0.36, i 38.7 there, a 33.9, e 0.39, i 38.7 from the two TESS lines alone. The same object is in the fast and the slow list of both fields, so it appears up to four times here.
- s28-1-2-fast-2040-1543 with s69-1-1-slow-1930-1679: pictures no picture (z < 7.5); `results/part-epoch2/s0069_1_1_slow_fwd3.png` on `survey-j`.
- s9-1-1-fast-1657-1234 with s37-1-1-fast-714-1575: pictures no picture (z < 7.5); no picture (z < 7.5).
- s7-1-4-slow-784-1742 with s61-1-4-slow-1960-1877: pictures `results/part-c/s0007_1_4_slow_fwd2.png` on `survey-e`; no picture (z < 7.5).
- s29-1-1-slow-1028-1056 with s69-1-1-slow-1944-1396: pictures `results/part-b/s0029_1_1_slow_fwd4.png` on `survey-b`; no picture (z < 7.5).
- s7-1-3-slow-1811-807 with s34-1-4-slow-121-762: pictures no picture (z < 7.5); no picture (z < 7.5).
- s28-1-3-fast-1175-1544 with s59-1-2-fast-735-1140: pictures no picture (z < 7.5); no picture (z < 7.5).
- s9-1-1-fast-1259-1041 with s37-1-1-fast-725-873: pictures no picture (z < 7.5); no picture (z < 7.5).
- s7-1-4-slow-137-1866 with s61-1-4-slow-1369-1881: pictures no picture (z < 7.5); `results/part-epoch2/s0061_1_4_slow_fwd2.png` on `lead`.
- s32-1-1-fast-404-1080 with s73-1-4-fast-207-1921: pictures no picture (z < 7.5); no picture (z < 7.5).
- s9-1-4-fast-58-1806 with s36-1-1-fast-467-512: pictures no picture (z < 7.5); no picture (z < 7.5).
- s5-1-3-fast-1358-1925 with s48-1-2-fast-1696-671: pictures no picture (z < 7.5); no picture (z < 7.5).
- s5-1-4-slow-926-477 with s32-1-4-slow-1381-718: pictures no picture (z < 7.5); no picture (z < 7.5).
- s27-1-4-fast-121-1613 with s96-1-1-fast-1897-764: pictures no picture (z < 7.5); no picture (z < 7.5).
- s7-1-2-fast-601-1033 with s35-1-3-fast-1077-1312: pictures no picture (z < 7.5); no picture (z < 7.5).
- s9-1-4-fast-184-50 with s23-1-3-fast-1045-196: pictures no picture (z < 7.5); no picture (z < 7.5). Weak: both peaks are near z 6.5 to 7, T is high, and such pairs are where chance links are expected.
- s1-1-2-fast-672-1292 with s31-1-1-fast-830-1170: pictures no picture (z < 7.5); no picture (z < 7.5).
- s18-1-3-fast-642-1103 with s73-1-4-fast-594-1625: pictures no picture (z < 7.5); no picture (z < 7.5).
- s5-1-2-slow-1249-1495 with s32-1-2-slow-822-1719: pictures no picture (z < 7.5); no picture (z < 7.5).
- s10-1-4-fast-1616-1907 with s36-1-2-fast-1315-732: pictures no picture (z < 7.5); no picture (z < 7.5).
- s4-1-3-fast-1102-1168 with s59-1-2-fast-812-1236: pictures no picture (z < 7.5); no picture (z < 7.5).
- s21-1-4-fast-1375-340 with s65-1-3-fast-285-1713: pictures no picture (z < 7.5); no picture (z < 7.5).
- s4-1-3-fast-1708-1451 with s59-1-2-fast-812-1236: pictures no picture (z < 7.5); no picture (z < 7.5).
- s2-1-1-slow-703-1736 with s69-1-4-slow-379-1709: pictures no picture (z < 7.5); `results/part-epoch2/s0069_1_4_slow_fwd3.png` on `survey-m`.
- s1-1-3-fast-70-1682 with s31-1-1-fast-550-544: pictures no picture (z < 7.5); no picture (z < 7.5).

**How to read this table:** 114 links are listed; at this level the null lists give 48 to 83. So a large part of the table, above all its lower half and the rows with a high T or no dV, is chance. The rows at the top with small T are the ones to follow. Fields without injections (S43 1-2, S59 1-2, S73) have no brightness check. For fast tracks of 14 px/day and more the reversed lists are not a fair null: crossing main-belt asteroids lift forward peaks (`ALERT-FABLE.md`, session R, 14:21 UTC). There (b), made of the forward lists themselves, is the number to use.

Other links without a known object: 0 with c3 of 0.01 or more, at chance level (`results/part-linker/links.json`).

## Chance level of the whole desk
Links that pass T, by c3.

| Pairs | c3 <= 0.0001 / 0.001 / 0.01 / any |
|---|---|
| forward, no known object | 82.0 / 108.0 / 114.0 / 114.0 |
| (a) reversed lists, scaled to the forward pairs | 83.3 / 83.3 / 83.3 / 83.3 |
| (a2) the same at random places, mean of 4 | 58.5 / 58.5 / 58.5 / 58.5 |
| (b) forward lists at random places, mean of 4, without copies of real links | 21.2 / 36.0 / 48.5 / 48.8 |

Scale of (a): fast-fast 3.53, fast-slow 2.62, slow-slow 2.03. Reversed links before scaling: 24.

## Known objects, the test of the linker
200 of 202 pairs of the same known object pass; 2 fail version 2: s19-1-4-slow-386-1734 + s73-1-3-slow-1516-1436 (2010 WD81, T 18.1); s8-1-4-slow-187-67 + s35-1-4-slow-1113-120 ((543354) 2014 AN55, T 19.2). Links of a known object with something else: 25: s13-1-3-fast-954-1282 (2025 NP607) with s27-1-4-fast-76-1198 (no match), T 1.9; s3-1-3-slow-374-1776 (2026 XB1 = GCT0204) with s30-1-3-slow-48-1741 (no match), T 1.1; s1-1-4-slow-950-1504 (GCT0130 (SkyDex)) with s28-1-4-slow-950-1470 (GCT0130 V 22.3 off 1.8 px), T 2.8; s7-1-3-fast-1910-1125 (2026 EH139) with s34-1-3-fast-1343-1128 (no match), T 4.5; s7-1-3-fast-1910-1125 (2026 EH139) with s34-1-3-slow-1343-1128 (no match), T 4.3; s7-1-4-slow-336-1813 (TESS TNO-8 (Han 2026)) with s34-1-4-slow-1145-1994 (TESS TNO-8), T 1.5; s10-1-4-slow-1273-1886 (no match) with s37-1-4-slow-1600-1932 ((560552) 2015 GO50), T 1.1; s3-1-1-fast-829-1433 (GCT0088 V 21.5) with s30-1-3-fast-794-1341 (GCT0088 (SkyDex)), T 2.5; s33-1-3-fast-746-486 (2026 GW20) with s46-1-4-fast-1393-1305 (no match), T 3.2; s4-1-3-fast-1858-1462 (no match) with s61-1-4-fast-1114-1582 (2025 DL50), T 13.9; s7-1-4-slow-336-1813 (TESS TNO-8 (Han 2026)) with s61-1-4-slow-1369-1881 (no match), T 3.6; s7-1-4-slow-336-1813 (TESS TNO-8 (Han 2026)) with s61-1-4-slow-1960-1877 (no match), T 3.6; s34-1-4-slow-1145-1994 (TESS TNO-8) with s61-1-4-slow-1369-1881 (no match), T 1.5; s34-1-4-slow-1145-1994 (TESS TNO-8) with s61-1-4-slow-1960-1877 (no match), T 6.8; s28-1-1-slow-1947-1298 (TESS TNO-4) with s68-1-2-slow-665-1479 (no match), T 2.2; s28-1-1-slow-1947-1298 (TESS TNO-4) with s96-1-1-slow-218-1429 (no match), T 9.4; s5-1-4-slow-926-477 (no match) with s71-2-4-slow-1691-1436 ((543735) 2014 OS394), T 6.6; s2-1-1-slow-430-932 (MIT Candidate-5) with s96-1-1-slow-218-1429 (no match), T 14.9; s1-1-2-slow-81-1340 (TESS TNO-4) with s68-1-2-slow-665-1479 (no match), T 2.8; s1-1-2-slow-81-1340 (TESS TNO-4) with s96-1-1-slow-218-1429 (no match), T 12.0; s29-1-1-slow-1028-1056 (no match) with s69-1-1-slow-1720-1411 (MIT Candidate-5), T 12.0; s29-1-1-slow-539-989 (MIT Candidate-5) with s69-1-1-slow-1944-1396 (no match), T 14.7; s2-1-1-slow-430-932 (MIT Candidate-5) with s69-1-1-slow-1944-1396 (no match), T 10.2; s28-1-1-slow-1947-1298 (TESS TNO-4) with s95-1-2-slow-1748-1374 (no match), T 2.8; s1-1-2-slow-81-1340 (TESS TNO-4) with s95-1-2-slow-1748-1374 (no match), T 6.1.

Where only one side is named, the other is usually the same object, not listed by the owner of that field: worth a look by session K.

## Links of version 1 and what version 2 says
| Pair | Version 1 (13:09 UTC) | Version 2 |
|---|---|---|
| s19-1-4-slow-72-1900 + s73-1-3-slow-1918-1537 | possible link | passes, T 2.6 |
| s2-1-3-fast-772-1438 + s30-1-3-fast-1481-755 | possible link | fails, T 18.4 |
| s23-1-2-slow-729-253 + s50-1-2-slow-1306-212 | possible link | passes, T 2.4 |
| s3-1-3-fast-1315-1828 + s30-1-3-fast-1518-522 | fails on brightness | no link |
| s3-1-3-slow-374-1776 + s30-1-3-slow-48-1741 | best link, 0.017; known since (2026 XB1) | passes, T 1.1 |
| s9-1-4-fast-184-50 + s23-1-3-fast-1045-196 | possible link | passes, T 10.3 |

Sets of three sectors where every pair links: 9: s6-1-4-fast-960-1072, s33-1-3-fast-1412-169, s46-1-4-fast-721-976; s7-1-4-slow-784-1742, s34-1-4-slow-1667-1962, s61-1-4-slow-1960-1877; s1-1-2-slow-1612-1786, s28-1-2-slow-2039-1543, s69-1-1-slow-1930-1679; s28-1-1-slow-526-1089, s68-1-2-slow-630-923, s96-1-1-slow-651-733; s20-1-2-slow-683-334, s47-1-2-slow-989-846, s60-1-1-slow-1181-1404; s1-1-1-fast-1339-471, s28-1-2-fast-127-1046, s69-1-4-fast-1066-1675; s9-1-1-fast-313-693, s35-2-3-fast-1375-540, s62-2-4-fast-371-1676; s1-1-2-slow-1612-1786, s28-1-2-fast-2040-1543, s69-1-1-slow-1930-1679; s9-1-3-fast-1667-1818, s36-1-2-fast-887-735, s64-2-4-fast-1791-829.

## Not checked here
- Comets, and objects last observed before 2018, against N1 to N9 on the dates of their own observations. N6 and N7 were not compared in this way at all.
- A joint fit of MIT Candidate-5 with the ground positions of 2025 VS38.
- Rounds took 30 to 60 minutes in the afternoon, not 15. Fields finished after 18:18 UTC are not linked.
- Peaks below z 6.5, pairs of two peaks below z 7.0, and backward orbits nearer than about 13 au, which the search does not cover.
- Orbits with perihelion under 2 au.
- The widths of distance and brightness come from injections in one field (S19 1-2) and were widened to cover the known objects.
- No image was looked at by this desk. The pictures are those of the field owners.
- Of 350 open peaks at z >= 7.5 (no known object, not called residue by the owner), 77 are in a link listed above. For most of the others no suitable second sector has been searched yet.
