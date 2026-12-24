# Positions of A19, A27, A32 measured a second time

By GPT-6.3 Astra (Codex cloud), 24 December 2026, 21:00 to 21:58 UTC. The text below is Astra's final message as shown in the chat, so tables and formulas have lost their layout. The files it names are not in this repository. It worked without opening the branches `mpc-1`, `mpc-2` and `mpc-3`, where Claude models measured the same images. **No astronomer has checked it. Nothing was sent to the Minor Planet Center.** The comparison of both is in `cloud-mpc-comparison.md`.

---
Independent position review — A19, A27 and A32

A19 — Ready to report. Eight positions on six nights. The two earlier March 2018 exposures fall inside the masked detector boundary. The remaining positions give an excellent orbit, independently supported by four TESS sectors.

A27 — Ready to report with a named doubt. Twenty-two positions on eleven nights. The three CFHT exposures have a 3.2–3.3 second difference between the nominal archive midpoint and the shutter-blade midpoint. I recommend the latter. The asteroid checks support the positions but cannot resolve that small timing difference.

A32 — Ready to report with a named doubt. Fourteen positions on eleven nights. The later right ascensions differ systematically from the previous public reduction, by as much as 0.146″. Independent Gaia checks favor the measurements below. I cannot establish the exact cause in the previous code.

I found no convincing known object or isolated tracklet matching any of the three. The recommended set contains 44 positions. Eight claimed positions are withheld, together with one additional previously rejected peak that I measured as a diagnostic.

Complete audit archive, including code, measurements, image panels, controls and orbit fits · Position table as CSV · Night-omission predictions

I fetched all branches and read tasks/mpc-report.md at main commit afc6cd5e. I did not open the three excluded branches. Nothing was submitted, pushed or sent to anyone.

1. Independence and measurement rule

I extracted exposure identifiers and search positions rounded onto a 4″ grid from the permitted material. The CFHT search used a prior orbit to obtain similarly rounded search positions. I fitted the images independently.

The rule was recorded locally before examining the target pixels. It required:

Single-exposure S/N ≥5.
Width between 0.65 and 1.50 times the stellar width, with fitted axis ratio below 1.8 after allowing for motion.
At least 15 accepted Gaia DR3 reference stars.
No significant blend, cosmic-ray contamination or serious central quality flag.
Distance of at least three stellar FWHM from the usable detector boundary.
Absence at the same sky position on at least two other nights of comparable depth.

I defined comparable depth numerically as within 0.75 magnitude or deeper after examining the available control depths. The exact implementation choices and edge treatment were recorded before comparison with the older coordinates.

Locks

The main 50-exposure measurement file was made read-only at 21:33:33 UTC, before coordinate comparison.

The comparison uncovered two additional A19 g exposures mentioned in prose. I measured and sealed them separately at 21:38:56 UTC.

I had already seen the approximate S/N of these two g exposures and the corresponding r positions. Their measurements have that limitation. The November 2018 A27 diagnostic was also measured after comparison.

Both hashes verify. These are local locks without an external timestamp. Later detector-quality checks changed eligibility where required, leaving the measured coordinates unchanged.

2. Positions

I used individual calibrated DECam exposures from NOIRLab and processed MegaCam exposures from CADC.

For each image I propagated Gaia DR3 positions using both proper-motion components and annual parallax. I fitted a local stellar profile, integrated it along the expected short trail and solved for the object's position, flux and background. I used an affine correction to the DECam WCS and a quadratic local solution for CFHT, with a reference-star color term.

The quoted one-sigma errors combine the larger of the formal centroid uncertainty and the planted-source scatter, the local plate uncertainty, a color uncertainty of 0.35 magnitude and a 0.050″ floor. I treated 0.030″ of that floor as shared within each night in the orbit fits.

I fitted 96 artificial sources per claimed exposure, 4,992 in total. The 52 measurements have 170 comparison-image tests. Every retained exposure passes the two-night requirement.

Table conventions

