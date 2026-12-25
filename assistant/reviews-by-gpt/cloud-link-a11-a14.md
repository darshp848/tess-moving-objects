# Do the early and late sightings of A14 and A11 belong together? Answer of GPT-6.3 Astra

Final message of a cloud session of GPT-6.3 Astra (OpenAI), 24 December 2026, 23:46 UTC, copied as it is. It worked alone and saw no result of branch link-1. No astronomer has checked it. Nothing was sent to anyone.

A14 — No under the locked 3″ rule. The single images strongly support the link and rule out the proposed 30″ shift. The 2009 group can still move 7.54″ with one orbit, and 2018 can move 1.07″. I would keep the 2020 ultraviolet position out of a submission pending independent confirmation.

A11 — Yes, single images alone show the link. The allowed shifts are 0.22″ for 2014 and 0.18″ for 2018. Even using only the six additional CFHT r images gives 0.32″ and 0.24″.

Download the complete analysis, code and locked measurements — links.zip · REPORT.md · All 1,190 exposure entries · 32 qualifying positions · Control measurements

The packaged analysis reproduced both search orbits and both single-image fits. All measurement, photometry and timestamp hashes verified.

What changed

I used the 21 A14 and five A11 positions from the specified tables on main. I kept the four excluded branches closed. Nothing was submitted or pushed.

A14. Nine qualifying images on seven nights give χ² 46.00 for 54 degrees of freedom, p = 0.772. The original 2009/2018 limits were 356.0″/206.7″. The five Pan-STARRS images alone added to that baseline give 7.84″/20.00″. Adding Mt Lemmon as well gives 6.58″/1.21″. Removing one new night at a time from the full fit gives ranges of 6.64–11.44″/0.93–1.79″. Adding a shared 0.05″ error per night gives 8.45″/1.30″.

14 January 2021, Mt Lemmon. M023 passes at S/N 5.82. My new position differs from the earlier reduction by −0.003″ east and −0.005″ north. It lies 0.88σ from the fit without its night. With just this image added, the original groups can still move 163.5″/80.0″ and the new point 132.7″. A 30″ translation still fits. In the full set, removing M023 changes the limits to 7.46″/1.05″. Its value is greatest alongside Pan-STARRS when the other late images are unavailable.

17 December 2020, CFHT. The u source passed the image rule. Two other u nights show peaks of 0.96 and 1.88 where a persistent source should have given about 6.25 and 7.12. But the source is 4.07σ from the orbit fitted without its night. Keeping it in the primary test avoids clipping. Excluding it gives 6.64″/0.97″. Excluding both ZTF points instead gives 6.11″/0.87″.

A11. Twenty-three qualifying images on 13 nights give χ² 29.67 for 50 degrees of freedom, p = 0.990. The original five observations admit bound orbits displaced by at least 10,350″/4,970″. These are feasible examples near a very long degeneracy. Dropping one new night at a time gives 0.22–0.25″/0.17–0.19″. A shared 0.05″ per night gives 0.31″/0.22″. Every new position lies within 1.72σ of its prediction with that night left out.

20 September 2020, ZTF. The source is unusually bright at r = 21.05 compared with the CFHT measurements near 22.2. The next two ZTF nights give 1.89 and 1.09. Four additional Pan-STARRS peaks range from 2.80 to 3.31, suggesting possible contamination. I would flag this position. Without it the limits are 0.22″/0.19″.

Test and limits

I froze the rule at 22:45:54 UTC and SHA256-locked each extraction locally before comparison. I already knew the previous Mt Lemmon result. The search combined the supplied ground positions, TESS sectors 20/47 for A14 and 18/58/85 for A11, 8/16 Catalina nightly positions and ZTF information. A14 used eight ZTF season positions. For A11 I sampled the available ZTF orbit at three seasons with an assumed 0.27″ error. I removed the same-night Catalina stack when testing its frames. ZTF season data can overlap the search images. All listed sources also fall inside the search ellipses with all Catalina stacks and ZTF removed. The maximum normalized distances then are 0.67 for A14 and 0.87 for A11.

