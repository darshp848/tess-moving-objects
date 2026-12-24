# STATUS (lead run, 24 Dec 2026)

Updated 09:45 UTC. Gate: G4 review done, all gate fields are being run again with the corrected code. **No READY.md yet; expected about 10:30 UTC.**

## Progress
- G4: a Fable reviewer checked the code. The two-level sum equals a direct sum, the PRF orientation is right, the speed grid has no holes. Its must-fix points are in (`PROTOCOL.md`, "Changes from version 1").
- Sky positions fixed (SIP reference pixel, found by workers C and E). Known-object lists and asteroid masks were right already, because `known.py` handles this correctly. Sky positions derived from pixels were wrong, so the ZTF check of the S19 1-1 peak is being repeated.
- Blind finds in S19 1-2 with version 2 code, coordinates not used: Bienor z 119, and **2006 UX184 (V 22.0, 6.9 px/day) z 9.9**. Reversed: highest 7.6.
- Two peaks match no known object (own check, worker D, JPL, MPC tracklets). Each is seen in one sector only. They are peaks, not discoveries.

| | Peak 1, S19 1-1 (1840, 1507) | Peak 2, S19 1-2 (848, 803) |
|---|---|---|
| Speed, z | 17.2 px/day, about 11 | 6.9 px/day, about 9 |
| r from the Sun | 5.9 au (5.7 to 6.1) | 19.6 au (18.2 to 22.4) |
| a, e, i | 12.1 au, 0.52, 18.0 deg | not measured, i 27 to 40 deg |
| TESS parallax amplitude, 1 expected | 1.04 +- 0.07 | 0.96 +- 0.27 |
| Crosstalk, row repeats | nothing found | partly checked |
| ZTF stack, rule p < 0.01 | p 0.70 and 0.51, no detection. ZTF would show r 21.9 in 62% of tests | p 0.05 and 0.03, no detection. Too faint for ZTF to exclude |
| Next | no good second sector (S48: expected S/N 4.5) | S73 1-4 and S59 1-1 can show it |
- 09:38: a filter for bad time bins was too strict and made about 75 false peaks in two blocks of S19 1-2, equal numbers forward and reversed. Corrected; the gate runs started again. **READY.md about 10:30 UTC.**
- The methods session made the search twice as fast with the same result. Merged and proved again against a direct sum.

## ADVICE.md: taken so far
| Point | Decision |
|---|---|
| Refine more peaks per tile | Taken: being set from the injection run |
| Year bug in the loader | Fixed |
| No bonus for Milky Way or northern fields | Taken: fields will be ordered by latitude and depth |
| Set thresholds on `z` only | Taken |
| Fields with known Centaurs early | Taken |
| Slow range on survey fields | Taken after the correction: runs after the fast range from the same cube, with its own counts |
| `z` normalised by speed (review) | Taken |
| Two-years-later sectors before latitude 24 deg fields | Under consideration: a second epoch is needed for any link |

## G0 machine and network
- 4 vCPU (Xeon 2.3 GHz, AVX-512), 15 GB RAM, about 60 GB disk free by `df` (30 GB assumed), no GPU.
- TESS bucket (first 18 MB of each `ffic` file): 124 MB/s with 4 connections, 129 MB/s with 8. One 30-minute CCD-sector (about 1200 frames, 21 GB) should take about 3 minutes.
- Disk plan: frames are averaged into 1 h bins as they arrive. No raw frame is written. One binned cube is about 5 GB and is deleted after its field is finished.

| Host | HTTP |
|---|---|
| stpubdata.s3.amazonaws.com | 200 |
| mast.stsci.edu, archive.stsci.edu, ps1images.stsci.edu | reachable |
| ssd.jpl.nasa.gov, ssd-api.jpl.nasa.gov, naif.jpl.nasa.gov | 200 |
| minorplanetcenter.net | 200 |
| ssp.imcce.fr, vizier.cds.unistra.fr, gea.esac.esa.int | reachable |
| irsa.ipac.caltech.edu | reachable |
| datalab.noirlab.edu | 200 |
| astroarchive.noirlab.edu | no answer on the first try, to be tested again |
| zenodo.org | 200, but slow (16 s) |
| arxiv.org, skymapper.anu.edu.au, CADC, ftp.lowell.edu | 200 |

The open status shows the front page answers. Each service is tested again when it is first used.

## Next step
Finish G1 to G3 on S19 1-1, 1-2, 1-4 and S23 1-2, commit `PROTOCOL.md`, then the Fable review (G4).