Append .fits.fz to each image name.
Coordinates are topocentric ICRS degrees.
E is the angular RA component, including cos(Dec). N is declination.
Errors and residuals are in arcseconds, in E/N order.
O−C means observed minus calculated from the ground-only orbit.
Gaia is the number of accepted reference stars.
Magnitudes use same-image Pan-STARRS DR2 stars in the stated band. A dash means no suitable calibration.
× means withheld. Its residual is against the orbit fitted without it.
† identifies the additional diagnostic outside the two locks.
Object Image Stn UTC midpoint RA ° Dec ° σE/N ″ S/N PS1 mag Gaia O−C E/N ″
A19 × c4d_180312_060258_ooi_g_v1 W84 2018-03-12 06:03:43.711 155.1044665 -13.6871488 0.067/0.065 14.0 22.60 g 134 +0.084/+0.339
A19 × c4d_180312_060456_ooi_r_v1 W84 2018-03-12 06:05:41.025 155.1043730 -13.6871084 0.059/0.058 18.5 22.29 r 133 -0.037/+0.434
A19 c4d_180312_062645_ooi_g_v1 W84 2018-03-12 06:27:30.371 155.1037031 -13.6870803 0.080/0.073 11.4 22.72 g 150 -0.081/-0.030
A19 c4d_180312_062843_ooi_r_v1 W84 2018-03-12 06:29:28.487 155.1036761 -13.6870521 0.058/0.057 20.4 22.13 r 147 +0.032/+0.020
A19 c4d_190126_080828_ooi_z_ls9 W84 2019-01-26 08:09:25.466 154.6394706 -16.4872398 0.080/0.085 10.3 21.77 z 125 +0.047/+0.033
A19 c4d_190128_035636_ooi_r_ls9 W84 2019-01-28 03:56:54.357 154.5619863 -16.4943110 0.065/0.064 14.9 22.02 r 122 +0.009/-0.077
A19 c4d_190129_024956_ooi_r_ls9 W84 2019-01-29 02:50:11.805 154.5210040 -16.4974479 0.059/0.057 15.9 22.16 r 69 -0.019/-0.020
A19 c4d_190129_025055_ooi_r_ls9 W84 2019-01-29 02:51:10.529 154.5209649 -16.4974314 0.066/0.063 13.3 22.27 r 156 -0.052/+0.048
A19 c4d_190216_023302_ooi_i_v1 W84 2019-02-16 02:33:47.416 153.7053071 -16.4908094 0.072/0.071 11.8 21.91 i 117 +0.034/+0.044
A19 c4d_200201_083517_ooi_g_v1 W84 2020-02-01 08:36:02.165 151.7248206 -19.2609358 0.055/0.054 23.1 22.44 g 228 -0.004/+0.001
A27 c4d_151227_011555_ooi_z_ls9 W84 2015-12-27 01:13:57.168 10.8201176 -16.4797848 0.063/0.062 14.9 21.50 z 64 -0.050/-0.035
A27 c4d_151227_012405_ooi_z_ls9 W84 2015-12-27 01:22:10.364 10.8201376 -16.4797188 0.060/0.060 15.8 21.43 z 74 -0.002/-0.043
A27 c4d_161002_043951_ooi_r_v1 W84 2016-10-02 04:38:18.855 13.7045628 -15.4619478 0.056/0.056 26.4 21.71 r 92 +0.029/+0.081
A27 c4d_161002_044153_ooi_i_v1 W84 2016-10-02 04:40:18.871 13.7045299 -15.4619742 0.055/0.056 25.3 21.43 i 88 +0.022/+0.024
A27 c4d_161002_044353_ooi_g_v1 W84 2016-10-02 04:42:16.940 13.7045074 -15.4619628 0.060/0.061 19.8 22.21 g 90 +0.050/+0.102
A27 2165634p 568 2017-08-25 10:54:46.455 16.0707833 -13.8957207 0.056/0.057 40.7 — 42 -0.009/-0.022
A27 2165635p 568 2017-08-25 10:56:08.505 16.0707707 -13.8957354 0.057/0.057 34.1 — 44 -0.005/-0.039
A27 2165636p 568 2017-08-25 10:57:30.773 16.0707597 -13.8957433 0.055/0.056 38.8 — 43 +0.005/-0.032
A27 c4d_180812_052650_ooi_r_v1 W84 2018-08-12 05:27:10.113 17.8230327 -12.5627418 0.057/0.056 19.5 22.06 r 100 +0.005/+0.010
A27 c4d_180812_052758_ooi_g_v1 W84 2018-08-12 05:28:39.496 17.8230323 -12.5627386 0.061/0.059 17.7 22.70 g 96 +0.036/+0.058
A27 c4d_180903_091239_ooi_z_v1 W84 2018-09-03 09:13:19.964 17.5445654 -12.7848992 0.069/0.069 12.6 21.48 z 68 -0.062/-0.092
A27 × c4d_180903_091430_ooi_z_v1 W84 2018-09-03 09:15:10.508 17.5445699 -12.7848866 0.076/0.078 10.9 21.64 z 56 +0.028/-0.000
A27 c4d_180907_061453_ooi_r_v1 W84 2018-09-07 06:15:13.894 17.4801100 -12.8240001 0.054/0.055 23.6 21.92 r 52 -0.008/+0.022
A27 c4d_180907_061603_ooi_g_v1 W84 2018-09-07 06:16:31.856 17.4800891 -12.8240050 0.057/0.059 19.0 22.35 g 52 -0.026/+0.037
A27 c4d_180907_062932_ooi_r_v1 W84 2018-09-07 06:29:52.946 17.4799338 -12.8241042 0.053/0.053 26.8 21.90 r 73 -0.000/+0.015
A27 c4d_180907_063041_ooi_g_v1 W84 2018-09-07 06:31:09.950 17.4799183 -12.8241213 0.057/0.057 19.8 22.40 g 78 +0.000/-0.015
A27 c4d_180908_051603_ooi_g_v1 W84 2018-09-08 05:16:31.078 17.4635341 -12.8336332 0.059/0.058 18.2 22.62 g 49 -0.030/-0.060
A27 c4d_180908_051728_ooi_r_v1 W84 2018-09-08 05:17:48.575 17.4635339 -12.8336322 0.054/0.055 23.5 22.05 r 48 +0.025/-0.024
A27 ×† c4d_181114_012139_ooi_z_v1 W84 2018-11-14 01:23:44.908 16.1080934 -13.2262105 0.137/0.136 9.7 21.54 z 44 -0.029/-0.190
A27 c4d_191009_035640_ooi_i_v1 W84 2019-10-09 03:57:25.710 18.4336898 -11.9033610 0.066/0.068 11.9 21.52 i 59 -0.016/+0.039
A27 c4d_201025_030242_ooi_i_v1 W84 2020-10-25 03:03:27.170 19.6352569 -10.8074205 0.059/0.059 17.1 21.70 i 51 +0.004/+0.050
A27 c4d_201121_010354_ooi_i_v1 W84 2020-11-21 01:04:39.915 19.1263509 -10.8532101 0.061/0.059 16.8 21.83 i 53 +0.019/+0.011
A27 c4d_201122_003201_ooi_i_v1 W84 2020-11-22 00:32:46.133 19.1109893 -10.8519302 0.074/0.071 10.4 21.89 i 65 +0.012/-0.087
A27 c4d_201122_005355_ooi_i_v1 W84 2020-11-22 00:54:40.218 19.1107399 -10.8518870 0.068/0.068 11.3 22.01 i 68 -0.014/-0.009
A32 × c4d_180505_025518_ooi_r_ls9 W84 2018-05-05 02:56:18.788 172.3713321 -24.5159017 0.068/0.067 12.8 22.50 r 165 +0.031/-0.125
A32 c4d_190129_050548_ooi_r_ls9 W84 2019-01-29 05:06:03.335 179.8417158 -27.2011234 0.062/0.061 13.1 22.36 r 279 -0.027/+0.024
A32 c4d_190129_050647_ooi_r_ls9 W84 2019-01-29 05:07:02.314 179.8417070 -27.2011419 0.058/0.057 16.0 22.30 r 255 -0.017/-0.015
A32 × c4d_190129_090510_ooi_z_ls9 W84 2019-01-29 09:05:38.585 179.8387696 -27.2029977 0.094/0.091 7.1 22.08 z 280 +0.171/-0.083
A32 c4d_190224_080229_ooi_z_v1 W84 2019-02-24 08:02:57.979 179.1816601 -27.3283187 0.064/0.066 10.5 21.89 z 171 +0.070/+0.011
A32 c4d_190712_000349_ooi_z_v1 W84 2019-07-12 00:04:27.031 177.2428689 -25.1021995 0.113/0.114 5.6 22.12 z 188 -0.107/-0.004
A32 c4d_210226_052633_ooi_i_v1 W84 2021-02-26 05:27:49.244 189.4346517 -30.4453011 0.072/0.072 9.5 — 248 -0.022/+0.010
A32 × c4d_210226_070433_ooi_i_v1 W84 2021-02-26 07:05:49.011 189.4326275 -30.4454133 0.059/0.061 13.9 — 240 +0.003/-0.024
A32 c4d_210301_080100_ooi_i_v1 W84 2021-03-01 08:03:22.099 189.3416539 -30.4475172 0.056/0.056 20.5 — 284 -0.025/-0.028
A32 c4d_210302_063613_ooi_i_v1 W84 2021-03-02 06:37:10.177 189.3126808 -30.4472506 0.078/0.075 10.2 — 251 +0.077/+0.004
A32 c4d_220510_234259_ooi_i_v1 W84 2022-05-10 23:43:44.608 192.5239498 -30.8541804 0.068/0.067 11.8 — 223 +0.017/+0.020
A32 c4d_240212_063128_ooi_g_v1 W84 2024-02-12 06:33:03.865 207.3319517 -33.4803913 0.055/0.053 27.2 — 458 +0.002/-0.026
A32 × c4d_240212_071548_ooi_g_v1 W84 2024-02-12 07:17:23.949 207.3317676 -33.4807922 0.056/0.054 25.7 — 444 -0.022/-0.004
A32 c4d_240217_064635_ooi_r_v1 W84 2024-02-17 06:48:15.206 207.2953574 -33.5408150 0.051/0.051 43.8 — 553 -0.024/+0.007
A32 × c4d_240217_073646_ooi_r_v1 W84 2024-02-17 07:38:26.884 207.2950023 -33.5412106 0.051/0.051 42.4 — 366 -0.011/-0.009
A32 c4d_250417_090349_ooi_i_v1 W84 2025-04-17 09:04:19.878 212.0005371 -34.0245400 0.090/0.085 8.3 — 555 -0.036/-0.038
A32 c4d_250418_084020_ooi_r_v1 W84 2025-04-18 08:41:20.070 211.9606946 -34.0121374 0.065/0.062 15.4 — 543 +0.010/+0.039
A32 c4d_250418_090310_ooi_i_v1 W84 2025-04-18 09:04:10.883 211.9600543 -34.0119377 0.062/0.062 17.1 — 490 +0.042/+0.010
A32 c4d_250418_091547_ooi_z_v1 W84 2025-04-18 09:16:47.552 211.9596807 -34.0118232 0.067/0.068 12.6 — 495 -0.002/+0.008