I propagated Gaia DR3 stars with proper motion and parallax and fitted local plates with ≥15 stars. I fitted an empirical stellar profile and sky, taking the larger of local and fit noise. The centre had to lie inside the 3σ ellipse including 0.15″ and 0.12 times the seeing in quadrature. I required S/N ≥5, width 0.6–1.6 times stellar, a clean core, no significant second core and two distinct other nights below 3 at the fixed sky position. Comparisons include other bands and some shallower images. Some Pan-STARRS controls are about 0.5 mag shallower than the target. Several Mayall VR widths are near the lower cut. Removing all CFHT images still gives 0.32″/0.22″ for A11. Keeping only additions at S/N ≥10 gives 0.31″/0.23″.

For the link I refitted a six-component bound orbit with planetary gravity, observatory parallax and light time, using only single images. I translated each UTC year rigidly east and north. I estimated the largest displacement from zero with Δχ² ≤11.83 relative to the unshifted fit. I checked the local ellipse by nonlinear refits for the primary tests. Single additions use refits along the long direction and omissions use the local approximation. The rule requires both original groups below 3″, p >0.001 and no critical dependency. I chose 3″ before measuring.

With all qualifying singles the best 30″ trials cost about 565/21,600 in Δχ² for A14 and 235,000/613,000 for A11.

The other year limits in arcseconds are 2012 0.46, 2013 0.43, 2020 1.61 and 2021 1.39 for A14. For A11 they are 2010 0.52, 2011 0.35, 2012 0.25, 2016 0.30, 2017 0.16, 2020 0.85, 2021 1.38 and 2023 0.97. The best local east/north translations of the original groups are (−2.07, −1.80) and (−0.27, −0.11) for A14, and (0.00, −0.01) and (0.00, −0.04) for A11.

The complete displacement experiments are in motion14.csv and motion11.csv, including the individual-night tests.

A14 had 591 target entries, 517 usable tests and 1.02 expected unrelated peaks. A11 had 599 target entries, 496 usable tests and 1.56 expected unrelated peaks. I used ellipse area times (local ≥5σ peaks + 0.5) divided by usable sky area within 165″ outside the central exclusion. This includes stationary objects. Repeated fields and overlapping warps are correlated, so these expectations are not false-link probabilities.

New measurements

Each row is one image. Errors and observed minus computed residuals are east and north in arcseconds. Magnitudes use Pan-STARRS stars. A dash means no matching calibration.

The ellipse gives 3σ semiaxes in arcseconds and angle east of north in degrees. λ is the expected unrelated count in thousandths. The next column gives two control peaks with filters, preferring the same band and greater depth.

Alone gives the two original year limits in chronological order and then the new year's limit when adding just that image. Omit gives the original limits with that image removed from the full fit. All limits are in arcseconds.

The UTC display carries milliseconds, which exceed the known clock accuracy in some archives. Mayall records approximate UTC. I used the shutter interval for CFHT and ZTF, converted Pan-STARRS TAI to UTC, used the corrected Catalina midpoint and added half an exposure to start times elsewhere. ZTF shutter times supersede the rounded OBSJD after a separate timestamp lock. The files include full identifiers, predicted centres, control dates and uncertainties.

