# Identity sweep: unexplained peaks against short-arc objects that the survey's check called "weak" or "near"

Session F, 24 December 2026, 14:08 to 14:58 UTC. Calculation only; no image opened. Code `code_F/ident.py`, rule in its header (pushed 12:35 UTC, before the first run). Table: `identity_sweep_F.csv`. Fits of the matches: `ident_F/`.

**What was tested.** All forward peaks with z >= 7.5 in the `*_known.json` files of branches `lead` and `survey-b` to `survey-n` (81 files, read at 14:07 UTC) that had no firm match but a WEAK or NEAR match with a designated object of V < 23.6: 44 pairs of peak and object, 16 peaks. For each pair one n-body orbit is fitted to the object's MPC positions and the nine TESS track places together (TESS position from JPL Horizons). "Same" needs every TESS place within 21", mean within 10", and the MPC rms up by less than 0.15". The same fit with the track moved by 21 arcmin in three directions must fail.

**Result: four peaks are designated objects. All four were found by Rubin (station X05) in 2025 or 2026; TESS saw them 7 to 8 years earlier.**

| Peak | z | Object | MPC positions, arc | MPC rms alone / joint | TESS residual, largest | Controls passing |
|---|---|---|---|---|---|---|
| S7 1-3 slow (921, 1774) | 9.6 | 2026 ES136 | 14, 39 d | 0.04" / 0.04" | 3.4" | 0 of 3 |
| S7 1-3 fast (1910, 1125) | 10.6 | 2026 EH139 | 34, 97 d | 0.11" / 0.12" | 10.0" | 0 of 3 |
| S1 1-4 slow (308, 1154) | 8.7 | 2025 NA550 | 13, 34 d | 0.08" / 0.09" | 9.1" | 0 of 3 |
| S10 1-4 slow (1273, 1886) | 7.7 | 2026 ER137 | 32, 33 d | 0.05" / 0.05" | 10.9" | 0 of 3 |

Joint orbits: 2025 NA550 a 41.8, e 0.04, i 18.3, 40.4 au; 2026 ER137 a 57.0, e 0.35, i 17.0, 36.9 au.

**Weak points, stated plainly.**
- In three of the four (not ES136) the north-south residual runs steadily through the sector, by 15 to 18" in total (0.7"/day, 0.03 px/day). The rule has no clause on a trend. A z 8 to 10 track has a rate error of about that size, but I did not measure it by injection. Hence "very probably" for those three.
- A 33 to 39 day arc bends easily over seven years: one control for ES136 failed only just (MPC rms 0.20", TESS 21"). The identity rests on the whole picture: the peak lies 1 to 12 arcmin from a seven-year extrapolation that is itself uncertain by that much, with the right speed, direction and brightness, and one orbit then fits both data sets to their errors.
- The other 38 pairs fail clearly (MPC rms 0.3" to 100" in the joint fit, or TESS residuals of arcminutes). One is undecided: S32 1-3 fast (1499, 546), z 12.1, against 2014 EN105 (3-day arc in 2014); the fit did not converge and a 3-day arc could not decide anyway.
- Among the pairs that fail: 2025 NA550 is not either S13 1-3 peak; 2025 XA26 is none of the three S7 peaks it was named for; 2026 WM7 is not the S17 peak; 2022 QY7 is not the S3 peak.

**Not checked.** Objects without a designation (SkyDex lists: session G did those). Objects fainter than V 23.6 in the survey's estimate. Peaks whose known-file holds no track. Peaks below z 7.5. Known files pushed after 14:07 UTC. No ground image was used, so the two newly matched peaks are named, not confirmed by pixels.

# Second sweep, 18:08 UTC: known files pushed after 14:07 UTC (45 more pairs, 166 files read at 17:46 UTC)
Same code and rule. State at 18:08: about half of the pairs done; the list at the end of this section is completed when the run ends.

| Peak | z | Object | MPC positions, arc | MPC rms alone / joint | TESS residual, largest | Controls passing |
|---|---|---|---|---|---|---|
| S2 1-1 slow (430, 932) **and** S29 1-1 slow (539, 989), fitted together | 8.6, 7.7 | **2025 VS38** | 14, 11 d (Nov 2025) | 0.036" / 0.076" | 17.8" (S29, a z 7.7 track) | 0 of 3 |
| S34 1-2 slow (653, 1673) | 8.5 | 2026 EN130 | 11, 39 d | 0.092" / 0.099" | 7.7" | 0 of 3 |
| S34 1-3 fast (1343, 1128) | 8.5 | 2026 EH139 (second sector) | 34, 97 d | 0.113" / 0.115" | 10.0" | 0 of 3 |
| S7 1-2 fast (303, 888) | 8.8 | 2026 EC176 | 10, 55 d | 0.083" / 0.102" | 8.4" | 0 of 3 (one only just: 0.27", 23") |

**MIT Candidate-5 is 2025 VS38.** Worker B linked the S2 1-1 and S29 1-1 peaks and named them as very probably Candidate-5 of Han et al. 2026 (i 24.0, r 36.9 au, in exactly these two fields). Here one orbit goes through both TESS tracks (August 2018 and September 2020) and the 14 MPC positions of 2025 VS38 (Rubin, 15 to 26 November 2025): a 44.59, e 0.174, i 24.03, node 54.26, 36.87 au from the Sun in 2018. The inclination and distance are those of Candidate-5. Each track alone also fits (i 24.03, r 36.88 and 36.89), but with one track an 11-day arc is too loose (one shifted control passes); with both tracks the three controls fail clearly (MPC rms 2.3" to 3.1"). The MPC's own orbit (a 64, e 0.56 from 11 days) is far off, which is why the survey's check gave only a weak match. Worker J wrote a rule for the same question (`results/part-epoch2/vs38_rule.md` on `survey-j`) with a third sector; this result is independent of that work and uses the MPC positions themselves.
With this, 2026 EH139 is seen in two TESS sectors (S7 and S34), each fitting its 2026 arc: the "very probably" for it can go.

Fail clearly (so far): S46 1-4 slow (831, 649) is not 2026 GZ20 (25 deg from the ZTF orbit of that object; the fit with its 7-day arc did not converge); S34 1-4 slow (1145, 1994) is not 2026 ES136 (it is TNO-8, see `s0007_1_4_336_1813.md`); S34 1-3 (1133, 642) is not 2026 GN24; S29 1-1 (1028, 1056) is not 2025 VS38; S29 1-1 (539, 989) is not 2025 VL47; and the pairs with 2026 JD12, EX134, AV33, DN89, GK28, 2002 XF91. No result: S46 1-4 fast (659, 1734) against 2014 HK537 (long arc, fit ran out of time).

## Second sweep finished, 18:45 UTC
43 pairs in `identity_sweep2_F.csv`. Matches: the four of the table above (2025 VS38 with both tracks; 2026 EN130; 2026 EH139; 2026 EC176). All other pairs with a result fail clearly.
Void, and why: S46 1-4 slow (53, 528) against 2002 AO217 (1-day arc) and 2004 VA76 (2-day arc): the fit "passes", but so do two or three of the three shifted-track controls, so arcs this short decide nothing. The same holds for 2025 VS38 with one track only (one control passes); with both tracks no control passes.
No result: S29 1-1 slow (1954, 1554) against 2025 VL47 and S46 1-4 fast (659, 1734) against 2014 HK537 (fits ran out of time); S34 1-3 (1602, 1601) against 2017 BO239 (no fit). The pairs with 2026 ES136, GZ20, DU90 in S34 1-3 were run by hand (see above and `s0034_1_3_1133_642.md`).
