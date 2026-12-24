# Links between sectors (session P, round of 13:59 UTC, 24 December 2026)

Rules: `PROTOCOL-P.md`; version 2 since 13:40 UTC. A link is two TESS peaks that one bound orbit can join. It is not a discovery, and "no match" only covers the lists named by the field owners and by session K.

**State:** 111 peak lists from 57 CCD-sectors; 2248 forward peaks at z >= 6.5 (259 of them known or reported objects) and 1342 reversed. Lists with more than 10 reversed peaks at 7.5 (`noisy`) count nowhere: none so far. Pairs without a known object: 1891575 forward, 848268 reversed.

## Links without a known object, c1 below 0.05
| First peak | Second peak | z | Speed px/day | Orbit from the two lines | T (limit 16.8) | dV | c1 | c2 | desk (a) / (a2) / (b) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| s13-1-3-slow-995-1995 | s27-1-4-slow-820-1980 | 8.7, 12.4 | 4.48, 4.43 | r 30.4 +- 0.2, a 39.9, e 0.27, i 16.7 | 8.0 | -0.32 | 0.003 +- 0.001 | 0.00 | 0.0 / 0.2 / 0.0 | **linked candidate** |
| s13-1-3-slow-869-1928 | s27-1-4-slow-740-1969 | 8.7, 10.6 | 4.06, 3.97 | r 33.8 +- 0.2, a 60.2, e 0.49, i 18.6 | 2.0 | -0.29 | 0.004 +- 0.001 | 0.00 | 0.0 / 0.2 / 0.0 | **linked candidate** |
| s23-1-2-slow-729-253 | s50-1-2-slow-1306-212 | 10.2, 6.7 | 3.50, 3.59 | r 42.4 +- 0.3, a 50.2, e 0.33, i 27.9 | 2.4 | +0.47 | 0.027 +- 0.005 | 0.03 | 3.8 / 0.6 / 0.8 | possible link |
| s9-1-4-fast-184-50 | s23-1-3-fast-1045-196 | 7.2, 6.5 | 17.24, 15.39 | r 8.0 +- 0.0, a 29.2, e 0.74, i 36.3 | 10.3 | -0.54 | 0.028 +- 0.005 | 0.04 | 3.8 / 0.6 / 1.1 | possible link |
| s7-1-4-fast-301-25 | s73-1-4-fast-1694-877 | 8.1, 6.8 | 10.46, 12.75 | r 21.5 +- 0.0, a 584.1, e 0.97, i 138.3 | 4.7 | ? | 0.048 +- 0.016 | 0.05 | 3.8 / 2.3 / 2.0 | possible link |
| s19-1-4-slow-72-1900 | s73-1-3-slow-1918-1537 | 9.8, 8.5 | 4.08, 4.09 | r 35.3 +- 0.2, a 39.2, e 0.10, i 16.8 | 2.6 | +0.38 | 0.048 +- 0.009 | 0.05 | 3.8 / 2.3 / 2.0 | possible link |

**c1 from 0.05 to 0.15**, at or above the limit:

| First peak | Second peak | z | Speed px/day | Orbit from the two lines | T (limit 16.8) | dV | c1 | c2 | desk (a) / (a2) / (b) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| s11-1-3-fast-220-582 | s39-1-4-fast-1292-144 | 8.1, 8.3 | 9.31, 9.20 | r 14.0 +- 0.0, a 19.4, e 0.28, i 10.7 | 3.7 | -0.31 | 0.058 +- 0.011 | 0.06 | 3.8 / 2.3 / 2.5 | chance level |

