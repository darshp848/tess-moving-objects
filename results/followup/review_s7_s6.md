# Independent review of three objects: S7 1-4 slow (784, 1742), S6 1-4 fast (960, 1072), S7 1-3 slow (1666, 1977)

Reviewer: a separate agent that did none of this work. Own code in `/home/user/review7/`. 24 December 2026. Nothing was submitted or sent to anyone. No SkyBoT. Aim: show that "confirmed from the ground" is wrong or overstated, or that the object is already published.

## Rules, written before I opened any pixel (14:50 UTC, 24 December 2026)

What I had seen at this time: the three follow-up records with their tables of positions and magnitudes, the peak files, and for object 2 my own orbit fit to the eleven listed DECam positions (section 2a below). No image, no cutout, no stack.

The same rule holds for all three objects.

- **Orbit used for the places.** My own n-body fit (Sun, eight planet systems and Pluto from DE440; topocentric; light time) to the positions the record lists. For a night that is in their list I also give the place predicted with that night left out of the fit. For an image they did not use, the place comes from the fit with no knowledge of that image.
- **Images.** DECam CCD images from the Legacy Surveys viewer (layer `ls-dr11`, then `ls-dr10`), found by asking the exposure list at places along my orbit every 15 days from 2012.7 to 2025.0 and keeping exposures whose start time puts the object on the CCD. ZTF difference images from IRSA where the record used ZTF.
- **Measurement.** Gaussian matched filter of the header seeing, robust noise of the filtered image. Magnitude from the header zero point, not compared with theirs until the verdict is written.
- **R1, source.** A local peak of S/N >= 5 within 1.0 arcsec of the predicted place (within 3 sigma of the orbit error plus 0.5 arcsec, if that is larger).
- **R2, moves away.** At the same sky place, in every image of another night that holds it, S/N < 3.5. I give the highest value and the number of images. No other-night image: R2 is "not tested", and the night does not count.
- **R3, chance.** The same R1 + R2 test at 50 places shifted by 15 to 60 arcsec. At most 1 of 50 may pass.
- **R4, shape.** Width of the source 0.7 to 1.5 times the header seeing.
- **Night passes** if R1 to R4 pass in at least one exposure. **"Confirmed from the ground" stands** if at least two nights pass and one orbit fits all with chi2 probability above 0.001. It is **overstated** if only one night passes, and **wrong** if the predicted place is empty (S/N < 3) in two exposures deep enough to show their magnitude at S/N 8.
- **ZTF (objects 1 and 3).** Stack along my orbit, difference images, weight 1/variance, weight of one image capped at 5%. Pass: S/N >= 7 at the exact place and above all of 300 shifted places; the sky place of one day earlier and one day later stays below 3.5.
- I look at the pixels of every counted exposure as a picture.

### Object 2, predicted places written before pixels (14:54 UTC)
My fit to the eleven listed DECam positions (2a). DECam exposures on the Legacy Surveys viewer that hold the place at their own time: 13 (300 list queries along the orbit, 110 answered HTTP 500, which I read as no exposure; then one query per exposure). All 13 are in session F's list of 50 names, so the viewer has **no DECam image that they did not see**. Images they saw but did not count, which I test with the same rule: 2019-02-22 z (two), 2020-01-31 g second exposure, 2023-01-23 g. Images nobody used: ZTF after June 2021; I stack them on my DECam-only orbit if time allows (rule above).

| Exposure | Band | MJD start | RA | Dec |
|---|---|---|---|---|
| c4d_190222_032247 | z | 58536.14082 | 113.118138 | +5.716724 |
| c4d_190222_033433 | z | 58536.14899 | 113.118021 | +5.716762 |
| c4d_191113_083749 | z | 58800.35959 | 115.735192 | +4.993179 |
| c4d_191211_083330 | z | 58828.35660 | 115.407001 | +4.874189 |
| c4d_191211_083824 | z | 58828.36000 | 115.406947 | +4.874181 |
| c4d_200131_040102 | g | 58879.16738 | 114.465297 | +4.901330 |
| c4d_200131_040201 | g | 58879.16807 | 114.465284 | +4.901333 |
| c4d_200203_055720 | g | 58882.24815 | 114.408890 | +4.911899 |
| c4d_200203_055819 | r | 58882.24883 | 114.408877 | +4.911902 |
| c4d_200317_031814 | r | 58925.13766 | 113.839963 | +5.112333 |
| c4d_200317_032001 | r | 58925.13890 | 113.839955 | +5.112339 |
| c4d_230123_064701 | g | 59967.28265 | 117.556089 | +2.680234 |
| c4d_230128_062242 | g | 59972.26576 | 117.460606 | +2.695213 |