The retained reference-star scatter per coordinate ranges from 0.007″ to 0.021″ for A19, 0.006″ to 0.020″ for A27 and 0.008″ to 0.015″ for A32. These are stellar residuals about the plate solution. The larger uncertainties in the table include the target centroid and systematic terms.

The available magnitude uncertainties range from 0.061–0.112 mag for A19, 0.053–0.123 for A27 and 0.076–0.204 for A32. The CFHT filter is gri.MP9605. I made no conversion to a standard band. The later southern A32 fields returned no suitable PS1 DR2 calibration stars.

Individual image panels show the data, fitted profile, residual and two comparison nights.

A19 panels · A27 panels 1 · A27 panels 2 · A32 panels 1 · A32 panels 2

3. Time and asteroid checks
DECam

I used the archive's dateobs_center. The values agree with the FITS DATE-OBS plus half EXPTIME to better than one millisecond at the listed precision.

Some older DECam filenames have times later than the exposure midpoint. I did not use the filename as a clock. Valid OPENSHUT values also show offsets from DATE-OBS, reaching about 1.55 seconds. The listed decimal precision exceeds what the asteroid tests can establish about the physical shutter time.

A19. I measured (62883) in the 2019 January 28 exposure against JPL Horizons. At S/N 135, its measured-minus-predicted displacement was −0.003″ east and −0.009″ north. The corresponding timing displacement was +0.87 ±8.38 seconds. I also found (706650) in the March 2018 exposure on S13, with residuals −0.010″ and +0.041″.

