# Positions of A2, A13, A14 measured a second time

By GPT-6.3 Astra (Codex cloud), 24 December 2026, 21:00 to 21:58 UTC. The text below is Astra's final message as shown in the chat, so tables and formulas have lost their layout. The files it names are not in this repository. It worked without opening the branches `mpc-1`, `mpc-2` and `mpc-3`, where Claude models measured the same images. **No astronomer has checked it. Nothing was sent to the Minor Planet Center.** The comparison of both is in `cloud-mpc-comparison.md`.

---
A2 — ready to report. 16 positions on 14 nights. A fast asteroid confirms the Pan-STARRS time conversion. The seven SDSS and DECam positions alone fit to 0.068″ radial RMS.

A13 — ready with a timing doubt. 12 positions on nine nights. The four Mayall archive midpoints use approximate start times. A second header clock differs by 1.10–2.08 seconds. This shifts the predicted place by less than 0.002″.

A14 — ready with a linkage doubt. 21 primary positions on five nights plus one supplemental position on a sixth night. One Mt Lemmon exposure in 2021 strongly constrains the orbit. I found it using the approximate place from a nightly stack. The 21 CFHT and Bok positions alone fit to 0.038″ RMS but predict that exposure 56.3″ away, a 1.33σ difference given their extrapolation uncertainty.

No matching known object or isolated tracklet emerged for any of the three. These are recommendations for human review. No astronomer has checked this work. Nothing was submitted, pushed or sent.

I measured 54 individually claimed exposures and retained 49. Of four additional Mt Lemmon stack contributors listed at S/N ≥5, only A14’s 2021 exposure passed individually. The table gives all 50 positions. For A14, its residuals use the 22-position fit. The primary 21-position fit is preserved in base/. I used no stack positions, TESS priors or residual clipping in the reported fits.

Single exposures

Positions are ICRS. E is ΔRA × cos Dec and N is ΔDec. Errors are 1σ. O−C means measured minus computed. Gaia counts include only stars retained in the plate fit. Magnitudes use same-image stars with Pan-STARRS DR2 photometry in the same band. The unfiltered frame has no magnitude. Image identifiers are abbreviated as in the archive lists. Full filenames are in images.csv and the MPC station entries are in codes_used.txt.