Places are for the start time in the name; the measurement uses the middle of the exposure (motion under 0.1 arcsec).

### Objects 1 and 3, places and extra rules written before their pixels (15:16 UTC)
At this time I had my orbit fits of both objects (sections 1a, 3a) and no pixel of either.

**Object 1, the two nights of January 2019** (Data Lab cutout service; the viewer does not serve them). Places from my fit **without** these two nights (nine positions of seven other nights): 27 Jan (MJD 58510.18319) RA 120.666908, Dec +2.812688; 28 Jan (MJD 58511.21041) RA 120.644702, Dec +2.817554. Error of the prediction about 0.1 arcsec.
- R1 to R4 as above, R2 with the other night as the other-night image.
- **Jump test.** Aperture photometry (radius 1.5 x seeing, sky from a ring) of the source at the place in both nights, tied to at least 10 stars measured in both cutouts with the same aperture rule. The jump is **real** if the difference exceeds 3 sigma of my errors and 0.5 mag; **not shown** otherwise. I also say whether the 27 January place is touched by a masked pixel, a neighbour within 3 arcsec or a CCD edge, since these are the dull explanations.
- Other DECam nights of object 1: viewer images, rule as above, places from my fit to all eleven positions (leave-one-night-out misses are 0.03 to 0.4 arcsec, 2.7 arcsec for 2024).
- ZTF, object 1: images **after June 2023 if IRSA lists any** (theirs end in 2023), else all, on my DECam-only orbit.

**Object 3.** DECam 11 and 12 January 2019 (Data Lab): places from my fit to the six listed positions: RA 86.019704, Dec +11.598424 and RA 85.970535, Dec +11.609578. Both nights are in the fit, so this is a second measurement, not a prediction. R2 uses the other night. ZTF: **their** published state vector, nothing refitted, on images **after April 2021**, which their fit did not use (their list ends 2021-04). Same ZTF rule. A third night measured here does not exist in single images; I say so if that stays true.

### Object 1, viewer exposures and places, before their pixels (15:24 UTC)
301 list queries along my orbit (14 answered HTTP 500). 10 exposures hold the place at their own time. All ten are nights of their table; the viewer has no DECam image of this object that they did not use.

| Exposure | Band | MJD start | RA | Dec |
|---|---|---|---|---|
| c4d_150110_072643 | z | 57032.31022 | 115.040033 | +4.904472 |
| c4d_171113_055716 | r | 58070.24810 | 120.456690 | +3.416806 |
| c4d_171113_055831 | g | 58070.24897 | 120.456685 | +3.416800 |
| c4d_171113_060105 | g | 58070.25075 | 120.456674 | +3.416788 |
| c4d_181017_073736 | g | 58408.31778 | 121.900931 | +3.108111 |
| c4d_181017_084624 | z | 58408.36556 | 121.901213 | +3.107666 |
| c4d_181103_073354 | z | 58425.31521 | 121.943847 | +2.961030 |
| c4d_181104_061929 | r | 58426.26353 | 121.942597 | +2.953620 |
| c4d_240130_024411 | z | 60339.11402 | 127.861303 | +0.176445 |
| c4d_240130_024615 | z | 60339.11545 | 127.861272 | +0.176452 |

# Results

Times are the clock of this machine. Code, logs and pictures: `/home/user/review7/` (`orb.py` orbit, `fitgen.py`, `p*_fit.py`, `tess.py`, `explist.py`, `cover.py`, `meas.py`, `pair.py`, `ztf.py`, `known.py`, `known_old.py`, `sbid.py`; `p2_cutouts.png`, `p1_cutouts.png`, `pairs.png`, `p1_2017_others.png`).

Two departures from the rules above, both made without knowing the outcome at the target: (1) the first run of `meas.py` also asked for the shape clause at the shifted places; the rule says R1 + R2 only, so I ran it again as written and give those numbers. (2) My shape measure (second moments) is poor below S/N 9; it fails several faint sources that look like points in the picture. I did not change the rule. Such exposures do not count.

