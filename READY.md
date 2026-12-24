# READY

Go-ahead for survey workers. Written 24 December 2026, 10:20 UTC. Gates G0 to G4 have passed (numbers in `PROTOCOL.md` and `results/part-gates/`).

- **Commit to run:** `0af6b87` (10:50 UTC; replaces `35ee0c5`; only the slow-range segment test changed, see the end of `PROTOCOL.md`; do not run finished fields again) on `lead` (merge it into your branch; do not change `search/`).
- **Set up (once):** `python3 -m venv /home/user/venv && /home/user/venv/bin/pip install numpy scipy astropy numba matplotlib requests pandas astropy-healpix jplephem` and gcc. The C code compiles itself on first use. It needs AVX-512, 15 GB RAM and 17 GB of free disk.
- **Command for one field**, from the repository root:

```
/home/user/venv/bin/python -m search.field SECTOR CAM CCD PART          # PART is your part letter in lower case, e.g. b or d
```

  Run it in the background with a log. It takes about 10 to 13 minutes. If it dies, give the same command again: finished steps are kept. It deletes its big files at the end. Results go to `results/part-PART/`.
- **Fields and order:** `FIELDS.csv`, column `part`, and the rule in `PROTOCOL.md`, "Field order" (it replaces the order in `tasks/worker.md` where they differ). Sectors 27 to 39 load in about 10 to 15 minutes each (65 GB).
- **Check before your first field:** `python -m search.field 19 1 2 check`. Expected: Bienor at about x 1724, y 1309, z 47 (119 before the local scaling), 2006 UX184 at x 1455, y 1371, z 9.9, and one unexplained peak at x 848, y 803, z 9.1. No reversed peak at 7.5 or more. Counts and depth should agree with `results/part-gates/s0019_1_2.json` (same code, same seeds).
- Each field runs the fast range (6 to 18 px/day) and then the slow range (1 to 6) from the same loaded cube, and writes one JSON for each.
- **Thresholds and cuts** are in `PROTOCOL.md`. Report every forward and reversed peak with z >= 7.5; the JSON holds those from 6.5 up. Pictures are made for the ones over 7.5.
- **If a peak looks good** (point-like, steady running S/N, no star residue): check known objects with worker D's tool, then worker E's independent stack, and list it in `STATUS-<X>.md` with sector, camera, CCD, x, y, vx, vy, delta, z. The lead decides what is followed up in a second sector.
- **Follow-up of good peaks: see `FOLLOWUP.md`** (assignments and recipe, 11:45 UTC).
- **Do not** call anything a discovery. One sector gives a peak.
- Known weak spots: objects on the CCD for less than half of the sector fail the cuts; a peak within a few px of a stronger track can be its side lobe; peaks beside saturated stars (see the picture "path on star image") are usually residue.