Object Image Station UTC middle RA ° Dec ° σ E/N ″ S/N Mag ± error Gaia N (E/N RMS ″) O−C E/N ″
A2 frame-r-008116-3-0035 645 2009-10-18T03:55:17.314Z 327.6189637 +24.2829475 0.056/0.056 17.68 r 21.92±0.07 174 (0.007/0.009) +0.002/-0.017
A2 frame-r-008142-1-0033 645 2009-11-10T01:16:26.053Z 327.5677013 +23.5985963 0.069/0.067 12.50 r 21.85±0.09 170 (0.010/0.010) -0.022/-0.021
A2 1924.043.wrp.r.55424_41368 F51 2010-08-16T09:56:02.564Z 334.2839324 +25.9959342 0.086/0.086 7.33 r 21.50±0.15 173 (0.022/0.019) +0.005/+0.167
A2 1924.043.wrp.i.55429_38207 F51 2010-08-21T09:10:33.700Z 334.1078068 +25.9456874 0.121/0.121 6.07 i 21.09±0.18 172 (0.025/0.021) +0.063/-0.114
A2 1924.036.wrp.i.55455_25271 F51 2010-09-16T06:04:17.326Z 333.2077707 +25.4940062 0.109/0.109 6.65 i 21.28±0.17 173 (0.019/0.014) +0.134/-0.019
A2 1925.045.wrp.r.55822_30269 F51 2011-09-18T07:16:12.134Z 338.0046867 +25.6070152 0.074/0.075 8.00 r 21.97±0.14 174 (0.014/0.014) -0.043/-0.080
A2 1925.045.wrp.r.55822_31466 F51 2011-09-18T07:33:27.668Z 338.0042902 +25.6067769 0.071/0.071 8.21 r 21.99±0.14 174 (0.010/0.013) -0.024/+0.022
A2 1928.038.wrp.z.56468_54662 F51 2013-06-25T13:07:38.030Z 349.4798717 +25.5479113 0.117/0.117 5.32 z 21.10±0.21 170 (0.020/0.023) -0.025/-0.006
A2 1927.033.wrp.r.56558_29948 F51 2013-09-23T07:11:35.585Z 347.3279651 +25.3446025 0.082/0.082 6.86 r 21.70±0.16 173 (0.020/0.021) +0.097/+0.060
A2 1927.033.wrp.r.56558_31067 F51 2013-09-23T07:27:42.079Z 347.3275449 +25.3443144 0.088/0.088 6.40 r 21.67±0.17 173 (0.014/0.019) -0.033/-0.104
A2 1927.015.wrp.i.56589_23764 F51 2013-10-24T05:42:34.670Z 346.4675541 +24.5456442 0.126/0.126 5.31 i 21.53±0.21 173 (0.015/0.016) -0.143/+0.206
A2 c4d_180902_061924 W84 2018-09-02T06:20:04.528Z 9.6792024 +23.0458064 0.069/0.069 14.32 z 21.44±0.08 87 (0.007/0.014) -0.038/-0.069
A2 c4d_181013_032906 W84 2018-10-13T03:30:02.747Z 8.3890904 +22.4083053 0.075/0.075 16.59 r 21.92±0.07 139 (0.016/0.024) +0.008/-0.014
A2 c4d_181015_015027 W84 2018-10-15T01:52:32.671Z 8.3267988 +22.3672894 0.091/0.091 11.91 z 21.36±0.10 90 (0.014/0.022) +0.068/+0.146
A2 c4d_231025_031208 W84 2023-10-25T03:12:53.866Z 26.0895340 +17.8427615 0.121/0.121 7.13 i 21.71±0.16 66 (0.014/0.011) +0.018/-0.045
A2 c4d_241109_023556 W84 2024-11-09T02:36:41.846Z 28.7928932 +16.6083951 0.059/0.059 16.40 i 21.99±0.08 107 (0.010/0.017) -0.008/+0.001
A13 k4m_151124_084104 U90 2015-11-24T08:42:03.052Z 109.7425063 +41.3783744 0.134/0.134 6.45 z 22.00±0.17 172 (0.020/0.019) -0.063/-0.021
A13 k4m_151124_084729 U90 2015-11-24T08:48:28.053Z 109.7424541 +41.3784188 0.059/0.059 13.73 z 21.94±0.09 141 (0.006/0.006) +0.012/+0.008
A13 k4m_160126_063207 U90 2016-01-26T06:32:50.052Z 108.1267550 +41.6667031 0.084/0.085 8.72 z 21.88±0.13 172 (0.010/0.009) +0.014/+0.021
A13 ksb_160204_050339 V00 2016-02-04T05:04:56.475Z 107.8967862 +41.6594824 0.145/0.151 7.77 r 22.27±0.14 169 (0.016/0.012) -0.078/+0.083
A13 ksb_160213_040436 V00 2016-02-13T04:05:43.005Z 107.6898342 +41.6392228 0.086/0.086 9.59 r 22.62±0.12 172 (0.006/0.008) +0.014/-0.064
A13 k4m_170203_051656 U90 2017-02-03T05:19:01.053Z 110.1630571 +41.5519544 0.096/0.096 6.40 z 22.07±0.17 164 (0.010/0.011) -0.052/+0.045
A13 ksb_170214_043324 V00 2017-02-14T04:35:19.377Z 109.9042085 +41.5308986 0.103/0.106 7.83 r 22.56±0.14 167 (0.009/0.015) +0.076/+0.037
A13 ksb_170320_025939 V00 2017-03-20T03:00:35.055Z 109.4300115 +41.3546181 0.087/0.087 9.51 r 22.63±0.12 168 (0.013/0.016) -0.010/-0.056
A13 2229463p T14 2017-11-23T11:38:36.498Z 114.2890125 +41.0344626 0.057/0.057 15.18 r 22.60±0.08 116 (0.008/0.011) -0.009/+0.052
A13 2229464p T14 2017-11-23T11:39:48.252Z 114.2890012 +41.0344371 0.056/0.056 17.99 r 22.36±0.07 116 (0.008/0.009) -0.003/-0.067
A13 2229465p T14 2017-11-23T11:43:14.770Z 114.2889649 +41.0344813 0.052/0.052 48.15 r 22.45±0.04 101 (0.006/0.004) +0.002/+0.016
A13 2229723p T14 2017-11-24T13:33:53.451Z 114.2718870 +41.0439296 0.051/0.052 46.73 r 22.45±0.04 112 (0.003/0.005) +0.008/+0.000
A14 1147808p T14 2009-12-13T06:07:29.484Z 28.9817583 +16.7437768 0.061/0.061 9.49 z 22.49±0.12 55 (0.010/0.017) +0.007/+0.040
A14 1147809p T14 2009-12-13T06:11:17.754Z 28.9816769 +16.7437521 0.062/0.063 8.88 z 22.41±0.13 57 (0.012/0.019) -0.036/+0.010
A14 1147811p T14 2009-12-13T06:18:55.561Z 28.9815514 +16.7437236 0.057/0.057 11.79 z 22.26±0.10 52 (0.011/0.018) +0.010/+0.026
A14 1147812p T14 2009-12-13T06:22:49.772Z 28.9814813 +16.7437045 0.060/0.060 9.90 z 22.43±0.12 57 (0.010/0.020) +0.012/+0.017
A14 1147813p T14 2009-12-13T06:27:56.222Z 28.9814007 +16.7436806 0.053/0.053 24.60 r 22.81±0.06 55 (0.010/0.018) +0.054/+0.010
A14 1147814p T14 2009-12-13T06:31:44.327Z 28.9813184 +16.7436699 0.053/0.053 24.82 r 22.83±0.06 56 (0.012/0.020) +0.009/+0.031
A14 1147816p T14 2009-12-13T06:39:25.142Z 28.9811935 +16.7436397 0.056/0.056 18.41 r 22.79±0.07 52 (0.011/0.020) +0.060/+0.041
A14 1147817p T14 2009-12-13T06:43:13.948Z 28.9811053 +16.7436098 0.058/0.058 16.68 r 22.72±0.07 58 (0.014/0.022) -0.006/-0.007
A14 1148015p T14 2009-12-14T05:20:21.858Z 28.9576622 +16.7378359 0.055/0.055 23.34 r 22.66±0.06 56 (0.011/0.017) -0.012/-0.027
A14 1148016p T14 2009-12-14T05:24:10.069Z 28.9575907 +16.7378334 0.054/0.055 23.14 r 22.75±0.06 57 (0.013/0.021) -0.027/+0.020
A14 1148017p T14 2009-12-14T05:27:59.106Z 28.9575270 +16.7378083 0.053/0.053 25.58 r 22.72±0.06 57 (0.013/0.019) -0.015/-0.014
A14 1148018p T14 2009-12-14T05:31:47.975Z 28.9574633 +16.7377972 0.054/0.054 25.20 r 22.75±0.06 53 (0.012/0.026) -0.003/+0.003
A14 1148019p T14 2009-12-14T05:35:42.492Z 28.9573935 +16.7377799 0.052/0.053 30.56 r 22.69±0.05 56 (0.011/0.019) -0.006/-0.001
A14 1148020p T14 2009-12-14T05:40:46.359Z 28.9573024 +16.7377502 0.055/0.055 15.36 z 22.35±0.08 56 (0.010/0.015) -0.013/-0.033
A14 1148021p T14 2009-12-14T05:44:36.235Z 28.9572288 +16.7377269 0.055/0.056 14.78 z 22.36±0.08 57 (0.012/0.018) -0.034/-0.060
A14 1148022p T14 2009-12-14T05:48:24.451Z 28.9571797 +16.7377230 0.054/0.054 16.19 z 22.29±0.08 57 (0.012/0.019) +0.028/-0.017
A14 1148023p T14 2009-12-14T05:52:13.221Z 28.9570957 +16.7377066 0.055/0.055 15.89 z 22.26±0.08 52 (0.010/0.018) -0.030/-0.020
A14 1148024p T14 2009-12-14T05:56:02.305Z 28.9570365 +16.7376940 0.054/0.054 16.11 z 22.38±0.08 56 (0.011/0.021) -0.002/-0.008
A14 ksb_181212_094433 V00 2018-12-12T09:46:38.343Z 94.7058705 +48.0272279 0.069/0.069 17.43 r 21.78±0.07 163 (0.020/0.013) -0.056/+0.048
A14 ksb_181213_075822 V00 2018-12-13T08:00:27.248Z 94.6399469 +48.0380189 0.090/0.090 15.73 r 21.71±0.08 167 (0.012/0.020) +0.070/-0.001
A14 ksb_181214_061717 V00 2018-12-14T06:18:48.437Z 94.5732957 +48.0483634 0.071/0.071 18.29 r 21.70±0.07 168 (0.012/0.016) +0.014/-0.043
A14 g96_20210114_2b_n47037_01_0004.arch G96 2021-01-14T06:47:47.552Z 116.3337430 +48.1305331 0.273/0.261 5.82 — 85 (0.051/0.057) -0.009/-0.067
Exclusions
A2 — 1924.043.wrp.r.55424_42331 measured 4.89σ, 1924.043.wrp.i.55429_38061 4.59σ and 1927.024.wrp.r.56571_26616 4.94σ. All fell below 5σ. The last also failed the width fit.
A14 — 1147810p and 1147815p measured 6.27σ and 6.40σ but were 1.86 and 3.28 times the stellar width. The latter also left a second positive residual.
A2 — g96_20230916_2b_n18012_01_0003.arch measured 4.42σ and had only one usable comparison night.
A13 — g96_20201219_2b_n40043_01_0001.arch had a 10.09σ peak that recurred at 3.83–12.12σ on four other nights. I could not isolate the moving source.
A14 — g96_20220220_2b_n47040_01_0001.arch measured 4.23σ. It lies 0.025″ from the prediction, but fails the single-image threshold.
A14 — I checked six further exposures at fixed predicted positions. All were below 5σ and excluded. For g96_20210114_2b_n47037_01_0001.arch, g96_20210114_2b_n47037_01_0002.arch and g96_20210114_2b_n47037_01_0003.arch the scores were 2.45, 0.13 and 3.99. For g96_20220220_2b_n47040_01_0002.arch, g96_20220220_2b_n47040_01_0003.arch and g96_20220220_2b_n47040_01_0004.arch they were 4.27, 1.96 and 2.39.
Measurement and timing