## Object 2: S7 1-4 slow (784, 1742), A5 (written 15:42 UTC)

**Verdict: "confirmed from the ground" stands. I could not break it and did not find it in any list.**

### 2a. Orbit
- My fit to the eleven DECam positions of session F, no TESS and no ZTF: chi2 5.1 for 22 numbers and 6 parameters. Largest residual 0.36 arcsec (2019-11-13, source next to a CCD edge).
- Heliocentric, ecliptic J2000, JD 2458503.63 TDB: a 47.611, e 0.0660, i 30.859, node 267.002, peri 263.99, q 44.47, r 45.577 au. Formal errors: a 0.005, e 0.0001, i 0.0005. This agrees with worker E's ZTF orbit (47.613, 0.0657, 30.857), which shares no image with it, and with session F's orbit G within its error (47.59 +- 0.14).
- Session F's state vector, run with my code, misses the three sources it did not use and that lie outside 2016 to 2020 by 0.9 arcsec (2015) and 4.2 arcsec (2023). Both are inside F's stated regions. So G was a fair prediction, and its a is 0.02 au low.
- Leave one night out, predict it from the other seven (predicted minus observed, east and north, arcsec; 1 sigma region):

| Night left out | Miss | Region |
|---|---|---|
| 2015-03-08 | -0.07, -0.15 | 0.47 x 0.24 |
| 2016-03-03 | -0.03, -0.05 | 0.26 x 0.20 |
| 2019-11-13 | -0.08, +0.41 | 0.16 x 0.06 |
| 2019-12-11 | +0.02, -0.01 and +0.08, -0.07 | 0.15 x 0.07 |
| 2020-01-31 | +0.26, +0.03 | 0.09 x 0.08 |
| 2020-02-03 | -0.02, -0.05 and -0.05, -0.10 | 0.09 x 0.08 |
| 2020-03-17 | -0.07, -0.04 and -0.04, -0.12 | 0.17 x 0.07 |
| 2023-01-28 | -1.21, +0.76 | 2.76 x 0.22 |

  Two misses are larger than the region plus a measuring error of 0.2 arcsec: 2019-11-13 (0.41) and 2020-01-31 (0.26). Both are faint sources (S/N 9 and 5.5), the first within 40 pixels of a CCD edge. Not a sign of a wrong link.
- **TESS, both sectors, from the ground-only orbit** (TESS position from the cached JPL table, WCS of one frame per CCD):

| Sector | My place at the reference time (px) | Blind peak | Difference (px) |
|---|---|---|---|
| S7 1-4, z 8.4 | 783.70, 1741.52 | 783.77, 1741.80 | -0.07, -0.28 |
| S34 1-4, z 8.2 (survey-n) | 1667.13, 1962.46 | 1666.90, 1962.39 | +0.23, +0.07 |

  The track ends agree to 0.3 px in both sectors. The error of the orbit is below 0.01 px, so the differences are TESS measuring errors. Worker N's S34 list has 6 forward peaks of z 6.5 or more on the CCD; one within 0.3 px of a given place by chance: about 4 in 10 million. **TESS saw it blind in two sectors two years apart.** No record said so before `OBJECTS.md`.

