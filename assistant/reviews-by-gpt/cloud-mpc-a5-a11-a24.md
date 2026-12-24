# Positions of A5, A11, A24 measured a second time

By GPT-6.3 Astra (Codex cloud), 24 December 2026, 21:00 to 21:58 UTC. The text below is Astra's final message as shown in the chat, so tables and formulas have lost their layout. The files it names are not in this repository. It worked without opening the branches `mpc-1`, `mpc-2` and `mpc-3`, where Claude models measured the same images. **No astronomer has checked it. Nothing was sent to the Minor Planet Center.** The comparison of both is in `cloud-mpc-comparison.md`.

---
A5 — Ready to report. 15 positions on 9 nights. The largest shift from subtracting a nearby bright star in the three disputed images was 0.016″. I would use all 15.

A11 — Ready with a named doubt about the 2014 link. 5 positions on 4 nights. The single 2014 exposure anchors a 33-day arc in 2018. The image and the independent TESS check support the association. The five positions alone give a weak prediction outside that arc.

A24 — Ready to report. 31 positions on 19 nights. I exclude the strong 18 November 2021 detection because two other nights show light at the same sky position.

I found no compatible known orbit or outside tracklet. SkyBoT returned HTTP 403 on a known-asteroid test, so that check remains open. These are recommendations for human review. I made no submission, push or contact.

Full review package, 3.2 MB · REPORT.md · Position CSV · Offline image viewer · Withheld nights · Exclusions

Measurements

I fetched all branches and followed the second-measurement instructions on main at afc6cd5. I did not open mpc-1, mpc-2 or mpc-3. This was a targeted remeasurement. I used the named notes for the exposure inventory and coarse pointing, rounding positions to a 6″ coordinate grid. A5 and A24 used the earlier orbits for pointing, A11 the earlier coordinates. I knew the claim and selection history.

I locked the rule at 21:03:31 UTC and the measurements at 21:25:41 UTC on 24 December 2026 before comparing the numbers. The read-only record blind.json has SHA-256

18763e56fdf38eb01cbc3f4b7fd011e70316637d14eae9cd2575323ce57546df

The lock is local, with no external timestamp. Of 77 exposures, 74 yielded diagnostic peaks, 52 passed provisionally and 51 survived the controls. No retained centroid was changed or averaged.

I fit a translated stellar profile from the same chip plus a tilted sky to calibrated DECam pixels from NOIRLab or the Legacy Surveys CCD archive. I corrected the image solution with Gaia DR3 positions propagated using proper motion and parallax. Clipped star scatter ranged from 0.004–0.021″ east and 0.005–0.050″ north. Errors combine the centroid uncertainty, at least 0.60 seeing FWHM/S/N, the local plate uncertainty and a 0.035″ floor in quadrature. S/N uses local filtered noise and source photon noise.

I required S/N ≥5, width 0.60–1.55 times stellar, axial ratio <2.2, ≥15 Gaia matches, a clean core, an isolated profile, clearance of at least 15 pixels and three seeing widths, and two blank nights. A blank required expected S/N ≥5 from stellar flux ratios, absolute forced S/N <3.5 and no ≥5σ peak within 0.7″. Some controls use different bands, so depth depends on color.

In 100 isolated source injections per provisional detection, the median fractions passing S/N, position and shape were 100%, 100% and 97% for A5, A11 and A24. The weakest cases recovered 57–58%.

Image names are the unique DECam stems. The CSV gives full filenames, chips, programs, exposure numbers, star scatter and magnitude errors. Coordinates are ICRS degrees. Errors and observed-minus-computed residuals are in arcseconds east (ΔRA cos Dec) and north (ΔDec). A dash means no same-band Pan-STARRS DR2 calibration. The viewer shows the measurement and two controls for each row. I used at least five standards on the chip and made no VR conversion.