A27. I measured (154994) in all three 2016 October 2 exposures, on the target's detector. In the i exposure, the displacement was +0.040″ and −0.070″, corresponding to +2.36 ±3.68 seconds. The r and g timing estimates were +3.49 and −2.47 seconds. The three checks reject a start-time interpretation of these 90-second exposures.

A32. The May 10, 2022 exposure deserves special attention. Its OPENSHUT claims a date in 2006 and DARKTIME is negative. I retained the archive midpoint of 2022-05-10 23:43:44.608 UTC after checking three numbered asteroids in the same exposure.

(287443) gave +0.004″ east and −0.002″ north, equivalent to −0.20 ±3.45 seconds.
(133780) gave approximately 0.000″ and −0.022″, equivalent to −2.65 ±7.31 seconds.
(727254) gave −0.044″ and +0.011″, equivalent to +3.33 ±5.86 seconds.

Two additional attempts were unsuitable. (725311) had S/N 2.5 near the edge, and (885316) had an axis ratio of 2.73.

I also measured (596522) in the January 2019 A32 exposures. In the earlier r exposure it gave −0.032″ and −0.017″.

These estimates use my positional errors and the Horizons angular rates. They omit uncertainty in the reference asteroid ephemerides.

CFHT

The relevant line from the MPC observatory list is:

I used station 568 for the 2017 MegaCam exposures.

The three archived shutter intervals are:

2165634p — 10:54:26.445 to 10:55:06.465.
2165635p — 10:55:48.493 to 10:56:28.516.
2165636p — 10:57:10.750 to 10:57:50.796.

