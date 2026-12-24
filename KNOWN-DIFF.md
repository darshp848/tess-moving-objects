# Where the known-object desk differs from a worker

Newest first. Compared with the machine-readable files only (the `known` field and `_known.json`). A weak candidate is not a match. No verdict on what is real. Differences from prose in STATUS files are at the end, by hand.

- 2026-12-24 15:04 UTC | s0018_1_2 fast (170.5, 2029.1) z 9.62: desk MATCH 167P/CINEOS (0.6 px); worker's files: nothing (search.known field list only).
- 2026-12-24 14:31 UTC | s0034_1_3 slow (1343.2, 1127.5) z 7.56: desk has a weak candidate 2026 EH139 (NEAR: max 6.6 px over sector); worker's files: nothing (search.known field list only).
- 2026-12-24 14:30 UTC | s0034_1_3 fast (1343.0, 1127.7) z 8.54: desk has a weak candidate 2026 EH139 (NEAR: max 6.8 px over sector); worker's files: nothing (search.known field list only).
- 2026-12-24 14:30 UTC | s0034_1_3 slow (1602.1, 1601.4) z 12.69: desk says weak 2026 ES136 (4.3 px, NEAR: max 4.6 px over sector); worker's files name 2026 ES136 [search.known].
- 2026-12-24 14:07 UTC | s0039_1_4 fast (1292.0, 144.1) z 8.34: desk MATCH 2025 MT437 ( px); worker's files: nothing (tool D run).
- 2026-12-24 13:38 UTC | s0038_1_3 fast (-0.8, 1345.2) z 7.82: desk says weak 2010 EU65 (0.7 px, NEAR: max 4.7 px over sector); worker's files name 2010 EU65 [search.known], 2010 EU65 [tool-d NEAR].
- 2026-12-24 13:36 UTC | s0027_1_4 slow (819.6, 1979.6) z 12.45: desk MATCH TESS TNO-9 (Han 2026) ( px); worker's files: nothing (search.known field list only).
- 2026-12-24 13:36 UTC | s0020_1_1 slow (331.0, 364.0) z 12.28: desk MATCH P9c0002 (2.4 px); worker's files: nothing (search.known field list only).
- 2026-12-24 13:36 UTC | s0035_1_4 fast (483.2, 361.2) z 15.05: desk says weak P/2020 B4 (Sheppard) (2.5 px, NEAR: max 3.1 px over sector); worker's files name P/2020 B4 (Sheppard) [search.known], P/2020 B4 (Sheppard) [tool-d NEAR].
- 2026-12-24 13:12 UTC | s0059_1_4 slow (532.3, 1609.2) z 7.04: desk has a weak candidate TESS TNO-2 (same CCD and sector and similar distance; no position published); worker's files: nothing (search.known field list only).
- 2026-12-24 13:11 UTC | s0073_1_3 slow (1318.4, 1217.0) z 7.09: desk has a weak candidate TESS TNO-2 (same CCD and sector and similar distance; no position published); worker's files: nothing (search.known field list only).
- 2026-12-24 13:10 UTC | s0007_1_3 slow (1451.9, 1694.7) z 7.13: desk has a weak candidate 2026 EW178 (NEAR: max 13.2 px over sector); worker's files: nothing (search.known field list only).
- 2026-12-24 13:07 UTC | s0019_1_1 slow (844.5, 1227.9) z 7.57: desk has a weak candidate TESS TNO-5 (same CCD and sector and similar distance; no position published); worker's files: nothing (search.known field list only).
- 2026-12-24 13:07 UTC | s0020_1_4 fast (1768.9, 50.5) z 7.92: desk says weak C/2005 L3 (McNaught) (3.0 px, NEAR: max 3.0 px over sector); worker's files name C/2005 L3 (McNaught) [tool-d MATCH].
- 2026-12-24 13:06 UTC | s0011_1_3 fast (220.1, 582.0) z 8.14: desk MATCH 2025 MT437 ( px); worker's files: nothing (tool D run).
- 2026-12-24 13:06 UTC | s0013_1_3 slow (994.7, 1995.3) z 8.67: desk MATCH TESS TNO-9 (Han 2026) ( px); worker's files: 2025 NA550 [tool-d WEAK], GCT0436 [tool-d REPORTED].
- 2026-12-24 13:06 UTC | s0021_1_4 fast (62.0, 840.5) z 8.64: desk says weak C/2012 K8 (Lemmon) (3.6 px, NEAR: max 6.2 px over sector); worker's files name C/2012 K8 (Lemmon) [search.known], C/2012 K8 (Lemmon) [tool-d NEAR].
- 2026-12-24 13:05 UTC | s0018_1_4 fast (641.0, 1560.5) z 9.44: desk says weak C/2009 F4 (McNaught) (4.9 px, NEAR: max 4.9 px over sector); worker's files name C/2009 F4 (McNaught) [search.known], C/2009 F4 (McNaught) [tool-d NEAR].
- 2026-12-24 13:04 UTC | s0007_1_4 slow (335.8, 1813.4) z 11.34: desk MATCH TESS TNO-8 (Han 2026) ( px); worker's files: 2016 CG438 [tool-d WEAK], 2025 XA26 [tool-d WEAK], 2026 EN123 [tool-d WEAK], 2015 BL641 [tool-d WEAK].
- 2026-12-24 12:59 UTC | s0002_1_3 fast (1826.3, 156.5) z 11.63: desk says weak P/2012 B1 (PANSTARRS) (3.5 px, NEAR: max 4.6 px over sector); worker's files name P/2012 B1 (PANSTARRS) [search.known], P/2012 B1 (PANSTARRS) [tool-d NEAR].

## Differences and remarks against what workers wrote in prose (by hand, about 13:55 UTC)

- S20 1-1 slow (331.0, 364.0) z 12.3, worker N "not in the pipeline list": desk **match P9c0002**. Its published Sector 20 position is 1 arcsec from the peak (LITERATURE.md, a SkyDex report without designation). Tool D alone calls it weak (no anomaly published).
- S6 1-3 slow (101.5, 665.3): agrees with worker D, match DP2-U001.
- S13 1-3 fast (954, 1282): agrees with worker E, match 2025 NP607 (the `search.known` list has it in the wrong place).
- S3 1-3 slow (373.7, 1776.3), worker C "REAL AND ALREADY KNOWN: 2026 XB1 = GCT0204": the desk alone gets only weak GCT0204 (orbit without anomaly; 0.9 px). Worker C's identification rests on DECam images, which the desk did not check.
- S7 1-4 slow (336, 1813), worker E "probably TESS TNO-8" and later on its orbit in ZTF: the desk cannot test this (no position or full orbit of TNO-8 here). Its weak entry 2025 XA26 is a 64-day-arc orbit moved 3.5 deg; do not read it as an identification.
- S7 1-3 (1910, 1125) 2026 EH139 and (921, 1774) 2026 ES136, worker D "2026 EH139" / "probably 2026 ES136": desk says weak (NEAR, 13.8 and 8.6 px; JPL Horizons agrees for EH139). No moved track had a NEAR entry, so these are unlikely to be chance, but they are not within 3 px.
- S10 1-4 slow (1273, 1886), worker C "probably 2026 ER137": desk says weak (NEAR, 6.5 px).
- S17 1-3 slow (956, 1607), worker B asked for the list of recent reports: nothing within its own place. The only entry is a poor orbit (2026 WM7) 35 px off, which is chance level.
- S17 1-4 fast (1315, 548), worker B asked the same: no match and no weak entry.