Object Slot Image Station UTC middle RA ° Dec ° σE/N S/N Mag Gaia O−C Ellipse λ×1000 Controls Alone Omit
A14 P074 rings.v3.skycell.1940.025.wrp.i.56224_55109 F51 2012-10-24T13:13:57.139 45.2291143 +29.0310610 0.104/0.104 6.02 21.49i 104 +0.05,-0.03 0.81×0.58@56 2.6 i0.2 i-0.3 137.2/147.5/94.2 11.4/1.79
A14 P091 rings.v3.skycell.2019.020.wrp.r.56621_30487 F51 2013-11-25T07:19:21.098 49.5880337 +32.9395236 0.095/0.095 5.99 22.01r 103 +0.08,+0.10 0.78×0.55@56 2.1 r1.3 r0.7 151.5/140.8/109.2 7.26/1.26
A14 P092 rings.v3.skycell.2019.020.wrp.r.56621_31634 F51 2013-11-25T07:35:52.777 49.5873129 +32.9393850 0.099/0.099 6.35 21.86r 103 -0.11,-0.07 0.79×0.57@56 2.3 r1.4 r2.0 151.6/141.1/109.6 8.32/1.07
A14 P093 rings.v3.skycell.2019.020.wrp.r.56625_33502 F51 2013-11-29T08:02:46.333 49.3637709 +32.9045676 0.084/0.084 7.01 21.80r 105 -0.02,+0.02 0.77×0.55@56 1.5 r0.4 r1.0 150.4/140.9/109.2 7.65/1.23
A14 P094 rings.v3.skycell.2019.020.wrp.r.56625_34659 F51 2013-11-29T08:19:25.575 49.3631269 +32.9044294 0.110/0.110 5.03 22.05r 105 -0.01,-0.10 0.77×0.55@56 1.7 r1.5 r1.6 151.8/141.8/110.1 7.91/1.06
A14 C001 2570633p T14 2020-12-17T13:16:48.286 118.2113674 +47.6899910 0.124/0.125 5.37 — 32 +0.32,-0.19 0.63×0.60@105 2.6 u1.9 u1.0 163.7/82.6/137.7 6.64/0.97
A14 Z031 ztf_20210113286863_000748_zr_c12_o_q4_sciimg.fits I41 2021-01-13T06:53:20.724 116.4063825 +48.1219833 0.163/0.169 6.22 20.84r 101 -0.30,-0.16 0.80×0.76@105 1.0 r0.7 r0.2 163.8/81.0/133.7 7.49/1.02
A14 M023 g96_20210114_2b_n47037_01_0004.arch G96 2021-01-14T06:47:47.552 116.3337418 +48.1305316 0.274/0.261 5.82 — 101 -0.22,+0.08 1.04×1.01@105 2.0 r-0.1 r1.8 163.5/80.0/132.7 7.46/1.05
A14 Z045 ztf_20210118408299_000748_zr_c12_o_q4_sciimg.fits I41 2021-01-18T09:48:14.937 116.0328902 +48.1590819 0.168/0.153 6.02 21.33r 102 -0.38,+0.03 0.77×0.73@104 1.1 r0.7 r1.7 162.9/79.6/131.6 6.78/0.93
A11 P036 rings.v3.skycell.1852.053.wrp.r.55475_53367 F51 2010-10-06T12:48:49.907 18.2994736 +26.3287396 0.116/0.116 6.05 21.70r 103 -0.03,-0.06 0.95×0.65@70 2.2 r1.2 r1.0 94.0/23.3/230.9 0.22/0.18
A11 E002 WFI.2011-11-02T02:15:09.971 809 2011-11-02T02:15:24.967 19.6168935 +26.9191528 0.077/0.077 7.89 — 83 +0.00,+0.04 0.85×0.57@71 13.0 z0.8 z1.3 88.0/23.6/169.2 0.23/0.17
A11 C002 1522055p T14 2012-01-28T05:21:08.226 19.0306019 +26.1406823 0.053/0.053 36.63 22.21r 70 +0.01,-0.01 0.97×0.59@64 12.0 r0.2 r1.2 60.6/21.1/172.0 0.22/0.18
A11 C004 1525521p T14 2012-02-15T06:16:40.856 19.3381966 +26.1177194 0.058/0.058 21.30 22.26r 50 -0.04,-0.01 0.96×0.62@62 7.8 r1.8 r1.1 54.1/20.3/164.3 0.22/0.18
A11 P044 rings.v3.skycell.1853.077.wrp.z.56291_27828 F51 2012-12-30T06:40:58.584 20.7636463 +27.1014887 0.104/0.104 5.13 21.06z 104 +0.14,+0.10 0.86×0.57@67 1.1 z1.7 z2.4 59.4/22.1/115.0 0.23/0.17
A11 N001 k4m_160126_032550_ooi_zd_ls9.fits.fz U90 2016-01-26T03:26:43.052 26.8255583 +29.1592141 0.071/0.071 12.85 21.36z 99 -0.03,+0.03 0.73×0.62@63 4.7 z1.7 z1.1 5.29/11.1/4.07 0.22/0.18
A11 K00 k4m_170108_034811_ori.fits.fz U90 2017-01-08T03:48:26.052 28.8350786 +29.9842354 0.071/0.073 9.44 — 98 +0.03,-0.03 0.64×0.55@65 1.6 r-0.4 z1.7 46.2/13.6/16.8 0.22/0.17
A11 K01 k4m_170108_035003_ori.fits.fz U90 2017-01-08T03:51:18.054 28.8350835 +29.9842020 0.133/0.133 8.92 — 23 +0.06,-0.09 0.91×0.85@65 4.9 r-0.6 z1.6 47.4/13.5/16.9 0.22/0.17
A11 K02 k4m_170108_035317_ori.fits.fz U90 2017-01-08T03:54:32.053 28.8350991 +29.9841592 0.142/0.142 7.90 — 26 +0.12,-0.17 0.89×0.82@65 4.8 r-0.8 z1.6 51.1/14.0/17.9 0.22/0.17
A11 K03 k4m_170108_035631_ori.fits.fz U90 2017-01-08T03:57:46.053 28.8350442 +29.9841901 0.180/0.180 6.66 — 20 -0.04,+0.02 0.94×0.88@65 5.0 r-0.5 z1.2 44.9/13.6/16.4 0.22/0.18
A11 K04 k4m_170108_040045_ori.fits.fz U90 2017-01-08T04:02:00.053 28.8350283 +29.9841378 0.197/0.197 5.40 — 26 -0.08,-0.08 0.88×0.81@65 4.0 r-0.6 z0.7 46.2/13.5/16.6 0.22/0.18
A11 K05 k4m_170108_040359_ori.fits.fz U90 2017-01-08T04:05:14.052 28.8350317 +29.9841664 0.112/0.100 8.32 — 80 -0.05,+0.10 0.73×0.65@65 3.9 r-0.5 z0.7 44.9/14.1/16.9 0.22/0.18
A11 K06 k4m_170108_040713_ori.fits.fz U90 2017-01-08T04:08:28.052 28.8349787 +29.9841113 0.124/0.124 9.15 — 27 -0.21,-0.03 0.88×0.82@65 4.4 r-0.3 z0.0 45.0/13.7/16.7 0.22/0.18
A11 K07 k4m_170108_041046_ori.fits.fz U90 2017-01-08T04:12:01.052 28.8350735 +29.9840873 0.147/0.147 7.92 — 25 +0.10,-0.04 0.91×0.85@65 4.3 r-0.6 z0.7 46.2/13.4/16.6 0.22/0.17
A11 K08 k4m_170108_041401_ori.fits.fz U90 2017-01-08T04:15:16.053 28.8350665 +29.9840685 0.147/0.147 7.85 — 22 +0.09,-0.03 0.91×0.84@65 4.5 r-0.6 z0.5 46.0/13.3/16.5 0.22/0.17
A11 K09 k4m_170108_041715_ori.fits.fz U90 2017-01-08T04:18:30.053 28.8350352 +29.9840536 0.135/0.136 8.23 — 27 +0.00,-0.01 0.88×0.82@65 4.9 r-0.6 z0.0 45.2/13.4/16.4 0.22/0.18
A11 C017 2164376p T14 2017-08-18T14:27:38.483 33.4766063 +31.4276394 0.051/0.051 60.50 22.19r 57 -0.01,-0.02 0.51×0.49@81 5.6 r1.5 r1.0 171.8/12.9/22.4 0.23/0.18
A11 C019 2165468p T14 2017-08-24T13:16:56.327 33.4404056 +31.4636502 0.051/0.051 63.99 22.20r 74 +0.00,-0.02 0.52×0.50@79 8.2 r0.8 r0.8 195.4/12.8/22.3 0.23/0.18
A11 C020 2165469p T14 2017-08-24T13:20:38.005 33.4403867 +31.4636664 0.051/0.051 63.48 22.20r 70 +0.01,-0.01 0.51×0.50@79 7.6 r1.0 r1.0 194.0/12.8/22.1 0.23/0.18
A11 C024 2229696p T14 2017-11-24T10:05:22.429 31.5476681 +31.1344363 0.052/0.052 45.56 22.22r 49 -0.00,-0.03 0.55×0.52@74 6.3 r2.4 r2.1 267.5/11.3/17.4 0.22/0.18
A11 Z012 ztf_20200920367211_000653_zr_c06_o_q2_sciimg.fits I41 2020-09-20T08:49:03.002 39.9089874 +33.2651629 0.162/0.161 6.90 21.05r 99 +0.17,+0.11 0.84×0.83@82 1.7 r2.9 r2.9 603.5/40.1/83.5 0.22/0.19
A11 M078 g96_20211128_2b_n34016_01_0003.arch G96 2021-11-28T04:27:27.070 40.6312028 +33.4492668 0.253/0.253 5.19 — 103 -0.31,+0.24 0.97×0.96@66 2.7 r1.9 r1.2 512.7/34.6/142.5 0.23/0.18
A11 Z044 ztf_20231021365741_000654_zr_c11_o_q1_sciimg.fits I41 2023-10-21T08:47:25.004 46.4835124 +34.6240103 0.190/0.190 5.10 21.23r 102 +0.01,-0.17 0.81×0.78@79 2.0 r1.3 r0.6 296.0/28.4/318.6 0.25/0.18
Archive coverage and exposure scores

