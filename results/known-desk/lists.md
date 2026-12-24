## Lists searched (code L1 in the `lists` column), with their dates, all fetched 24 December 2026

`KNOWN.csv` holds the forward peaks with z >= 7 that passed the workers' cuts. `KNOWN-CUT.csv` holds those the cuts rejected (mostly star and asteroid residue), with shortened notes.

| List | Date or version | What is compared |
|---|---|---|
| MPC orbits, MPCORB with DAILY.DAT and Distant.txt | 23 December 2026, 1,603,515 orbits | place seen from TESS over the sector |
| JPL comets | SBDB query 24 December; 3,574 with an epoch within 60 years of 2021 | same |
| Recently reported orbits (3,152; many without designation) | SkyDex commit a7feb88 (24 Dec 12:38 UTC, includes the GCT list), Giorgi Zenodo 25157200, DTN0001, DTN0002, P9c0002, 24 objects only JPL lists | same; 719 have no anomaly, so only the orbit's path |
| Published positions | P9c0002, DTN0001, DTN0002 (`tools/k/positions.csv`) | place at that time |
| MPC isolated tracklets | July 2018 to October 2021, 500,830 tracklets, file of 24 December | tracklets on the track, in the note column |
| Han et al. 2026 (arXiv 2611.18452) | Tables 1 to 3 | CCD, sector and distance; a, e, i, q for our orbits (`tools/k/reverse.py`) |
| JPL Horizons | 24 December | second look at every NEAR candidate |
| JPL sb_ident | 24 December | outside check of unmatched peaks with z >= 8 that passed the cuts |
| Reverse test | MPCORB one-opposition objects, 4,949 with a > 5.5 au | our ground orbits run to each object's last-observation day. Control: our S3 1-3 orbit lands 0.6 arcsec from 2026 XB1 |
| Identified by other sessions | `tools/k/identified.csv` | their ground orbits; marked "identified by another session", not re-tested here |

**Short-arc joint fit** (`tools/k/shortarc.py`, built 17:35 UTC): one orbit through five places of the TESS track and two places of a one-opposition catalog object where it was observed. Known answers: 2025 MT437 in S11 and S39 (chi2 0.1, 1.0) and 2026 GW20 in S33 (0.7), next candidate 81 or more. On moved tracks a fit with chi2 < 2 and an arc of 5 days or more still happens a few percent of the time, so a hit alone is "weak".

Coverage at 19:01 UTC: 1321 of 1424 unmatched peaks that passed the cuts were fitted; 103 were not reached (highest z among them 16.6). Peaks rejected by the cuts were not fitted.

**Reports added after the first fetch:** SkyDex commit 3d0ff33 (24 Dec 17:24 UTC). Its 7 new orbits were compared with all 1,387 unmatched peaks of that moment: no hit (`results/known-desk/newreports.json`).

## How to read "how sure"

- **match**: within 3 px over the sector at the object's own place, or a published position within 3 px, or another session's orbit (said so in `basis`).
- **weak**: everything less. The `chance` column says how often a track moved 300 and 200 px got an entry like it. A weak entry from a poor or reported orbit is common by chance and is not an identification.
- **none**: nothing in the lists above. It does not mean nobody has found it.

## Tool tests before use
76 known objects from JPL positions: all with good orbits MATCH, Bienor MATCH; one poor-orbit TNO only NEAR and a few poor orbits only WEAK. TESS TNO-5 = 2026 XZ5 within 1.2 px; P9c0002, DTN0001, DTN0002 found.

## Not checked
- **Short-arc objects.** Their catalog orbits can be degrees wrong in the TESS year (2025 MT437: 2.3 deg). The short-arc joint fit (below) covers only the peaks it reached, only one-opposition objects with a > 5.5 au, and is weak for arcs under 5 days. "none" is weaker for this reason.
- **Cut peaks** (`KNOWN-CUT.csv`): those checked late were tested for MATCH and NEAR only (note says so); those marked "not checked" were not reached.
- Objects with no published orbit; embargoed lists (two by Ajmera); MPEC texts; lists published after 12:38 UTC on 24 December unless a later line says so.
- Han et al. print no node, perihelion direction or positions, so their 19 objects cannot be tested against a one-sector track.
- SkyBoT: not used. The service did not answer this machine (one try); the lead reports that it refused theirs.
- Comets are moved without non-gravitational forces except for the Horizons check of NEAR cases.
- Reversed peaks were not put in the table. Differences from workers' prose are by hand and not complete.
- No verdict on what is real. Nothing was sent to anyone.

**"Same CCD and sector" labels for Han et al. objects** (`basis` starts so): the distance from the TESS track is within 25% and the tilt estimated from the track within 5 deg. A slow peak on an unrelated CCD passes this 16 to 21% of the time (559 peaks, measured 16:58 UTC). Treat it as a lead, not an identification. The stronger cases are TNO-1 (S7 1-1, z 16.7), TNO-4 (S1 1-2, z 16.0; S28 1-1, z 12.4), because the peaks are strong and the tilt agrees to 1 deg.

**Which result files are read:** `results/part-*/` of `lead`, `linker`, `methods`, `fable-followup`, `fable-followup-2` and `survey-b/c/d/e/h/j/m/n`. Other branches (`speed`, `wider`, `three-sector`, `identity-2`, `chip-gap`, `asteroid-control`, `fable-review`, `fable-s11`, `archive-hunt`) held no field that is missing from those when checked at 17:20 UTC; peaks that only their other code finds are not in the table.
