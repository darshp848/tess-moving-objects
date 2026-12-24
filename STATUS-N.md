# STATUS, survey worker N (24 Dec 2026)

Updated 13:47 UTC. 2 fields finished. Running S37 1-2.

- Fields: part C of `FIELDS.csv`, from the middle of the fields nobody had claimed when I started, then one before, one after, and so on (`ORDER-N.csv`, fixed before the first field). A free field in `NEXT-FIELDS.md` (branch `linker`) goes first.
- Code: commit `0af6b87`, as `READY.md` names it, in a separate worktree. `search/` is not changed. Driver `tools/n/run_part.py`, tables `tools/n/status.py`.
- Nothing heavy runs beside a field: workers C and E lost fields to a full memory that way.
- Results go to `results/part-c/`. Known-object checks belong to session K, follow-up to F, G and the lead.
- **Check on Sector 19 camera 1 CCD 2 passed at 12:56 UTC:** the fast range equals `results/part-gates/s0019_1_2.json` in all counts, all 88 forward and 47 reversed peaks (difference 0.0) and the depth. Bienor z 47.4, 2006 UX184 z 9.9, unexplained peak at (848, 803) z 9.1, no reversed peak at 7.5.
- The slow range of the check equals the lead's file too (32 forward and 20 reversed peaks, same counts and depth).
- Speed of this machine on that field: load 163 s, clean 197 s, fast search 287 s, depth 111 s. That is slower than the lead's 212 s for the search.
- From 13:18 UTC on the driver reads the newest list in `NEXT-FIELDS.md` first. It leaves out sectors over 55 there, because the known-object list at the frozen commit ends at Sector 55 (and such a field takes about 45 minutes). Fields outside `FIELDS.csv` go to `results/part-epoch2/` so that they stay out of the pooled survey counts.
- Sky places, rates and directions of all forward peaks with z >= 7: `results/part-c/peaks_n.csv`.
- **For sessions K and G, 13:23 UTC: S20 1-1 slow (331.0, 364.0) z 12.3 and (534.1, 725.0) z 10.6.** Both are star-like, grow steadily in both orbits, and the field has no reversed peak above 7 in the slow range. Not in the pipeline's known-object list. One sector each: peaks. I do no follow-up on them.
- **For sessions P, F and the lead, 13:43 UTC: S34 1-4 slow shows a peak in both boxes that session P wrote for Sector 7 before this field was loaded** (`BOXES.csv`, 13:02 UTC; I started the field at 13:18). (1145.5, 1993.6) z 10.0 lies in the box of S7 1-4 slow (336, 1813) z 11.3. (1666.9, 1962.4) z 8.2 lies in the box of S7 1-4 slow (784, 1742) z 8.4. No other peak passes 7.5 in the slow list; the highest reversed peak is z 7.1. No peak of z 6.5 or more lies in the box of S7 1-4 slow (184, 1538) z 7.6, which holds all of its allowed orbits, nor in the one of S7 1-3 slow (1666, 1977), which holds 42%. The joint orbit fit has not been done here, so these are matches in place and speed, not yet links. One of the two S7 peaks may be TESS TNO-8 of Han et al. 2026 (note of worker E).
- The five numbers under `depth.sn` in the result files are the 10, 25, 50, 75 and 90% points of the injected S/N (`search/depth.py`, line 28), not speed bins. The first version of this page had that wrong, and `STATUS-B.md` still does. The table below now uses `by_rate`, the medians by speed.

## Fields
Counts after cuts at z >= 6.5 / 7 / 7.5. Depth is the median S/N of V = 20.5 injections in three speed bins (6 to 10, 10 to 14, 14 to 18 px/day; slow range 1 to 2.7, 2.7 to 4.3, 4.3 to 6). "V at 50%" scales the lead's full blind test on S22 1-4 to the field by that S/N, as `PROTOCOL.md` says; it is an estimate, not a blind test of this field. "Known" counts listed objects brighter than V 21.5 that are on the CCD for more than 14 days, and how many came out at z >= 7.5.

| Field | Range | Forward | Reversed | Depth | V at 50% | Known found | Minutes | Flag |
|---|---|---|---|---|---|---|---|---|
| S20 1-1 | fast | 55 / 6 / 0 | 51 / 4 / 0 | 37 40 44 | 22.3 22.3 22.4 | 0 of 0 | 13.8 |  |
| S20 1-1 | slow | 10 / 5 / 3 | 5 / 0 / 0 | 24 36 42 | 21.9 22.1 22.1 | 1 of 1 | 2.6 |  |
| S34 1-4 | fast | 17 / 5 / 1 | 17 / 0 / 0 | 31 36 39 | 22.1 22.2 22.2 | 0 of 0 | 15.6 |  |
| S34 1-4 | slow | 6 / 3 / 2 | 1 / 1 / 0 | 19 32 38 | 21.6 22.0 22.0 | 0 of 0 | 2.7 |  |

- Sum, fast, 2 fields, at 6.5 / 7 / 7.5 / 8: forward 72 / 11 / 1 / 0, reversed 68 / 4 / 0 / 0
- Sum, slow, 2 fields, at 6.5 / 7 / 7.5 / 8: forward 16 / 8 / 5 / 5, reversed 6 / 1 / 0 / 0

## Peaks at z >= 7.5
One sector each: these are peaks. "Known" is the pipeline's own list (`search/known.py`); the full check belongs to session K (`KNOWN.csv` on `known-desk`). V assumes V - T = 0.65.

| Field | Range | Direction | x, y | BTJD | vx, vy | delta au | z | V | shape | Known | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S20 1-1 | slow | fwd | 1536.9, 529.8 | 1855.70 | 4.20, 0.44 | 33.1 | 52.8 | 20.1 | 0.94 | (230965) 2004 XA192 V 19.7 |  |
| S20 1-1 | slow | fwd | 331.0, 364.0 | 1855.70 | 4.60, 0.20 | 30.7 | 12.3 | 22.1 | 0.88 | - | **Clean point source**, steady growth in both orbits, odd and even bins alike. RA 127.0036, Dec +47.4984, 89.8"/day toward 289 deg. Not in the pipeline list; JPL identification service timed out twice. For session K and G |
| S20 1-1 | slow | fwd | 534.1, 725.0 | 1855.70 | 3.81, 0.14 | 36.2 | 10.6 | 22.5 | 0.92 | - | **Clean point source**, grows in both orbits. RA 124.6108, Dec +45.9931, 76.1"/day toward 287 deg. No JPL object of like speed within 0.4 deg. For session K and G |
| S34 1-4 | fast | fwd | 667.0, 423.2 | 2241.41 | 14.40, 3.64 | 13.6 | 7.5 | 22.0 | 0.86 | - | Probable artefact: broad smear along the motion, uneven growth |
| S34 1-4 | slow | fwd | 1145.5, 1993.6 | 2241.44 | 3.56, 0.20 | 42.8 | 10.0 | 22.5 | 0.69 | - |  |
| S34 1-4 | slow | fwd | 1666.9, 1962.4 | 2241.44 | 3.42, 0.24 | 54.4 | 8.2 | 22.6 | 0.82 | - | **Inside the box written by session P at 13:02** for S7 1-4 slow (784, 1742) z 8.4, speed 3.43 against 3.1 to 3.4; chance expected 0.004. Star-like, grows in both orbits. RA 115.5119, Dec +4.1602 |