### 2b. Pixels (my rule above; 13 exposures, all of them in session F's list)
| Exposure | S/N at place | Off (arcsec) | Other nights, highest S/N (images) | Shifted 50 | Width | Mag (mine) | Counts |
|---|---|---|---|---|---|---|---|
| 2019-02-22 z, 70 s (two) | 11.1, 9.5 | 0.2, 0.1 | 12.1 (5), 4.6 (5) | 0, 0 | 1.16, 0.72 | - | no: a fixed source and a bright star are there |
| 2019-11-13 z, 122 s | 8.7 (5.7 at the exact place) | 0.46 | 2.2 (6) | 2 | not measurable | 21.56 | no: R3, R4; CCD edge |
| **2019-12-11 z, 266 s** | 8.9 | 0.04 | 0.6 (7) | 0 | 1.09 | 21.88 | **passes** |
| 2019-12-11 z, 198 s | 8.7 | 0.06 | 0.7 (7) | 4 | 1.06 | 21.86 | no: R3 |
| 2020-01-31 g, 30 s | 5.5 | 0.17 | 0.4 (9) | 0 | 0.59 | 22.68 | no: R4 |
| 2020-01-31 g, 35 s | 3.1 | 0.21 | 0.4 (9) | 0 | 0.92 | - | no: R1 (depth g 22.0) |
| 2020-02-03 g, 30 s | 6.7 | 0.04 | 2.2 (7) | 0 | 0.46 | 22.48 | no: R4 |
| **2020-02-03 r, 30 s** | 18.0 | 0.16 | 2.1 (7) | 0 | 0.95 | 22.06 | **passes** |
| **2020-03-17 r, 79 s** | 21.2 | 0.09 | 1.5 (10) | 0 | 1.17 | 22.23 | **passes** |
| **2020-03-17 r, 69 s** | 19.0 | 0.22 | 1.5 (10) | 1 | 1.11 | 22.17 | **passes** |
| 2023-01-23 g, 90 s | 19.1 | 0.09 | 6.1 (11) | 0 | 1.21 | - | no: a fixed source is there |
| 2023-01-28 g, 90 s | 7.1 | 0.05 | 0.8 (8) | 0 | 0.55 | 22.44 | no: R4 |

- **Three nights pass every clause of my rule: 2019-12-11, 2020-02-03, 2020-03-17.** Session F's three are 2016-03-03, 2020-02-03, 2020-03-17. Together four nights.
- In the pictures (`p2_cutouts.png`) a point source sits at the place on 2019-12-11 (both), 2020-01-31 (first), 2020-02-03 (both), 2020-03-17 (first; the second is at a CCD edge) and 2023-01-28. Nothing is there in the other-night images.
- Differences from session F. (1) 2019-12-11: F found S/N 3.8 on one other night and did not count it. I find at most 0.7 in seven images of other nights. Not resolved; F's value may come from a CCD edge 10 px away. (2) 2023-01-28: F gives S/N 15.3 and depth g 23.47. I get 7.1 and 22.8. Not resolved. (3) Magnitudes: mine are 0.1 to 0.2 fainter (r 22.06 to 22.23 against 21.97 to 22.13). I use the header zero point as it is. F subtracts 0.10 and does not say why.
- 2015-03-08 and 2016-03-03: the viewer serves no pixels. I did not query the NSC catalogue. So one of F's three passing nights is not checked by me. The positions fit my orbit to 0.1 arcsec when left out.
- No DECam exposure exists on the viewer that F did not list.
- **ZTF images that nobody used (after June 2021), on my DECam-only orbit, nothing fitted.** IRSA lists 552 images from September 2021 to 2026 (55 list queries, 4 without answer); 432 have a listed depth of 19.5 or more; 340 cutouts came; 284 used on 170 nights (33 partial, 23 with noise far from the listed depth). The control map has 30,720 shifted places (15 to 100 arcsec), not the 300 of my rule.

| Images | Number | S/N at the exact place | Highest shifted place | Sky place one day before / after |
|---|---|---|---|---|
| all | 284 | **17.8**, and the highest pixel within 5 arcsec is the exact place | 5.1 | 1.9 / 0.7 |
| season 2021-22 | 63 | 7.6 | 4.2 | 2.2 / 0.3 |
| 2022-23 | 46 | 7.4 | 4.3 | 0.3 / -1.2 |
| 2023-24 | 46 | 9.5 | 4.3 | 1.4 / 0.3 |
| 2024-25 | 95 | 8.9 | 4.4 | 0.8 / 2.1 |
| 2025-26 | 34 | 6.1 | 5.0 | -0.6 / -0.4 |

  This passes my ZTF rule in the whole and in four of five seasons (2025-26 has 6.1 where 7 is asked). 83% of the images are positive at the place, the best single image has S/N 4.1. r 22.30 (S/N 15), g 22.78 (S/N 10), zero points as listed, no colour terms; E has r 22.13, g 22.67. Nothing stays at the sky place of the day before or after, so it is not a fixed source. **This is the cleanest test in the record: images taken up to 3.6 years after the last position in the fit, on a third data set, with no freedom.**

