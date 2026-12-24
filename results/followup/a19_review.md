# A19: review by a session that did none of the work

Outside reviewer (Claude Fable 5.2), 24 December 2026, 18:52 to 19:20 UTC. Private. Nothing was sent to anyone. The task was to break the claim. Code and logs: `results/records/review_a19/`. I took the four image names, the claimed places and the three TESS peak lines (x, y, tref from the JSON files) and measured before reading the reasoning. My code is that of the A24 and N1 reviewers (cutouts, n-body fit), run on this object.

**Verdict: I could not break it. "Confirmed from the ground" stands for three nights (28 January, 29 January, 16 February 2019), with two reservations on how blind the third night was (section 4). It is not shown to be unknown to others; it is only absent from the lists named in section 3 on 24 December 2026. One reviewer, about 30 minutes, same viewer images as the session. No astronomer has looked.**

## 1. Own cutouts (`cut.py`, `cut.json`, `cutouts.png`)

DECam CCD images from the public Legacy Surveys viewer, tied to Gaia stars by me (8 to 11 stars, scatter under 0.04 arcsec), matched-filter S/N, centroid within 1.5 arcsec of the claimed place.

| Exposure | CCD | My S/N (claimed) | My place minus claimed (arcsec E, N) | My mag | 5 sigma depth | Random places as high |
|---|---|---|---|---|---|---|
| c4d_190128_035636 r 36 s | N2 | 16.5 (15.8) | +0.01, +0.12 | r 21.97 | 23.27 | 1.3% |
| c4d_190129_024956 r 30 s | N27 | 17.7 (13.3) | -0.11, +0.18 | r 22.14 | 23.52 | 4.2% |
| c4d_190129_025055 r 30 s | S25 | 15.2 (12.9) | -0.11, -0.04 | r 22.18 | 23.39 | 5.0% |
| c4d_190216_023302 i 90 s | S15 | 11.9 (12.6) | +0.02, -0.07 | i 21.87 | 22.81 | 4.7% |

- All four sources are there, at the claimed places to 0.2 arcsec. They are star-like (width ratio 0.42 to 0.45; a point source gives 0.4). No Legacy DR10 catalogue source lies within 3 arcsec of any of them.
- The two exposures of 29 January fall on different CCDs (N27 and S25), 61 s apart. So the source is not a fault of one chip. (The session names N28 for the first; the viewer gave me N27.)
- Same sky places on other nights, 3 images each (12 March 2018 r 90 s, depth 23.7 to 23.8; 26 January 2019 z; 28/29 January r; 7 and 13 February 2020 i; 24 February 2021 i): S/N at the place -1.5 to +2.1; highest within 1.5 arcsec 3.2. Empty.
- "Random places as high": share of 200 places nearby where a search of the same 1.5 arcsec reaches the source's S/N. These fields hold many stars and galaxies, so 1 to 5% of random places hold something as bright. One image alone is therefore weak. The weight is in the next section: four places on one orbit to 0.1 arcsec, and empty at other times.
- Brightness: r 21.97 to 22.18, i 21.87 by my own zero points. The session's "r 22.1 to 22.4" is a little faint for 28 January. The peak files give TESS V 22.6, 22.4 and 22.1 (S9, S35, S62); `OBJECTS.md` says "TESS V 21.4 to 21.9". I did not find where that comes from.

## 2. Own orbit (`orb_a19.py`, `orb_a19.log`, `orb_a19.json`)

Own n-body fit (Sun and eight planets, DE440s), own start values from a grid, not the claimed orbit. Data: my four DECam places (0.12 arcsec each) and one sky point per TESS peak at the field's own `tref` (5 arcsec, a quarter pixel).

| Fit | chi2 | What it predicts, not in the fit | Result |
|---|---|---|---|
| A: DECam + S9 | 0.7 for 10 numbers | S35 peak | peak minus orbit -31, -28 px; orbit scatter 37 x 27 px. Agrees, weak test |
| B: DECam + S9 + S35 | 1.6 for 12 | S62 peak | peak minus orbit **-0.7, -0.6 px; scatter 0.6 x 1.2 px**. Agrees, sharp test |
| C: DECam + three peaks | 2.7 for 14 | | TESS residuals 5.3, 4.3, 2.0 arcsec |
| D: three TESS peaks only, no ground | 0 (6 numbers, 6 free) | the four DECam places | measured minus predicted 12 E, 2 S arcsec (9 E, 2 S on 16 Feb); region 23 x 5 arcsec (1 sigma). Agrees |
| E: C with one night left out | 0.9 to 2.4 | that night | 28 Jan: 0.03, -0.09 arcsec (1 sigma 0.10 x 0.07). 29 Jan: -0.05, -0.01 and -0.05, +0.06 (0.12 x 0.09). 16 Feb: +1.87, -0.23 (1.65 x 0.20) |

