# STATUS (lead run, 24 Dec 2026)

Updated 13:35 UTC. **Survey (G5) running on five machines, follow-up (G6) in parallel.** About 25 survey fields done.

## Where things stand
| Object | State |
|---|---|
| Peak 3 (S23 1-2) | Confirmed from the ground: 11 DECam images, 8 nights, 2017 to 2024, independent review passed. 45.7 au orbit, 42 au away, V about 22.7. **The final positions are ready:** `results/followup/peak3_final.json` and `peak3_final.md`, 11 DECam images, two separate codes, tied to Gaia DR3, one orbit fits all (chi-square 12.8 for 16 degrees of freedom). The draft report still holds old numbers; its star-catalog code should be Gaia DR3. Pan-STARRS band magnitudes are in. The image of 2025-06-01 gives no decision by its rule: a source 0.3" from the prediction at S/N 4.7 (5 needed), image too shallow for a fail. It stays out |
| Peak 4 (S19 1-4) | Confirmed from the ground by stacked ZTF images; independent review passed (704 images, S/N 33; 104 images from after 2024, never fitted, S/N 11). On one orbit in three TESS sectors. 39.2 au orbit, 35 au away, V 22.6 to 22.9. No single night shows it, so there are no positions that could be reported yet |
| S17 1-3 slow (955, 1606) | Linked candidate: passes worker B's ZTF test |
| S6 1-3 slow (102, 665) | Already reported by others (SkyDex DP2-U001) and very probably MIT Candidate-6 (worker D). Not our find |
| **Peak 2 (S19 1-2), a Centaur orbit, found in the fast range** | Linked candidate in three TESS sectors: S19 z 9.1 and S73 z 9.0 blind, S59 z 8.3 at the predicted pixel (methods session, rule written first). Seen in ZTF stacks of December 2022 and December 2023 (p 0.006 each, the lowest the test can give), not in December 2019 (p 0.012). a 27.6, e 0.36, i 31.5, 20.6 au from the Sun in 2019. Still to do: one orbit must predict other ZTF seasons; recent-report lists |
| S2 1-3 fast, z 28.7: also a Centaur-type orbit | Signal in Sector 43 three years later on the same orbit (a 8.8, e 0.18, i 12.4, r 7.3 au), but the test was changed after a first try, so a clean third test in Sector 44 decides. Earlier ZTF test on other dates failed |
| Peak 1 (S19 1-1) | One sector only. ZTF shows nothing, which counts mildly against it |
| S11 1-4 fast (973, 1832), z 27 | Bright moving source, about V 20.8, possibly on a backward orbit near 16 au. No known object at its place so far; follow-up running |
| S3 1-3 slow (374, 1776) | Worker C: a match in Sector 30, linked candidate |
| S3 1-3 fast (315, 432) z 9.8; S2 1-3 slow (1623, 1512) z 8.0 | Not seen in ground images deep enough to show them: most likely false alarms |
| Others | See `results/CANDIDATES.csv` and the workers' `STATUS-<X>.md` |

None of these matches a known object in the lists named in each record, except where stated. That does not mean nobody has found them. **Nothing has been sent to anyone.**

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

## Peaks that match no known object (gate fields)
| | Where | Speed px/day | z | State |
|---|---|---|---|---|
| 1 | S19 1-1 (1840, 1507) | 17.2 | 11.2 | Peak. r 5.9 au if real. ZTF no detection. No good second sector |
| 2 | S19 1-2 (848, 803) | 6.9 | 9.1 | Peak. r about 20 au. S73 1-4 could show it, large region |
| 3 | S23 1-2 (729, 253) | 3.5 | 10.2 | **Seen from the ground.** A blind peak in S50 fits the same orbit. The orbit then predicted the places in DECam archive images, and the object is there: 11 images, 8 nights, 2017 to 2024, the last one predicted and found by an independent reviewer. a 45.69 au, e 0.16, i 27.9 deg, 42 au from the Sun, V about 22.7. No match in the lists checked. Record: `results/followup/peak3.md`. Review: `results/followup/peak3_review.md` |
| 4 | S19 1-4 (72, 1900) | 4.1 | 9.8 | **Linked candidate.** A blind peak in S73 (z 8.5) lies in the box written down before loading and fits one orbit: a 39.2, e 0.10, i 16.8, 35 au; chance about 0.03. The orbit's exact place in S59 shows S/N 5.7, below the blind limit (p < 0.002), so three sectors agree. Ground images are being searched |

"No match in the lists checked" does not mean nobody has found it. Nothing has been sent to anyone; reporting needs the owner's yes.

## This machine now
150 backward orbits as injections, then part A of `FIELDS.csv`, with pauses for second-epoch sectors.

## Hosts and machine (G0)
4 vCPU with AVX-512, 15 GB RAM, about 60 GB disk. TESS bucket 124 MB/s. One 30-minute CCD-sector: load 1.7 min, clean 2.5, search both ways 3.5, slow range 2. All hosts in the brief answer except astroarchive.noirlab.edu (resets connections). SkyBoT (ssp.imcce.fr, vo.imcce.fr) now refuses this machine with 403, so it is not used any more. MPChecker refuses requests from outside its form.

## ADVICE.md
All points marked "fix before READY" are in. Not taken: a prior on orbits (small gain, more freedom). Bright-mover masking and the Isolated Tracklet File were dropped after tests on `methods`. Backward orbits: wording corrected, extra injections to come.
