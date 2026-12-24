# Links between sectors (session P, round of 13:02 UTC, 24 December 2026)

Rules: `PROTOCOL-P.md`, written before the first link. A link is two TESS peaks that one bound orbit can join. It is not a discovery, and "no match" only means the lists named by the field owners and session K.

**State:** 75 peak lists from 39 CCD-sectors; 1450 forward peaks at z >= 6.5 (168 of them known objects) and 930 reversed. Lists with more than 10 reversed peaks at 7.5 (`noisy`) count nowhere: none so far.

## Chance level of the whole desk
Links with agreeing brightness, by c1 (chance links expected for this peak in this list). Known objects are left out of the forward rows.

| Pairs | c1 <= 0.02 / 0.05 / 0.1 / any |
|---|---|
| forward, no known object | 0 / 3 / 4 / 5 |
| (a) reversed lists, velocities turned round | 1 / 1 / 1 / 1 |
| (a2) the same, second list shifted, mean of 10 | 0.1 / 0.2 / 0.5 / 0.9 |
| (b) forward, second list shifted by 100 to 400 px, mean of 10 | 0.0 / 1.4 / 1.8 / 1.9 |

Check: 13 links join a known object with itself in another sector; 1 links join a known object to something else: s3-1-3-slow-374-1776 (2026 XB1 = GCT0204 (Cerati) with s30-1-3-slow-48-1741 (None), c1 0.017.

## Links without a known object, c1 below 0.05
| First peak | Second peak | z | Speed px/day | Orbit | chi2/3 | dV | c1 | c2 | desk (a) / (a2) / (b) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| s9-1-4-fast-184-50 | s23-1-3-fast-1045-196 | 7.2, 6.5 | 17.24, 15.39 | r 8.0 +- 0.0, a 29.2, e 0.74, i 36.3 | 1.7 | -0.54 | 0.029 | 0.06 | 1 / 0.1 / 0.2 | possible link |
| s23-1-2-slow-729-253 | s50-1-2-slow-1306-212 | 10.2, 6.7 | 3.50, 3.59 | r 42.4 +- 0.3, a 50.2, e 0.33, i 27.9 | 0.1 | 0.47 | 0.035 | 0.02 | 1 / 0.2 / 0.6 | possible link |
| s2-1-3-fast-772-1438 | s30-1-3-fast-1481-755 | 7.0, 7.3 | 18.10, 17.38 | r 7.5 +- 0.0, a 5.8, e 0.40, i 12.9 | 7.2 | -0.61 | 0.044 | 0.00 | 1 / 0.2 / 1.0 | possible link |
| s3-1-3-fast-1315-1828 | s30-1-3-fast-1518-522 | 6.7, 6.7 | 12.70, 16.49 | r 13.9 +- 0.0, a 10.6, e 0.88, i 77.8 | 8.6 | 0.91 | 0.049 | 0.02 | 1 / 0.2 / 1.4 | fails on brightness |

c2 is the sum of c1 over all lists the first peak was tried against. "desk" is the number of links at least this good, brightness included, that the null lists give.

- s9-1-4-fast-184-50 with s23-1-3-fast-1045-196: pictures no picture (z < 7.5); no picture (z < 7.5).
- s23-1-2-slow-729-253 with s50-1-2-slow-1306-212: pictures `results/part-gates/s0023_1_2_slow_fwd2.png` on `lead`; no picture (z < 7.5).
- s2-1-3-fast-772-1438 with s30-1-3-fast-1481-755: pictures no picture (z < 7.5); no picture (z < 7.5).
- s3-1-3-fast-1315-1828 with s30-1-3-fast-1518-522: pictures no picture (z < 7.5); no picture (z < 7.5).

Other links without a known object: 4 with c1 of 0.05 or more. They are at chance level and are kept only in `results/part-linker/links.json`.

Sets of three sectors where every pair links: 0.

## Not checked here
- Peaks below z 6.5, and backward orbits nearer than about 13 au, which the search does not cover.
- The curve of the track inside one sector. The line alone is used, so distances are looser than a joint fit on the images.
- No image was looked at by this desk. Pictures are those of the field owners.
- Of 67 unmatched peaks at z >= 7.5, 1 are in a link with c1 below 0.05. For most of the others the second sector has not been searched yet.