### 2c. Rules before results, and number of tries
- **Session F, DECam rule T8:** in commit `3048a5c` (13:30:12). Result in `348fbf9` (13:58:13). The rule is in git before the result. Provable. One try. The places came from worker E's ZTF orbit, so this was a test of that orbit, not a blind find; F says so.
- **Session F, ZTF on the DECam orbit (T6c):** rule in `4a2ae6b` (13:34:38), results in `ce48948` (14:24:54). Provable.
- **Worker E, ZTF:** this line is weak alone. The rule had three versions (12:03, 12:27, 12:32), each changed after a failed result on this peak or on the other peak of the CCD. Under the third version four forward tests were run: two failed (p 0.015 and 0.07), two passed (season A by 9.65 against 9.23). One restart (unbound orbits). The blind control 2021 CK46 failed. I would not call the object confirmed on E's record alone. E's orbit is right all the same: an orbit from DECam alone gives the same elements.
- **S34 place:** E's file with "x 1667 y 1962" is in `968883b` (13:21:36). Worker N's field result is `85698b9` (13:39:54), a blind run of the whole CCD. The order holds, and it does not matter much: N did not know the place.

### 2d. Already published? Not found
- **Han et al. 2026, their frame** (barycentric, JD 2460000.5): a 47.750, e 0.0663, i 30.778, q 44.58, r 45.40. No TNO of theirs has i within 3.4 deg (nearest in all elements: TNO-6 with a 46.40, e 0.165, i 26.31; TNO-8 with i 25.90). No candidate has i within 1.5 deg. Not in their lists.
- **MPC orbit file fetched at 15:02 UTC today** (10,444 orbits with a over 5.5 au): none with i within 1 deg, a within 8%, e within 0.08 and node within 8 deg. My orbit run to the last-observation date of each of 9,816 orbits seen since 2010: the nearest is 3.5 deg away. Short-arc objects last seen in 2026: nearest 3.6 deg (2025 YX24), so there was nothing near enough to refit. 600 distant orbits last seen before 2010 and 71,721 short-arc orbits of any size last seen in 2025 or 2026: nearest 0.29 deg (a main-belt orbit). My orbit is good to an arcsecond, so 0.29 deg is no match.
- **JPL sb_ident** (geocentre, 0.25 deg half width): 2020-02-03: 4 bodies, nearest 565 arcsec. 2023-01-28: 3 bodies, nearest 426 arcsec. 2016-03-03: no answer in several tries.
- **MPC isolated tracklets, file fetched at 15:31 UTC today** (7.56 million observations since 2010): none within 90 arcsec of the path.
- **SkyDex lists** (clone of 10:11 UTC today): GCT list (509), isolated-tracklet links (186), Giorgi table (2,230), `supp.json` (30,731 orbits): none with matching i, a, e and node. Nearest in i and a have nodes 50 to 170 deg away.
- Not checked: SkyBoT (by instruction), MPEC texts, embargoed lists, lists without orbits, Han's unpublished field list.

### 2e. Verdict, what stays unchecked, sentences to correct
- **"Confirmed from the ground" stands**, in the words of `FOLLOWUP.md`: at least two nights passed a rule that git holds before the result (session F: 2020-02-03 and 2020-03-17, plus 2016-03-03 from a catalogue). My own rule passes three nights (2019-12-11, 2020-02-03, 2020-03-17), and ZTF images that nobody had used show it at S/N 17.8 on the exact predicted path. Two blind TESS sectors fit the ground orbit to 0.3 px. "Unknown" should read: not found in the lists named in 2d on 24 December 2026.
- Unchecked: the 2015 and 2016 pixels (catalogue only); the difference of S/N on 2023-01-28 and of the other-night value on 2019-12-11; JPL for 2016; Sectors 61 and 88; no review by an astronomer; no deep catalogue was read for a fixed source (the ZTF day-before and day-after test and the other-night images stand in for it).
- Sentences to correct:
  1. `OBJECTS.md` A5 "Nights alone: 8 ... 3 nights pass every clause of the rule (2016-03-03, 2020-02-03, 2020-03-17)": add that an independent rule passes 2019-12-11 as well, and that 2016-03-03 rests on a catalogue.
  2. Session F: "One sector of TESS only" and worker E: "one sector" are out of date. It is in S7 and S34, both blind. A joint fit is not needed to say so: the ground orbit passes both peaks within 0.3 px.
  3. Session F: "six more nights show the source" in one place and "five more" in another; its table has five.
  4. Orbit line in `OBJECTS.md`: "a 47.59 +- 0.14 (DECam)" can be replaced by a 47.611 +- 0.005 (DECam alone, 2015 to 2023, formal error).
  5. Worker E's record should say that its own rule passed only in its third version, and that the weight of the claim lies with DECam and the later ZTF seasons.
  6. Magnitude: say "r 22.0 to 22.3"; the three measurements differ by 0.2 mag and F's 0.10 mag shift of the zero point is not explained.