Object Image Stn UTC middle RA ° Dec ° σE, σN ″ S/N Mag Gaia O−C E, N ″
A5 c4d_150308_025451 W84 2015-03-08T02:52:48.660Z 109.0335565 +8.6329113 0.059, 0.059 14.20 — 477 +0.032, +0.054
A5 c4d_150308_025752 W84 2015-03-08T02:55:47.353Z 109.0335372 +8.6329032 0.060, 0.060 14.20 — 489 +0.031, -0.005
A5 c4d_160303_024959 W84 2016-03-03T02:47:52.908Z 110.0576308 +7.9088582 0.054, 0.054 18.27 — 473 -0.040, -0.011
A5 c4d_160303_025255 W84 2016-03-03T02:50:51.471Z 110.0576141 +7.9088641 0.055, 0.055 17.93 — 465 -0.021, -0.020
A5 c4d_190222_032247 W84 2019-02-22T03:23:22.283Z 113.1181297 +5.7167334 0.064, 0.064 8.96 21.81 z 211 -0.028, -0.010
A5 c4d_190222_033433 W84 2019-02-22T03:35:08.005Z 113.1180287 +5.7167555 0.060, 0.060 9.04 21.91 z 220 +0.029, -0.064
A5 c4d_191211_083330 W84 2019-12-11T08:35:43.699Z 115.4069776 +4.8741841 0.071, 0.071 10.34 21.85 z 450 +0.037, -0.053
A5 c4d_191211_083824 W84 2019-12-11T08:40:03.770Z 115.4069073 +4.8741993 0.078, 0.078 8.55 21.82 z 172 -0.044, +0.030
A5 c4d_200131_040102 W84 2020-01-31T04:01:17.869Z 114.4652471 +4.9013387 0.132, 0.132 5.74 22.72 g 198 -0.171, -0.016
A5 c4d_200203_055720 W84 2020-02-03T05:57:35.342Z 114.4088844 +4.9119061 0.072, 0.072 9.44 22.32 g 222 -0.014, -0.021
A5 c4d_200203_055819 W84 2020-02-03T05:58:34.661Z 114.4088797 +4.9119209 0.046, 0.046 16.95 21.86 r 230 +0.014, +0.023
A5 c4d_200317_031814 W84 2020-03-17T03:18:53.671Z 113.8399722 +5.1123368 0.044, 0.044 20.27 22.12 r 228 +0.012, -0.027
A5 c4d_200317_032001 W84 2020-03-17T03:20:35.529Z 113.8399597 +5.1123676 0.048, 0.048 17.76 22.13 r 213 -0.002, +0.062
A5 c4d_230123_064701 W84 2023-01-23T06:47:46.498Z 117.5560892 +2.6802514 0.052, 0.052 16.76 22.41 g 175 +0.014, +0.013
A5 c4d_230128_062242 W84 2023-01-28T06:23:27.133Z 117.4606010 +2.6952243 0.058, 0.058 15.00 22.32 g 187 -0.010, -0.008
A11 c4d_140813_095040 W84 2014-08-13T09:48:38.391Z 27.1385696 +29.4040135 0.055, 0.055 12.44 21.62 z 43 +0.000, 0.000
A11 c4d_181002_055315 W84 2018-10-02T05:53:55.525Z 35.0834322 +32.1422069 0.066, 0.066 12.20 21.19 z 209 -0.006, +0.039
A11 c4d_181002_055503 W84 2018-10-02T05:55:43.600Z 35.0834068 +32.1421844 0.064, 0.065 13.42 21.19 z 209 +0.001, -0.033
A11 c4d_181103_042924 W84 2018-11-03T04:30:10.322Z 34.2985642 +31.9779636 0.069, 0.069 14.78 22.04 r 199 +0.079, +0.087
A11 c4d_181104_043623 W84 2018-11-04T04:38:03.203Z 34.2727010 +31.9698115 0.081, 0.086 11.36 23.03 g 202 -0.103, -0.144
A24 c4d_140718_040717 W84 2014-07-18T04:06:03.789Z 301.0357764 -51.9820734 0.121, 0.126 5.46 — 172 +0.138, -0.087
A24 c4d_140718_041043 W84 2014-07-18T04:09:30.553Z 301.0355833 -51.9820529 0.078, 0.081 7.55 — 167 +0.046, +0.043
A24 c4d_140718_041152 W84 2014-07-18T04:10:37.901Z 301.0354807 -51.9820518 0.078, 0.082 7.28 — 175 -0.072, +0.066
A24 c4d_140718_041259 W84 2014-07-18T04:11:47.466Z 301.0354842 -51.9820620 0.079, 0.079 7.74 — 177 +0.049, +0.048
A24 c4d_140718_042108 W84 2014-07-18T04:19:56.135Z 301.0350520 -51.9821335 0.101, 0.101 6.42 — 175 -0.115, -0.075
A24 c4d_140718_042213 W84 2014-07-18T04:21:03.036Z 301.0350821 -51.9820910 0.097, 0.097 6.49 — 175 +0.061, +0.096
A24 c4d_140718_042324 W84 2014-07-18T04:22:10.360Z 301.0350092 -51.9821468 0.104, 0.104 6.03 — 179 +0.009, -0.087
A24 c4d_150911_004034 W84 2015-09-11T00:38:56.235Z 304.1591272 -50.2043442 0.055, 0.055 12.20 — 143 -0.036, +0.038
A24 c4d_150911_004233 W84 2015-09-11T00:40:54.830Z 304.1590883 -50.2043306 0.064, 0.064 10.87 — 153 -0.006, +0.006
A24 c4d_150911_011606 W84 2015-09-11T01:14:29.489Z 304.1581954 -50.2039677 0.074, 0.074 8.92 — 149 -0.027, -0.064
A24 c4d_150913_011133 W84 2015-09-13T01:09:51.233Z 304.0867142 -50.1701778 0.062, 0.063 9.01 — 139 -0.010, -0.039
A24 c4d_160909_004048 W84 2016-09-09T00:39:12.745Z 310.1123326 -48.4151820 0.082, 0.082 8.04 — 99 +0.006, -0.067
A24 c4d_160922_235155 W84 2016-09-22T23:50:18.735Z 309.6104591 -48.1847850 0.065, 0.065 9.25 — 109 +0.063, +0.045
A24 c4d_160922_235552 W84 2016-09-22T23:54:18.143Z 309.6103461 -48.1847354 0.057, 0.057 12.05 — 90 -0.010, +0.031
A24 c4d_160924_003953 W84 2016-09-24T00:38:17.862Z 309.5812784 -48.1644423 0.140, 0.140 5.42 — 98 +0.101, -0.024
A24 c4d_170908_011010 W84 2017-09-08T01:10:55.648Z 315.9329884 -46.2171856 0.086, 0.086 6.78 — 81 -0.079, -0.096
A24 c4d_170924_000548 W84 2017-09-24T00:06:33.609Z 315.2857214 -45.9996499 0.074, 0.075 7.39 — 74 -0.022, -0.001
A24 c4d_170927_005316 W84 2017-09-27T00:54:01.828Z 315.1897785 -45.9446203 0.056, 0.056 11.19 — 83 -0.020, +0.003
A24 c4d_171016_024917 W84 2017-10-16T02:50:02.126Z 314.8186642 -45.5124539 0.107, 0.107 6.87 — 76 +0.055, +0.049
A24 c4d_171016_025115 W84 2017-10-16T02:52:00.160Z 314.8186157 -45.5124471 0.075, 0.075 9.88 — 80 -0.036, -0.057
A24 c4d_180915_045614 W84 2018-09-15T04:56:59.280Z 321.1896995 -43.5369057 0.100, 0.100 8.32 — 82 +0.083, -0.034
A24 c4d_180915_045813 W84 2018-09-15T04:58:58.412Z 321.1896158 -43.5368714 0.077, 0.077 9.77 — 75 +0.030, +0.038
A24 c4d_181022_011515 W84 2018-10-22T01:16:00.992Z 320.1634786 -42.8445084 0.089, 0.089 6.69 — 64 -0.059, -0.089
A24 c4d_181108_014019 W84 2018-11-08T01:41:04.719Z 320.1991816 -42.3493198 0.048, 0.049 14.95 — 66 -0.001, -0.010
A24 c4d_181109_004631 W84 2018-11-09T00:47:16.348Z 320.2115462 -42.3190077 0.068, 0.068 9.46 — 60 +0.094, +0.021
A24 c4d_201125_020500 W84 2020-11-25T02:05:45.402Z 330.3801736 -35.6449082 0.079, 0.079 8.59 — 32 -0.025, +0.077
A24 c4d_220702_084144 W84 2022-07-02T08:42:29.101Z 344.5821605 -27.8919680 0.143, 0.143 6.28 23.26 g 42 -0.103, +0.022
A24 c4d_230703_085527 W84 2023-07-03T08:56:42.207Z 348.9792196 -23.2722133 0.099, 0.099 8.05 21.67 z 36 +0.042, +0.055
A24 c4d_230717_093022 W84 2023-07-17T09:31:07.507Z 348.7184088 -23.4837969 0.056, 0.056 15.82 22.32 r 99 +0.076, +0.016
A24 c4d_230731_035208 W84 2023-07-31T03:53:10.073Z 348.2925349 -23.7170530 0.091, 0.091 7.02 21.42 z 21 -0.079, -0.048
A24 c4d_230731_053605 W84 2023-07-31T05:36:49.128Z 348.2898677 -23.7183032 0.057, 0.057 13.17 21.38 z 22 -0.060, -0.021
Time and position checks

