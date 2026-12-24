# Reports and circulars: A6, A7, A8, A9, A10, A12 (searched 24 Dec 2026)

## Result: no match for any of the six

| Object | Result | Comets (nearest; all excluded) | Nearest asteroid / Centaur / scattered object (a > 5.5 au; all excluded) |
|---|---|---|---|
| A6 (i 18.956, node 122.28) | not found. Tracklet C1M76NP is in the MPC Isolated Tracklet File, no designation | none within 1 deg i, 3 deg node | 2016 SR105: i 18.72, node 122.40, a 47.1, e 0.586, q 19.5, arc 2013-2018. i off 0.23 deg (limit 0.1 to 0.5) and it never comes nearer than 19.5 au; A6 was at 13.9 |
| A7 (31.512, 300.15) | not found. LA10352 and C1M26YP in the ITF, no designation | none | 2016 EQ398: i 30.77, node 300.66, q 22.9 (i off 0.75) |
| A8 (12.445, 56.645) | not found | 247P (q 1.48, i 13.66, node 53.99), 355P, C/2017 S2 (q 3.6) | By angle: 2006 HC123 (i 12.62, node 57.22, q 31), 2017 GY8 (i 13.62, q 8.4). Closest inside a 5.5 au: (635563) 2013 UT33, i 12.34, node 56.94, a 5.28, e 0.11, long arc; a and distance do not fit A8 (8.8 au, seen at 7.3) |
| A9 (151.4, 70.33) | not found | C/1978 G2: q 6.28, i 153.18, node 72.21, peri 229.5. Only comet with q 14-20: C/2025 D1, i 84.5 | A/2025 O4: i 144.25, node 68.65 (i off 7) |
| A10 (7.472, 288.68) | not found | 447P (i 7.41, node 302.8), 510P (i 8.21, node 280.7) | **2026 EF132: i 7.462, node 288.63, a 43.9** (A10: a 42.86), but e 0.14, peri 314. Excluded, see below |
| A12 (about 29, 118) | not found | 353P/McNaught: q 2.21, i 28.41, node 121.46 | 2015 VQ207 (i 28.5, node 117.6, q 31), 2014 SY403 (q 36). No object near these angles has q near 7 |

### 2026 EF132 and A10 (a coincidence worth a second look)
- Source: MPC Distant.txt and https://data.minorplanetcenter.net/api/get-obs (43-day arc, 26 positions, Rubin X05, 12 Mar to 24 Apr 2026, mag about 23.7; MPEC ref 2026-T09).
- i differs by 0.010 deg, node by 0.045 deg, a by 2 percent. e (0.14 vs 0.882) and peri (314 vs 118) differ completely.
- Two-body test (approximate Earth position, both possible perihelion times from r = 5.123 au): on 12 Mar 2026 the A10 orbit is 25 to 29 deg from where 2026 EF132 was observed, at 14 to 15 au, while EF132's orbit puts it at about 39 au. So EF132 is not A10 as A10 is fitted now.
- Unknown: whether any step of the A10 fit used EF132-like starting values. The owner of the fit can check.

## Who runs the programs (names only)
- V00: the Bok NEO Survey (Spacewatch and Catalina Sky Survey, with the University of Minnesota; 90Prime camera). Sources: https://spacewatch.lpl.arizona.edu/sites/default/files/McMillan_et_al-2026-The_Journal_of_the_Astronautical_Sciences.pdf and web-search summary of the EPSC-DPS 2025 abstract. That C1M76NP and C1M26YP belong to this survey is my inference from the station and camera. Spacewatch also has bright-time follow-up at Bok under other codes (695).
- G37 (LA10352, 21 Dec 2025): program not identified.
- I found no distant-object list published by either program. The MPC's Centaur/SDO list credits 17 objects to V00 and 4 to G37 as discovery station; none matches.

## Places: opened
- JPL SBDB: all 4099 comets; asteroid classes CEN, TNO, PAA, HYA, AST (10639 rows)
- MPC files: CometEls.txt (latest ref MPEC 2026-YB1), Distant.txt (10383), Unusual.txt (43562), DAILY.DAT (31128)
- MPC list of Centaurs and scattered-disk objects (2253 parsed): https://www.minorplanetcenter.net/iau/lists/Centaurs.html
- MPC WAMO and get-obs APIs
- CBET titles 5748-5797: http://www.cbat.eps.harvard.edu/cbet/RecentCBETs.html (nothing distant matching)
- COBS home page only (no perihelion data; its comet database was not queried)
- BAA comets 2019 and 2026: https://people.ast.cam.ac.uk/~jds/coms19.htm , coms26.htm
- mpecwatch G37 station page (first 100,000 characters): https://sbnmpc.astro.umd.edu/mpecwatch/byStation/station_G37.html
- alphaXiv search 2024-2026 (C/2024 L1 paper 2611.19581, LiDO 2610.19865, high-inclination reservoirs 2511.03021: abstracts in the search list only; none gives an object matching the six)
- Web search: MPEC 2026-X/Y, retrograde/high-tilt Centaurs, G37 and V00 programs, CBET/comet 2019

