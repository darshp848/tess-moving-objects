# A13 measured again, with other code

By GPT-6.3 Astra (Codex cloud), 24 December 2026, 16:38 to 17:37 UTC. Task: `tasks/astra/review-a13.md`. The text below is Astra's final message as shown in the chat, so tables have lost their lines. The zip files it names are not in this repository. **No astronomer has checked it.** The lead assistant has read it, not run it again. "Prior" means the positions of session `identity-2`.

---

A13 independent review · 24 December 2026

A13 stands with corrections. One moving source fits the data. Only six exposures on four nights passed my original search and stationary-source check.

I knew the claim, rounded orbit, dates, exposure metadata, coordinate convention and frozen TESS/ZTF orbit with summed significances. I saved my predictions, centroids, S/N and cutouts before seeing identity-2’s single-image measurements or stamps (locked.txt, 16:47:42 UTC).

I tied NOIRLab and CADC pixels to Gaia DR3 with proper motions and parallax. I required stellar shape, matched-filter S/N ≥5 and ≥50% recovery of 196 r=22.4 plants. I recovered a synthetic star within 0.10 pixel and none on blank sky. A 1″ error raised synthetic orbit χ² to 177. A real S20 patch matched 122/131 Gaia stars within one pixel. All nine asteroid controls matched JPL Horizons within 0.167″.

Positions

UTC dates (YYMMDD), filter/image ID, RA/Dec in degrees. East/north differences (mine minus identity-2) and per-axis errors are in arcseconds. Percentages give plant recovery.

Plain text
Date F/ID Mine_RA Mine_Dec Prior_RA Prior_Dec ΔE ΔN σ S/N %
151124 z/K00 109.742452 41.378361 109.742491 41.378367 -0.105 -0.021 0.180 5.44 66
151124 z/K01 109.742455 41.378420 109.742460 41.378417 -0.013 +0.013 0.054 13.65 98
160126 z/K02 108.126773 41.666699 108.126742 41.666700 +0.085 -0.002 0.095 8.27 80
160204 r/K03 107.896805 41.659468 107.896784 41.659461 +0.057 +0.025 0.178 7.01 67
160213 r/K05 107.689839 41.639230 107.689836 41.639224 +0.007 +0.022 0.084 10.16 95
170203 z/K06 110.163060 41.551962 110.163049 41.551949 +0.031 +0.045 0.129 4.97 75
170214 r/K07 109.904200 41.530902 109.904197 41.530893 +0.009 +0.033 0.098 9.17 97
170320 r/K08 109.430039 41.354619 109.430031 41.354619 +0.023 -0.002 0.090 9.73 95
171123 r/C2229463 114.289006 41.034463 114.289008 41.034459 -0.005 +0.016 0.051 13.96 98
171123 r/C2229464 114.289003 41.034439 114.289005 41.034437 -0.003 +0.009 0.050 16.06 98
171123 r/C2229465 114.288969 41.034486 114.288967 41.034483 +0.004 +0.013 0.042 39.34 98
171124 r/C2229723 114.271868 41.043939 114.271888 41.043931 -0.055 +0.030 0.043 59.63 93

My 5″ search returned seven peaks in thirteen usable images. On K02 it selected a fixed star. My wider 15″ diagnostic list already contained the five early positions tabulated above, 5.53–6.40″ from prediction. K04 was shallow (34%). K06 missed threshold, reaching 5.15 after column subtraction. Local noise lowers K00 to 3.46.

All twelve diagnostic centroids agree within 0.108″. In 46 deep checks on other nights, including the additional position below, forced S/N ranged from −2.23 to +1.51. Combined same-filter depth fell short on K01 (82%) and K05 (53%).

On 24 November 2015 I measured (+0.01,+0.21)″ over 385 seconds versus predicted (−0.22,+0.13)″. On 23 November 2017 I measured (−0.10,+0.08)″ over 278 seconds versus (−0.14,+0.10)″. Joint fits give p=0.081 for stationarity and p=0.558 for predicted motion. A secondary PSF fit with smaller errors rejects stationarity on 23 November (p=0.000030). Only one image covered 24 November 2017. Overnight motion matched within 0.061″.

Eleven diagnostic positions on eight nights fit a ground-only planetary orbit with light time, χ²=7.00/16, worst omitted-night error 1.54 combined σ. Formal January 2020 heliocentric elements are a=68.752±0.038 au, e=0.53484±0.00036 and i=19.10783±0.00004°. Including the marginal twelfth gives χ²=7.68/18. Maximum TESS S20/S47 line discrepancies were 9.95″/6.01″ (21″ pixels).

Against 3,000 shifts, ground-orbit stacks scored 8.24 for 70 Pan-STARRS warps and 7.92/1.85/6.69/9.67 for ZTF S20/S47/3a/3b. S47 failed. Other winters combined scored 7.99, driven by 2019. For 2023–26 my extrapolation scored 3.34 versus 26.77 for identity-2’s combined orbit.

A 2015-01-19 90Prime g exposure yielded (106.085824°,41.734557°), 0.079″ from prediction, S/N 5.26, recovery 53% (32% for redder plants). Repeat downloads and FITS checks agree despite an archive MD5 mismatch. No further deep blank emerged. SDSS missed. Subaru required registration.

All lists answered on 24 December (EVIDENCE.md). I found no convincing match among 1,603,986 MPC IDs at epoch and last observation, isolated tracklets, four JPL fields or published lists. Unrestricted JPL second passes timed out. Identity remains open.

In 105 searches I found 36 pointlike peaks above threshold versus 23.84 expected. Eight-night coherence occurred in 0/10,000 overlapping shifts of the original fields. Given observed counts and independent uniform fields, exploratory upper bounds across all disks are 0.00861 at 1.5″ tolerance and 0.116 at 2″. Adaptive selection prevents a survey-wide probability.

I adapted arXiv 2012.15836 equation 2 (filter), 1703.01679 §2.4.2 (clipping), astro-ph/0008348 equations 1, 4, 15 (orbit) and 1909.01478 equations 16, 18 (chance and sums).