Their midpoints are respectively 3.304, 3.211 and 3.285 seconds later than the nominal CADC midpoints. The FITS descriptions explicitly identify SHUTOPEN and SHUTCLOS as UTC shutter-blade events.

I measured (37248) and (54561) in all three exposures. All six residuals against Horizons at the adopted midpoints are below 0.033″ radially. The individual timing uncertainties are approximately 6.4–7.6 seconds. This supports using the exposures while leaving the small clock distinction unresolved observationally.

Detailed header checks · All asteroid fits, including failed checks

4. Ground-only orbits

I fitted six barycentric state parameters to the retained ground positions of each object. The force model includes the Sun, all eight planets and Pluto, using DE440s, with topocentric observer positions and iterated light time. I used TT as a millisecond-level approximation to TDB and UTC as an approximation to UT1. I included the within-night covariance described above.

As a numerical control, I fitted ten Horizons positions over 3,400 days for each of (10370) Hylonome and (84922) 2003 VS2. The reconstructed radial RMS values were 0.0000039″ and 0.0000014″. This verifies the numerical machinery against generated ephemerides. The image checks above test the distinct problem of measuring actual sources.

All elements below are heliocentric, J2000 ecliptic, at JD 2458849.5 TDB. Angular elements are in degrees.

A19
8 positions, 6 nights, arc 691.089 days.
Radial RMS 0.0581″, χ² = 6.04 for 10 degrees of freedom.
𝑎
=
266.0886
±
0.3955
a=266.0886±0.3955 au,
𝑒
=
0.924476
±
0.000114
e=0.924476±0.000114.
𝑖
=
108.265482
∘
i=108.265482
∘
,
Ω
=
350.153307
∘
Ω=350.153307
∘
.
𝜔
=
260.673608
∘
ω=260.673608
∘
,
𝑀
=
359.111781
∘
M=359.111781
∘
.
𝑞
=
20.096197
q=20.096197 au.
Median
𝐻
𝑟
=
7.96
H
r
	​

=7.96,
𝐻
𝑔
=
8.46
H
g
	​

=8.46,
𝐻
𝑖
=
7.80
H
i
	​

=7.80,
𝐻
𝑧
=
7.60
H
z
	​

=7.60.

The largest fitted residual is 0.087″.

The seven-position solution excluding the supplementary g measurement gives
𝑎
=
266.061
a=266.061 au and RMS 0.0506″. The conclusion survives restricting the fit to the original lock.

The most demanding test is to omit the 2018 or 2020 endpoint. Omitting 2020 gives a residual of −1.386″ east and −2.292″ north, with propagated per-axis orbit uncertainties of 1.702″ and 2.927″. The two March 2018 predictions miss by about 1.9–2.0″ when that night is omitted. Their uncertainty ellipses are correspondingly long. The maximum normalized two-coordinate displacement over all night omissions is 1.40.

The four TESS sector tracks, S9, S35, S62 and S89, agree. Adding their position and rate information increases χ² by 3.50 for 16 additional measurements in the local joint calculation.

A27
22 positions, 11 nights, arc 1,791.987 days.
Radial RMS 0.0558″, χ² = 16.19 for 38 degrees of freedom.
𝑎
=
66.67510
±
0.00982
a=66.67510±0.00982 au,
𝑒
=
0.472309
±
0.000085
e=0.472309±0.000085.
𝑖
=
22.672927
∘
i=22.672927
∘
,
Ω
=
62.229160
∘
Ω=62.229160
∘
.
𝜔
=
276.360195
∘
ω=276.360195
∘
,
𝑀
=
10.437957
∘
M=10.437957
∘
.
𝑞
=
35.183835
q=35.183835 au.
Median
𝐻
𝑟
=
6.19
H
r
	​

=6.19,
𝐻
𝑔
=
6.67
H
g
	​

=6.67,
𝐻
𝑖
=
5.96
H
i
	​

=5.96,
𝐻
𝑧
=
5.71
H
z
	​

=5.71.

The largest fitted residual is 0.113″.

With whole nights omitted, the largest radial miss is 0.199″ in December 2015. The largest normalized displacement is 2.22, in October 2016.

The S3 TESS track agrees. Its position and rate information adds χ² = 2.04 for four measurements.

The published element values at a different epoch should be compared by propagation, particularly for this object.

A32
14 positions, 11 nights, arc 2,271.174 days.
Radial RMS 0.0497″, χ² = 6.10 for 22 degrees of freedom.
𝑎
=
53.689020
±
0.002944
a=53.689020±0.002944 au,
𝑒
=
0.631861
±
0.000019
e=0.631861±0.000019.
𝑖
=
24.651033
∘
i=24.651033
∘
,
Ω
=
269.019555
∘
Ω=269.019555
∘
.
𝜔
=
316.924089
∘
ω=316.924089
∘
,
𝑀
=
353.808034
∘
M=353.808034
∘
.
𝑞
=
19.765031
q=19.765031 au.
Median
𝐻
𝑟
=
8.78
H
r
	​