- The ground sources lie where the TESS peaks alone put the object (D), and the ground orbit with two peaks hits the third peak inside one pixel (B). Each night is predicted by the others (E). I found no way to make these fail.
- **Orbit C, heliocentric, ecliptic J2000, osculating at JD 2458530.5 (16 Feb 2019): a 265.2, e 0.9242, i 108.227, node 350.132, argument of perihelion 260.70, q 20.09 au, r 25.23 au.** Backward orbit. The claim (a 257, e 0.922, i 108.23, q 20.07) agrees.
- How well are a and e known? Formal errors of C: a +-1.6, e +-0.0005, q +-0.014. They are too small: they rest on my assumed 5 arcsec per TESS peak and on three peaks at whole-sector reference times. Without S62 (fit B) a is 270 +- 7. With the ground and S9 alone (A, seven weeks) e is 1.14 +- 0.21: not known at all. So i, node, q and r are firm; a is "about 260 to 275 (heliocentric, 2019)", e 0.92 to 0.93. The range in `OBJECTS.md` (a 220 to 307) is safe. For such an orbit a against the center of mass differs (the claim says 244); I did not compute it.
- Two errors of my own on the way, logs kept. v1 put TESS points at tref -6 and +6 days on a straight line; the path seen from TESS curves, and this is wrong by up to 44 arcsec (`orb_a19_v1_linear_track_wrong.log`). v2 used tref -1 and +1 day with the listed vx, vy (`orb_a19_v2_two_points.log`).
- **Open point from v2:** the listed vy of the peaks in S35 and S62 (2.02 and 2.03 px/day) is 0.3 to 0.55 px/day above the orbit (1.63 to 1.70 and 1.47). Worker N's own written range for S62 was 1.49 to 1.57; the peak passed only through the +-0.5 allowance. vx agrees to 0.1. Either the listed vy is not the plain rate at tref, or the track fit is biased in y. Not resolved. It does not move the places.

## 3. Known object? (`known_el.py`, `place.py`, `jpl_a19.py`, logs beside them)

All on 24 December 2026.
- **MPCORB of today** (1,603,986 orbits, newest observation 24 Dec 2026). By elements, i within 6 deg of 108.2 and node within 12 deg of 350: 2012 RQ22 (i 102.41, node 343.9, q 15.3, a 73) and 2025 DB51 (i 104.73, node 357.2, perihelion direction 109 against 261). Both differ in i by 3.5 to 5.8 deg, against my error of 0.004 deg. Not the same. All 28 backward orbits with q over 8 au were listed; none fits.
- **By place** (two-body places of all MPCORB orbits against orbit C, 29 Jan 2019, 13 Mar 2019, 22 Feb 2021, 27 Feb 2023, 24 Dec 2026): no orbit with a over 6 au within 0.3 deg; the nearest distant ones (2026 EK177 at 0.33 deg, delta 34.7 au) are at another distance. The main-belt objects within 0.5 deg move 5 times faster.
- **JPL sb_ident** (two-pass, site 807, box 0.5 x 0.5 deg): 28 Jan 2019 at my place: two objects, 883 and 923 arcsec away, moving 22 to 30 arcsec/h (ours: 5.9). 22 Feb 2021 at the orbit place: two, 540 and 1,215 arcsec away, 30 to 40 arcsec/h. 24 Dec 2026: see the log; the orbit place is known to 39 x 8 arcsec there.
- **MPC isolated tracklet file** (8,922,938 lines, newest 23 Dec 2026): no observation within 120 arcsec of orbit C at its own time, 2010 to 2026. Outside 2018 to 2023 the orbit place is less sure than 120 arcsec only at the far ends (39 arcsec in December 2026; not computed for 2010 to 2017).
- **supp.json** (30,731 orbits: JPL, Giorgi, SkyDex lists, as used by the A24 review): the same two JPL objects in the plane, nothing else; 244 backward orbits, none near.
- Not checked: SkyBoT, MPECs, embargoed or unpublished lists, Han et al. 2026 beyond the session's text search, comets by elements (the session did that).

## 4. Order of rules and results (`push_times.log`: GitHub push record of survey-e and survey-n)