## Places: refused or failed
- MPC Recent MPECs page: HTTP 403
- Seiichi Yoshida's pages (aerith.net): expired certificate (two pages)
- comets-ml archive (groups.io): HTTP 402
- Transient Name Server search: HTTP 403
- SciX search: no API token
- Springer article page: HTTP 503 (the Spacewatch copy opened)
- Project Pluto pseudo-MPEC index: HTTP 404 at the address tried

## Not done
- Individual MPECs, including those of the last three months, were not read. The MPC orbit files were compared instead; that is not the same as reading the circulars.
- CBETs older than 5748 not listed.
- TNS not searched by position.

## Notes
- MPC WAMO needs "trkSub station" (e.g. "C1M76NP V00"); without the station it answers "malformed".
- Tracklet submissions: LA10352 10 Jan 2026, C1M26YP 22 Sep 2026, C1M76NP 3 Oct 2026.


## A10 and 2026 EF132: settled by the main session, 24 December 2026
Not the same object. 2026 EF132 was at RA 183.3, Dec -9.6 in March 2026, about 39 au away (43-day arc). At that distance it moves about 9 degrees in 6.4 years, so in October 2019 it was near RA 174. A10 was then at RA 29.0, Dec +21.4, and moved 16.5 TESS pixels a day, far too fast for 39 au. The fit of A10 began from 68,000 random orbits, not from a listed one (survey-b, s0017_1_4_1315_548.md), and tilts from 7.4 to 7.8 fit almost as well, so the close agreement in tilt means little. Chance of such an agreement in tilt and node with one of about 10,000 listed distant objects: roughly 0.3 percent for A10 alone, one or two percent for 13 objects.

## Second pass in Chrome (24 December 2026): no match found

| Place | Outcome in Chrome |
|---|---|
| MPC Recent MPECs | Opened. Lists only the latest 100 (2026-Y20 to Y119, 17 to 24 Dec). |
| MPEC 2026-Y101 (comets) | Opened; read about the first 57,000 of 82,000 characters (observations, not orbits). |
| MPECs 2026-T09, U73, U80, X39 | Opened, headers only: all are Daily Orbit Updates (0.1 to 16 MB each), not read through. |
| MPEC half-month index (K26T.html) | 404. |
| Transient Name Server | Opened (public position search). "No results found" for: A6 tracklet place 18-21 Dec 2025, 5'; A7 places 20-23 Dec 2025 and 16-19 Jan 2026, 5'; A10 predicted place RA 29.0 Dec +21.4, 18-25 Oct 2019, 60'. A12 place (RA 22:10:06 Dec -27:48:36, Aug 2018): HTTP 429 Too Many Requests, stopped. Other objects not searched (no observed-date positions to hand). |
| comets-ml (groups.io) | Opened. Searched "retrograde" (52), "centaur" (79), "distant" (258), newest first, first page of each, which reaches back past Dec 2025 for the first two. Nothing matches any of the objects (2026 AF17 i 129, 2026 BW8 i 145, C/2026 M5 are other orbits). Cookie banner not accepted. |
| COBS comet list | Opened; it has no perihelion distance column, so it cannot be filtered at 5 au. Excel/MPC exports not downloaded. |
| Springer article | HTTP 503 again. The Spacewatch copy was read earlier. |
| Project Pluto | Home page opened; /mpecs.htm is 404; no public archive of pseudo-MPECs seen (only current NEOCP and tools). |
| Yoshida (aerith.net) | Blocked in Chrome (ERR_BLOCKED_BY_CLIENT); stopped. |

### All 13 against MPC Distant.txt (nearest in tilt and node), for the distant ones
None within 0.5 deg in both: A1 (nearest 2026 HT29, tilt off 0.78), A2 (2026 HJ30, off 1.2 and 1.8), A3 (2025 NR560, off 0.5 and 1.4), A4 ((472271), off 1.1 and 0.8), A5 (2010 EX175, off 1.5 and 0.9), A11 ((181868), tilt off 0.23, node off 0.59; 2025 ND131 is off 0.29 and 0.07 but a 6.4 au against 54), A13 (2005 GA187 off 0.35 and 0.37, a 39.2 e 0.22 against a 68.9 e 0.54; other orbit, though inside 0.5 deg).
