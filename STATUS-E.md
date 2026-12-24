# STATUS, worker E (24 Dec 2026)

Updated 11:22 UTC. Running part C, last to first in each group, on commit 35ee0c5 (`search/` unchanged). Check field S19 1-2 equalled the lead's result.

## Notes
- 0013_1_3 and 0007_1_4 failed on the first try at 10:57 and 11:00: my own vetting ran beside them and the machine ran out of memory. Not a fault of the pipeline. Both are run again with the same command.
- Side work (tool E) and its tests: `results/tool-e/README.md`.


## Fields
Counts are forward/reversed at z 6.5, 7.0 and **7.5** after cuts. Depth is the median S/N of injections at V = 20.5. Known objects: on the CCD at mid-sector, V < 22 or found.

| Field | Fast counts | Known, fast | Depth | Slow counts | Known, slow | Depth |
|---|---|---|---|---|---|---|
| 0012_1_3 | 25/25, 3/3, **2/0** | 2003 HM57 V 20.4 z 19.3; 2010 EO65 V 21.3 not found | 14 | 3/6, 1/0, **1/0** | 2010 KZ39 V 20.7 z 7.6 | 8 |
| 0013_1_3 | not done | not done |
| 0007_1_4 | not done | not done |
| 0011_1_3 | 37/27, 7/5, **4/1** | 2010 EU65 V 21.4 z 13.1; 2014 CN23 V 21.7 z 9.6 | 28 | 3/5, 3/0, **2/0** | Goibniu V 19.9 z 43.9; 2004 EW95 V 20.9 z 22.1; 2025 MY349 V 21.8 not found; 2014 GF54 V 22.1 z 7.4 | 21 |

Totals at z >= 7.5, known objects included: fast 6 forward, 1 reversed; slow 3 forward, 0 reversed.

## Forward peaks at z >= 7.5 with no match in `search/known.py`
One sector each: these are peaks, nothing more. Tool D here runs without the list of recently reported objects (`supp.json`), so that check is still open. "E stack" is the S/N from my separate code and whether it passes the rule fixed at 10:13 UTC (calibrated on fast tracks only).

| Field | Range | x | y | BTJD | vx | vy | Delta au | z | Tool D | E stack |
|---|---|---|---|---|---|---|---|---|---|---|
| 0012_1_3 | fast | 1561.3 | 1530.1 | 1639.51 | 14.04 | 0.32 | 9.8 | 7.6 | nothing | not run |
| 0011_1_3 | fast | 220.1 | 582.0 | 1610.34 | 9.30 | -0.21 | 13.3 | 8.1 | nothing | not run |
| 0011_1_3 | fast | 1377.3 | 303.2 | 1610.34 | 14.44 | 0.94 | 10.5 | 7.8 | nothing | not run |