I searched NOIRLab across cameras, Legacy DR9/10, CADC and SSOIS, Pan-STARRS warps, Catalina and Mt Lemmon, ESO raw and processed lists, Subaru, Gemini, SDSS, WFCAM, PTF, ZTF and additional CATCH surveys. The search is incomplete. Subaru listed seven HSC images for A14 and four for A11. I could not obtain public pixels without registration. Three 2026 CFHT CaHK products denied access. Gemini and SDSS yielded no usable additional detector overlap. Both A14 DECam products missed the silicon. The other two nearby ESO WFI pointings were off detector. Missing pixels and rejected fields are untested.

The list includes 536 Mt Lemmon/Bok entries, 49 selected Bigelow frames, 12 WFCAM exposures, 203 Pan-STARRS warps, 125 PTF and 150 ZTF attempts. I prioritized depth and seeing. Some IRSA queries timed out or returned gateway errors. Many shallow, infrared and non-optical pointings were screened by metadata only.

Read slots from left to right. B is Bigelow, C MegaCam, D DECam, E ESO WFI, K Mayall VR, L NEAT/LONEOS, M Mt Lemmon/Bok, N Mayall z, P Pan-STARRS, S SDSS, T PTF, W WFCAM and Z ZTF.

Each slot maps to a filename in inventory.csv. Scores are the fitted peak inside the ellipse or the signed centre score if no fit qualified geometrically.