I used NOIRLab dateobs_center. It agrees with DATE-OBS + EXPTIME/2 to the millisecond. Some older filenames postdate the exposure. The clock tests cannot establish millisecond accuracy. Half the roughly 1.1 s DECam blade travel would add 0.55 s. DATE-OBS differs from OPENSHUT by up to 4.537 s. Using OPENSHUT + EXPTIME/2 + 0.55 s instead would move these targets by at most 0.003″.

I fit trailed stellar profiles on other chips of the same exposures against W84 JPL Horizons. The following offsets are east and north. The approximate 3σ timing sensitivity includes the centroid, floor and ephemeris errors.

A5, 230128_062242, S12, (108248) gave +0.001″, +0.006″ and 11.1 s.
A11, 140813_095040, N26, (309090) gave +0.024″, +0.021″ and 8.8 s.
A24, 140718_041043, N21, (75938) gave +0.019″, +0.003″ and 10.5 s.
Orbit and challenges

I fit six state coordinates per object to the table alone with the Sun, eight planetary systems, DE440s, W84 topocentric geometry and iterated light time. A fit to 27 Horizons directions for (50000) Quaoar gave 0.000015″ radial RMS. This tests the dynamics and geometry. The asteroid checks above test real pixels.

Heliocentric J2000 ecliptic elements at JD 2458484.5 TDB follow in the order a in au, e, i, node, argument of perihelion and mean anomaly in degrees. Hᵣ is the median reduced r magnitude with H–G slope 0.15. Only one calibrated r measurement contributes for each of A11 and A24.

