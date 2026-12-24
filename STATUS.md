# STATUS (lead run, 24 Dec 2026)

Updated 12:00 UTC. **Gates G0 to G4 passed. `READY.md` is out. Survey (G5) starts.**

## Gate results (all blind: coordinates not used by the search)
| Gate | Result |
|---|---|
| G1 slow | Makemake z 106 (40 after local scaling); TESS TNO-5 (2026 XZ5) z 17.5, published 13.9; TESS TNO-2 (2010 WD81) z 17.8, published 10.3; also 2003 VS2 z 47, Chaos 16.1, 2018 RW137 8.5, 2026 XE3 (V 22.1) 9.9. Not found at 7.5: 2003 YO179 (V 21.7), 2003 UP292 (V 21.9), 2024 XX49 (V 22.3) |
| G1 fast | Bienor z 119 (47 after local scaling); 2006 UX184 (V 22.0) z 9.9 |
| G2 fast | 50% recovery at V 21.99 in crowded S19 1-2, V 22.15 in sparse S23 1-2 (400 injections each). By speed 21.9 to 22.25. To be repeated once with the last small code change |
| G3 | Reversed peaks at z >= 7.5: none in S19 1-2 (fast), S23 1-2, S19 1-1, S19 1-4 (slow) |
| G4 | Fable review and a second outside review. Points taken are listed in `PROTOCOL.md` |

"z" is the signal-to-noise ratio of the summed track.

## Completeness (z >= 7.5 after cuts, 400 injections each)
Correction, 11:50 UTC: the two fast-range rows used peak lists made just before the last change of the refinement (the run picked up existing files). They are being measured again on S22 1-4. The slow-range rows are not affected.
| Field | Range | 50% at V | Brightest objects found |
|---|---|---|---|
| S23 1-2, sparse | 6 to 18 px/day | 22.15 (22.1 / 22.3 / 22.2 by speed) | 96% |
| S19 1-2, crowded | 6 to 18 | 21.98 (21.9 / 22.1 / 22.1) | 99% |
| S23 1-2 | 1 to 6 | 21.84 with the old segment test, new test finds more bright ones | 92% with the new test |
| S19 1-2 | 1 to 6 | 21.67 (21.5 below 2.7 px/day, 21.9 above) | 89% |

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
4 vCPU with AVX-512, 15 GB RAM, about 60 GB disk. TESS bucket 124 MB/s. One 30-minute CCD-sector: load 1.7 min, clean 2.5, search both ways 3.5, slow range 2. All hosts in the brief answer except astroarchive.noirlab.edu (no answer).

## ADVICE.md
All points marked "fix before READY" are in. Not taken: a prior on orbits (small gain, more freedom). Bright-mover masking and the Isolated Tracklet File were dropped after tests on `methods`. Backward orbits: wording corrected, extra injections to come.