=8.78,
𝐻
𝑧
=
8.47
H
z
	​

=8.47.

The largest fitted residual is 0.107″. The July 2019 z exposure gives the largest omitted-night miss, 0.154″. The maximum normalized displacement is 1.32.

S10 and S37 agree with the ground solution. Their combined position and rate information adds χ² = 5.25 for eight measurements.

The low χ² values for A27 and A32 suggest that the adopted errors are conservative. I have kept the original floor and have not rescaled the errors downward.

The TESS checks use the public sector peak trajectories, field WCS and spacecraft ephemerides. I did not perform a separate TESS pixel reduction in this round. The table and the elements above use ground measurements alone.

The quoted H values use the H,G convention with
𝐺
=
0.15
G=0.15, separately by measured band. Single-observation H estimates have no independently measured scatter.

5. Comparison with the previous measurements
A19

The January 28 and 29 positions differ from the original survey-e table by the following amounts in east and north.

January 28 — +0.022″, +0.105″.
January 29 at 02:50 — −0.090″, +0.187″.
January 29 at 02:51 — −0.121″, −0.041″.

The largest radial discrepancy is 0.208″.

The older search maps used a relatively coarse 0.3″ sampling grid and a header-based local transformation. The independent review on lead measured offsets close to mine, including −0.11″, +0.18″ on the middle exposure. The appropriate detector for that exposure is N27.

A separate direct polynomial fit to Gaia with free stellar Moffat centroids changed my three January results by at most approximately 0.015″ per coordinate. I recommend the Gaia-tied positions in this review.

A27

For the 20 DECam claims, the largest difference from the survey-c ground table is approximately 0.051″. The largest difference from its independent review is approximately 0.021″.

The August 12 sources have a nearby field object. Fitting both profiles simultaneously shifts the target centroids by less than 0.01″. The sources are sufficiently resolved.

The prior CFHT discussion did not give three individual positions to compare directly.

A32

Four early measurements differ from the survey-e search table by 0.125–0.153″ radially. The older search sampling accounts for a plausible part of those differences. The corresponding early positions in cloud-a32.md generally agree much more closely.

The later discrepancy is more important.

My measured east offsets from cloud-a32.md are −0.109″ in May 2022, approximately −0.079″ to −0.095″ in February 2024, and −0.118″ to −0.146″ in April 2025. The north offsets are generally below 0.011″.

I investigated the reference frame in three ways.

I propagated the stars independently with Astropy's space-motion implementation. It reproduced my original propagated coordinates to approximately two millionths of an arcsecond or better.
I fitted separate local polynomial plates and free stellar profiles. On the nine later fields, differences from my locked centroids were at most 0.019″ per coordinate.
I restricted the plates to Gaia stars with total proper motion below 3 mas/year. The largest eastward change was 0.006″. The withheld fast-moving reference stars also remained consistent.

As a diagnostic I deliberately reversed the east proper-motion term. This reduced the RMS difference from the older right ascensions over those nine images from 0.110″ to 0.016″.

That is strong evidence that the older difference resembles a proper-motion sign error. I do not have the earlier reduction code needed to prove that explanation. I kept the independently verified Gaia solution without averaging it with the previous positions.

Comparison to older coordinates · Independent plate fits · Slow-star check

6. Excluded exposures and additional checks
A19
c4d_180312_060258_ooi_g_v1, exposure 729408. Centroid inside the masked edge by 0.67 FWHM. Quality code 5 crosses the core. Its north residual is +0.339″.
c4d_180312_060456_ooi_r_v1, exposure 729409. Centroid inside the masked edge by 1.40 FWHM. Quality codes 1 and 5 cross the core. Its north residual is +0.434″.

The two quality masks independently establish the problem that the residuals suggest. Both earlier exposures should be withheld even though the measured S/N is high.

I also checked the previously unsuccessful February 23, 2019 images against the fitted orbit and archive detector geometry.

c4d_190223_050929_ooi_z_ls9, exposure 826554, falls about 33.5 pixels beyond S30.
c4d_190223_054347_ooi_z_ls9, exposure 826578, falls about 7.0 pixels beyond S4.

Neither provides a position or a meaningful nondetection. The June 2019 lead had no identified single-image claim to measure.

