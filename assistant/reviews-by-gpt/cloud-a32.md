# A32 measured again without seeing the first measurements

**Cause found, 24 December 2026, 22:38 UTC.** The right ascensions in the tables below are 0.076 to 0.125 arcsec too far east. The program divided the eastward shift by the cosine of the right ascension where it needed the cosine of the declination. The same GPT session found this in its own program, and with that one change the old fits come within 0.021 arcsec of the new ones. It was not the sign of the star motions, as suspected earlier. Use the values in `../report/mpc-final/TMOA32.psv`.

By GPT-6.3 Astra (Codex cloud), 24 December 2026, 19:51 to 20:32 UTC. Task: prompt in the chat. The text below is Astra's final message as shown in the chat, so tables have lost their lines. The zip files it names are not in this repository. **No astronomer has checked it.** The lead assistant has read it, not run it again, and made one small check: the orbit that branch `survey-e` had published at 18:47 UTC, from 2018 to 2021 only, leads to the places that Astra then found in images of 2022, 2024 and 2025, within 0.3, 0.9 and 1.5 arcsec (`check_a32_later.py`, same folder).

**Correction, 24 December 2026, 22:25 UTC.** The right ascensions of 2022, 2024 and 2025 in the table below are probably 0.08 to 0.15 arcsec too far east. A newer measurement by another Astra session (`cloud-mpc-a19-a27-a32.md`) found this and checked its own star motions in three ways. Turning the sign of the star motions around reproduces most of the difference, but the older program is not available, so the cause is not proven. The linkage of A32 does not depend on it. Use the newer positions.

---

Verdict — The linkage holds. I recovered the same six DECam sources on all five claimed nights. The two TESS signals follow that orbit. I also recovered the object on July 12, 2019, which survey-e counted as a miss. The July 25, 2021 observations were too shallow for a decisive test. My conservative orbit uses 15 DECam positions on 12 nights, from May 2018 to April 2025. I found no convincing catalogue match. Discovery status remains open.

Blind test

I used the supplied peaks, dates and rounded orbit to initialize the search. I fixed the TESS predictions, rule and 11-image list at 19:57:11 UTC. At 20:07:04 UTC I sealed the centroids, S/N, selection and fits in a read-only file, then opened the restricted survey-e material at commit 9fe6b39. The lock is local and has no independent timestamp. Its SHA-256 begins a9da023bbd5ceb8a.

From MAST pixels I fitted a curved track with free position and rate corrections in each sector, using cadence WCS and Horizons spacecraft positions. The interpolated midpoint pixels were (629.85, 772.87) in S10 and (1215.65, 994.71) in S37. S/N was 8.5 and 9.7 against 170 displaced tracks per sector. Fixing the paths from the six DECam points alone gave 7.5 and 9.4. Both tracks were positive in all four time quarters. A separate Sector 64 test gave 5.9 against spatial shifts and 5.8 against time shifts. Only two short detector-edge stretches were usable, so I excluded it from the orbit.

The TESS-only fit gave a = 53.0 ± 4.1 au, e = 0.625 and i = 24.654°. Its one-sigma sky semiaxes were 181″ × 4.9″ in May 2018, 27″ × 4.0″ in January 2019, 20″ × 3.4″ in February and about 15″ × 2.7″ in March 2021. All six centroids fell within one combined sigma of those predictions.

Measurements

UTC shutter midpoints, topocentric ICRS degrees and approximate band magnitudes. Unmarked rows are the six blind matches. § marks the held-out July recovery and + marks post-lock extensions. † failed shape and ‡ has a flagged center. I excluded † and ‡ from the conservative fit. Plants gives recoveries out of 196 at the measured flux. Omit gives the positional miss in combined σ when I withheld that entire night from the joint fit.

