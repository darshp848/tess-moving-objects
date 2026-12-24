# Links between sectors (session P, round of 13:09 UTC, 24 December 2026)

Rules: `PROTOCOL-P.md`, written before the first link. A link is two TESS peaks that one bound orbit can join. It is not a discovery, and "no match" only means the lists named by the field owners and session K.

**State:** 79 peak lists from 41 CCD-sectors; 1508 forward peaks at z >= 6.5 (184 of them known objects) and 961 reversed. Lists with more than 10 reversed peaks at 7.5 (`noisy`) count nowhere: none so far.

## Chance level of the whole desk
Links with agreeing brightness, by c1 (chance links expected for this peak in this list). Known objects are left out of the forward rows.

| Pairs | c1 <= 0.02 / 0.05 / 0.1 / any |
|---|---|
| forward, no known object | 1 / 4 / 4 / 5 |
| (a) reversed lists, velocities turned round | 1 / 2 / 2 / 2 |
| (a2) the same, second list shifted, mean of 10 | 0.1 / 0.6 / 0.9 / 1.3 |
| (b) forward, second list shifted by 100 to 400 px, mean of 10 | 0.0 / 1.4 / 2.0 / 2.1 |

Check: 13 links join a known object with itself in another sector; 1 links join a known object to something else: s3-1-3-slow-374-1776 (GCT0204 V 22.0) with s30-1-3-slow-48-1741 (None), c1 0.017.

## Links without a known object, c1 below 0.05
| First peak | Second peak | z | Speed px/day | Orbit | chi2/3 | dV | c1 | c2 | desk (a) / (a2) / (b) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| s2-1-3-fast-772-1438 | s30-1-3-fast-1481-755 | 7.0, 7.3 | 18.10, 17.38 | r 7.5 +- 0.0, a 5.8, e 0.40, i 12.9 | 7.2 | -0.61 | 0.018 +- 0.013 | 0.02 | 1 / 0.1 / 0.0 | possible link |
| s9-1-4-fast-184-50 | s23-1-3-fast-1045-196 | 7.2, 6.5 | 17.24, 15.39 | r 8.0 +- 0.0, a 29.2, e 0.74, i 36.3 | 1.7 | -0.54 | 0.027 +- 0.004 | 0.06 | 1 / 0.1 / 0.0 | possible link |
| s23-1-2-slow-729-253 | s50-1-2-slow-1306-212 | 10.2, 6.7 | 3.50, 3.59 | r 42.4 +- 0.3, a 50.2, e 0.33, i 27.9 | 0.1 | 0.47 | 0.032 +- 0.002 | 0.03 | 1 / 0.2 / 0.2 | possible link |
| s19-1-4-slow-72-1900 | s73-1-3-slow-1918-1537 | 9.8, 8.5 | 4.08, 4.09 | r 35.3 +- 0.2, a 39.2, e 0.10, i 16.8 | 0.9 | 0.38 | 0.049 +- 0.003 | 0.08 | 2 / 0.6 / 1.4 | possible link |

c2 is the sum of c1 over all lists the first peak was tried against. "desk" is the number of links at least this good, brightness included, that the null lists give.

- s2-1-3-fast-772-1438 with s30-1-3-fast-1481-755: pictures no picture (z < 7.5); no picture (z < 7.5).
- s9-1-4-fast-184-50 with s23-1-3-fast-1045-196: pictures no picture (z < 7.5); no picture (z < 7.5).
- s23-1-2-slow-729-253 with s50-1-2-slow-1306-212: pictures `results/part-gates/s0023_1_2_slow_fwd2.png` on `lead`; no picture (z < 7.5).
- s19-1-4-slow-72-1900 with s73-1-3-slow-1918-1537: pictures `results/part-gates/s0019_1_4_slow_fwd4.png` on `lead`; `results/part-epoch2/s0073_1_3_slow_fwd3.png` on `lead`.

Other links without a known object: 4 with c1 of 0.05 or more. They are at chance level and are kept only in `results/part-linker/links.json`.

Sets of three sectors where every pair links: 0.

## Not checked here
- Peaks below z 6.5, and backward orbits nearer than about 13 au, which the search does not cover.
- The curve of the track inside one sector. The line alone is used, so distances are looser than a joint fit on the images.
- No image was looked at by this desk. Pictures are those of the field owners.
- Of 68 unmatched peaks at z >= 7.5, 3 are in a link with c1 below 0.05. For most of the others the second sector has not been searched yet.