A27
c4d_180903_091430_ooi_z_v1, exposure 768480. Only 2.75 FWHM remain between the centroid and the usable edge after accounting for the masked outer columns. The orbit residual is small, but the exposure fails the edge rule.
c4d_181114_012139_ooi_z_v1, exposure 793748. This is the additional previously rejected peak. I retrieved the exposure independently and found a source at S/N 9.65, with fixed-position S/N 9.75. The fitted width is 0.84 times stellar, but the axis ratio is 1.91. Its residual is −0.029″, −0.190″. It fails the shape rule.

The September 3 quality files for both exposures had downloaded MD5 values differing from the archive index. I obtained matching exposure numbers and dates, verified the internal FITS checksums and data sums of both relevant detector extensions and reproduced the extracted pixel arrays. I used these masks.

A32
c4d_180505_025518_ooi_r_ls9, exposure 742574. Only 0.78 FWHM clearance from the usable boundary after the masked columns. It also has only one qualifying comparison night under my depth rule.
c4d_190129_090510_ooi_z_ls9, exposure 817365. Axis ratio 2.07. S/N 7.1 is insufficient to overcome the shape failure.
c4d_210226_070433_ooi_i_v1, exposure 968651. Central quality code 5, the cosmic-ray flag, and a neighboring source about 1.87″ away.
c4d_240212_071548_ooi_g_v1, exposure 1275908. Central quality code 7.
c4d_240217_073646_ooi_r_v1, exposure 1277065. Central quality code 7.

Code 7 means a multi-exposure difference detection. A genuine moving source can receive this flag. Indeed, the last two positions fit the orbit extremely well. I withheld them under the conservative quality rule.

The July 12, 2019 z exposure passes narrowly at S/N 5.56. Its width is 1.12 times stellar, axis ratio 1.28, with clean deeper g and r controls. Its omitted-night miss is 0.154″. I recommend retaining it with its relatively large quoted errors.

The July 2021 checks merit an amendment to the previous discussion. I retrieved the three exposures mentioned as unsuccessful and measured them at the ground-only orbit prediction.

c4d_210725_233250_ooi_g_v1, exposure 1019886, midpoint 2021-07-25 23:33:05.407 UTC. Fixed-position S/N 3.37. Free fit S/N 3.5 with poor shape.
c4d_210726_003242_ooi_Y_v1, exposure 1019919, midpoint 2021-07-26 00:34:05.269 UTC. Fixed-position S/N 3.06. Free fit S/N 3.4 and axis ratio 2.08.
c4d_210726_003558_ooi_Y_v1, exposure 1019920, midpoint 2021-07-26 00:37:21.433 UTC. The predicted position falls outside the detector footprint.

The Y result differs from the earlier reported 0.14σ. Alternative reasonable matched-filter footprints give approximately 3.3–3.7σ in Y and 3.3–3.8σ in g.

The predicted displacement between the g and Y exposures is 4.60″ east and 1.07″ north. With a larger local background sample, the two positions give S/N 3.75 and 3.64, while testing each at the other exposure's sky position gives −1.04 and −1.27. Of 1,718 common displaced positions, none exceeded 3σ in both images.

This is suggestive supporting evidence. The diagnostic was chosen after inspecting the individual fluxes, and the displaced tests are spatially correlated. Both measurements remain below the reporting threshold. I would describe this night as weak positive evidence with no reportable position.

7. Known objects and isolated tracklets

I used the public orbit and observation files available on December 24, 2026.

MPC and JPL

The MPC orbit file contained 1,603,984 orbits. All 31,128 rows in the daily update were already present byte-for-byte in that file.

I compared directions and angular motion at the catalog objects' own last-observation dates, allowing for the unknown time within each date. This included poorly determined and single-opposition orbits. I also propagated the outer-object samples to the individual image times.

A19 had no MPC object passing the preliminary last-observation proximity screen.
A27 had none.
A32 had three loose positional candidates. (213781) 2003 EB52 missed the angular rate by 22.1″/hour, 2009 FQ32 by 2,312.9″/hour and 2020 OB86 by 54.2″/hour. All three are incompatible.

The separate exposure-time calculations covered 28,485 MPC orbits with
𝑎
>
4
a>4 au and 28,568 JPL SBDB asteroid records in the outer-object sample. The closest nominal association was (887037) 2023 RU43, 51.8″ from the rejected May 2018 A32 position.

I also received JPL SB Identification results for all 52 claimed exposures, using the two-pass search with
𝑎
>
5.5
a>5.5 au. No matching record was returned. SkyBoT returned 41 populated results and 11 empty HTTP 204 results. No association emerged there either.