UTC Exposure RA Dec S/N Mag Plants Omit
2018-05-05 02:56:18.788 742574 172.371339 -24.515902 15.1 r 22.56 190 1.81
2019-01-29 05:06:03.335 817176 179.841722 -27.201123 14.6 r 22.42 191 1.13
2019-01-29 05:07:02.314 817177 179.841718 -27.201140 17.8 r 22.35 194 0.58
2019-01-29 09:05:38.585 817365† 179.838790 -27.202980 8.4 z 22.01 184 —
2019-02-24 08:02:57.979 827105 179.181669 -27.328320 11.2 z 21.82 192 1.19
2019-07-12 00:04:27.031 872542§ 177.242895 -25.102186 6.0 z 22.14 131 1.27
2021-02-26 05:27:49.244 968645+ 189.434675 -30.445299 9.5 i 21.99 185 0.35
2021-02-26 07:05:49.011 968651‡ 189.432644 -30.445414 17.1 i 21.76 196 —
2021-03-01 08:03:22.099 970178 189.341675 -30.447517 20.9 i 21.77 191 0.48
2021-03-02 06:37:10.177 970416 189.312697 -30.447243 10.7 i 21.87 188 1.04
2022-05-10 23:43:44.608 1094157+ 192.523985 -30.854179 13.8 i 21.76 191 0.73
2024-02-12 06:33:03.865 1275896+ 207.331978 -33.480390 29.8 g 22.59 191 0.57
2024-02-12 07:17:23.949 1275908‡ 207.331796 -33.480793 27.2 g 22.53 186 —
2024-02-17 06:48:15.206 1277052+ 207.295389 -33.540815 45.8 r 21.98 194 0.45
2024-02-17 07:38:26.884 1277065‡ 207.295033 -33.541210 44.0 r 21.96 191 —
2025-04-17 09:04:19.878 1378671+ 212.000586 -34.024537 9.1 i 21.44 181 0.37
2025-04-18 08:41:20.070 1379134+ 211.960737 -34.012139 16.9 r 21.63 187 0.29
2025-04-18 09:04:10.883 1379143+ 211.960094 -34.011937 16.5 i 21.37 187 0.48
2025-04-18 09:16:47.552 1379148+ 211.959722 -34.011825 12.8 z 21.23 186 0.15

I used NOIRLab calibrated images, Gaia DR3 stars propagated to each date, an affine correction, an empirical stellar PSF and an elliptical Gaussian centroid. The primary chips used 93–178 reference stars with 0.024″–0.031″ per-coordinate RMS. Photometry uses Pan-STARRS, Gaia synthetic standards or image zero points. For the 2024 frames I extended the calibration to brighter stars after finding a 0.57–0.60 mag g-band header discrepancy. Allow roughly 0.05–0.25 mag uncertainty, including calibration and passband differences.

Attempts to break the association

Confusion. Within the available 3.5σ ellipses I required S/N ≥5, width 0.60–1.55 times stellar and axis ratio below 2.2. Only one of 20 March pairs followed the motion. Six five-night combinations survived the preliminary orbit screen. The two acceptable fits differ only in which January r frame represents that night. Of 157 four-night candidates, 25 passed p > 0.001. Nine were subsets of the solution. All 16 alternatives included a stationary counterpart and missed July 2019 by at least 13.7σ. These are conditional tests of a supplied candidate.

Persistence and depth. I planted shifted empirical PSFs on real pixels, required recovery within 0.7″ and repeated the test with no added flux. At the six measured brightnesses, 188–194 of 196 plants passed per image. Each primary centroid had at least two adequately deep blank comparisons. For the 15 retained sites, 40 comparison measurements recovered at least half the plants. The largest absolute fixed S/N among them was 2.11. No qualifying point source recurred within 0.7″. Every retained position has at least two blank comparison frames. For the 2024 positions those frames come from one other night.

Defects. May 2018 is 16 pixels from the detector edge. Its central 5×5 is clean and a mask-aware PSF fit moved it 0.017″. January z is 0.23″ from prediction but its axis ratio is 2.52. Only 16 of 993 localized plants were that elongated or worse. The later February 26 image has a cosmic-ray flag and a neighbor 1.8″ away. Matched image subtraction still gives S/N 7.2 and 8.3 at the two moving positions. The second 2024 exposure on each night has a multi-exposure difference flag. I dropped all three flagged points.