I fetched all branches and left the three restricted branches unopened. I used approximate acquisition positions on a 4″ grid. I recorded the rule locally and clarified the wider A13 search after inspecting two fields. I locked the 54 measurements and exclusions at 21:17:53 UTC before comparing exact positions. SHA-256 of positions.csv is 379abb814aebb1bf74c4a461eae32fa7f882475c37cdcc062082ee4877b19ebe. After locking, I replaced general Maunakea code 568 with the MPC’s specific CFHT code T14 and refitted. For Mt Lemmon I had already seen the stack evidence. I locked a trial at the primary orbit predictions, then used rounded stack locations. I locked G96box.csv at 21:26:34 UTC with SHA-256 69f3fa1bb35d9d4e109537876b0eb103ef07e8705b8d2f2b5741bf7bed041dd5.

I propagated Gaia DR3 proper motions and parallaxes to the observation dates. I fitted each image’s stellar profile over a sloping sky. The cuts required S/N ≥5, width 0.6–1.6 times stellar, at least 15 Gaia stars, no evident blend, edge or artifact, and no persistent source on two or more other nights of comparable depth. Some comparison filters differ. Errors combine centroid uncertainty, plate uncertainty of at least 0.010″ and a 0.050″ floor in quadrature. Same-template plants passed the signal, width and residual tests in 3,638 of 4,000 trials, including 50 of 80 on the 2021 frame. This tests recovery conditional on position and sky quality.

