# Known answers, item 1: do the matches of `identity-2` come out again?

25 December 2026, 00:15 to 00:55 UTC. Work of an AI program; no astronomer has checked it. Nothing was sent to anyone. Numbers: `known1.json`.

**All nine come out as expected.** One fault was found in the old programs on the way (below). It changes none of these answers.

| Ours | Theirs | Expected | Got | rms of their positions, alone / joint (arcsec) | Largest TESS miss (arcsec) | Shifted copies as good, of 1,000 (expected / got) |
|---|---|---|---|---|---|---|
| K1 | 2026 ES136 | SAME | SAME | 0.04 / 0.04 | 3.4 | 0 / 0 |
| K2 | 2026 EH139 | SAME | SAME | 0.11 / 0.11 | 10.0 | 0 / 0 |
| K3 | 2025 NA550 | NOT DECIDED | NOT DECIDED | 0.04 / 0.06 | 9.1 | 22 / 22 |
| K4 | 2026 ER137 | NOT DECIDED | NOT DECIDED | 0.04 / 0.05 | 10.9 | 22 / 22 |
| L10 | 2026 GV20 | SAME | SAME | 0.05 / 0.08 | 18.7 | 0 / 0 |
| L21 | 2026 DB72 | SAME | SAME | 0.10 / 0.11 | 15.9 | 0 / 0 |
| A12 | tracklet P10IKok | found, fits | found, fits | 0.10 / 0.12 | 13.2 | see below |
| A6 | tracklet C1M76NP | found, fits | found, fits | 0.06 / 0.07 | 11.7 | see below |
| A7 | tracklet C1M26YP | found, fits | found, fits | 0.08 / 0.09 | 10.0 | see below |
| A7 | tracklet LA10352 | found, fits | found, fits | 0.01 / 0.03 | 11.4 | see below |

2026 GV20 and 2026 DB72 were reported by Rubin; the tracklets belong to the teams that sent them in.

**Chance for the tracklets** (the search again with everything moved by 1 degree, 8 directions): A6 and A7 none. A12 has 0.62 passing tracklets per copy, as in the old run. So a fit alone says little for A12. What sets P10IKok apart is that it lies inside the TESS sector in time, 1.2 arcsec from the track. The chance neighbour P10BVsf passes again too, and again no orbit takes TESS and both tracklets.

## How it was done
- Lists: OrbitSift v6 (557 names, 11,014 positions), Giorgi S4 and S5 (2,201 names, 30,887 positions), Minor Planet Center orbits (5,395 objects), isolated tracklets (2,491,110; the old run had 2,491,267). Positions of designated objects were fetched from the Center's service today.
- The orbit clouds were built again with the old recipe from the TESS lines stored in `tracks.json`. The peak lists were not read again, so this does not test the track places.
- TESS's own path came fresh from JPL Horizons, only for the dates needed. Test against Horizons, places not in the fit: 0.0005 arcsec at most.
- The two known-object steps, screen and joint fit, ran on all 50 screened pairs of K1, K3, K4, L10 and L21 and on 2026 EH139 for K2.

## What differs
- 50 of the 51 fitted pairs have the same verdict as before. K3 against GCT0216: the old run said "not decided" (no convergence), this one "different" (converged; misses by 6,579 arcsec in both). No match either way.
- For the answers in the table all numbers agree to the digits shown.

## A fault in the old programs
`screen.py` and `leads.py` moved an orbit to the nearest whole day of the planet table along a straight line and left its velocity unchanged. Orbits with an epoch off that grid then drift away from their true path.

| Object | Error in December 2025 (arcsec) | Error in 2000 (arcsec) |
|---|---|---|
| A8 | 139 | 204 |
| A10 | 138 | 172 |
| A6 | 25 | 49 |
| A9 | 3 | 14 |
| A2 | 1 | 18 |
| A3, A4, A5, A7, A11, A13 | 0.1 or less | under 1 |

- The tracklet search has a limit of 30 arcsec, so **the old "no tracklet" for A8 and A10 was not a valid test at those dates.** A6 passed only just: 24.8 arcsec, and 0.2 after the repair.
- The repair is `togrid` in `core.py`. The tracklet search was run again for A2 to A11 with the ground orbits: A6 and A7 as above, nothing for the others, A8 and A10 included.
- The clouds start on the grid, so K1 to K4, L10, L21 and A12 were never touched. The object screen has a limit of 0.2 degree; the error is at most 0.06 degree at the dates tried. It was run again for A2, A6, A7, A8, A9, A10, L10 and L21, with the same pairs kept (none for the A objects).

## Not a blind test
- The ground orbit of A6 was itself fitted to C1M76NP, so finding it that way proves little. The search was therefore repeated from the TESS places alone: C1M76NP, C1M26YP and LA10352 come out again, and nothing else.
- These are the programs of `identity-2` with the same rules and the same track places. This shows that they run the same here, not that the rules are right.

## Not done
- K2's other 162 screened pairs, and the 150 pairs of A12, were not fitted (the old K2 run stored only 2026 EH139).
- The object screen was not run again for A3, A4, A5, A11 and A13, whose error is far below its limit.

## Programs
`core.py`, `screen.py`, `leads.py` (repaired), `joint.py` (2 processes), `itf.py` (less memory), `test_core.py`, `clouds_known.py` (clouds from the stored lines, with `link.py` and `ephem.py` of branch `linker`), `mkgeo.py` (TESS path), `epoch_shift.py` (size of the fault).
