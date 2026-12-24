# STATUS (lead run, 24 Dec 2026)

Updated 14:50 UTC. **Survey (G5) running on five machines, follow-up (G6) in parallel.** About 25 survey fields done.

## Where things stand
**The full list with sources is `results/OBJECTS.md` (as of 14:36 UTC): 13 objects followed beyond one sector (6 confirmed from the ground, 6 linked candidates, 1 weaker link), 18 blind finds already reported by others, 27 open one-sector peaks with z >= 8, 34 rejected.** "No match" below means: not in the lists named in each record. It does not mean nobody has found it. **Nothing has been sent to anyone.**

| Object | State |
|---|---|
| Peak 3, S23 1-2 (729, 253) | Confirmed: 11 DECam images, 8 nights, 2017 to 2024 (more nights in other archives, session A). a 45.69, e 0.164, i 27.9. Reviewed twice. Final positions ready |
| S17 1-3 (956, 1607) | Confirmed: single DECam nights and others, S43 on the same orbit. a 33.3, e 0.36, i 38.7, q 21.2: beyond Neptune by semi-major axis, now at 23.5 au |
| Peak 4, S19 1-4 (72, 1900) | Confirmed by stacked ZTF images only. a 39.2, e 0.10, i 16.8. Reviewed twice |
| S7 1-3 (1666, 1977) | Confirmed: a 41.6, e 0.13, i 18.5 |
| S7 1-4 (784, 1742) | Confirmed: a 47.6, e 0.06, i 30.9 |
| S6 1-4 (960, 1072), a Centaur | Confirmed: a 20.3, e 0.35, i 19.0, q 13.2. Others have measured it too (unlinked tracklets at the MPC) |
| Peak 2, S19 1-2 (848, 803), a Centaur | Linked candidate: three TESS sectors, ZTF sums in two years, no single night. a 27.6, e 0.36, i 31.5, q 17.7. Unlinked tracklets by others exist |
| S2 1-3 (1545, 1356), z 28.7, a Centaur-type orbit | Linked candidate: S2 blind, S43, then a clean test in S44 passed (S/N 12.5), ZTF 2021 passed. Failed: CFHT August 2019 (no point source to r about 24.5), ZTF 2018 outside September, ZTF 2019. The light seems spread out. a 8.8, e 0.18, i 12.4 |
| S11 1-4 (973, 1832), z 27 | Linked candidate: S11 and S37 (z 23.4). Backward orbit, i 151, q 16.7 au, e near 1; spread-out source moving as predicted on one DECam night (23 May 2018; three frames opened after the rule was pushed: S/N 13.7, 0 of 2,000 shifted copies as high). July 2018: too shallow, no decision. August 2016: unexplained miss. A second night is needed. Independent review running |
| S17 1-4 (1315, 548), S18 1-3 (867, 1973), S1 1-3 (677, 1697), S20 1-1 (1120, 1824) | Weaker, see the list |
| Peak 1, S19 1-1 (1840, 1507), z 11.2 | One sector only. ZTF does not decide |

The two earlier TESS candidates named in the brief: Candidate-6 found blind in S6 1-3; it is the object SkyDex calls DP2-U001.

## Gate results (all blind: coordinates not used by the search)
| Gate | Result |
|---|---|
| G1 slow | Makemake z 106 (40 after local scaling); TESS TNO-5 (2026 XZ5) z 17.5, published 13.9; TESS TNO-2 (2010 WD81) z 17.8, published 10.3; also 2003 VS2 z 47, Chaos 16.1, 2018 RW137 8.5, 2026 XE3 (V 22.1) 9.9. Not found at 7.5: 2003 YO179 (V 21.7), 2003 UP292 (V 21.9), 2024 XX49 (V 22.3) |
| G1 fast | Bienor z 119 (47 after local scaling); 2006 UX184 (V 22.0) z 9.9 |
| G2 fast | 50% recovery at V 21.99 in crowded S19 1-2, V 22.15 in sparse S23 1-2 (400 injections each). By speed 21.9 to 22.25. To be repeated once with the last small code change |
| G3 | Reversed peaks at z >= 7.5: none in S19 1-2 (fast), S23 1-2, S19 1-1, S19 1-4 (slow) |
| G4 | Fable review and a second outside review. Points taken are listed in `PROTOCOL.md` |

"z" is the signal-to-noise ratio of the summed track.

## Completeness, final code (S22 1-4; z >= 7.5 after cuts and duplicate removal)
| Range | Injected | 50% at V | Brightest found |
|---|---|---|---|
| 6 to 18 px/day | 400 | 22.03 (22.0 / 22.1 / 22.1 by speed) | 97% |
| 1 to 6 px/day | 400 | 21.59 (21.4 below 2.7 px/day, 21.8 above) | 93% |
| 6 to 18, backward orbits 12 to 21 au from TESS | 200 | deeper than 22.0 (88% found at 21.75 to 22) | 97% |

V assumes V - T = 0.65. For red objects (V - T about 1.2) the limits are about 0.5 mag fainter in V. Earlier gate runs: 22.15 (sparse S23 1-2) and 21.98 (crowded S19 1-2), made with peak lists from just before the last change of the refinement.

## This machine now
Second-epoch sectors from the linker's `NEXT-FIELDS.md`, claims in `CLAIMS-LEAD.csv`.

## Hosts and machine (G0)
4 vCPU with AVX-512, 15 GB RAM, about 60 GB disk. TESS bucket 124 MB/s. One 30-minute CCD-sector: load 1.7 min, clean 2.5, search both ways 3.5, slow range 2. All hosts in the brief answer except astroarchive.noirlab.edu (resets connections). SkyBoT (ssp.imcce.fr, vo.imcce.fr) now refuses this machine with 403, so it is not used any more. MPChecker refuses requests from outside its form.

## ADVICE.md
All points marked "fix before READY" are in. Not taken: a prior on orbits (small gain, more freedom). Bright-mover masking and the Isolated Tracklet File were dropped after tests on `methods`. Backward orbits: wording corrected, extra injections to come.
