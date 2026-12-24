# STATUS (lead run, 24 Dec 2026)

Updated 19:09 UTC. **`REPORT.md` is pushed (final). The survey has ended on this machine.** Other sessions finish their last fields; numbers in the report are of 18:19 UTC.

## Where things stand
**Objects: `REPORT.md` (short) and `results/OBJECTS.md` (full list with sources, last edition 18:33 UTC).** 130 survey fields, 4 test fields and 23 second-look fields are pooled in `results/pooled.json`. 11 positions of A1 (peak 3) were sent to the Minor Planet Center by the owner on 24 December 2026; no answer yet. Nothing else was sent.

- **A14 (N1), a Centaur, is confirmed from the ground** on five single nights and was reviewed: `results/followup/n1.md`, `n1_review.md`.
- A24, a Centaur (eleven nights), and A19, on a backward orbit (five nights, four TESS sectors), were reviewed in the last hour and hold: `results/followup/a24_review.md`, `a19_review.md`.
- A9 (Sector 11): linked candidate. The 2026 sighting is disputed (5.1 here, 4.3 and "not found" on `fable-s11`): `results/followup/s11_third_sector.md`.

## For the owner to decide
- Old commits of most branches hold a local path with a first name (session `checks`, item C1). Files on `lead` are clean. Removing it from the history needs a rewrite of the history, which no session has done.
- Whether to report more objects, after an experienced person has looked.

## Next steps, if somebody goes on
1. S98 1-4 for the strong peaks of S32 1-3 (load worked, run broke off; 56 days of images, 31 minutes to load).
2. The faster code on `speed` (`TESS_FAST=1`, 7 to 8 minutes a field): one planted-object test on S19 1-2 is still missing. Not adopted here, because no fields were left to run.
3. The lower grid floor for the slow range (`methods` b01f9ab, first results on `refloor`): finds 42 of 46 planted objects just at the limit instead of 33. Not adopted here for the same reason.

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

## Known objects found blind in the survey (beyond 4.5 au, on the chip 20 days or more)
Fast range: 91 of 106 down to V 22, 21 of 63 at V 22 to 22.5. Slow range: 199 of 248 down to V 22, 97 of 304 at V 22 to 22.5. The bright misses are listed in `results/checks/known_recovery.json`; Ixion (V 19.4, S39 1-3) is one of them: it sits in a crowded Milky Way corner where the star subtraction removes slow objects (`results/checks/ixion.md`).

## Hosts and machine (G0)
4 vCPU with AVX-512, 15 GB RAM, about 60 GB disk. TESS bucket 124 MB/s. One 30-minute CCD-sector: load 1.7 min, clean 2.5, search both ways 3.5, slow range 2. All hosts in the brief answer except astroarchive.noirlab.edu (resets connections). SkyBoT (ssp.imcce.fr, vo.imcce.fr) now refuses this machine with 403, so it is not used any more. MPChecker refuses requests from outside its form.

## ADVICE.md
All points marked "fix before READY" are in. Not taken: a prior on orbits (small gain, more freedom). Bright-mover masking and the Isolated Tracklet File were dropped after tests on `methods`. Backward orbits: wording corrected, extra injections to come.