Outside A14’s CFHT set, the retained original positions agree with the earlier measurements within 0.078″. The CFHT differences reach 0.372″. Repeating a straight plate fit on the smaller field with Legacy Surveys stars reproduces the differences to a median 0.024″. I kept the wider Gaia distortion solution without averaging. For 1148021p, 36 of 1,600 extra plants were at least as elongated. Omitting it changes the fitted places by at most 0.015″.

Times are printed to milliseconds. Actual accuracy varies. SDSS uses the r-band drift-scan row time. Pan-STARRS uses TAI converted to UTC, 34–35 seconds earlier than the notes. NOIRLab uses dateobs_center. CFHT in 2017 uses shutter open and close, about 2.4 seconds later than nominal. In 2009 those shutter fields are zero, so I used UTC start plus half the measured exposure. The shutter delay remains uncertain. Mt Lemmon uses its corrected central MJD.

Same-exposure asteroid offsets from JPL Horizons and approximate 3σ clock sensitivity were 0.033″ and 40 s for A2 (261573), 0.033″ and 54 s for A13 (418343), and 0.036″ and 28 s for A14 (641167). Additional checks gave 0.027″ and 5 s on Pan-STARRS (162510) and 0.024″ and 20 s on the Mt Lemmon frame (300453).

Orbits and identity

