# STATUS (lead run, 24 Dec 2026)

Updated 09:25 UTC. Gate: G4 review done, all gate fields are being run again with the corrected code. **No READY.md yet; expected about 10:15 UTC.**

## Progress
- G4: a Fable reviewer checked the code. The two-level sum equals a direct sum, the PRF orientation is right, the speed grid has no holes. Its must-fix points are in (`PROTOCOL.md`, "Changes from version 1").
- Sky positions fixed (SIP reference pixel, found by workers C and E). Known-object lists and asteroid masks were right already, because `known.py` handles this correctly. Sky positions derived from pixels were wrong, so the ZTF check of the S19 1-1 peak is being repeated.
- Blind finds in S19 1-2 with version 2 code, coordinates not used: Bienor z 119, and **2006 UX184 (V 22.0, 6.9 px/day) z 9.9**. Reversed: highest 7.6.
- Two peaks match no known object: S19 1-1 (x 1840, y 1507, 17.2 px/day, z about 11) and S19 1-2 (x 848, y 803, 6.9 px/day, z about 9). Each is seen in one sector only. They are peaks, not discoveries.
- A few bins around orbit gaps and scattered light had wide tails and are now dropped.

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
