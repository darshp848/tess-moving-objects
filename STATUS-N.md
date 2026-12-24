# STATUS, survey worker N (24 Dec 2026)

Updated 13:22 UTC. 1 fields finished. Running S34 1-4.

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

## Fields
Counts after cuts at z >= 6.5 / 7 / 7.5. Depth is the S/N of V = 20.5 injections in five speed bins, slow to fast. "Known" counts listed objects brighter than V 21.5 that are on the CCD for more than 14 days, and how many came out at z >= 7.5.

| Field | Range | Forward | Reversed | Depth | Known found | Minutes | Flag |
|---|---|---|---|---|---|---|---|
| S20 1-1 | fast | 55 / 6 / 0 | 51 / 4 / 0 | 35 37 40 43 45 | 0 of 0 | 13.8 |  |
| S20 1-1 | slow | 10 / 5 / 3 | 5 / 0 / 0 | 16 25 33 38 42 | 1 of 1 | 2.6 |  |

- Sum, fast, 1 fields, at 6.5 / 7 / 7.5 / 8: forward 55 / 6 / 0 / 0, reversed 51 / 4 / 0 / 0
- Sum, slow, 1 fields, at 6.5 / 7 / 7.5 / 8: forward 10 / 5 / 3 / 3, reversed 5 / 0 / 0 / 0

## Peaks at z >= 7.5
One sector each: these are peaks. "Known" is the pipeline's own list (`search/known.py`); the full check belongs to session K (`KNOWN.csv` on `known-desk`). V assumes V - T = 0.65.

| Field | Range | Direction | x, y | BTJD | vx, vy | delta au | z | V | shape | Known | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S20 1-1 | slow | fwd | 1536.9, 529.8 | 1855.70 | 4.20, 0.44 | 33.1 | 52.8 | 20.1 | 0.94 | (230965) 2004 XA192 V 19.7 |  |
| S20 1-1 | slow | fwd | 331.0, 364.0 | 1855.70 | 4.60, 0.20 | 30.7 | 12.3 | 22.1 | 0.88 | - | **Clean point source**, steady growth in both orbits, odd and even bins alike. RA 127.0036, Dec +47.4984, 89.8"/day toward 289 deg. Not in the pipeline list; JPL identification service timed out twice. For session K and G |
| S20 1-1 | slow | fwd | 534.1, 725.0 | 1855.70 | 3.81, 0.14 | 36.2 | 10.6 | 22.5 | 0.92 | - | **Clean point source**, grows in both orbits. RA 124.6108, Dec +45.9931, 76.1"/day toward 287 deg. No JPL object of like speed within 0.4 deg. For session K and G |
