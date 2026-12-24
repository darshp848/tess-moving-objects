# Other people's work on the same public images (24 Dec 2026)

Result: no object in the lists opened here matches any of A1 to A13 in tilt and node or in position, apart from the
MPC tracklets for A6 and A7 that the brief already names. "Not found" means: not in the places below.
HSC0857 is another object than A13.

## A13 against HSC0857
Source: Giorgi, Zenodo 25157200 (13 Dec 2026), https://zenodo.org/records/25157200, Tables S1 and S5.

| | HSC0857 (FMG1461) | A13 (coordinator's new orbit) |
|---|---|---|
| a au, e | 43.741, 0.0735 | 68.94, 0.537 |
| i, node deg | 19.1503, 27.598 (errors 0.0003) | 19.108, 27.361 (errors 0.0001, 0.003) |
| q, distance au | 40.5; 46.6 | 31.94; 37.58 |
| brightness | r 24.2 to 24.8 | red 22.4 |
| place, 15 Jan 2020 | RA 197.47 Dec -3.12 | RA 117.96 Dec +40.84 (84.1 deg away) |
| place, 15 Jan 2022 | RA 199.11 Dec -4.56 | RA 122.59 Dec +40.17 (82.7 deg away) |

How HSC0857 was measured: 8 Subaru HSC positions on 6 nights, 3 seasons, 4 Apr 2016 to 6 Apr 2019 (arc 3.0 yr),
g, r, i, z, at RA 193 to 196, Dec +0.2 to -2.0; rms 0.048 arcsec; also matched to isolated tracklet H467129.
The places for 2020 and 2022 are my two-body propagation of its Table S1 state vector (approximate Earth position);
the same code reproduces its 8 positions to 3 to 32 arcsec. The two cannot be one object.

## Per object
| | Class | Nearest thing seen, and why it is not it |
|---|---|---|
| A1 | not found | none within 0.6 deg in i and node |
| A2 | not found | none |
| A3 | not found | none |
| A4 | not found | none |
| A5 | not found | GCT0355 (Cerati): i 31.4, a 151, q 41.4; A5 has i 30.86, a 47.6 |
| A6 | nothing beyond the brief's tracklet C1M76NP | DECam Cand 3 (AppleLamps): a 14.7, i 19.79 (0.8 deg off). ATHEON-ITF-2: i 19.44, q 29.5, beyond A6's 13.9 au |
| A7 | nothing beyond the brief's two tracklets | none |
| A8 | not found | Sharma WHOLE-ITF-CEN01: a 10.13, i 12.789, node 23.67; A8 node is 56.65 |
| A9 | not found | retrograde objects in OrbitSift Table have i 110, 138.5, 142.4 |
| A10 | not found | none |
| A11 | not found | 1999 CG119 (in Giorgi's list, known body): i 16.685, node 304.28 (0.2 and 0.5 deg off), distance 38 au |
| A12 | not found here | Giorgi NSC0290, NSC0681: i 28.3, 28.7, node 115, 119, but distance 42 and 45 au (A12: 7.2 au) |
| A13 | not found | HSC0857 excluded (above) |

## Places, and how each was opened
By fetch (web fetch tool or curl of public files and APIs):
- Giorgi Zenodo 25157200, Tables S1, S2, S3, S5: i and node of all 2,201 rows of S1 that have them compared by script.
  Rows without them: tilts compared, none near among undesignated.
- Cerati 2611.14330 v6 (498 objects): source, rare-orbit and "also found by others" tables. Positions file downloaded,
  not position-matched; the paper holds back positions of 110 objects. 2611.38833 (abstract and file list only).
- arXiv: API searches; 2611.16046 (Jongma, abstract: a Neptune Trojan, i 20.32); 2605.12391 (abstract: asteroids, no
  orbits); 2412.01687 (abstract only); 2010.13791 (Rice and Laughlin table read: 80 au and farther, Dec +49 to +79, excluded).
- alphaXiv search; general web search (several queries).
- GitHub: dawnstrata/tess-tno-search (candidate CSVs: none near our fields that fits), oklo/tess-trans-neptune-recoveries
  (known bright bodies), oklo/planet-nine-search (README, orbit catalogue of known bodies; candidate atlas not read
  through), gastonheinz/tess-tno-shift-stack (README), AppleLamps/astronomy-research, Atheon42, sandover, Belzedar94
  (repository list), souhhcong, YoranScholiers, SkyDex open pull requests (1 to 5 open; titles only).
- Zenodo API searches: 63 records since June 2026, stated tilts compared by script (tools/z.py), including the DTN
  series up to DTN0025 and Sharma 25095864. Records that state no tilt in the description were not all opened.
- skydex.org/centaur-p10lnm6; oklo.org feed and posts (links only).

In Chrome:
- Minor Planet Mailing List, https://groups.io/g/mpml (public): newest topics page; searches "TESS", "centaur",
  "Claude" (first page of each, titles and snippets). No report that matches.
- SciX / ADS search pages: 2025 to 2026 searches and DPS 2026 abstracts (first pages, titles).
- Rubin community forum (community.lsst.org now goes to rubin.community): "centaur candidate", no results.
- Zooniverse project list (space): first 20 of 25; no survey-image TNO list seen. Talk boards not read.
- preprints.org 202612.1731 v3 (Giorgi): the fetch tool got only a bot-protection notice; Chrome showed the abstract.
  Counts (2,175 objects) agree with the Zenodo tables used.

Stopped or not opened:
- SciX API tool: no token configured.
- gastonheinz candidates are kept in a database behind the project's own app and Google sign-in: not opened.
- Personal pages of the other searchers named in Cerati's table (Jimenez Alba and others): not opened one by one.
  Cerati says their lists are public candidate lists; SkyDex itself was already checked by others.
- Student theses, Cloudy Nights, Reddit, ATLAS and ZTF forums: web search only.

## For the others
- New public lists appear daily (Zenodo had new records on 24 Dec; SkyDex merges quickly). A later re-check is worth it.
- The team's note "HSC0857 ... OPEN" in results/OBJECTS.md can be closed: excluded.
