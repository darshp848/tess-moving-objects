# Last check of nine objects before a report

24 December 2026, session `mpc-final`. Made by AI programs (Claude). **No astronomer has checked this work.** Nothing was sent to anyone. Rules: `tasks/mpc-final.md`, written before these fits and not changed. Input: the nine files as they stood at 22:52 UTC (`READY`). No position was dropped.

**All nine pass the fixed rules. I would hold back TMOA11 all the same** until one more night is measured; the reason is below. That is a doubt outside the rules, so it does not change its PASS.

| Object | Result | Positions | Nights | rms per axis (arcsec) | Chance of chi-square | Largest residual (sigma) | Largest difference between the programs (arcsec) | Main doubt |
|---|---|---|---|---|---|---|---|---|
| TMOA02 | **PASS** | 15 | 13 | 0.068 | 0.854 | 2.29 | 0.0001 | Five of the 15 positions are faint (S/N 5.4 to 6.4), all from resampled Pan-STARRS images. |
| TMOA05 | **PASS** | 13 | 8 | 0.055 | 0.798 | 1.94 | under 0.0001 | The night of 3 March 2016 comes from raw chips and has no asteroid test of its time. |
| TMOA11 | **PASS** | 7 | 4 | 0.057 | 0.122 | 1.88 | under 0.0001 | **The link to the only image of 2014 is hardly tested by the reported positions.** It rests on TESS, which is not in the file. |
| TMOA13 | **PASS** | 10 | 7 | 0.046 | 0.678 | 2.17 | under 0.0001 | Weak image of 24 November 2015 (S/N 6); arc of only two years. |
| TMOA14 | **PASS** | 21 | 5 | 0.025 | 0.982 | 1.84 | under 0.0001 | Only two groups of nights, nine years apart; the link rests mostly on TESS. |
| TMOA19 | **PASS** | 8 | 6 | 0.041 | 0.371 | 1.79 | under 0.0001 | The size of the orbit hangs on the two end nights; one telescope. |
| TMOA24 | **PASS** | 28 | 17 | 0.058 | 0.824 | 1.43 | 0.0001 | 11 of 17 nights have one position; one telescope. |
| TMOA27 | **PASS** | 17 | 10 | 0.029 | 0.936 | 1.84 | under 0.0001 | The CFHT time could be 3.3 s earlier, if the other header field is right (0.002 arcsec). |
| TMOA32 | **PASS** | 14 | 11 | 0.036 | 0.986 | 1.81 | under 0.0001 | Eight of the 14 positions were measured only by GPT sessions, none by Claude. |

- "Nights" counts UTC dates per station. Programs: `tools/splits.py` and layup 1.1.0 (with ASSIST). A PASS means that the file is consistent and one orbit fits it. It does not show that nobody else has the object.
- TMOA11 has 7 positions and TMOA32 14, after the files changed at 22:52 UTC; both were fitted again. The other seven files did not change.

## Where I had to judge
- **TMOA27 and TMOA13, CFHT times.** The rule says header start plus half the exposure. These headers hold two starts. The files use the shutter times, which give a middle 3.2 to 3.3 s later (TMOA27) and about 2.4 s later (TMOA13) than the other start field. For TMOA27 the Canadian archive's own start is the earlier field (one query today). For TMOA13 the note says that this field is the start of the sequence, before the shutter opens. Both measuring sessions chose the shutter, and the effect is at most 0.002 arcsec. I counted this as no error. Someone who reads the rule as the other field would call it one. **TMOA14** uses the other field, because its shutter fields are 0; its CFHT times may be some seconds early (under 0.01 arcsec).
- **layup stopped too early on TMOA14** at first (chi-square 231). Given its own result as a new start, it went to 20.5, the same as `splits.py`. I then gave every object's result back in this way until chi-square stood still. Only TMOA14 changed. layup's second engine found the same orbit for TMOA14 without any start from us.
- For TMOA32 both engines of layup, and for TMOA14 its first engine, found no first orbit alone. They were started from the `splits.py` orbit made wrong by about 1 percent. For these the second program confirms the fit, less so the search for it.

