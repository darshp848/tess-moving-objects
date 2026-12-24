# Prior-discovery search in papers and their tables: A1, A2, A3, A4, A5, A11, A13 (24 Dec 2026)

## Verdicts
| Obj | Verdict | Nearest things seen, and why they are not it |
|---|---|---|
| A1 (i 27.878, node 98.645) | not found | GCT0229: node 15.3. HSC0528: r 62.8 au, node differs. Giorgi NSC decam_known_answer_0002: i 27.42, a 65.8, e 0.41. |
| A2 (i 38.720, node 218.552) | not found | No row with this tilt and node. LiDO nearest 2021 LK58 (i 39.51), 2021 LA58 (i 38.08), both a > 50 au. |
| A3 (i 16.802, node 335.62) | not found | GCT0018: node 282.6. GCT0287: a 42.5, e 0.089. |
| A4 (i 18.473, node 237.467) | not found | GCT0305: node 49 (repository list, checked by coordinator): excluded. decam_north_0032: node differs, footprint Dec > +3 (A4 is at -1.45). |
| A5 (i 30.860, node 267.00) | not found | HSC0092, HSC0135, HSC1269: node differs, a about 40 au. |
| A11 (i 16.885, node 304.774) | not found | GCT0301: node 313.9 (repository list, checked by coordinator): excluded. GCT0287: q 38.8 > r 35.4. (181868) 1999 CG119: known object elsewhere on the sky. |
| A13 (a 68.94, e 0.537, i 19.108, node 27.361) | not found | HSC0857: another object (below). GCT0068: node 295.8. GCT0431: a 64.9, e 0.44, i 19.27, q 36.5 (elements differ; node not published). 2016 SV56: a 69.5 but e 0.77, q 16.2. |

## HSC0857 against A13: measured places compared
Giorgi Table S5 has 9 HSC detections of HSC0857 (April 2016 to April 2019), all near RA 193 to 196, Dec +0.2 to -2.0.
An orbit with A13's a, e, i, node, fitted to its two places (argp 33.95, M 14.25 at mid-January 2020, rms 0.014 deg),
is at RA 106 to 114, Dec +41 on those dates: 85 to 88 deg away. Another object. Its listed a 43.7, e 0.07, q 40.5,
mag 24.5 to 25 also differ.

## Recent public deposits (Zenodo): positions and elements tested
Zenodo records dated June to 24 Dec 2026 matching TNO/Kuiper/TESS/DECam searches (142 listed, about 100 relevant),
including many amateur candidate deposits. Every readable CSV, JSON, PSV, MPC80 and text file, also inside small zip
and tar.gz bundles, was read in memory. Each measured position was compared with where A1, A2, A3, A4, A5, A11 and
A13 would be on that date (0.25 deg; positive control: repository positions of A1, A2, A5 match to 0.03 deg), and
each (i, node) pair within 0.5 deg. **No position hit. One plane hit: HSC0857 (above).**
Not read: PDFs, images, files over 8 to 12 MB (among them bundles for 2026 HZ21, 2025 MT387, 2025 NR562, RL00js0,
2026 DE92, a 106 MB HSC bundle), and a few that timed out (Roman substack astrometry, one orbit.json and others).

## Where each place was read
| Place | How | Result |
|---|---|---|
| LiDO, arXiv 2610.19865 | fetch | table compared on i (no node column); astrometry at MPC |
| Giorgi Zenodo 25157200 (13 Dec, only version found), S1 2,230 rows with node, S2, S3, S5 | direct read | compared |
| Giorgi preprint 202612.1731, now v3 | opened in Chrome (abstract page) | 2,175 objects, 1,253 designated, 922 not. Full text and any newer supplement NOT opened (needs a file download). Explorer on GitHub is still catalogue 1.0, frozen 13 Dec. So up to about 47 distinct objects of v3 may be in no table I read. |
| Giorgi NSC preprint 202611.2314 | fetch | tables read; no node |
| Cerati 2611.14330 (v5 text, v4 catalogue), 2611.38833 | fetch / direct read | a, e, i only; nodes withheld |
| DES Y6 VizieR J/ApJS/258/41 (814), OSSOS J/ApJS/236/18, J/AJ/152/70, J/AJ/152/111, DEEP J/AJ/167/136, Sheppard 2016 J/AJ/152/221 | direct read | compared i and node: nothing |
| Schwamb 2010 VizieR J/ApJ/720/1691 | direct read | no node column; all named, known objects |
| CFEPS arXiv 1108.4836 | fetch | tracked objects reported to MPC; lost detections have no orbit plane to compare. VizieR code returned no catalogue |
| Holman et al. 2025 (2506.02144) | arXiv source + IOP page in Chrome | **has no table** of the 109 objects (only Table 1, exposures). Searched r >= 80 au only as targets |
| Weryk 2016 (PS1), Kurlander 2024 (PS1 Centaurs) | fetch + source | summary tables only; Kurlander's 9 new ones are designated, none is A2 |
| La Silla-QUEST, Rabinowitz 2012 | IOP page in Chrome | objects reported to MPC; limit R 21.4, brighter than all of A1-A13 here; orbit table not compared |
| Palomar (Schwamb) | VizieR | compared (above); limit about 21.3 |
| ZTF (Brown & Batygin 2021), Pan-STARRS P9 (Brown 2024) | search summary only | no new objects reported: **has none** |
| Catalina (Brown 2015) | via Weryk text | no new objects: **has none** |
| SkyMapper, WISE, AKARI, DESI/DECaLS | SciX in Chrome and alphaXiv search | no table of distant objects with orbits found; SciX result lists only partly readable |
| FOSSIL | SciX in Chrome | colour and light-curve work and one Sedna-like discovery (designated); no discovery table found |
| CLASSY | SciX in Chrome, web search | no published discovery table found |
| TESS shift-stack (Rice & Laughlin 2010.13791) | fetch | candidates at 80 to 200 au, excluded by distance |
| New Horizons HSC list 2407.21142 | not opened | field near RA 285, Dec -20, none of these objects |
| preprints.org, plataformamedia | fetch refused, opened in Chrome | no bot check or sign-in appeared |

No CAPTCHA, sign-in or paywall was met in Chrome.

## Rubin
- First look: 9 TNOs (web search summary). DP1 and DP2: no TNO count found.
- February 2026 batch: 409 candidates; April 2026: about 380 TNOs, "confirmed by" MPC (Rubin news page).
- Cerati 2611.38833: 2,415 Rubin discoveries with a > 30 au or Centaur orbits in the MPC catalogue (late Nov 2026).
  Holman (private communication quoted there): 2,440 previously unknown TNOs in data to 28 June 2026.
- Those in the MPC catalogue are covered by the orbit-file check already done. I could **not** verify object by object
  that everything Rubin found is in the file of 23 December, and Cerati reports many Rubin alert detections of
  designated objects not yet at the MPC (1,616 detections on 20 Nov).
- Not done: searching Rubin public alerts (Fink broker) at the predicted 2026 places of these objects. That would test
  whether Rubin has detected them without linking them. Worth doing for A2, A4, A5.
