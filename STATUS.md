# STATUS (lead run, 24 Dec 2026)

Updated 10:25 UTC. **Gates G0 to G4 passed. `READY.md` is out. Survey (G5) starts.**

## Gate results (all blind: coordinates not used by the search)
| Gate | Result |
|---|---|
| G1 slow | Makemake z 106 (40 after local scaling); TESS TNO-5 (2026 XZ5) z 17.5, published 13.9; TESS TNO-2 (2010 WD81) z 17.8, published 10.3; also 2003 VS2 z 47, Chaos 16.1, 2018 RW137 8.5, 2026 XE3 (V 22.1) 9.9. Not found at 7.5: 2003 YO179 (V 21.7), 2003 UP292 (V 21.9), 2024 XX49 (V 22.3) |
| G1 fast | Bienor z 119 (47 after local scaling); 2006 UX184 (V 22.0) z 9.9 |
| G2 fast | 50% recovery at V 21.99 in crowded S19 1-2, V 22.15 in sparse S23 1-2 (400 injections each). By speed 21.9 to 22.25. To be repeated once with the last small code change |
| G3 | Reversed peaks at z >= 7.5: none in S19 1-2 (fast), S23 1-2, S19 1-1, S19 1-4 (slow) |
| G4 | Fable review and a second outside review. Points taken are listed in `PROTOCOL.md` |

"z" is the signal-to-noise ratio of the summed track.

## Peaks that match no known object
One sector each. They are peaks, not discoveries.
| | Where | Speed px/day | z | Notes |
|---|---|---|---|---|
| 1 | S19 1-1 (1840, 1507) | 17.2 | about 11 | r 5.9 au if real; ZTF no detection (would show it in 62% of tests); no good second sector |
| 2 | S19 1-2 (848, 803) | 6.9 | 9.1 | r about 20 au; S73 1-4 and S59 1-1 could show it |
| 3 | S23 1-2 (729, 253) | 3.5 | 10.2 | about 40 au; follow-up started |
| 4 | S19 1-4 (72, 1900) | 4.1 | 9.8 | follow-up to come |

## This machine now
Remaining gate runs (S19 1-1 and 1-4 fast, injections for the slow range), then second-epoch sectors for peaks 2 to 4, then part A.

## Hosts and machine (G0)
4 vCPU with AVX-512, 15 GB RAM, about 60 GB disk. TESS bucket 124 MB/s. One 30-minute CCD-sector: load 1.7 min, clean 2.5, search both ways 3.5, slow range 2. All hosts in the brief answer except astroarchive.noirlab.edu (no answer).

## ADVICE.md
All points marked "fix before READY" are in. Not taken: a prior on orbits (small gain, more freedom). Bright-mover masking and the Isolated Tracklet File were dropped after tests on `methods`. Backward orbits: wording corrected, extra injections to come.