| Step | Pushed (UTC) | Commit |
|---|---|---|
| Worker N: S35 box for the S9 peak | 16:17:07 | 935d9727 |
| Worker N: S35 2-3 result | 16:45:53 | 1d35c196 |
| Worker N: S62 place (x 363 to 379, y 1655 to 1697) | 16:51:33 | 2a6c38d8 |
| Worker E: rules, before any image list | 17:13:23 | 17aa2908 |
| Worker E: DECam rule and TESS-only places | 17:20:15 | c4bec208 |
| Worker E: first DECam pass, "finds nothing" | 17:41:17 | 1cbcfb4b |
| Worker E: sources of 28 and 29 January | 17:51:32 | 17fb4a0a |
| Worker E: orbit and place for 16 February | 17:53:57 | 3f5bf2a1 |
| Worker E: 16 February result | 17:54:16 | a3a457a7 |
| Worker N: S62 2-4 result, z 16.6 at (371.2, 1676.5) | 18:01:44 | 4688312c |

- Rules were pushed before results at every step. The TESS side is clean: the S62 place was pushed 70 minutes before its result and holds to about one pixel.
- **The void first pass.** The first pass (17:24 to 17:41) failed the DECam rule and two further rules. A control (2026 BS14) then failed and showed a mask that hid bright moving sources. The rule was run again on the same images with the mask corrected. That is a second try, made for a stated cause that a control found; the control itself was set at 17:37, after the first failure. With the sources at S/N 12 to 18 in my own cutouts, without any mask of mine, the mask is not what makes them appear.
- **The third night was not blind, and the margin is 19 seconds.** The void pass printed at 17:24:51 "one of 4.5 (RA 153.70522 Dec -16.49113)" for 16 February. That is 1.3 arcsec from the final source. So the worker had seen this source 29 minutes before the place was "predicted". And the predicted place was pushed 19 s before the result, while the maps were being computed. Git shows the order; it cannot show that nothing had been seen. What saves the night is the test that needs no trust: the orbit from the January nights and TESS gave a region of 2.5 x 2.1 arcsec, and my fit E puts 16 February at 1.9 arcsec E, 1.1 sigma, from two other nights and three TESS peaks.
- Step 2 of the rule asks for "one bound orbit". The orbit written at 17:53 has e 1.053 (0.656 to 1.555), nominally unbound. Bound orbits were inside its range, and the three-sector fit is bound (e 0.924).
- The rule named "40 shifted clouds give the chance rate" for step 2. I found no count for the corrected pass in the rules file.
- The control object lay 4.0 arcsec off its JPL place, outside the 1.5 arcsec written. The session put this down to the JPL orbit. I did not check that.

## 5. DECam exposures the session did not use (`extra.py`, `extra.log`)

RUNNING at the time of this version. Result will be added here.

## Sentences to correct

1. `OBJECTS.md` A19, "Independent review: No" and table "no other session reviewed it": now one AI review (this file).
2. `OBJECTS.md` A19, "16 February predicted from them to 2.5 arcsec and found 1.6 arcsec off": add "the void pass had already listed this source (S/N 4.5, 1.3 arcsec away) at 17:24; the place was pushed 19 s before the result". The words "not wholly blind" are there further down; they belong beside the claim.
3. `OBJECTS.md` A19, "TESS V 21.4 to 21.9": the peak files give V 22.6, 22.4, 22.1. DECam: r 21.97 to 22.18, i 21.87 (this review).
4. `OBJECTS.md` A19, "e 0.922 (0.909 to 0.934); q 20.07 (20.00 to 20.14)": keep, and say that the errors rest on three TESS places and a seven-week ground arc; a ground image from another year is the next step.
5. `s0009_313_693.md` (survey-e), orbit table "a 190 (71 to 3,580), e 0.90, i 107.3, q 19.6" and "36% of the draws are unbound": out of date since the three-sector fit; it should point to the newer orbit. "r about 20 au at the end of 2026": my orbit gives delta 20.4 au on 24 Dec 2026.
6. `s0009_313_693.md`: "c4d_190129_024956 ... decam-817040-N28" in the rules file; my cutout with the source is on N27. Check which is meant.
7. Any sentence that says "no list holds the object": say "not found on 24 December 2026 in: MPCORB, MPC isolated tracklets, JPL sb_ident on three dates, supp.json".

## Not checked

- Images from another telescope, or DECam pixels from another archive than the Legacy Surveys viewer. Both sessions used the same calibrated CCD images.
- A night outside January to February 2019 (see section 5).
- The TESS peaks themselves: I did not rerun the search on S9, S35 or S62, the reversed-track counts, injections, or camera copies (Han et al. safeguard).
- The vy difference of section 2.
- Barycentric elements; errors from a proper TESS track covariance.
- Colour, shape beyond the width ratio, coma, light curve.
- SkyBoT, MPECs, embargoed lists.
