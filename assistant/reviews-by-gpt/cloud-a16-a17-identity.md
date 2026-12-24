# Are A16 and A17 already known? And all ground positions of A17

By GPT-6.3 Astra (Codex cloud), 24 December 2026, 19:10 to 19:30 UTC. Task: prompt in the chat. The text below is Astra's final message as shown in the chat, so tables have lost their lines. The zip files it names are not in this repository. **No astronomer has checked it.** The lead assistant has read it, not run it again. The positions of A17 come from this one session.

---

Verdict — I found no published orbit or designation matching either A17 or A16. A17 has been observed before under S027039, an isolated MPC tracklet. A16 has no matching isolated tracklet. I would publish both as “no catalog identity found in the sources checked on 24 December 2026.” Withheld positions, unpublished links and later updates remain open.

Isolated tracklets and chance fits

I searched the MPC isolated file stamped 18:26 UTC. I checked 8,868,455 positions and grouped observations by identifier, station and time. Only one tracklet passed.

Target Tracklet Observatory UTC date Result
A17 S027039 W84, Cerro Tololo DECam 2013-11-04 Three positions over 3.50 h
A16 None — — Nearest tracklet mean about 376″ away

With all 2013 and 2014 positions omitted, TESS and the 21 later A17 positions predict S027039 to 0.215″, 0.113″ and 0.134″. The old arc helped select the later detections, so this checks consistency. The extended fit including S027039 gives 0.076″, 0.111″ and 0.121″.

For the original association, use the wider search odds. In the earlier 50,000 displaced searches, 1.47% passed the original A17 screen, rising to 4.07% with a two-coordinate sky gate. Across 14 targets, 9.20% passed the original screen somewhere. Allowing six orbit parameters to move, 117/50,000 unrelated fits survived for A17 (0.234%), or 25/50,000 with S45 (0.050%).

For the present orbits, I calculated the fraction of a 3° displacement disk where any unrelated tracklet would fit. I allowed 0.30″ per position, 0.20″ shared per tracklet and propagated orbit uncertainty. I required a joint χ² upper tail above 1%.

A17 excluding 2013–14 gave about five fits per million displaced paths, varying from one to six per million at radii of 1°–5°. Only four contributing groups in the 3° test had three or more observations. The estimate is too sparse to assign precise odds to a three-position match.
A16 gave about 1.1% for any match, varying from 0.64% to 2.16%. Two-position groups from station 645 dominate. Doubling the TESS prior errors raises the 3° result to 4.1%.

These local frequencies depend on the chosen orbit and error model. They cannot establish posterior probabilities or be multiplied together.

Identity checks

I used A17’s extended orbit. Holding A16’s supplied a, e and i fixed at JD 2458556.5 leaves residuals of 1.19″ and 1.71″ after fitting the other angles. I also updated the three-sector TESS solution with the two W84 places, giving a ≈ 20.786 au, e ≈ 0.35175 and i ≈ 45.912°. Both searches agree.

I independently remeasured both A16 DECam sources, at S/N 12.5 and 19.7. After tying the fields to 40 and 135 Gaia DR3 stars, the positions agree with the supplied places within 0.08″.

MPCORB — I compared 1,603,986 orbits at their own last observation dates, scanning the entire year for one missing month and day. Among objects with a > 5.5 au, including 4,948 short arcs in the main run, the closest were 2026 ER175 for A17 at 0.65° and 2010 DJ10 for A16 at 4.02°. The known control (84922) was recovered within 81″.
JPL — I checked 28,568 asteroid records with a > 4 au, 4,099 comets and 989 MPC comet entries. Seven two-pass W84 searches for asteroids with a > 5.5 au returned one neighbor. 2026 DE92 was 577.7″ from A17 on 2023 May 14 and 38.7° away on its own last date.
SkyDex — I searched public orbit and position files, including all 540 GCT rows. No compatible plane and perihelion. In OrbitSift v6, the nearest of 11,018 released position rows was 0.81° away for A17 (GCT0364) and 0.995° for A16 (GCT0067, designated 2026 DL88).
Giorgi — I propagated 2,194 state vectors and checked 32,382 astrometry rows, including repeats. Nearest measured separations were 0.74° and 0.73°.
Han et al., Tables 1–3, give no match among 11 linked objects and eight candidates. At their barycentric epoch A17 has a ≈ 12.21 au and A16 ≈ 20.59–20.69 au. Even Candidate-6, which shares S6 and S45 with A17, was about 52 au from the Sun.
A17 ground astrometry

