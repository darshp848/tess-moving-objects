# STATUS (lead run, 24 Dec 2026)

Updated 07:55 UTC. Gate: G0 done in outline, building the pipeline.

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
Loader, star subtraction and CPU search in `search/`. Literature agent is running.