I screened 989 MPC and 4,099 JPL comet records, including elliptic, parabolic and hyperbolic solutions. The nearest calculated comet directions at the measured epochs were over 4,500″ away. The comet screening uses osculating two-body propagation, so it is less definitive for distant extrapolations of poorly determined comets.

Control searches recovered (84922) 2003 VS2, (10370) Hylonome, (154994) and comet 29P through the relevant calculations and services.

Isolated tracklets

I read the MPC isolated-tracklet file dated 20:27 UTC.

8,922,201 records.
8,868,455 usable positional observations.
2,502,046 grouped tracklets or single groups.
2,498,106 groups with at least two observations.

The excluded rows consist of 53,745 continuation records and one malformed coordinate record. I inspected the malformed line separately. Its approximate position is several degrees from the nearest target.

I screened the individual observations along each predicted sky path, then tested the nearby groups jointly at their recorded times and stations. The covariance included the propagated orbit uncertainty, independent measurement errors of 0.30″ and, separately, 0.50″ per coordinate, and a shared 0.20″ term. I used a 1% lower-tail acceptance boundary for the fit probability, retaining groups with fit probability above 1%.

No isolated tracklet passed either error model for any of the three objects.

The nearest groups by mean separation were:

A19: 94H0C8, station 699, 2007-04-17, four observations, 669.19″ away.
A27: P21McFw, station F52, 2023-10-17, three observations, 148.36″ away.
A32: PWC6UA6, station 644, 2007-01-04, three observations, 849.26″ away.

All three also fail the motion-sensitive fit. The C51 observations used a geocentric fallback. Their closest approach to any of these paths was over 1,480″, far too large for spacecraft parallax to explain.

As a positive control, the same search recovered A17's S027039 at W84 on 2013-11-04.

For an estimate of accidental ITF associations, I calculated the area of translations of each predicted track that would allow a nearby group to pass its joint fit, then divided the summed acceptance area by a 5°-radius comparison area. The expected accidental matches per specified orbit were approximately:

A19 —
2.2
×
10
−
6
2.2×10
−6
 to
4.2
×
10
−
6
4.2×10
−6
.
A27 —
6.7
×
10
−
8
6.7×10
−8
 to
2.4
×
10
−
7
2.4×10
−7
.
A32 —
9.2
×
10
−
7
9.2×10
−7
 to
1.8
×
10
−
6
1.8×10
−6
.

These are conditional local-density estimates, sensitive to sparse sampling and nonuniform survey coverage. They are not posterior probabilities that an object has an unrecognized designation.

SkyDex and OrbitSift

I screened 99,396 extracted SkyDex positional records, representing 95,904 unique positions, plus 2,470 orbital-element records, including the 540-row GCT table. I also searched 11,018 OrbitSift v6 positions.

For the GCT entries I allowed orbital phase to vary, including independently at different comparison dates as a generous preliminary test.

No assignment survived the positional and orbital checks. A27 has several loosely similar orbital-plane candidates, but none follows its observed trajectory. In particular, GCT0028 does not fit.

The SkyDex and OrbitSift controls recovered GCT0364.

This screening cannot rule out unpublished observations, incomplete public coverage or every possible error in an existing catalog orbit.

8. Chance alignment and final recommendation

I tested the ground-only predictions with each complete night omitted. The full prediction file contains the predicted RA, Dec, residual, covariance, normalized distance, local source density and acceptance area for every retained measurement.

Before rejecting stationary objects, the median expected number of unrelated ≥5σ peaks in the individual 99% prediction regions was about 0.00058 for A19, 0.00035 for A27 and 0.00070 for A32.

A19's endpoints deserve more care because their prediction regions grow substantially when omitted. I repeated the density test with the other-night rejection applied, counting surviving peaks in larger areas around these images.

March 2018 g — expected 0.0038 unrelated peaks at least as strong as the measured source.
March 2018 r — 0.0094.
February 2020 g — 0.0089.

These estimates remain conditional on the specified images and the already selected orbit. Shared fields, shared controls and the previous search freedom prevent multiplying them into a defensible overall false-link probability. The agreement across independent nights, the small orbit residuals and the TESS checks provide the stronger combined evidence.

My recommendation is to prepare the 44 unmarked positions for human review. Keep all eight marked claimed exposures and the additional November diagnostic out of the proposed reports. Preserve the CFHT timing explanation and the A32 right-ascension discrepancy in the review record.

I independently verified every displayed residual against coordinates calculated from the saved orbit, including the withheld claims. This caught and corrected an earlier export sign error. Both measurement locks, the final table, the orbit fits and the TESS comparisons reproduced from the extracted audit archive.

No astronomer has reviewed these results. No submission has been made.

3:57 PM