## Doubts per object, and does any speak against reporting?
- **TMOA02:** five of the 15 positions have S/N under 6.5. The Pan-STARRS places come from resampled images. For four nights JPL's identification service and SkyBoT did not answer the Claude session; they did answer the GPT session, with no match (nearest body 135 arcsec). Not against reporting.
- **TMOA05:** the 2016 time is untested, and a star lies 4 arcsec from those places. Without 2016 the other nights still predict it within 0.19 arcsec. Not against reporting.
- **TMOA11:** six positions lie within 33 days of 2018; one image of 2014 gives the long arc. From 2018 alone the 2014 place is missed by 634 arcsec, with an error of 2,019 arcsec. A source up to 2.3 degrees off along the path (and 189 arcsec across it) would also have fitted. So the good chi-square says little about this link. GPT's test with three TESS sectors added predicts the 2014 place within 3.8 arcsec, which is real support, but it is not in the file. If the link is wrong, the orbit size is wrong too. **I would not report it yet.** If it is sent, the comment should say that the 2014 position is a single one.
- **TMOA13:** the two r magnitudes of February 2016 differ by 0.64 (about 3.5 sigma). Two asteroids hint at a Mayall clock error of about 13 s, under 0.01 arcsec here. Not against reporting.
- **TMOA14:** the group of 2009 could lie 244 arcsec off along one line (51 across) and still fit. With TESS added, 2009 predicts 2018 within 1.7 arcsec (note on `mpc-1`), and GPT's single Mt Lemmon image of 2021, not in the file, fits as well. Two and three nights per group make each group sure. Reportable, with this doubt named. The place for 2027 is loose.
- **TMOA19:** two images near a chip edge disagreed and were left out by the masks, before this task; the cause is known. A backward orbit of 265 au. The real error of a is nearer 1 au than 0.24. Not against reporting.
- **TMOA24:** three faint or wide images pass narrowly. In the notes, asteroids tested the time on 4 of the 17 nights. Not against reporting.
- **TMOA27:** the time point above; one image has a galaxy 2.3 arcsec away. Not against reporting.
- **TMOA32:** six positions by Claude, eight by GPT, checked by a second GPT session. An older GPT table was 0.08 to 0.13 arcsec wrong in right ascension; the cause was found and the file has the new values. Both sets fit one orbit (each year is predicted by the others within 0.05 arcsec), which speaks against a leftover shift. 12 July 2019 is faint (S/N 6.2). Not against reporting.

All DECam-only objects (05, 11, 19, 24, 32) rest on one camera. All measurements use the same images and the same star catalog, so an error in those would be shared.

## Orbits from `splits.py`
Heliocentric, ecliptic J2000, 1-sigma formal errors. All elements, and those of layup, are in `orbits.json`. Elements change with the epoch: compare only at the same one.

| Object | Epoch (JD TDB) | a (au) | e | i (deg) | q (au) | Distance from the Sun at the epoch (au) | a within 3 sigma (au) | Distance at the positions, within 3 sigma (au) |
|---|---|---|---|---|---|---|---|---|
| TMOA02 | 2455456.5 | 33.4207 +- 0.00063 | 0.36615 +- 9.7e-06 | 38.6603 | 21.1839 +- 7.6e-05 | 21.395 | 33.419 to 33.423 | 21.30 to 25.36 |
| TMOA05 | 2458880.5 | 47.5161 +- 0.0014 | 0.06376 +- 2.4e-05 | 30.8601 | 44.4864 +- 0.00091 | 45.529 | 47.512 to 47.520 | 45.40 to 45.72 |
| TMOA11 | 2458392.5 | 54.0671 +- 0.22 | 0.35138 +- 0.004 | 16.8819 | 35.0689 +- 0.074 | 35.559 | 53.022 to 55.425 | 35.53 to 36.16 |
| TMOA13 | 2457788.5 | 69.8010 +- 0.034 | 0.54144 +- 0.00032 | 19.1118 | 32.0077 +- 0.0065 | 38.764 | 69.698 to 69.904 | 38.43 to 39.27 |
| TMOA14 | 2458464.5 | 26.8572 +- 0.02 | 0.44607 +- 0.00046 | 24.8899 | 14.8771 +- 0.0041 | 14.908 | 26.798 to 26.917 | 14.90 to 18.12 |
| TMOA19 | 2458508.5 | 264.8318 +- 0.24 | 0.92414 +- 7e-05 | 108.2235 | 20.0913 +- 0.00061 | 25.272 | 263.838 to 265.833 | 24.51 to 25.95 |
| TMOA24 | 2458376.5 | 22.2147 +- 0.00035 | 0.33106 +- 6.3e-06 | 30.1283 | 14.8602 +- 9.8e-05 | 18.378 | 22.214 to 22.216 | 16.33 to 20.31 |
| TMOA27 | 2458344.5 | 66.1563 +- 0.006 | 0.46825 +- 5.3e-05 | 22.6795 | 35.1788 +- 0.00036 | 36.690 | 66.138 to 66.174 | 36.21 to 37.18 |
| TMOA32 | 2459276.5 | 53.2707 +- 0.0026 | 0.62906 +- 1.7e-05 | 24.6540 | 19.7601 +- 8.5e-05 | 20.729 | 53.263 to 53.279 | 19.84 to 21.53 |