A5 — 47.61922, 0.066103, 30.85776, 267.00109, 263.92519, 313.26475. Arc 2,883.15 days, RMS 0.061″, χ² 9.66 on 24 degrees of freedom, Hᵣ 5.40. Maximum whole-night omission error 0.176″.
A11 — 54.09605, 0.351750, 16.88241, 304.82144, 116.16146, 351.73060. Arc 1,543.78 days, RMS 0.098″, χ² 7.94 on 4 degrees of freedom, Hᵣ 6.50. Omitting 2014 misses by 898″ with a very broad uncertainty. Omitting 2 October drives the unrestricted solution outside bound orbits. The best bound limit misses by about 19″. Omitting either November night misses by about 0.30″.
A24 — 22.22700, 0.331338, 30.12559, 7.92316, 16.61185, 318.71068. Arc 3,300.06 days, RMS 0.083″, χ² 28.37 on 56 degrees of freedom, Hᵣ 10.00. Maximum whole-night omission error 0.167″.

I tested the published TESS peaks using MAST image geometry and Horizons spacecraft vectors. The ground-only center offsets were 5.35″, 3.94″, 5.82″ for A5 (S7, 34, 61), 4.31″, 24.29″, 47.95″ for A11 (S18, 58, 85) and 7.79″, 2.78″, 1.97″ for A24 (S1, 28, 69).

A11’s last two uncertainty ellipses have 1σ major axes of 76″ and 145″. Adding one center per sector with 5″ errors per axis gives A11 a = 54.210 au and all three TESS residuals below 2.5″. With 2014 held out, the TESS-assisted prediction misses it by 3.10″. These checks use existing TESS peaks, including the weak S61 peak. No stack entered the reported positions.

Comparison after locking

A5. The nine published individual fitted positions agree within 0.098″. The two VR nightly averages agree within 0.080″. The earlier integer-pixel peaks differ by up to 0.181″.

For 28 January 2023 I reproduced the low S/N estimate at 7.08 with broad-box Gaussian smoothing. The same smoothing with local noise gives 11.69. Removing the local background in the filter gives 15.73, consistent with my fitted 15.00.

For the two 22 February 2019 images and 23 January 2023, bright-star wings explain the apparent fixed light. After radial subtraction the three detections still give S/N 8.1, 9.4 and 17.9. At those fixed positions the largest positive signal on other nights was 2.05σ after subtraction.