There are 28 fitted positions and two additional checks on 18 UTC dates. The last two rows missed the original selection cut but lie within 0.18″ of the extended orbit. The rejected 2010 peaks and exploratory 2012 stack supply no accepted positions.

Coordinates are ICRS degrees. Times are MPC times for S027039 and exposure midpoints otherwise. W84 is DECam. CFHT used 568 in 2015, modeled as T14 in the fit. S/N is the local peak score, which can exceed the earlier fixed-position score.

Native uses the image calibration. PS1 uses same-band field stars from Pan-STARRS DR2, where sufficient. I favor PS1 for 2013. The MPC gives r = 24.0 only on the first observation. The header calibration differs by up to 1.03 mag from my stellar recalibration. CFHT g is also sensitive to the photometry method. Treat hundredths as reporting precision. VR, N708 and N540 retain their own bands.

UTC Site RA ° Dec ° Band S/N Native PS1
2013-11-04 01:27:20.2 W84 24.289625 +0.602500 r 9.9 23.06 23.78
2013-11-04 02:58:38.8 W84 24.285833 +0.600722 r 8.8 23.39 23.95
2013-11-04 04:57:22.5 W84 24.280875 +0.598472 r 9.4 22.84 23.88
2014-10-21 05:52:54.4 W84 35.904100 +1.524189 g 4.8 24.17 24.05
2014-10-21 05:54:55.0 W84 35.903906 +1.524049 r 5.7 23.74 23.62
2014-12-16 03:10:11.5 W84 32.739114 +0.344325 g 4.0 24.24 24.27
2014-12-16 03:12:08.9 W84 32.739083 +0.344260 r 6.3 23.24 23.42
2015-10-06 13:30:32.7 568 49.171199 +2.556967 r 10.5 23.72 —
2015-10-06 13:46:52.9 568 49.170622 +2.556495 g 9.2 24.21 —
2017-12-21 05:51:26.0 W84 75.212403 +1.103023 VR 34.6 22.64 —
2019-02-03 03:44:57.5 W84 91.424978 +1.711179 VR 25.1 22.54 —
2019-02-03 03:47:55.8 W84 91.424885 +1.711258 VR 23.2 22.58 —
2019-12-11 05:36:46.7 W84 116.750728 +0.449057 i 7.5 22.32 22.11
2019-12-11 05:53:56.1 W84 116.750023 +0.448901 i 11.3 22.31 22.14
2020-02-02 02:00:29.9 W84 112.682220 +1.146148 i 14.0 21.97 21.85
2020-11-24 07:16:07.6 W84 138.172229 -0.062879 r 10.1 22.47 22.67
2021-02-01 07:34:36.9 W84 135.172895 +0.225438 r 6.0 21.97 22.20
2021-02-01 08:47:38.0 W84 135.168727 +0.227265 r 7.7 21.60 21.81
2021-03-10 00:51:19.7 W84 132.603057 +1.916982 N708 27.9 22.12 —
2021-03-10 01:22:50.7 W84 132.601966 +1.918083 N708 28.0 22.07 —
2021-03-19 01:56:10.8 W84 132.233211 +2.372381 r 7.3 21.89 22.35
2021-03-22 01:13:37.8 W84 132.144553 +2.518970 r 7.0 22.38 22.57
2022-01-27 07:06:06.5 W84 157.237271 -1.059375 N540 11.3 21.97 —
2022-01-27 07:21:35.7 W84 157.236620 -1.059033 N540 9.7 22.11 —
2022-01-28 07:07:41.7 W84 157.177655 -1.029761 N540 12.2 21.95 —
2022-01-29 06:22:06.5 W84 157.118935 -1.000288 N540 6.3 22.16 —
2022-01-29 06:30:35.6 W84 157.118538 -1.000105 N540 16.4 22.02 —
2022-01-29 07:01:32.8 W84 157.117183 -0.999429 N540 16.6 21.89 —
2023-04-17 04:58:10.5 W84 171.710603 +1.331147 r 8.9 22.67 22.90
2023-05-14 00:39:25.5 W84 170.978332 +2.201120 N540 9.2 22.68 —

Full report · Ground table with residuals and image IDs · Code, catalog checks and replay data