- **No unbound orbit and none inside 5 au within 3 sigma, for all nine.** e is at least 161 sigma below 1 (TMOA11 is the closest). A scan of distances from 2 to 300 au, with unbound orbits allowed, found no second solution: the next grid distance has a chi-square of more than 20,000 for every object.
- No flag from `splits.py`. Nights that it calls weakly tested: TMOA11: 2014-08-13, 2018-10-02, 2018-11-03; TMOA13: 2015-11-24; TMOA19: 2018-03-12, 2020-02-01. A wrong source on such a night could go unseen.
- Every night left out is predicted by the others; the lowest chance is 0.053 (TMOA02, 16 August 2010).

## Predicted place, 1 February 2027, 00:00 UTC, from the center of the Earth
| Object | RA (deg) | Dec (deg) | 1-sigma error, long and short axis (arcsec) | H (G 0.15) |
|---|---|---|---|---|
| TMOA02 | 33.67103 | +13.83106 | 0.06, 0.03 | r 8.34, i 7.84, z 7.61 |
| TMOA05 | 121.34607 | -0.25490 | 0.12, 0.04 | z 5.12, g 5.76, r 5.33 |
| TMOA11 | 51.85459 | +34.84071 | 142.05, 0.12 | z 5.63, g 7.41, r 6.50 |
| TMOA13 | 134.49706 | +37.43561 | 6.1, 0.17 | z 5.92, r 6.48 |
| TMOA14 | 166.11282 | +28.81704 | 133.03, 1.14 | z 9.60, r 9.97 |
| TMOA19 | 122.81878 | -40.66006 | 3.23, 0.28 | g 8.44, r 7.96, z 7.54, i 7.76 |
| TMOA24 | 358.09134 | -6.72503 | 0.1, 0.04 | z 9.21, r 10.02 |
| TMOA27 | 27.47319 | -3.57123 | 0.54, 0.06 | z 5.70, r 6.26, g 6.73, i 6.00 |
| TMOA32 | 226.00583 | -33.84860 | 0.1, 0.03 | r 8.82, z 8.42 |

The errors for TMOA11 and TMOA14 are over 2 arcminutes along one line. H is per band and not converted to V.

## Reviewer
A second AI session chose TMOA02, TMOA13 and TMOA14 and did not see my numbers. It wrote its own fitter and built Find_Orb, and tested the fitter on Chariklo and Chiron against JPL. Its chi-squares are 16.88, 11.10 and 20.53, the same as here. Its places differ from mine by at most 0.0003 arcsec. Find_Orb agrees too, but was started from the reviewer's orbit. The reviewer finds the errors in the files 15 to 25 percent too large on the whole, and notes that a shift shared by all images of one night is not in them: for TMOA14 the error of a would grow from 0.02 to 0.06 au. Numbers: `review.json`.

## File check
133 lines, 0 errors (`file-check.json`). Checked: time, place, errors, magnitude, band, exposure, exposure number, station, date not in the future, no line twice, and the night counts in the comments.
- Records: `mpc/*.json` of the measuring sessions; for the eight later TMOA32 lines GPT's table and `a32_meta.json`.
- **Start plus half the exposure** was recomputed from stored header starts for TMOA02, 05, 11, 13, 14 and 19 (largest difference 0.065 s, a CFHT line with shutter times). For TMOA24, 27 and 32 no start is stored. Their DECam times equal those in the reports of the GPT sessions, which used the archive's own middle time.
- `U90` in the TMOA13 file is `695` in the record. That is the change of code already announced, not an error.

## Not checked
- I opened no image. NOIRLab's archive resets connections from this machine, and its Data Lab tables timed out.
- I did not repeat the searches for known objects. "No match" is taken from the notes and GPT reports of today. SkyBoT did not answer the Claude session for TMOA19, 27 and 32, but answered the GPT session, with no match. For the later TMOA32 images it refused a test query; JPL, the orbit file and the isolated tracklets were searched for those. Unpublished lists and circulars were not searched.
- The official ADES tools were not run here.

## Repeat it
`code/run_splits.py`, `code/run_layup.py`, `code/check_files.py`, then `code/combine.py`.