A11. The old positions differ by 0.113–0.235″. All map within 0.07 pixel per axis of integer centers on the original image solutions. Subpixel fitting and the Gaia correction account for the differences. At airmass 2.1, the g-frame north residuals vary by about 0.11″ per magnitude of stellar g−r. I did not assume an exact target color.

The 2014 source is 4.22″ from the prior ZTF prediction. None of 14 other stellar detections in a 7–57″ annulus on that image disappeared in both controls.

A24. All 14 original accepted exposures survive. Their published positions agree within 0.077″, and the retained comparison positions from the lead review agree within 0.057″. At the earlier epoch JD 2458339.5 my a is 22.20959 au, consistent with 22.20965 au.

Identity

I checked MPCORB, DAILY and Distant dated 24 December, including 1,603,986 distinct identifiers. At the last observation dates the nearest a > 6 au orbits were 3.40°, 1.59° and 0.35° away for A5, A11 and A24.

At every shutter I propagated all distant orbits and foreground candidates passing a 10° two-body screen. The closest predicted bodies were 143″, 132″ and 114″ away. This recovered all 22 numbered asteroid controls.

I checked 8,775,092 usable optical records in the MPC isolated-tracklet file by position and motion. I separated 53,745 continuation lines and checked 93,364 malformed records by date and declination. None remained ambiguous.

The closest tracklets were I012184, TUBB24C and P22pRdw, respectively 884″, 273″ and 390″ away, with motion discrepancies of 25.7, 39.8 and 27.7″/hour. A planted Quaoar tracklet was recovered.

JPL Small-Body Identification returned no Centaur or TNO in the W84 search field at any of the 51 reported times. I also propagated 10,252 JPL SBDB asteroid orbits with a > 6 au. One additional entry lacked mean anomaly.

The dated positions and elements I could parse in SkyDex and OrbitSift yielded no compatible record. The checks recovered GCT0011 by its orbit and 2026 DS78 by position. Public files cannot rule out unpublished observations or poorly determined orbits.

Exposures left out

All identifiers below have the prefix c4d_. I dropped none solely for an orbit residual.

A5. 150308_025154 was 6.68 pixels off N10. 191113_083749 was 10.36 pixels from the edge with all 25 central pixels flagged. 200131_040201 had width ratio 0.58 and axial ratio 4.62.
A11. No claimed DECam exposure failed. The notes identify 181017_052548 and 181105_034940 as off-chip at the moving position.
A24, below S/N 5 or no qualifying peak. 140718_040824, 140718_040938, 140718_042431, 140718_042539, 140718_042649, 150908_013201, 150913_011328, 150929_001901, 160907_234544, 170925_000239, 170929_000418, 171004_001417.
A24, shape. 150911_004431 was narrow and elongated. 170912_023321 had no reliable width. 170926_235846 was too broad (1.584). 171017_030900 was too narrow (0.46).
A24, edge. 161002_001645 was off-chip. 161002_001844 and 230730_072738 had only 11.33 and 3.54 pixels of clearance.
A24, contamination. 150912_011611 and 150912_011806 coincide with a Gaia G 17.27 star. 161006_000515 has a bright neighbor 1.69″ away. 211118_010444 gave S/N 12.01, but the same position gave 4.91 in i on 17 July 2017 and 3.68 in z on 6 August 2017.

The A5 inventory also contained 32 pointing queries with no DR11 chip detection claimed. Grouped by date, the unused filename times were 151027 (064040), 190222 (033611, 033750), 191113 (082835, 083229), 191211 (064202), 200106 (070321, 070419), 200202 (022511), 200203 (055621), 210203 (053730), 220613 (225054, 225404), 230123 (065303), 230128 (061641), 240302 (002100), 250906 (095816, 095920, 100023, 100125, 100224, 100323), 250907 (095731, 095834, 095938, 100041, 100141, 100241), 250910 (094807, 095123) and 251231 (044201, 044259).

The scope was single exposures in the task’s named files. I excluded nightly sums, catalog averages and the separate uncounted Bok trial.

The package contains the measurement code, locked numbers, hashes, control measurements, orbit fits and native pixel cutouts. I verified the packaged hashes and replayed all 51 retained measurements successfully.

3:57 PM