A trailing f marks a high centre-only score.
A trailing + marks a qualifying image and ! a rejected shape or blend.
p means unreliable plate, x masked or unusable pixels, e edge or off detector and u unavailable.

The cut uses unrounded scores. The A11 score of 5.0 without a plus on CFHT 1860547p is below threshold.

CFHT 2170829p failed the residual-core cut. The bright A11 group M240–242 coincided with a persistent source. For Mayall K11–16 the fitted scores were below 5 despite high fixed-position scores. Duplicate amplifier, plate and cutout reductions count once.

Object Slots S/N in order
A11 B 001–005 -2.2 -1.2 -0.5 0.6 0.7
A11 C 001–025 u 36.6+ u 21.3+ e u e e u 5.0 2.6 u e e u u 60.5+ e 64.0+ 63.5+ 60.8! 0.1 x 45.6+ e
A11 C 026–026 u
A11 E 001–003 e 7.9+ e
A11 K 00–16 9.4+ 8.9+ 7.9+ 6.7+ 5.4+ 8.3+ 9.2+ 7.9+ 7.9+ 8.2+ 2.6 3.8 4.2 4.4 3.0 4.4 4.8
A11 L 001–025 x x x 2.9 1.1 1.4 p p p 0.2 p p p p 0.5 -0.1p 1.0 2.3p -0.5 p -0.7p -1.1p 0.1 p 1.2
A11 L 026–050 0.6 0.0p 0.1 1.8p 0.4p 0.6 -0.2 p p -0.5 1.0 0.4 0.3 0.2 p p 0.5p p p 0.4 1.0 -0.3 -0.3 0.4 0.6
A11 M 000–024 9.6f 4.5 6.0f 6.7f 2.5 2.6 1.9 2.0 1.0 4.8 4.9 2.1 2.1 2.2 0.5 0.9 2.5 1.5 3.3 3.7 2.1 2.2 1.9 2.9 2.3
A11 M 025–049 0.2 -0.1 1.3 2.6 3.3 1.7 2.5 1.5 3.4 2.2 2.3 0.2 0.4 2.1 -0.2 1.9 1.8 1.7 2.8 0.8 -0.4 1.6 1.0 0.5 1.5
A11 M 050–074 0.9 1.0 2.2 1.6 2.5 3.2 2.1 2.2 1.7 3.4 1.6 2.5 4.8 2.8 1.4 2.2 2.2 3.6 -1.7 -1.2 -1.2 -1.6 3.6 2.7 3.1
A11 M 075–099 2.6 2.8 3.9 5.2+ 4.7 1.7 0.2 0.8 1.8 3.1 -0.2 2.4 2.6 0.4 2.5 0.1 1.4 3.4 1.8 2.9 1.1 1.9 3.6 3.8 4.2
A11 M 100–124 3.0 3.4 1.5 2.4 2.3 2.5 1.1 0.7 -2.5 -1.9 -1.8 -1.4 0.5 1.2 1.0 4.3 0.3 2.2 3.0 1.3 0.6 2.6 1.9 0.7 p
A11 M 125–149 9.1f 9.2f p 9.2f 8.9f 8.3f 7.6f p 7.8f 8.0f 8.1f 7.4f p 7.8f 6.6f 2.8 3.0 2.8 2.6 1.5 2.5 1.9 2.3 2.0 1.1
A11 M 150–174 1.2 2.2 -0.2 -0.5 -0.9 -0.5 2.9 0.9 2.5 2.5 2.7 3.0 0.9 1.4 -1.7 -1.3 -1.5 -2.0 -1.7 -1.9 -1.8 -1.6 -1.7 -1.4 -1.8
A11 M 175–199 -1.2 1.3 1.3 0.9 1.5 4.9 2.2 4.6 2.8 3.5 1.3 3.6 3.5 1.3 1.8 2.1 2.7 4.8 3.6 3.1 3.0 2.6 1.3 1.6 1.7
A11 M 200–224 0.9 2.0 3.1 3.0 0.4 1.0 0.7 0.9 3.4 1.8 2.5 3.6 0.8 1.1 1.1 0.7 -1.6 -1.6 -1.4 -1.5 1.3 0.7 0.7 1.3 3.9
A11 M 225–249 0.9 4.5 4.6 0.5 0.5 1.8 -0.2 1.6 e 1.0 e 2.3 0.2 3.5 2.7 27.3! 24.3! 15.5! 14.3f 5.7f 3.5 3.0 1.3 1.3 0.9
A11 M 250–255 0.6 -0.8 -1.0 p 0.0 1.7
A11 N 001–001 12.9+
A11 P 001–025 x x x x p p p p p p p p x x 4.6 0.7 0.3 1.7 -0.4 -0.1 1.2 2.2 0.0 -0.4 0.0
A11 P 026–050 1.1 1.9 1.5 4.0 x 3.2 x 2.2 x 3.9 6.0+ 4.0 x x p p 3.9 1.7 5.1+ x 1.9 1.8 x x 2.6
A11 P 051–075 x x 1.7 3.0 x x x x 2.3 1.7 x x x x p 3.2 p 3.0 x 4.1 1.5 2.5 x x p
A11 P 076–078 4.0 3.0 x
A11 S 001–010 e e e e e e e e e e
A11 T 001–025 3.2 3.2 1.3 2.4 2.2 3.9 3.0p 3.3 0.4 0.9 4.3 1.9 2.9 0.0 0.1 1.5 3.1 -0.3 1.4 2.3 -0.1 1.4 3.5 2.7 -0.3
A11 T 026–050 2.1 2.3 3.0 0.7 2.8 1.9 -0.7 1.6 1.5 3.9 1.8 0.9 0.0 2.4 0.3 1.9 1.5 1.5 1.6 -1.1 0.9 0.6 0.8 1.8 -1.1
A11 T 051–075 0.7 1.6 1.2 1.8 1.6 2.4 3.1 2.2 4.0 4.4 0.6 0.2 0.8 1.8 3.1 1.7 3.4 1.5 1.5 1.9 0.7 2.0 2.2 0.0 0.5
A11 T 076–077 2.2 1.5
A11 W 001–012 1.6 1.0 2.5 2.3 2.1 2.3 2.9 2.0 2.6 0.7 2.3 2.7
A11 Z 001–025 2.3 0.9 1.4 0.4 2.9 1.2 0.7 3.1 2.0 1.8 3.2 6.9+ 1.6 1.7 3.8 1.2 2.4 2.5 3.3 -1.1 2.2 18.8f 4.2 3.9 4.0
A11 Z 026–050 2.7 1.1 2.7 3.7 2.5 -1.4 2.1 -0.8 6.7f 2.7 1.2 3.6 2.8 4.3 1.3 1.7 3.7 3.8 5.1+ 2.2 3.9 4.2 3.7 2.3 1.8
A11 Z 051–064 2.3 3.6 2.2 2.9 4.7 2.0 2.0 3.3 2.8 1.5 2.5 0.5 7.7f 4.6
A14 B 001–025 1.0 2.2 3.6 4.4 2.1 1.3 1.5 2.9 -0.9 4.1 3.0 1.9 1.6 p 2.2 3.4 1.6 1.8 1.5 5.2f 4.1 0.7 2.1 0.5 1.4
A14 B 026–044 0.7 0.8 4.9 2.3 1.4 2.5 1.1 3.8 0.8 1.9 1.0 1.3 0.0 2.3 p 0.5 2.0 1.9 2.3
A14 C 001–007 5.4+ u e 3.5 u u u
A14 D 001–001 e
A14 M 000–024 -1.1 0.8 0.4 -1.7 -0.8 0.2 1.4 -0.9 -0.7 2.4 0.6 2.5 1.7 2.4 3.3 2.2 1.7 3.6 2.8 3.1 2.7 0.6 4.7 5.8+ 0.0
A14 M 025–049 2.1 2.7 1.7 1.9 3.0 2.6 3.2 3.9 2.7 2.7 2.7 1.5 0.6 2.2 2.6 4.2 3.9 2.3 2.5 2.0 1.6 2.1 2.4 2.4 0.2
A14 M 050–074 3.2 -0.2 4.0 1.9 2.3 0.3 0.0 -0.6 0.8 0.8 1.5 2.7 2.6 2.5 2.0 1.5 2.3 2.5 2.1 1.9 2.4 1.5 2.1 2.0 4.5
A14 M 075–099 4.1 1.5 0.4 1.4 1.3 0.4 0.8 0.7 1.7 1.3 0.2 1.6 3.0 4.1 1.3 1.5 2.4 2.6 0.7 3.9 0.1 -2.0 -2.1 -1.9 -2.2
A14 M 100–124 -0.4 1.1 0.3 2.2 2.1 0.9 1.0 1.0 2.5 2.5 0.8 1.5 1.4 0.4 1.6 2.3 1.9 2.4 2.6 3.5 -0.3 1.0 1.5 0.1 2.4
A14 M 125–149 1.9 3.8 1.1 -0.4 3.0 1.4 -0.7 3.7 1.5 -0.3 2.3 1.0 0.1 0.3 0.0 2.3 3.6 1.9 3.1 1.7 p 0.8 p -0.1 0.6
A14 M 150–174 -0.2 1.2 0.0 0.5p -1.0 1.6 1.5 p 0.7p -0.2 0.5 0.5 0.7 0.7 1.5 0.8 2.9 -1.1 0.5 -1.1 0.9 0.0 -1.0 0.0 0.2
A14 M 175–199 1.0 -1.5 0.1 3.4 1.9 1.5 0.6 -0.3 1.9 2.7 1.3 1.1 -0.4 0.7 0.2 0.6 1.4 1.8 2.2 0.1 2.5 1.5 -0.8 0.8 0.6
A14 M 200–224 0.9 0.2 -0.1 1.9 0.4 0.2 2.2 -0.1 0.7 0.4 0.5 0.9 -0.3 -0.3 1.0 1.4 0.0 2.6 -0.6 1.4 1.4 2.1 1.0 1.7 0.9
A14 M 225–249 1.7 3.2 -0.4 1.0 0.9 -1.1 -0.2 0.7 2.3 0.4 1.2 -0.2 2.6 -0.9 0.4 -0.1 2.2 0.9 0.3 0.0 3.2 1.3 0.9 -0.7 0.6
A14 M 250–274 0.6 1.9 1.7 0.8 -0.8 3.4 0.7 0.7 1.2 -0.4 0.5 0.4 -0.1 1.8 1.0 -0.6 1.6 -1.1 3.0 -0.4 2.4 0.9 2.1 1.4 2.1
A14 M 275–279 0.6 -0.5 4.0 1.5 3.3
A14 P 001–025 x 2.3 -0.3 2.0 1.4 2.4 -0.3 x x x x 2.0 1.1 2.1 0.3 0.5 0.9 1.0 x 2.6 x x 4.3 x 2.7
A14 P 026–050 1.3 -0.4 p x x x 4.5 -0.1 x 2.8 x 1.8 0.3 x 0.8 0.7 x x 2.6 2.1 2.8 x x x x
A14 P 051–075 4.0 2.9 3.7 x x x x x x x x x 0.9 p 1.7 p x 2.0 x 1.6 x x 2.7 6.0+ 4.8
A14 P 076–100 x 0.8 x 2.9 2.2 3.7 x 3.5 2.1 2.8 0.2 2.0 2.6 x x 6.0+ 6.4+ 7.0+ 5.0+ x x 2.7 2.5 3.7 2.8
A14 P 101–125 x -0.5 -0.5 x x x 3.3 1.9 0.6 1.3 x p x p p x p x x x x x 3.2 p 2.4
A14 T 001–025 0.4 -1.4 1.7 2.6 -2.1 -0.5 1.9 3.4 0.7 1.4 2.5 -0.2 0.6 1.6 1.3 0.4 2.2 2.1 0.3 1.1 0.5 0.7 0.8 1.9 2.5
A14 T 026–048 0.6 0.2 1.6 2.2 1.6 1.5 4.8 3.1 -0.2 0.8 2.4 0.5 1.0 0.8 3.4 4.6 0.2 0.8 -0.3 1.7 -0.1 -2.2 1.3
A14 Z 001–025 1.5 2.5 2.3 1.9 2.3 1.7 3.6 4.6 2.6 15.7f 17.6f 11.8f 2.9 3.4 1.9 1.5 2.2 2.7 3.0 1.1 3.3 1.3 2.5 1.6 1.2
A14 Z 026–050 4.2 2.1 2.2 2.6 4.1 6.2+ 4.2 3.9 3.5 3.6 0.0 3.8 1.5 0.2 3.2 2.2 3.4 3.3 3.3 6.0+ 1.4 3.0 4.4 0.4 2.7
A14 Z 051–075 1.1 3.3 2.4 1.7 2.1 2.5 -0.2 3.5 3.4 3.7 2.5 4.1 3.4 2.2 1.3 4.3 3.4 3.6 4.3 3.0 1.9 1.8 1.4 24.5f 18.5f
A14 Z 076–086 18.6f 13.3f 1.5 3.1 1.5 1.6 1.4 1.8 4.5 3.4 0.6