## Object 3: S6 1-4 fast (960, 1072), A6 (written 15:44 UTC)

**Verdict: the object is real and on this orbit; I could not break it. "Confirmed from the ground" holds by the words of `FOLLOWUP.md` only with a caveat: the DECam rule is not provably older than its result, and the passing run came after a look. By my own rule one of the two DECam nights fails the chance clause. It is not in any orbit list I read, but another survey has measured it (tracklet C1M76NP, still unlinked at 15:31 UTC today).**

Note: the task text and one line of `OBJECTS.md` say "S33 1-4". The second-sector peak is on **S33 camera 1 CCD 3**. S33 1-4 was a miss, because the object was on the next CCD.

### 3a. Orbit
- Six ground positions are listed: two DECam (11 and 12 January 2019) and four of the Kitt Peak tracklet (19 December 2025). My fit, no TESS, no ZTF: chi2 2.0 for 12 numbers and 6 parameters. Residuals: DECam 0.01 arcsec, tracklet up to 0.17.
- Heliocentric, JD 2458479.087: a 20.276, e 0.3483, i 18.956, node 122.281, peri 0.194, q 13.213, r 13.922. Same as theirs. Formal errors from these six positions alone are much larger than theirs (a 0.03, i 0.03 deg); theirs lean on ZTF.
- Their state vector, run with my code, fits the six places to 0.18 arcsec or better.
- Three nights, two of them one day apart: leaving a night out says little here. Two stronger tests instead:
  - **TESS from the ground-only orbit.** S6 1-4: my place (959.89, 1072.01), blind peak (959.92, 1071.87), difference -0.03, +0.14 px. S33 1-3: my place (1412.36, 168.68) with an orbit error of 0.8 x 2.2 px, blind peak z 6.7 at (1412.19, 168.74), difference +0.17, -0.06 px. Both agree.
  - **Tracklet left out.** Orbit from the two DECam places and the two TESS places (5 arcsec each): the tracklet of 2025 lies 32 arcsec from the prediction, inside a 1 sigma region of 439 x 40 arcsec. It agrees, but this test is loose.
- The S33 1-3 peak has z 6.7, below the survey limit of 7.5. It counts only because the place was given by the orbit. With 39 forward peaks on the CCD, one within 0.5 px by chance is about 1 in 100,000. I agree with that number in size.

### 3b. Pixels
DECam CCDs from the Data Lab (the viewer has none). Places from my fit, so a second measurement, not a prediction.

| Night | S/N at place | Off (arcsec) | Other night, same sky place | Width | Shifted places that pass R1 + R2 | Mag (matched filter, header zero point) | By my rule |
|---|---|---|---|---|---|---|---|
| 2019-01-11 VR, 450 s | 24.3 | 0.02 | -0.5 | 1.03 | 0 of 50 (3 of 400) | 21.97 | passes |
| 2019-01-12 VR, 520 s | 18.6 | 0.01 | +0.3 | 1.00 | 2 of 50 (17 of 400) | 21.86 | **fails R3** (limit 1 of 50) |

- Both sources are plain point sources in the picture (`pairs.png`), 180 arcsec apart, each absent in the other night. The mask carries flag 7 at both, as worker D found.
- The second night fails my chance clause: lone one-night peaks of S/N 5 or more are common in this deep image of a crowded field (4% of random places). My clause did not ask for the brightness of the target (S/N 19) or for the pair. Their rule did (pair on one orbit, 0 of 400 with the shape test, 7 of 400 without). I report the fail as written and do not think it is a real doubt.
- My S/N values are about half of theirs (24 and 19 against 47 and 44). My noise is the robust scatter of the filtered image, which is high in a crowded field. Magnitudes agree (21.97 and 21.86 against 21.91 and 21.88). My aperture values differ by 0.27 mag between the nights against 0.11 from the matched filter; the source is trailed by 0.9 arcsec, so I do not trust the aperture value.
- **Nights measured in images by anyone here: two. The third night is another survey's tracklet.** I could not add a third.
