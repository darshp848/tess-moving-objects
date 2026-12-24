# STATUS, survey worker N (24 Dec 2026)

Updated 12:59 UTC. 0 fields finished. Running.

- Fields: part C of `FIELDS.csv`, from the middle of the fields nobody had claimed when I started, then one before, one after, and so on (`ORDER-N.csv`, fixed before the first field). A free field in `NEXT-FIELDS.md` (branch `linker`) goes first.
- Code: commit `0af6b87`, as `READY.md` names it, in a separate worktree. `search/` is not changed. Driver `tools/n/run_part.py`, tables `tools/n/status.py`.
- Nothing heavy runs beside a field: workers C and E lost fields to a full memory that way.
- Results go to `results/part-c/`. Known-object checks belong to session K, follow-up to F, G and the lead.
- **Check on Sector 19 camera 1 CCD 2 passed at 12:56 UTC:** the fast range equals `results/part-gates/s0019_1_2.json` in all counts, all 88 forward and 47 reversed peaks (difference 0.0) and the depth. Bienor z 47.4, 2006 UX184 z 9.9, unexplained peak at (848, 803) z 9.1, no reversed peak at 7.5.
- The slow range of the check equals the lead's file too (32 forward and 20 reversed peaks, same counts and depth).
- Speed of this machine on that field: load 163 s, clean 197 s, fast search 287 s, depth 111 s. That is slower than the lead's 212 s for the search.

## Fields
Counts after cuts at z >= 6.5 / 7 / 7.5. Depth is the S/N of V = 20.5 injections in five speed bins, slow to fast. "Known" counts listed objects brighter than V 21.5 that are on the CCD for more than 14 days, and how many came out at z >= 7.5.

| Field | Range | Forward | Reversed | Depth | Known found | Minutes | Flag |
|---|---|---|---|---|---|---|---|


## Peaks at z >= 7.5
One sector each: these are peaks. "Known" is the pipeline's own list (`search/known.py`); the full check belongs to session K (`KNOWN.csv` on `known-desk`). V assumes V - T = 0.65.

| Field | Range | Direction | x, y | BTJD | vx, vy | delta au | z | V | shape | Known | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