I fitted six state components per object with solar and planetary gravity, topocentric observers and light time. Heliocentric elements are J2000 ecliptic a in au, e, i, Ω, ω and M at JD TDB. Hᵣ assumes 0.14 mag per degree of phase. I withheld each UTC night in turn. residuals.csv gives all withheld predictions.

A2 spans 5,501 days. At JD 2457873.5 the elements are 33.06085, 0.360011, 38.74240°, 218.53551°, 105.10379°, 19.64493°. Hᵣ ≈ 8.25. Radial RMS 0.111″. Largest withheld error 0.262″.
A13 spans 731 days. At JD 2457716.5 the elements are 69.85716, 0.541714, 19.11159°, 27.45653°, 139.42674°, 342.81927°. Hᵣ ≈ 6.52. Radial RMS 0.061″. Largest withheld error 0.129″.
A14’s 21 primary positions span 3,288 days. At JD 2456822.5 the elements are 27.14896, 0.451718, 24.87553°, 25.62079°, 75.21265°, 346.41737°. Hᵣ ≈ 9.90. Radial RMS 0.038″. Largest withheld error 0.267″.
With Mt Lemmon, A14 spans 4,050 days. At JD 2457203.5 the elements are 27.11628, 0.451482, 24.88636°, 25.64224°, 75.43689°, 348.96822°. Hᵣ ≈ 9.90. Radial RMS 0.043″. Apart from the 2021 holdout, the largest withheld error is 0.131″.

As a separate linkage check I used the 22-position fit to predict 2022 without fitting any 2022 images. The three extra exposures scored 4.98 together, summing their fixed-position scores and dividing by √3. Of 1,952 shifted tracks, 22 scored at least as high. After screening for fixed sources on other nights, none of the 1,803 remaining shifts did. This supports the linkage. The stack was already known, so the rank cannot give a blind false-alarm probability.

Two TESS tracks per object agree within 8.3″, 9.9″ and 6.4″ respectively. Adding them at low weight gives ground RMS values of 0.111″, 0.062″ and 0.045″. Without Mt Lemmon the A14 prediction differs from the later TESS track by up to 92″.

I checked the orbit code against Varuna and Chiron. The largest offset from Horizons was 0.045″. I searched the 24 December 2026 MPC orbit file and daily update, including numerical propagation of 10,577 and 27 orbits reaching 7 au. I screened 8,868,455 isolated MPC observations and compared position and motion for 1,029 distinct nearby groups. The closest points were 137″, 311″ and 257″ away, with motion differences of 29, 23 and 64″/hour. The same search recovered all three control tracklets for A6 and A7.

SkyBoT covered all 50. The nearest returns for A2, A13 and A14 were 135″, 55″ and 387″ away. JPL identification returned results for 50 of 50 retained exposures. Most JPL queries used approximate Centaur and trans-Neptunian positions. I also checked public SkyDex data, 11,018 OrbitSift positions and 2,194 Giorgi orbits. Partial catalogues and poorly determined short arcs limit any claim of uniqueness. All nine station drafts passed the official ADES schema check offline.

REPORT.md · Measurement table CSV · Complete package with code, locks, orbit fits and offline drafts — 1.39 MB

3:56 PM
