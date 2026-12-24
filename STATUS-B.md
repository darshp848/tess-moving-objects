# STATUS, survey worker B (24 Dec 2026)

Updated 08:59 UTC. No go-ahead yet (`READY.md` not on `lead`). No new field searched.

- Side work: `tools/b/archives.py` finds ground exposures and cutouts in ZTF, Pan-STARRS1, DECam and SkyMapper. Tested on five known Centaurs, see `tools/b/README.md`.
- Host problems: astroarchive.noirlab.edu resets connections, IRSA metadata search and Data Lab TAP time out. Other open routes are used instead.
- `tools/b/peak_check.py` takes a TESS peak (sector, camera, CCD, pixel, speed) and stacks ZTF images of the same weeks. 2007 RG283 found this way at S/N 13. **For the lead:** the S19 1-1 peak at x 1840, y 1507 is not seen in ZTF, but the stack is just too shallow to rule it out (`results/part-b/gate_peak_ztf.md`).
- Next: finish the batch test, then wait for `READY.md`.
