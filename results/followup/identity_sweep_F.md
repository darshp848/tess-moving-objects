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