- **c1**: chance links expected for this first peak in this second list. **c2**: the same summed over all lists it was tried against. **desk**: how many links with a c1 this small the null lists give over all pairs tried: (a) reversed lists, (a2) reversed lists at random places, (b) forward lists at random places.
- s13-1-3-slow-995-1995 with s27-1-4-slow-820-1980: pictures not found; `results/part-b/s0027_1_4_slow_fwd1.png` on `survey-m`. **Seen from the ground by session G on five nights of 2019 and one of 2021** (`results/followup/s0013_1_3_995_1995.md` on `fable-followup-2`; known-object check still open there, GCT0436 is a weak match only). G's orbit, which does not use Sector 27, puts the object 6 arcsec from this peak and at the same speed. For the lead and G: Sector 27 adds 13 months of TESS arc.
- s13-1-3-slow-869-1928 with s27-1-4-slow-740-1969: pictures not found; `results/part-b/s0027_1_4_slow_fwd3.png` on `survey-m`. **Seen from the ground by session G on images of 2018, 2019 and 2022** (`results/followup/s0013_1_3_869_1928.md` on `fable-followup-2`; no match in the lists named there). The box for Sector 27 was written at 13:02 UTC, before worker M claimed the field at 13:13. G's orbit, which does not use Sector 27, puts the object 1 arcsec from this peak (`tools/p/orbit_at_peak.py`). For the lead and G: Sector 27 adds 13 months of TESS arc.
- s23-1-2-slow-729-253 with s50-1-2-slow-1306-212: pictures `results/part-gates/s0023_1_2_slow_fwd2.png` on `lead`; no picture (z < 7.5). Peak 3 of the lead, confirmed from the ground.
- s9-1-4-fast-184-50 with s23-1-3-fast-1045-196: pictures no picture (z < 7.5); no picture (z < 7.5). Weak: both peaks are near z 6.5 to 7, T is high, and such pairs are where chance links are expected.
- s7-1-4-fast-301-25 with s73-1-4-fast-1694-877: pictures `results/part-c/s0007_1_4_fast_fwd2.png` on `survey-e`; no picture (z < 7.5). Weak: nearly unbound backward orbit and no brightness check.
- s19-1-4-slow-72-1900 with s73-1-3-slow-1918-1537: pictures `results/part-gates/s0019_1_4_slow_fwd4.png` on `lead`; `results/part-epoch2/s0073_1_3_slow_fwd3.png` on `lead`. Peak 4 of the lead, confirmed from the ground.
- s11-1-3-fast-220-582 with s39-1-4-fast-1292-144: pictures not found; `results/part-c/s0039_1_4_fast_fwd2.png` on `survey-e`. Worker E wrote a box for this at 12:05 UTC and this desk at 13:02 UTC, both before Sector 39 was loaded (claimed 13:14). E found the same peak as the only one in the box; the orbit and chance rate here are the joint fit E asked for. Session K finds no known object for the first peak. **Handed to F and G:** use the joint orbit (`results/part-linker/links.json`, `state`) for ground images.

Other links without a known object: 4 with c1 of 0.15 or more, at chance level (`results/part-linker/links.json`).

## Chance level of the whole desk
Links that pass version 2, by c1.

| Pairs | c1 <= 0.02 / 0.05 / 0.1 / any |
|---|---|
| forward, no known object | 2.0 / 6.0 / 7.0 / 11.0 |
| (a) reversed lists, scaled to the forward pairs | 0.0 / 3.8 / 3.8 / 3.8 |
| (a2) the same at random places, mean of 10 | 0.5 / 2.3 / 2.8 / 2.8 |
| (b) forward lists at random places, mean of 10, without copies of real links | 0.6 / 2.3 / 3.5 / 4.9 |

Scale of (a): fast-fast 2.40, fast-slow 1.80, slow-slow 1.35. Reversed links before scaling: 2.

## Known objects, the test of the linker
36 of 38 pairs of the same known object pass; 2 fail version 2: s19-1-4-slow-386-1734 + s73-1-3-slow-1516-1436 (2010 WD81, T 18.1); s8-1-4-slow-187-67 + s35-1-4-slow-1113-120 ((543354) 2014 AN55, T 19.2). Links of a known object with something else: 2: s13-1-3-fast-954-1282 (2025 NP607) with s27-1-4-fast-76-1198 (no match), T 1.9, c1 0.018; s3-1-3-slow-374-1776 (GCT0204 V 22.0) with s30-1-3-slow-48-1741 (no match), T 1.1, c1 0.026.

Where only one side is named, the other is usually the same object, not listed by the owner of that field: worth a look by session K.

## Links of version 1 and what version 2 says
| Pair | Version 1 (13:09 UTC) | Version 2 |
|---|---|---|
| s19-1-4-slow-72-1900 + s73-1-3-slow-1918-1537 | possible link | passes, T 2.6 |
| s2-1-3-fast-772-1438 + s30-1-3-fast-1481-755 | possible link | fails, T 18.4 |
| s23-1-2-slow-729-253 + s50-1-2-slow-1306-212 | possible link | passes, T 2.4 |
| s3-1-3-fast-1315-1828 + s30-1-3-fast-1518-522 | fails on brightness | fails, T over the limit from the orbit or perihelion |
| s3-1-3-slow-374-1776 + s30-1-3-slow-48-1741 | best link, 0.017; known since (2026 XB1) | passes, T 1.1 |
| s9-1-4-fast-184-50 + s23-1-3-fast-1045-196 | possible link | passes, T 10.3 |

Sets of three sectors where every pair links: 0.

## Not checked here
- Peaks below z 6.5, and backward orbits nearer than about 13 au, which the search does not cover.
- Orbits with perihelion under 2 au.
- The widths of distance and brightness come from injections in one field (S19 1-2) and were widened to cover the known objects.
- No image was looked at by this desk. The pictures are those of the field owners.
- Of 77 open peaks at z >= 7.5 (no known object, not called residue by the owner), 8 are in a link with c1 below 0.05. For most of the others no suitable second sector has been searched yet.
