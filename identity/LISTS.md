# Lists of other people's objects read for the identity check

Read on 25 December 2026, 00:15 to 00:40 UTC, by an AI program. No astronomer has checked it. Only public pages were read, without an account. Nothing was sent to anyone. The lists themselves are not copied here; they belong to their authors.

This file says what was collected. It is not a result: the comparison with our orbits is separate.

| List | Version or date | Objects | Positions | Orbits | Not read or missing |
|---|---|---|---|---|---|
| SkyDex, public repository (findings by many authors) | commit eb9378a, 24 December 2026, 23:59 UTC | 4,708 names with a position. Names are not objects: one object can have several names, and most rows are asteroids, moons or single detections | 44,128 | 2,896 rows (variants of one orbit are counted apart) | see below |
| JPL small-body database, query service | read 25 December 2026 | 30,213: all with a over 5.5 au, q over 4.5 au or e of 1 or more, and all comets (4,099) | none (first and last observing dates are given) | 30,213 | some old objects have incomplete dates |
| Minor Planet Electronic Circulars, V1 to Y119 | 1 November to 24 December 2026 | 900 circulars opened; 211 kept: all since 15 December, and earlier ones on comets or distant objects | 25,760 (1,023 names) | 939 rows (314 names) | circulars after Y119 did not exist yet |
| Confirmation pages (NEOCP and PCCP) | updated to 24 December 2026 | 23 (3 of them also on the comet page) | 212 | none | none |
| Han et al. 2026 (TESS), elements | from our branch `known-desk` | 19 | none | 19, with a, e, i, q only | no node, perihelion direction or date |
| OrbitSift paper, table of rare classes | paper source, version 5 text | 28 | none in the paper | 28, with a, e, i, q only | the author gives no node and holds back most positions of rare objects |

## SkyDex: what was and was not read
- 409 findings on moving objects were chosen by their own labels and names. 3,071 files of them were read. All could be opened. 1,363 held no dated position or orbit that the program could use.
- 119 files were left out by name: predicted places, artificial objects, star lists, lists of exposures.
- Not opened: 1,127 Python files, 37 shell scripts, and all images. Positions written only inside program code are therefore missing.
- 29,590 rows had a place but no time. Most are stars, search fields or ephemerides with a date only. 68 rows were predictions and were left out.
- 146 state vectors do not say which axes they use. They were not turned into orbits. Part of them are planets.
- The GCT catalogue there lists 540 objects with node and inclination. In this clone, 330 GCT objects of that catalogue have no positions.
- Our own entries (`tess-archive-distant-object-candidates` and `tmo0003-tess-decam-tno-candidate`) were set aside: 117 rows.

## Pages that opened without a login
- Central Bureau: list of the recent telegrams (newest: CBET 5797, 23 December 2026, comet C/2026 X5) and the text of that one. The other telegrams were not read. The orbits of comets come from JPL and the circulars above.
- Minor Planet Center: lists of trans-Neptunian objects and of Centaurs, the files `Distant.txt` and `CometEls.txt`. They were downloaded but not analysed here.

## Pages that did not open
- The folder listing of the 2026 circulars did not answer within 60 seconds. The circulars were opened one by one by number instead.
- No page asked for a login and none refused with 403 or 503.

## Limits
- The programs recognise positions and orbits by column names and line formats. A few rows can be wrong or carry the wrong name. A match must be checked in the original file.
- The search of the text looked only for orbits with a, e, i and node on one line.