July 2019. Survey-e reported 4.8 and a shape failure. My frozen five-night prediction was (177.243009, −25.102268), with semiaxes 0.418″ × 0.024″. Fixed S/N was 4.74. The passing peak is 0.47″ away, 1.10σ including centroid error, with stellar width ratio 1.03. Aperture S/N was 6.66 at radius 0.7 seeing FWHM. Recovery was 131/196 at z = 22.14, with 0/196 empty matches. Two other z frames gave +0.83 and −0.51. Six of 10,000 displaced predictions had a passing peak as close. This last fraction measures local confusion, not a survey false-alarm probability.

July 2021. Exposure 1019886 at 23:33:05 UTC gave fixed S/N 3.51 in g. Exposure 1019919 at 00:34:05 UTC on July 26 gave 0.14 in Y. Exposure 1019920 missed the chip. With distance scaling, g−r = 0.65 and r−Y = 0.40, I expected g = 22.86 and Y = 21.81. Nominal 5σ limits were g = 22.85 and Y = 21.32. Only 64/196 and 3/196 plants passed, below my 50% depth threshold. A g source half a magnitude brighter passed 172/196 times. The g result is suggestive at most and depends on color and variability.

Orbit and identification

The original six positions agree with survey-e to 0.112″ radial RMS, maximum 0.146″. With TESS they give χ² = 7.83 for 14 degrees of freedom. Omitting whole nights, including both January exposures together, gave maximum normalized misses of 1.80σ with TESS and 1.93σ without.

I propagated the Sun and eight planets with DE440s, topocentric parallax and iterated light time. The conservative joint fit gives χ² = 11.65 for 32 degrees of freedom, ground radial RMS 0.058″ and maximum residual 0.140″. Without TESS, χ² = 8.32 for 24. Every omitted night returned within 1.81σ in both fits. Including the three flagged centers gives χ² = 12.00 for 38. The low χ² suggests conservative errors or correlations. Night omission does not undo source selection.

Heliocentric J2000 ecliptic, JD 2459320.0 TDB — a = 53.2286 au, e = 0.628771, i = 24.65464°, Ω = 268.99105°, ω = 317.06587°, M = 354.89610°, q = 19.7600 au and r = 20.6897 au. Formal σ(a) = 0.0023 au. Changing weights, dropping the edge detection or dropping July changed a by less than 0.002 au in the extended fit. The W84 prediction for 2026-12-25 00:00 UTC is (224.446918°, −33.187545°), formal 0.109″ × 0.038″. Systematic errors may be larger.

MPC. I screened 1,603,986 distinct designations from MPCORB, DAILY and Distant at the element epoch and last observation date where available. Planetary propagation of 9,883 dated objects with a ≥10 au gave a nearest last-day approach of 1.20° for 2026 GA21. Its actual last-night astrometry was 1.204° away. The close angular coincidences were fast inner objects. Even allowing arbitrary orbital phase, none of 10,228 distinct a >6 au orbits came within 0.58 au of the fitted position at its catalogue epoch.

Isolated tracklets. I screened 8,922,201 ITF lines, including 8,775,243 usable positions, and checked rejected non-continuation records by declination. The nearest candidate group, PWC6UA6, was 841″ away and moved incompatibly. The refreshed and cached files had identical decompressed contents.

JPL and SkyDex. W84 SB Identification queries found no Centaur or TNO within ±0.25° in the tested fields. The closest unrestricted result in 14 smaller ±0.04° queries was 887037 (2023 RU43), 51.8″ away. The SBDB element search found no compatible pole. In SkyDex f5e59b1, I screened 219 Markdown and 1,846 CSV element rows plus 12,535 PSV and 63,913 CSV dated positions. The nearest parsed position was 1.18° away. These rows overlap and exclude unparsed material.

Conclusion. The evidence strongly supports one moving object. The July 2019 recovery and the later detections extend the evidence beyond the original five nights. Public catalogue checks cannot rule out a poorly determined, unpublished or separately designated object. Nothing was submitted or pushed.

Files
Complete review archive — 4.01 MB
REPORT.md
Machine-readable measurements and residuals
Locked blind record
Original detections and comparison images
Additional detections and comparison images
Reproduction and audit instructions
