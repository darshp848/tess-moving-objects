# STATUS, survey worker B (24 Dec 2026)

Updated 10:16 UTC. No go-ahead yet (`READY.md` not on `lead`). No new field searched.

- Side work: `tools/b/archives.py` finds ground exposures and cutouts in ZTF, Pan-STARRS1, DECam and SkyMapper. Tested on five known Centaurs, see `tools/b/README.md`.
- Host problems: astroarchive.noirlab.edu resets connections, IRSA metadata search and Data Lab TAP time out. Other open routes are used instead.
- `tools/b/peak_check.py` stacks ZTF images along a TESS peak, now with observatory positions, radial speeds and injections. **For the lead:** the S19 1-1 peak at x 1840, y 1507 is not seen in ZTF. Injected sources of r 21.2 are found 18 times in 24, of r 21.5 only 2 in 24, so ZTF does not decide for V 22 (`results/part-b/gate_peak_ztf.md`).
- Dry run of `lead` at 71595ea on the gate field S19 1-2 on this machine: 11.5 min, Bienor z 119, 2006 UX184 (V 22.0) z 9.9, three peaks forward and two reversed at 7.5.
- Next: wait for `READY.md`, then the known-object check, then part B with `tools/b/run_part.py`.
