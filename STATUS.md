# STATUS (lead run, 24 Dec 2026)

Updated 08:31 UTC. Gate: G1 to G3 under way on the gate fields. **No READY.md yet.**

## Progress
- Pipeline in `search/`: loader 1.6 to 2.2 min per CCD-sector, star subtraction 2.2 min, search forward and reversed about 7 min (6 to 18 px/day).
- G1 so far (blind, coordinates not used, first version): Bienor S19 1-2 at S/N 94, 2007 RG283 (V 20.5) S19 1-1 at S/N 31. The other gate objects are still to be run.
- Injections of V = 20.5 give S/N about 33 (crowded S19 1-2) and 33 (sparse S23 1-2) along the true track, so S/N 7 is near V 22.1 for a full track. This is not yet a blind recovery figure.
- Star subtraction, two methods compared by injection: splines only against splines plus principal components. S/N 23.2 against 29 to 33. Components chosen (32, with 1-day splines).
- Work in hand: full blind injections, forward against reversed counts, protocol.
- One peak in the gate field S19 1-1 (S/N 10.4, V about 22, 17.2 px/day) matches no known object so far. It is one sector only, so it is a peak and nothing more. It is being followed up.

## ADVICE.md: taken so far
| Point | Decision |
|---|---|
| Refine more peaks per tile | Taken: being set from the injection run |
| Year bug in the loader | Fixed |
| No bonus for Milky Way or northern fields | Taken: fields will be ordered by latitude and depth |
| Set thresholds on `z` only | Taken |
| Fields with known Centaurs early | Taken |
| Drop 1 to 6 px/day on survey fields | To be decided from its running time |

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
