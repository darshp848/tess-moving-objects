# METHODS: tests of other techniques (branch `methods`)

Error bars are 1 sigma. Times are UTC, 24 December 2026. All reviewers and advisers named here are AI sessions; no astronomer has checked this file.

## Summary for a reader new to the subject
**The question.** The survey adds up hundreds of images from the TESS satellite along possible paths of a distant object. Something too faint for one image then shows up as a peak. Is there a better way than the one we use? Between 08:30 and 17:32 this session ran 44 numbered tests. Nearly all used four test fields and artificial objects put into the images. A rule for keeping or dropping each idea was written down first, with the exceptions named in the section on rules.

**The answer in one sentence: the core of the method is about as good as we can make it, and the gains came from what happens around it.** `z` below is the strength of a peak in units of the noise; the survey lists peaks over 7.5.

1. **The search itself is near its best.** Before the final cuts it finds 96 to 98% of the artificial objects that its images can show, and for slow objects 94 to 96% after them. For slow objects just above the limit it was only about 80%, until the change in point 2. Other ways of removing stars, other noise models, finer grids, extra cuts and a separate treatment of the slowest objects gave a few percent at most, or made it worse. The same search now runs twice as fast.
2. **One weak spot was found late.** For slow objects (Neptune's distance and beyond) the search first scans a coarse grid of paths and looks closely only at peaks above a floor. The floor was too high. With the floor at 5.0 instead of 6.0 it finds 111 of 125 weak objects (z 6.5 to 7.5), against 81, in three fields, with no extra false peak over 7.5. Fields searched before the change will have missed some objects with z between 6.5 and 8 (one known object, 2003 UP292, is an example). For fast objects the change gains too little.
3. **One TESS sector proves nothing.** In the test fields, peaks with z over 9 were mostly real (3 of 4). Of nine peaks between 7.5 and 8.6, none was seen by the ground telescope ZTF: two are false by our test, three probably false, four undecided. That does not make such peaks worthless: elsewhere in the survey three with z 8.2 to 8.6 were confirmed. What carries a peak further is a second sector, then a third one at a place predicted beforehand, then ground images. For each step there is now a tested tool.
4. **Our brightness values were wrong.** Star removal also removes part of the object's light. Listed magnitudes are too faint: by 0.5 to 0.9 for artificial objects (more for the slowest), by about 0.3 to 0.5 for known real ones. A correction table is given below; a corrected value is good to about 0.4. How faint the survey can see is not affected.
5. **Tests against false alarms.** The usual check is to run the search backwards in time. Two other checks were tried. Counting negative peaks did not work. The other one shifts the two halves of the observing time against each other, so that a real object no longer adds up. It gives about the same number of false peaks as running backwards (668 against 616 places over 6.5 in one field), so the usual check holds. In the fast range, over 7.5, it gave 5 against 1; too few to judge.

**One object as an example (peak 2).** The search found it blind in two TESS sectors, and it was seen at the predicted place in a third. Ground telescopes show it on one orbit from 2009 to 2026: CFHT, ZTF, the Lowell Discovery Telescope and the Bok telescope. An independent review found it real. It is a Centaur, an object whose orbit crosses those of giant planets (17.7 times the Earth's distance from the Sun at its closest, 37 times at its farthest). It had no designation in the files we read on 24 December 2026. **It is not our discovery:** others reported it to the Minor Planet Center in December 2025 and January 2026. Not checked: the name services SkyBoT, MPChecker and JPL, and the TESS tracks by the reviewer. The reviewer is an AI session; its first ZTF run failed and was repeated with one added cut.

**What to change in a next run,** in this order (technical):
- slow grid floor 5.0 (`b01f9ab`, tests 36, 38 and 43);
- choose as second sector number n+27, not n+26, and test two or three CCDs (test 8);
- load only the strip of rows needed for a second sector: about 5 minutes, not 20 to 25 (tests 27, 30);
- mask asteroids down to V 21.5 (test 29) and bright movers before the star fit (test 10);
- correct the magnitudes (test 16);
- for every object with a good orbit, look in the file of unlinked observations and in image archives of all years (test 26, peak 2).

**Mistakes made here and corrected:** a wrong colour step, used twice, made ZTF seem to speak against peak 1; peak 2 was called "confirmed from the ground" too early; test 28 first claimed too much; test 41 had one run that was not valid. Each is marked where it stands.

## Not tested, and weak points
**Not tested**
- Objects whose path crosses the gap between two CCDs. 6.6% of the fast and 1.4% of the slow objects spend less than 70% of the time on one chip. That is from 1,500 test orbits per range; the median gain in z for them would be about 30%. My estimate, not a test: joining chips adds about 3% more objects at most. The branch `chip-gap` works on this.
- Fields south of declination -28, where ZTF does not reach. The ground tests here all rest on ZTF, except for peak 2.
- ZTF from one sector on faint objects chosen beforehand, with at least 40 images each. Test 33 had only ten cases.
- The weighted segment test (32, 42) in the fast range.
- Masking bright movers first (10) as a full blind run in the slow range.
- Neural networks or other trained classifiers. There are too few real examples in the test fields, and artificial ones do not show the false peaks that matter.
- Combining two sectors before the search. The number of paths grows too much for this machine; linking peak lists was used instead.
- Real objects that change brightness by a magnitude or more, or that have a coma. Injected objects were points, with changes up to 0.8 mag.
- Colours of objects from TESS alone: not possible with one filter.

**Weak points**
- Nearly all tests use two to four fields (S19 1-1, 1-2, 1-4 and S23 1-2), all camera 1 and all with 30-minute images. Later sectors have shorter exposures; there we tested strips, links, forced stacks and one full field in both ranges (tests 43 and 44).
- Many ideas were tried on the same fields. A gain of 1 to 3% in one of them may be chance. That is why 5% was asked for in most star-subtraction tests.
- The limit e under 0.9 for links was chosen after a look at the first links.
- For tests 24, 31 and 32, git alone cannot prove that the rule came before the result.
- The reversed count is a fair measure of noise, but slightly too low near z 6.5, where faint asteroids add forward peaks (test 18).

## Bug in the bin filter: fixed by the lead at 09:38
`clean.py` between bb33aae and 5879797 set dropped bins to zero weight before the normalisation was taken. In 7 of 256 blocks of S19 1-2 the stored values saturated: 95 distinct reversed peaks over 7.5 instead of 0. I found it separately at 09:40; the lead had already corrected it. Nothing made with that version is used below. The blocks lie on the path of comet C/2017 T2 (V 13), which is masked only after the principal components are fitted: see test 10.

## For the lead, 16:31 UTC: peak 2 is now seen alone on a single night. CFHT, September 2009
The independent review (Fable, own code, rules written before the pixels) is finished: **real; no designation found; others reported it before us.** Files: `results/followup/peak2_review/` (start with `review.md`), picture: `results/followup/peak2_cfht2009.png`.

- **CFHT MegaPrime, 21 September 2009:** a point source in five single exposures (g S/N 33 to 36, i S/N 28 to 30) that moves among fixed stars. 20 September 2009: two more, 1.5 arcsec from a star, measured after subtraction. The place was fixed before the images were opened. The object lies 1.9 arcsec from it on both nights, 2 formal errors along the track, 10 years before the first data used in the orbit. Nothing is at these places on the other night. So the rule in your list ("a night that shows the object alone") is met.
- **I checked the astrometry with a second plate solution** (`methods/peak2_cfht_check.py`). Six of seven positions agree within 0.2 arcsec. For the last one (1119104) my own star match failed (10 stars); tied to the neighbouring exposure it agrees too. The reviewer's star match depends on its start values, so repeat it before positions are used for a report.
- **ZTF images never used before:** 2018 to 2024, 272 images, S/N 17.7 (highest control 3.0); after 2024, 109 images, S/N 16.5 (3.1). Said plainly: the reviewer's first run gave 0.2 and 1.0, because 5% of the cutouts had a broken noise estimate. A cut on depth alone, made after that failure, gave the numbers above.
- **Better orbit** (CFHT, ZTF, the two tracklets; 2009 to 2026, chi2 35 for 56): a 27.5630 +- 0.0008, e 0.35682, i 31.5120, node 300.1528, peri 189.972, q 17.728 au. Place for 25 December 2026, 08:00 UTC, Palomar: RA 107.66207, Dec +32.51882, good to about 0.3 arcsec.
- **Brightness:** the reviewer's r for 2018 to 2024 is 22.53, mine 22.09. Not explained. Do not quote r better than 0.4 mag.
- **On the rules:** the reviewer wrote them in a local file with times, before the images were opened. That file came to git in one commit with the result, so git cannot prove the order. Your master list notes the same about session R's CFHT result; the two were done separately.
- **What to write:** "seen by CFHT in 2009, by ZTF 2018 to 2026, reported to the MPC by the Lowell Discovery Telescope (21 December 2025) and the Bok telescope (17 January 2026); no designation found on 24 December 2026". Not new, not ours.
- **Not done:** the reviewer did not check the TESS tracks. The 2008 CFHT images gave no test (star match failed). SkyBoT, MPChecker and the JPL identification were not asked.
- **For your other objects:** the CFHT images were found only because the archive search covered all years, not 200 days around TESS. `cadc.py` in the review folder does it, for one orbit.

## For the lead, 16:02 UTC: the slow search drops weak objects. One-line fix, no old peak changes
**`git cherry-pick b01f9ab`** (`search/stack.py`: grid floor 5.0 instead of 6.0 in the slow range). Grid peaks under 6.0 were never refined, but the coarse grid keeps only 75 to 90% of an object's S/N. So objects with a true z of 6.5 to 8 were often lost, and those are the ones linking lives on. 400 injections in S19 1-2, rule pushed first:

| True z | found with floor 6.0 | 5.5 | **5.0** | 4.5 |
|---|---|---|---|---|
| 6.5 to 7.5 | 33 of 46 | 39 | **42** | 42 |
| 7.5 to 8.5 | 34 of 41 | 37 | **39** | 39 |
| over 8.5 | 123 of 123 | 123 | 123 | 123 |
| reversed places over 6.5 / 7.5 | 21 / 1 | 24 / 1 | **24 / 1** | 24 / 1 |
| time, both ways, 3 processes | 26 s | 31 s | **51 s** | 92 s |

It only adds refined peaks; those already found stay as they are. So it can go into the remaining slow runs, second epochs first, without making old and new counts incomparable over 8.5. Say in the report from which field on. For finished fields the cubes are gone; the strip loader makes a repeat cheap where a partner is expected. **Confirmed on a second field at 16:27 (test 38, S23 1-2): 36 of 41 against 25 at true z 6.5 to 7.5; reversed places over 6.5: 20 against 17, over 7.5 none. And in a later sector at 17:23 (test 43, S59 1-4): 33 of 38 against 23, reversed 9 against 8, over 7.5 none.** Found through 2003 UP292 (true z 6.8 to 7.2 in S19 1-4, in no list). The fast range gains too little (test 37): keep 6.0 there.

## For the lead, 15:52 UTC: what r to expect on the ground, and two lines for `FINDINGS.md`
- **Expected r from TESS (test 35): r = corrected V + 0.35, give or take 0.2 (0.4 for a single object: peak 4 is 0.35 off).** (Corrected V = listed V minus the table of test 16; r is the ZTF stack at the JPL place.) Ten detections of six known objects, slow range: corrected T minus r has median -1.02 and scatter 0.17. For objects of this colour about -0.6 to -0.9 is expected, so my correction is about 0.2 mag too large, or ZTF stacks lose a little light; without it TESS values are 0.3 to 0.5 too faint. Peak 2 gives -0.86, peak 3 about -1.05, peak 4 -1.37. So peak 4 is 0.35 mag off, not the 0.65 I wrote before.
- **`FINDINGS.md`, A3 (peak 4):** "Missed in a third TESS sector where it should have shown" is no longer right. The blind list of S59 has nothing over 6.5, but at the pixel predicted from S19 and S73 the sum gives 5.3 here and 5.7 in your run, with no random place of 2,000 as high (rule pushed first, e44392f). A blind search of a strip of the same frames finds it at 6.6.
- **A7 (peak 2):** "strong ZTF sums" can be made exact: an orbit fitted to 2018 to early 2021 predicted 183 later images, S/N 13.3, against 3.5 at most at 200 shifted places.

## For the lead, 15:04 UTC: a second-epoch test in 5 minutes instead of 25
For the open one-sector peaks: load only the rows where the object can be, then search them blind.
```
python -m methods.strip SECTOR CAM CCD Y0 Y1 data/NAME      # Y0 and Y1 in steps of 256, e.g. 1536 1792
python -m methods.strip slow data/NAME                      # or fast: clean and blind search, forward and reversed
```
Checked on S59 1-4, rows 1536 to 1792, against your full-CCD list:

| Full CCD | Strip |
|---|---|
| 2018 PO175, z 11.1 | 11.3, same place |
| 2019 BX15, z 8.3 (9.2 before local scaling) | 9.1, 0.1 px |
| (532, 1609), z 7.0 | 6.9 |
| peak 4: not in the list | **(1203.2, 1565.2), z 6.6** |

Time: 279 s to load, 17 s to clean and search 8 tiles both ways (the first strip of a sector needs 2 minutes more; Sectors 1 to 26 load in under a minute). My rule allowed 0.7 in z; 2019 BX15 differs by 0.79, because the local noise scaling comes out differently in a strip. All peaks were found and no false one over 7.5 appeared (highest reversed 7.3), so I recommend it. Use `orbit.predict` for the rows: the region is long in x and usually under 150 rows high.
**Which peaks first:** from the top down, slow ones before fast ones at equal z (test 28, corrected).

## For the lead, 13:51 UTC: two other telescopes have recorded peak 2. It is real, and others have measured it
I compared the ZTF orbit with the MPC's Isolated Tracklet File (observations that the MPC has not linked to any object). **Seven observations on two nights lie on it.** The orbit used no data after December 2024.

| Tracklet | Telescope | Time (UTC) | Observations | Observed minus orbit (E, N) | Motion, arcsec/h: observed / orbit | Mag |
|---|---|---|---|---|---|---|
| LA10352 | G37, Lowell Discovery Telescope | 2025-12-21 10:49 to 12:29 | 3 | -0.51", +0.27" | -6.543, -0.210 / -6.554, -0.220 | G 21.4 |
| C1M26YP | V00, Bok telescope, Kitt Peak | 2026-01-17 07:26 to 07:51 | 4 | -0.5 to -0.8", +0.2 to +0.35" | -5.9, -0.9 / -6.4, -1.2 (24 minutes only) | G 21.5 to 21.7 |

- Expected by chance within 3 arcsec: 0.0002 observations. The next nearest unlinked one is 306 arcsec away.
- **What it means for the claim:** the object is real; three telescopes besides TESS have it (ZTF, G37, V00). It also means that **other observers have measured it and reported it to the MPC in December 2025 and January 2026**. Whether somebody is following it is not known. **Do not call it new or ours.** Say: "no designation found; unlinked observations by others exist". Who found it first cannot be settled from these files.
- These are real single-image positions, so the orbit can now be fitted with ordinary astrometry (`results/followup/peak2_itf.json`). Any report to the MPC is the owner's decision.
- MPC orbits (1,603,515): none with a between 14 and 60 au, inclination within 3 deg and node within 6 deg has a similar a and e. Worker D's supplement (3,117 recently reported orbits: Giorgi, GCT, SkyDex, checked by elements at 13:52): seven have i within 3 deg and node within 8 deg, none with a under 40. So no list we hold has it. SkyDex pages newer than that file were not looked at.
- **Do this for every object with a multi-season orbit:** `python -m methods.itf_lookup ORBIT.json` (needs `python -m methods.itf build` once, 40 s). Peak 4: nothing within 60 arcsec, and only 30 unlinked observations within half a degree of its path, so that says little.

## For the lead, 13:50 UTC: peak 2 passes the ZTF prediction test. Seen from the ground on one orbit, 2018 to 2024
Your own code (`followup.ztf_years`, `ztf_cutouts`, `ztf_years_test`, default split), started from a joint fit of the three TESS sectors (`joint.posterior`: S/N 8.2, 8.9 and 7.8 on one orbit), at most 4 images per night and filter.

| ZTF images | used in the fit | number | S/N | shifted places |
|---|---|---|---|---|
| up to day 426 (February 2021) | yes | 271 | 25.9 | 3.9 at most |
| **later ones, 3 more years** | **no, predicted** | 183 | **13.3** | median 1.5, at most 3.5 of 200; p 0.005, the lowest possible |
| all | yes | 454 | 34.9 | - |

- **Orbit** (heliocentric, J2000 ecliptic; formal errors, too small): a 27.563, e 0.3568, i 31.512, q 17.728, node 300.153, peri 189.975, r 20.575 au. Barycentric ICRF state at JD(TDB) 2458828.506383: 5.5078409685, 13.1020655859, 14.8848581369, -0.0037925697, 0.0013816477, -0.0013401199 (au, au/day).
- **Brightness:** g 22.86 (213 images), r 22.09 (239), so V about 22.4. With q 17.7 and a under 30 au it is a Centaur, the kind of object this survey is for.
- *Corrected 15:11:* I called this "confirmed from the ground", by the rule used for peak 4 at that time. The list of objects asks for a night that shows the object alone. We have none of our own; two nights by other telescopes exist (entry above). So the right words are: **three TESS sectors, a ZTF orbit that predicts later images, and two nights by others on the same orbit; no single night of ours.** One telescope and one kind of image on our side.
- **Not done, needed before any stronger word:** a review by someone who has not seen this work; your check of it against worker D's supplement (GCT, SkyDex, DTN), MPC orbits on their last dates and the isolated tracklets, now that the orbit is good to about an arcsec. `known.py` alone shows nothing at the three TESS places. Nothing here says that nobody has found it.
- How it was found, for the method section: blind z 9.1 in S19; blind z 9.0 in S73, linked by comparing the saved peak lists; forced stack in S59 at a place written down first; then ZTF. Record: `results/followup/peak2_years.json`, code `methods/peak2*.py`, `methods/ztf_linked.py`.

## For the lead, 13:10 UTC: peak 2 is seen in ZTF in two separate years
The rule was pushed at 13:06 (c109e5f), before any image was loaded. Each window was run once.

| Window (32 days either side) | images, nights | S/N | highest of 168 controls | p | r mag |
|---|---|---|---|---|---|
| December 2019 (S19) | 22, 9 | 5.65 | 5.77 | 0.012, fails | 21.6 |
| December 2022 (S59) | 18, 14 | **9.2** | 8.2 | **0.006, passes** | 21.7 |
| December 2023 (S73) | 11, 8 | **6.9** | 6.9 | **0.006, passes** | 21.55 |

- **Two of three pass: the rule is met.** 0.006 is the lowest value this test can give. *Corrected 15:15:* the magnitudes of single windows (21.55 to 21.7) are about 0.4 too bright: the best of many tracks at S/N 6 to 9 is picked high. The full stack gives r 22.09.
- The margins over the controls are small in two windows, and all of this is one telescope. The stricter test comes next: one orbit fitted to part of the ZTF seasons must predict the others (`followup.ztf_years_test`, as for peak 4). Until then: "linked candidate in three sectors, seen in ZTF stacks of two years".
- Still open and more urgent for you: the known-object lists of worker D and the MPC tracklets.

## For the lead, 13:06 UTC: ZTF rule for peak 2, written before any image list or pixel was loaded here
- The blind search of S59 1-1 did find it: z 7.89 at x 621.7, y 2007.0, 7.3 px/day. The cuts rejected it (one segment at -4.1). So it is blind in two sectors; in S59 the blind search had it, but the cuts removed it, and the count is "forced".
- **Rule.** Orbits: 400 draws from the three-sector fit. Three windows that share no images: 32 days either side of mid-sector of S19 (December 2019), S59 (December 2022) and S73 (December 2023). Best S/N within 10 arcsec of the allowed tracks, at most 4 images per night and filter, 90 images at most, against 168 equal regions nearby; statistic with single images clipped at S/N 4 (c82a340). **Pass: p under 0.01 in at least two of the three windows.** One window: "possible". None: not seen; the image depth then says whether that means anything (r about 21.4 to 22.2 expected).
- If it passes: one orbit through two windows must predict the place in the third within 3 arcsec. *(This was not done. The stronger season test of 13:50 took its place: 183 images not used in the fit.)*

## For the lead, 13:05 UTC: peak 2 is a track in three sectors (the first in the fast range)
Rule and place were pushed at 13:05 (8464a29); then the forced stack was run once.

| Sector | place | px/day | z | how |
|---|---|---|---|---|
| 19 1-2 | x 848, y 803 | 6.9 | 9.1 | blind (yours) |
| 73 1-4 | x 418, y 1790 | 7.3 | 9.0 | blind, linked by `linkall` |
| **59 1-1** | predicted x 621, y 2007; **found x 622, y 2007** | 7.2 | **8.3** | forced on the S19 + S73 orbit; 0 of 2,000 random places as high, 95% under 3.1 |

- **Passed** (z over 5, p under 0.001). One point source in the map, positive in 7 of 8 segments. The third segment is at -4.2 (star residue), which is probably why the blind cuts threw it out. That was not checked in the list.
- **Orbit, three sectors:** chi2 0.7 for 7 degrees of freedom. **a 27.6, e 0.358, i 31.5, q 17.7, r 20.58 +- 0.05 au** (December 2019). Barycentric state at JD 2458828.38626 (light left): 5.5095616, 13.1063999, 14.8899645 au; -0.00379379, 0.00138121, -0.00134163 au/day.
- V from TESS (listed 22.6, corrected 21.9; T about 21.2 to 21.7).
- `known.py`: no catalogued object under 14 px/day within 150 px at any of the three places. **Not checked: worker D's supplement and the lists of recent reports (GCT, SkyDex), MPC tracklets.** Please run those.
- It is still TESS only: "linked candidate, three sectors".

Positions, Earth's centre, 0h UT (1 sigma along x across, arcsec): 2018-12-15 59.9988 +47.9537 (12 x 6); 2019-10-15 69.2882 +47.5264 (22 x 5); 2019-12-10 66.5403 +47.4474 (5 x 5); 2020-01-15 64.8670 +46.7752 (13 x 7); 2020-12-10 72.8463 +46.4706 (6 x 4); 2021-12-10 79.2029 +45.1108 (7 x 4); 2022-12-10 85.4701 +43.3472 (5 x 4); 2023-12-20 91.0163 +41.1492 (5 x 4); 2024-12-20 96.8706 +38.6221 (17 x 11); 2025-12-20 102.5347 +35.7348 (37 x 25). I am running the ZTF test on this orbit now; rule in the next entry.

## For the lead, 13:05 UTC: peak 2 has a partner in Sector 73
S73 1-4, your frozen fast search: **x 418, y 1790, 7.3 px/day, z 8.96**, no known object there. With peak 2 (S19 1-2, x 848, y 803, z 9.14) it fits one orbit: chi2 0.3 for 3 degrees of freedom, **a 27.5, e 0.35, i 31.5, q 17.8, r 20.56 +- 0.15 au** (your one-sector estimate: r about 20, S73 1-4 with 74%). Found by `linkall fast 7.0`, which also links 2006 UX184 (S19 and S59) as it should. Against it: the same run gives one reversed link and one other forward link, both with q of 1 to 2 au, so my rule "no reversed link" is **not** met. Only a third sector can decide.

**Rule for the third sector, written 13:05 before the forced stack is run:** the orbit puts it in S59 1-1 at x 621, y 2007 at mid-sector (95%: 25 x 12 px), 7.2 px/day, on the chip all month but 40 px from its edge. 200 orbits from the fit, best sum, 2,000 random places as control. **z of 5 or more with p under 0.001: three sectors. Under 3 with normal weight: the link is probably false. Between: undecided.** I have seen the blind list of S59 1-1 over z 7.2: nothing is at this place, so z cannot be much over 7. 2006 UX184 (S19 z 9.9, S59 z 9.5) shows that about 8 would be expected.

## For the lead, 12:55 UTC: ZTF works from ONE sector, but `ztf_stack` picked its images badly
**Fix: `git cherry-pick c82a340`** (`search/followup.py`, at most 4 images per night and filter; `clip=4.` for faint targets). `ztf_stack` kept the 90 deepest images. In some fields one night has 165 repeat exposures, so all 90 came from that night. Star residues stay in place there: **2018 RW137 gave S/N 31 at a place 33 arcsec from the true one, with controls up to 34.** With the fix it is found. **Any ZTF result so far whose images come from few nights should be run again**; look at the number of nights.

Test 22: five objects of S19 1-4, orbit cloud from that one sector only, images within 32 days, 168 control regions. Scored against the JPL orbit (peak 4: your final orbit).

| Object | TESS z | V or r | images | S/N | highest control | p | distance from the true orbit |
|---|---|---|---|---|---|---|---|
| 2003 VS2 | 54.7 | V 19.6 | 54 | 31.9 | 20.2 | 0.006 | 1.2" |
| Chaos | 16.1 | V 20.8 | 41 | 20.6 | 12.3 | 0.006 | 0.8" |
| 2010 WD81 | 17.8 | V 21.3 | 40 | 16.0 | 10.9 | 0.006 | 0.7" |
| **peak 4** | 9.8 | r 22.3 | 62 | 7.5 | 6.7 | 0.006 | 1.7" |
| 2018 RW137 | 8.5 | V 21.5 | 38 | 7.6 | 7.2 (6.4 with the clip) | 0.006 | 1.4" |

- **5 of 5, but only the three bright ones (z 16 and more) are untouched tests of the limit per night.** It was added after peak 4 and 2018 RW137 had been run (peak 4 passed without it too). These two pass by only 0.8 and 0.5 to 1.2 over the highest control. *Corrected 15:15: I first wrote that "ZTF first" holds from z 8.5. It is shown for bright objects and likely at z 8.5 to 10. Peak 2 (z 9.1, 22 images) missed the line in its own S19 window (p 0.012).* Test 33 checked this: slow objects down to r 21.9 are found, r 22 and fainter are not. Every run with p under 0.01 was at the right place (within 2.1", random halves included).
- **It is at its limit there.** With half of the images (as if 0.38 mag fainter) peak 4 passes in 1 of 5 random halves (3 of 5 with the clip) and 2018 RW137 in 0 of 5 (1 of 5). With a quarter almost never. So for z under about 8, or fewer than 40 images, a non-detection means nothing: use a second TESS sector.
- Runs with p between 0.01 and 0.05 were mostly at a wrong place. Do not use them as support.

## For the lead, 11:50 UTC: peak 4 is in Sector 59 too, at the predicted pixel
Rule and place were pushed at 11:28 (e44392f), before S59 was loaded here. Result of the forced stack (200 orbits from the S19 + S73 fit, your frozen cleaning):

| | predicted place, S59 1-4 | best z | same bundle at 2,000 random places | JPL orbit |
|---|---|---|---|---|
| **peak 4** | x 1203, y 1565 (95%: 10 x 1 px) | **5.3**, at x 1202.8, y 1565.5 | none as high, p 0.0005; 95% of them under 2.8 to 3.0 | - |
| 2010 WD81, control | x 968, y 1432 | 14.1 | none, p 0.0005 | 13.9, 0.2 px away |

- The rule asked for z 5 and p under 0.001: **passed. Peak 4 is a track in three sectors.** The map around the place shows one point source centred on the prediction.
- **It explains the missing detection:** 5.3 is under the 6.5 floor of your S59 list. It is lower than the 8 to 9 I expected. A star of 16,000 e/s lies on the path, and the first five of eight segments are weak (0.5 to 1.5 each), the last three stronger (2 to 3.4). Say this in the report.
- **Orbit from the three sectors:** a 39.31, e 0.105, i 16.81, q 35.2, r 35.36 +- 0.17 au (December 2019). The semi-major axis is near Neptune's 3:2 resonance (39.4), but its error is not computed here.
- It is still TESS data only. Say "linked candidate, three sectors", not "confirmed".

Sky positions for the ground search, Earth's centre, 0h UT, 1 sigma along x across the path. The control with the same recipe is 9, 5 and 19 arcsec from JPL in October 2018, December 2021 and December 2025.

| Date | RA | Dec | error (arcsec) |
|---|---|---|---|
| 2018-10-15 | 75.6207 | +39.6111 | 33 x 7 |
| 2019-10-15 | 77.9867 | +39.6569 | 25 x 5 |
| 2019-12-15 | 76.4353 | +39.7473 | 5 x 5 |
| 2020-01-15 | 75.5650 | +39.5831 | 17 x 6 |
| 2020-12-15 | 78.8142 | +39.7759 | 11 x 4 |
| 2021-12-15 | 81.2314 | +39.7579 | 13 x 3 |
| 2022-12-15 | 83.6523 | +39.6900 | 9 x 4 |
| 2023-12-15 | 86.0730 | +39.5724 | 6 x 5 |
| 2024-12-15 | 88.4578 | +39.4055 | 24 x 6 |
| 2025-12-15 | 90.8634 | +39.1906 | 50 x 10 |

Other dates: `python -m methods.peak4_orbit` (needs the S59 cube) or refit from `methods/fields`.

## For the lead, 11:34 UTC: link all saved peak lists with each other
`python -m methods.linkall slow 6.5 'results/part-*/*slow.json'` (code in `methods/`, uses `methods/linktool`, a copy of worker C's tool). It takes the saved JSON files only, tries every pair of peaks from different sectors that a bound orbit can join, and does the same with the reversed lists. Run on the seven slow lists there are (S19 1-1, 1-2, 1-4, S23 1-2, S50 1-2, S59 1-4, S73 1-3), with **no known position given**:

| | pairs fitted | links | what they are |
|---|---|---|---|
| forward | 41 | 8 | 2003 VS2, 2010 WD81 (twice), Makemake, 2007 XV50, 2019 BX15, **peak 3 (confirmed since)**, **peak 4** |
| reversed | 12 | 0 | |

9 seconds. Seven of the eight are certain to be real objects. The rule is worker C's four conditions plus **e < 0.9**. Without that cut there were three more links, one forward and two reversed, all with e of 0.99 or more. I chose the cut after seeing them, so its false-alarm rate must be taken from new fields. It also loses real pairs only one year apart, whose e is not yet determined (2010 WD81 in S59 and S73).
Suggested: run it whenever a few more slow fields are in, and write the rule (z over 6.5 in both, e < 0.9, reversed count beside it) in `PROTOCOL.md` first. A link of a 6.7 peak was real in the one case we can check, so keep saving peaks down to 6.5.
Peak 4: chance of a link like this with a noise peak of S73 1-3 is 0.007 (20,000 trials of its other peaks at random places; your own count gives 0.03, use the larger). Predicted sky positions, 1 sigma along the path: 2019-12-15 RA 76.4350 Dec +39.7474 (7"), 2020-12-15 78.8185 +39.7759 (99"), 2021-12-15 81.2362 +39.7577 (133"), 2022-12-15 83.6558 +39.6896 (99"), 2023-12-15 86.0725 +39.5722 (8"); across it 4 to 8". Earth's centre.

## For the lead, 11:28 UTC: peak 4 has a partner in Sector 73, and a sharp test in Sector 59
I loaded S73 1-3 to test the forced stack (test 17). The blind slow search (your frozen settings) has a peak at **x 1918, y 1537, 4.09 px/day, z 8.54, inside the box you wrote down for peak 4** (z over 6.5, speed 3.1 to 4.7). No catalogued object of `known.py` lies there. **Corrected 11:31: I first wrote that the reversed peaks there stay below 7. They do not: the highest are 7.9, 7.4 and 7.1**, so this field is noisier than the gate fields and z 8.5 is worth less there.
- Both tracks: 4.08 and 4.09 px/day, best distance 31.8 au from each sector on its own.
- One orbit fits both: chi2 0.6 for 3 degrees of freedom, a 39.2, e 0.10, i 16.8, q 35.3, r 35.3 +- 0.3 au.
- **That orbit puts it in S59 1-4 at x 1203, y 1565 at mid-sector (95%: 8 x 1 px), 4.13 px/day**, on the chip all month. Your blind list has no peak over 6.5 there.

**Rule written before S59 is loaded here (11:28):** forced stack of 200 orbits drawn from the S19 + S73 fit, best sum counts, null = the same bundle at 2,000 random places. Expected z about 8 to 9. **z of 5 or more with p under 0.001: three-sector track. Under 3: the link is false or the object is much fainter in S59. Between 3 and 5: undecided.** If the path has less than 40% of the normal weight (masked star), the test does not count. The same run repeats the test on 2010 WD81, 2007 XV50, 2018 PO175 and 2019 BX15. Result here in about 25 minutes. For you meanwhile: the known-object lists of worker D, and DECam or CFHT at the orbit above.

## For the lead, 11:10 UTC, corrected 11:25: magnitudes read too faint
**1. The V given by `search/vet.py` is too faint by 0.5 to 1 mag** (test 16). The star subtraction removes part of the source and the flux is read without correcting for it. Subtract this from the listed V:

| Fast range, px/day | 6-9 | 9-12 | 12-15 | 15-18 | | Slow range | 1-2.2 | 2.2-3.5 | 3.5-4.8 | 4.8-6 |
|---|---|---|---|---|---|---|---|---|---|---|
| measured / true flux | 0.50 | 0.57 | 0.62 | 0.65 | | | 0.25-0.28 | 0.44-0.47 | 0.53-0.56 | 0.57-0.62 |
| mag to subtract | 0.74 | 0.61 | 0.52 | 0.47 | | | 1.4-1.5 | 0.8-0.9 | 0.65 | 0.55 |

Known objects in your gate files show the same sign without any injection: 9 objects, listed V minus JPL V = +0.09 to +0.58, median 0.44 (Makemake, +2.4, left out: it saturates the clip). So the correction is between about 0.45 and the table (for fast objects the two agree within 0.1 to 0.3 mag). Thresholds, completeness and the flux *ratio* of two peaks at similar speed are not affected. (Corrected 16:55: S/N does suffer from the same loss at low speed, 11 against 17 for V 21; the completeness figures already contain that.)

**2. Correction, 11:25 UTC: ZTF does not decide on peak 1.** At 11:11 I wrote that ZTF speaks against it. That was wrong: I turned V into r with a step of 0.45, which is not right for AB magnitudes. TESS measures T, not V. Corrected T of peak 1 is about 20.95. That is r (AB) about 21.45 for a grey object and about 21.7 to 21.9 for a red one. Worker B found injected sources of r 21.5 on the right track in 10 of 24 cases and over S/N 6 in 2 of 24. So the non-detection says little, as worker B wrote.

**3. Peak 3 is now confirmed from the ground by the lead (commit 2f46341), so my doubts about the Sector 50 partner are settled.** The chance estimate was fair at the time (a prediction of z 10 and a peak of 6.7), but the prediction was too high: injections on both CCDs give z 8.0 +- 1.4 in S50 for a source as bright as the S23 peak.
The ground images also check the flux scale from outside TESS. DECam gives i 21.78 to 21.85 (AB), about T 21.35 (T is about i - 0.45 for a red object; rough). TESS with the correction above: T 21.10 (S23, a peak picked because it was high) and 21.32 (S50). Without it: 21.81 for S23. **So the correction holds for peak 3.** *(15:52: the misfit of peak 4 is 0.35 mag, see test 35.)* For peak 4 it does not fit: ZTF r 22.33 and g 22.93 mean T of about 21.6 to 21.7, the corrected TESS value is 21.0 and the uncorrected one 21.6. Six known objects of the gate fields with a typical colour (V - T about 1) agree with the correction within about 0.3 mag, except Chaos (0.5 too faint even so). Not resolved: a flux loss in the ZTF stack is possible. Treat a corrected T as good to about 0.4 mag.
It also shows that V - T = 0.65 does not fit every object: with g - r about 0.9, V is about 22.65 and V - T about 1.3. For the report, give limits in T as well as V. The 50% limits V 21.98 and 22.15 mean T 21.33 and 21.50. For red objects like this one, that is V of about 22.6 to 22.8.

**4. Best next step for any linked pair: a forced stack in a third sector.** After a link the path is known to a few hundred trials, so z of 4 to 5 is already significant there. Being built and tested now (test 17).

## Table
| # | Technique | Gain or loss | False alarms | Time | Verdict |
|---|---|---|---|---|---|
| 44 | **Fast search in a later sector**, S59 1-4 (200 s images), 400 injections, floor 6.0 | true z over 8.5: 37 of 37 found; 7.5 to 8.5: 58 of 61; 6.5 to 7.5: 32 of 45 | reversed places over 6.5: 32; over 7.0: 3; over 7.5: 0 | 222 s | **as good as in the 30-minute sectors** |
| 43 | **Slow search and floor of 5.0 in a later sector**, S59 1-4 (200 s images), 400 injections | true z over 7.5: 87 of 87 found with either floor. True z 6.5 to 7.5: 33 of 38 with floor 5.0, 23 of 38 with 6.0 (+26 points) | reversed places over 6.5: 9 and 8; over 7.0: 1 and 1; over 7.5: 0 and 0 | +17 s | **confirmed in a third field: adopt b01f9ab**. The search works as well with short images |
| 42 | **The weighted segment test (32) on 800 unseen injections**, slow range | over 7.5: the present cuts lose 12 of 374, all in S23 1-2; 5 of the 12 come back, none is lost. Over 6.5: 6 of 15 back | reversed places over 7.5: 1 and 1; over 6.5: 53 against 44 | - | **not validated: keep the present cuts.** 5 of 12 is under the half asked for. It does little harm and brings back 1% of the objects, so `methods.rescue` may be used for a look |
| 41 | **A second null that keeps the forward direction** (`methods/swapnull.py`: offsets between segments exchanged between the halves of the sector), S19 1-2, grid stage | - | places over 6.5 after the cuts, exchanged against reversed: slow 74 and 69, fast 594 and 547 (ratios 1.07 and 1.09). Over 7.5: slow 5 and 3, fast 5 and 1. One of the fast five is half of Bienor; the other four reach only 5.3 to 6.4 when summed along the exact track | 4 min per range | **the reversed count stands** (rule: a second null only from 1.5 times). Weak spots: one field, grid stage only, and the fast tail over 7.5 has too few places to decide. The first run was not valid (injections in the cube) |
| 40 | **A cut on z without the strongest bins** (`methods/topbins.py`) | set to lose 1% of the injections | reversed peaks over 6.5 removed, without the 4 strongest bins: S23 1-2 slow 10 of 20, S19 1-2 slow 6 of 23, S19 1-2 fast 12 of 73. Without the 2 strongest: 10, 4 and 8. The limit itself differs from field to field (0.72, 0.81, 0.89) | seconds | **drop**: 30% was asked for in both fields. As a hint for one peak it is useful: in the slow range z without its 2 strongest bins should stay over 0.8 of z (1 of 439 injections is lower, 10 of 43 reversed peaks) |
| 39 | **Separate cleaning for the slowest objects** (1 to 2.2 px/day): 27-day knots, 8 components, 256 px blocks | S23 1-2, 262 pieces, ratio of median S/N: all three together **0.75 +- 0.02**. Alone: knots 1.03 +- 0.02, 8 components 0.72 +- 0.02, 256 px 0.92 +- 0.02 | knots or 256 px alone: about 3 times more random tracks beyond 4 sigma | - | **drop**. The rule asked for 1.15. S19 1-2 not run. The gains of 6 to 11% in test 13 (S19) do not carry over to this field |
| 38 | **Slow grid floor 5.0 on a second field**, S23 1-2 (sparse) | true z 6.5 to 7.5: 36 of 41 against 25 (+27 points); 7.5 to 8.5: 37 of 44 against 35 | reversed places over 6.5: 20 against 17; over 7.0: 1 and 1; over 7.5: 0 and 0 | +20 s | **confirmed: adopt b01f9ab** |
| 37 | **Grid floor 5.5 or 5.2 instead of 6.0, fast range** (S19 1-2, 400 injections, same rule as test 36) | true z 6.5 to 7.5: 59 of 68 against 54 (+7 points; the rule asked for +10); 7.5 to 8.5: 40 of 40 against 39; over 8.5: 111 of 112 against 110. 5.2 gives the same as 5.5 | reversed places over 6.5: 73 against 65; over 7.0: 13 and 13; over 7.5: 0 and 0 | +84 s per field (5.5), +188 s (5.2) | **drop**: under the rule. The fast grid keeps 6.0. |
| 36 | **Grid floor 5.0 instead of 6.0, slow range** | injections of true z 6.5 to 7.5: 42 of 46 against 33; 7.5 to 8.5: 39 of 41 against 34 | reversed over 6.5: 24 against 21; over 7.5: 1 and 1 | +25 s per field | **adopt now**: `git cherry-pick b01f9ab` |
| 35 | **Flux scale against ZTF** for six known objects, ten detections | corrected T - r = -1.02, scatter 0.17; -0.6 to -0.9 expected from colours | - | - | use r = corrected V + 0.35 (+-0.2) to judge ground images |
| 34 | **False links to expect** when all lists are linked (peaks put at random places, same speeds) | - | slow over 6.5, ten fields: **0.4** (up to 0.6); fast over 7.0, nine lists: 0.07 (up to 0.2) | 3 to 6 min | give this number with every table of links. My "no false link" was luck as much as method. Links with fit probability over 0.05 and e under 0.6 are 6 times cleaner (0.07) and still hold all twelve known links but none with a larger e |
| 33 | **Known faint objects through the one-sector ZTF test** (10 cases, z 7.6 to 12.1) | 5 right within 1.3 arcsec, 1 found 7 arcsec from a catalogue place that is itself that uncertain (2026 XE3), 4 not found | no pass at a place without an object | 5 min each | **of these ten, all slow ones to r of about 21.9 were found, some with only 12 to 37 images (few cases, no guarantee); not at r 22 and fainter, not for a fast object with a 200 arcsec region** |
| 32 | **Segment test weighted by the light in each segment**, slow range (`methods/wcut.py`) | S23 1-2: 215 against 208 injections kept, none lost; S19 1-2: 189 and 189 | reversed over 7.5 in six fields: 20 and 20; over 6.5: 98 and 107 | can be applied to the saved results | **not validated, also not by test 42**: my rule asked for half of the lost objects back on unseen data, and the unseen field had only one, which stayed lost. For a look: `python -m methods.rescue 'results/part-*/s*_slow.json'`** lists what it brings back |
| 31 | Ceiling of the slow search | blind search returns 211 of 216 (S23 1-2) and 186 of 194 (S19 1-2) reachable injections. Cuts lose 8 more in S23, 0 in S19 | - | 3 min | the search is fine over z 8.5. *Corrected 17:06:* weaker objects were lost at the grid floor (test 36), and test 42 shows losses by the cuts up to 5 px/day |
| 30 | **Blind search inside a strip** (`methods.strip slow DIR`) | all three peaks over 7 of the full CCD found again within 0.2 px; peak 4 found blind at 6.6 | highest reversed 7.3 (6.6 in the full list) | 5 min against 20 to 25 for S56 and later | **adopt** for second epochs. My rule was missed by 0.09 in z for one object (2019 BX15) |
| 29 | **Deeper asteroid mask: V 21.5 instead of 19** (the lead's idea; its price measured here) | S/N of injections: V 20.5 -0.2%, V 21.5 -1.0 +- 0.1% (a tenth of the tracks lose 3.5% or more), in the densest gate field | lead's test, S9 1-3: forward peaks over 6.5 fall from 40 to 15, reversed 19 to 12 | +5 s to clean, longer asteroid table | **adopt for the next run or any field run again**: `TESS_MASK_V=21.5 TESS_TRACK_V=21.5` and test 10. Not in the middle of this survey |
| 28 | **How many one-sector peaks are real?** Gate fields, ZTF test of all unexplained peaks | z over 9: 4 peaks, 3 real, 1 open. **z 7.5 to 8.6: 9 peaks, none seen: 2 false, 3 probably false, 3 undecided, 1 not testable** (corrected 15:15) | the reversed counts predict 2.6 false (1.2 to 5.7): no contradiction | 4 min per peak | **change the wording**: z 7.5 is a list limit, not evidence. *Corrected 15:11: "nothing real under 9" holds for these four fields only. In the survey three objects of the slow range with z 8.2, 8.4 and 8.6 were confirmed since.* Follow up from the top down, but do not stop at 9 |
| 27 | **Download only the rows that matter** for a second or third sector (`methods/strip.py`) | same path, summed S/N against the full CCD: 0.998, 1.03, 1.04 | - | Sector 59 (200 s frames): 6.5 min for the first strip of a sector, 4.5 min for each further one, against about 20. Sector 19 (30 min frames): 50 and 40 s against 110 | **adopt** for follow-up; also saves disk (0.9 GB, not 5) |
| 26 | **Isolated Tracklet File against a multi-season orbit** (`methods/itf_lookup.py`) | peak 2: 7 observations by two other telescopes within 0.9 arcsec, same motion | chance within 3 arcsec: 0.0002 | 1 min | **adopt** for every object with an orbit good to about an arcmin. (Test 1 stands: no use for whole fields) |
| 25 | A cut that forgives one bad segment | +2 of 756 injections (0.3%) | reversed peaks over 7.5: 39 places before, 67 after, in 10 lists | - | **drop**. Keep the cuts for the blind list; recover such cases with the forced stack, which uses no cuts. (These raw lists come before the local noise scaling, so their counts are higher than yours) |
| 24 | **Links in the fast range** (`linkall fast 7.0`, e < 0.9) | 3 links in 9 lists: 2006 UX184 (known), **peak 2 (then found in a third sector)**, one with q 2.2 au (not believed) | reversed: 1, with q 1.2 au | 9 s | **adopt with a third sector as the judge** (peak 2 then passed the ZTF prediction test). My rule "no reversed link" was not met; a limit q > 5 au would remove both odd links but was thought of afterwards |
| 23 | Star background fitted with the candidate's own path left out (Astra's idea) | worse: median z of 8 objects 9.0 falls to 6.9, ratio 0.69; better for none | noise of displaced tracks doubles | - | **drop** |
| 22 | **ZTF stack from one TESS sector; at most 4 images per night** | 5 of 5 objects found within 1.7 arcsec; three of them (z 16 to 55) untouched, two (z 8.5 and 9.8) were known when the limit was added. Without it 2018 RW137 is lost | every run with p under 0.01 was right; clip at S/N 4 lowers the highest control by 0.3 to 4 | 2 to 4 min per object | **adopt**: `git cherry-pick c82a340` |
| 21 | Wiener-type star subtraction (each component taken off only as far as a group of pixels shows it), slow range, S23 1-2 | best of five variants +2.2 +- 1.7%; more components (48) -1.8%; 4-day knots -9% | more negative tails (17 to 32e-4 beyond -4 sigma against 8e-4) | equal | **drop**: under the 5% asked for. S19 not run |
| 20 | **Link all saved peak lists with each other** (`methods/linkall.py`, e < 0.9) | slow range, 10 fields: 14 links: 12 of seven known objects, peak 3, peak 4. None false | reversed: 0 of 18 pairs; with the lists of S73 1-4 and S59 1-1, added after the rule was fixed, 4 new links, all right | 6 s | **adopt** for the slow range |
| 19 | **Pooling tool for the saved survey results**: `python -m methods.pool 'results/part-*/s*.json'` | reversed tail with its error, known objects against magnitude, repeats at one detector place, corrected V | gate fields: 13 unexplained forward peaks over 7.5, 0 reversed | 2 s | **use for the report** (fits no threshold by itself) |
| 18 | Are the forward peaks caused by faint catalogued asteroids (V 19 to 21.5, not masked)? | not the strong ones: they add 0.0 to 0.6 to the z of each peak over 7.5 | they do lift weak peaks: 39% of the forward peaks at 6.5 to 7 have more asteroid light than 84% of random tracks (reversed 24%, chance 16%) | - | no change; reversed counts are slightly too low as a null near 6.5 |
| 17 | **Forced stack in a third sector along a linked orbit** (`methods/forced.py`) | 7 of 7 tests on 4 known objects: within 0.5 px, 97 to 102% of the z on the JPL orbit. Finds what the blind list misses: 2019 BX15 z 5.2, peak 4 z 5.3 | z of 4 or more at 0.05 to 1.5% of random places, depending on the field | 1 min once the field is cleaned | **adopt** for every linked pair; ask for z 5 and the measured p, not z 4 |
| 16 | **Flux scale of `vet.py`** against injected flux and known objects | listed V is 0.5 to 0.9 mag too faint (1.5 at 1 to 2 px/day) | - | - | **adopt the correction table above** for every listed V |
| 15 | Repeat of tests 4, 10, 11, 13, 14 on the sparse field S23 1-2 | your settings are the best or equal: 1-day knots -8%, 16 components -2.5%, 64 px 0%, 256 px (slow) -7%. Filling movers before the fit: +2.1 +- 0.3% fast, +2.2 +- 0.7% slow. PRF width factor 1.002 (759 stars) | 1-day knots: 15 times more noise beyond 4 sigma | - | **settings confirmed**; test 10 holds in both fields |
| 14 | Block size 64 and 256 px instead of 128, both ranges | 64 px: +1 to +4%; 256 px: +1 to +4% (0.04 mag at most) | equal | 256 px takes twice as long | **drop**, not worth a change of frozen code |
| 13 | Star subtraction in the slow range: knots 5, 9, 14, 27 days; 0, 8, 16, 24 components | within -5 to +2% of yours; 0 components -44% | noise tails equal | equal | **keep yours** (9 days, 16) |
| 12 | **Second epoch for the Sector 14 to 23 fields** (none in the list) | 12 later fields hold 42% of the objects of those 24 fields, 24 hold 62% | - | 24 fields of 27 to 55 | **adopt if time is left** after `FIELDS.csv`: `methods/north_partners.csv`, top to bottom |
| 11 | Check of the PRF width on 242 real stars (S19 1-2) | model right to 1% (median factor 0.991, by place 0.96 to 1.00) | - | 4 s | no sign that the PRF inflates the completeness (two camera 1 fields only) |
| 10 | Mask movers before the star fit, 4 times the radius for V < 14 | blocks on the comet's path: S/N +21 +- 2%; elsewhere +0.7%. Blind: 174 against 170 of 256 at 7.5 | reversed over 7: 11 against 13; over 7.5: 0 and 0 | +15 s | **better, but small. Do not stop the survey for it.** Use it if the code is changed anyway or a field with a bright comet is run again: `git cherry-pick 2fcab13` |
| 9 | Chance links between noise peaks, two sectors two years apart | - | 1.2e-3 per pair fast (15 of 12,500), slow 0 to 3e-3, it depends on the pair of CCDs (8 of 2,500 and 0 of 8,000) | - | **change the linking rule**, see below |
| 8 | **Second epoch: pair Sector n with n+27, not n+26, and test two or three CCDs** | share of a field's fast objects seen again: same CCD 26 sectors later 0% (median); best CCD 31%, best two 52%. Slow objects: 70% and 90% | more pairs to test | geometry only | **adopt**: use `methods/second_epoch.csv` to order the fields |
| 7b | Wrong PRF width; rotating sources | width x0.85: +0.17 mag, x1.15: -0.16, x1.3: -0.31. Rotation 0.3 and 0.8 mag peak to peak, 5 to 16 h: below 0.01 mag | - | - | no change needed |
| 7a | Injections with orbits the search was not built for | retrograde 139/149 found (93 +- 2%), high radial speed 149/149, normal 197/200 (98.5 +- 0.9%), V 20.5 to 21.5 | - | - | no change needed. Name the small retrograde loss in the report |
| 6 | Negative-flux null beside the reversed null | none | disagrees: negative reversed 294 over 6.5 and 9 over 7.5, normal reversed 60 and 0 | doubles the search | **drop** |
| 5b | Retry when the PRF server sends a bad file (it did once here and killed the run) | none | none | none | **adopt**: `git cherry-pick 62d5a9f` |
| 5 | **Faster grid search**, same sums | none: every peak identical (1411 forward, 406 reversed on 16 tiles; slow range 72 and 93 on 5 tiles) | identical | 16 tiles, both signs, 4 processes: **124 s to 58-65 s** | **adopt**: `git cherry-pick 3b3b8f2` |
| 4 | Star subtraction: knots 1, 2, 3, 5 days; 16, 24, 32 components; shrinkage per pixel | against your 2 days and 32: all within -1.2% to +2.6% in S/N (0.03 mag) | noise tails equal | equal | **keep yours** (2 days, 32) |
| 3 | Finer rounding or speed step in the grid stage | best grid track keeps 0.752 of the ideal S/N now; half-pixel level-1 tables 0.780; one rounding 0.798; no rounding 0.854; speed step 0.11: 0.764 | - | 2 to 4 times more level-1 sums, or 1.6 times more tracks | **drop**: refinement recovers the loss (test 2: 98% of the reachable injections are found) |
| 2b | Mask bright movers and search again | at most +3 of 256 (from the ceiling in test 2) | not measured | about +100% | **drop**; stopped after 16 of 63 tiles |
| 2 | Refine 100 grid peaks per tile (12, 24, 50, 100, 200 compared) | blind recovery at 7.5: 120, 135, 146, 151, 151 of 256. 100 against 24: +16, none lost | reversed peaks over 7: 4, 4, 5, 5, 5; over 7.5: 0 for all | a few seconds per tile | **adopt 100** (commit 8be96bd) |
| 1 | Isolated Tracklet File matching for whole fields | 0.02 to 0.08 usable slow tracklets per field in the same weeks (rule: at least 1) | not reached | 20 s download, 12 s parse | **drop** as a survey tool |

## Plan and rules written before each test
Each rule was pushed before its run started, usually in the same command as the run. The gap can be short, so git alone cannot prove it for tests 24 (third sector of peak 2: 55 s between rule and result), 31 and 32. For the forced stack of peak 2 the uncut list of S59 1-1, which holds the peak, was already on disk; I had looked only at its peaks over 7.2 that pass the cuts. Changes made after a first look are marked in the text (tests 22, 28 and 32).

**Test 44, written 17:25 before the run.** *Fast range in a later sector.* S59 1-4, 400 injections, seed 91, V 21.6 to 22.7, floor 6.0 as in the survey. As good as before if at least 90% of the injections with true z over 8.5 are found (S19 1-2: 110 of 112) and no more than 2 places over 7.5 on reversed tracks.

**Test 43, written 17:04 before the images are loaded.** *Do the search and the floor of 5.0 behave the same in a later sector?* All completeness tests so far used 30-minute images. S59 1-4 (200 s images; the partner field of peak 4), slow range, 400 injections, seed 91, V 21.2 to 22.3, floors 6.0 and 5.0. Reported: share of the injections with true z over 8.5 that is found (as good as before if at least 90%; S19 1-2 gave 123 of 123, S23 1-2 150 of 158) and the gain at true z 6.5 to 7.5 (the floor is confirmed here with 10 points more, reversed places over 6.5 up by less than half, none more over 7.5).

**Test 42, written 17:01 before any look.** *The weighted segment test (32) on injections it has never seen.* The peak lists of tests 36 and 38 (floor 5.0; 400 injections each in S19 1-2 and S23 1-2, seed 91) are used as they are. Validated if, over 7.5 in both fields together, at least half of the injections that the present cuts lose come back, the new test loses at most a fifth as many as it gains, and places over 7.5 on reversed tracks rise by at most one. If the present cuts lose fewer than 4, no decision. The same counts over 6.5 (the linking list) are given for information.

**Test 41, written before its run** (third idea of the same round). *A second null that keeps the forward direction.* Reversed tracks move the other way, so things that drift the same way as the search (main-belt light, Trojans, Hildas) could give false peaks that the reversed count does not show. New null: shifts inside each segment as in the forward search, offsets between segments exchanged between the two halves of the sector. Count places over z 6.5 in the grid stage after the cuts, S19 1-2, fast and slow, same cubes; places within 30 px of a forward peak over z 15 left out. Report it as a second null if it has at least 1.5 times the places of the reversed search and over 2 sigma more. Under 1.25 times: the reversed count stands. Between: undecided. *Change, 16:49, after a first run that is not valid:* the cube held 400 injections, and in the exchanged search each of them still adds up in half of the sector (119 places against 49 in the slow range). Repeat on cubes without injections. Exchanged tracks that lie within 5 px of any forward peak over z 9 in the middle of either half are left out.

**Tests 39 and 40, written before any run.** Ideas of the sixth Fable round.
- *Test 39, separate cleaning for the slowest objects (1 to 2.2 px/day).* 27-day knots, 8 components and 256 px blocks together. In test 13 each of the three alone gave 6 to 11% there. 1500 injections of V 21.0 at 1 to 2.2 px/day, three strips, S23 1-2 first, S19 1-2 only if S23 passes. Keep if the median S/N is at least 1.15 times the present one in both fields and the share of random tracks beyond 4 sigma is at most 1.5 times as large. The parts are run beside it for information.
- *Test 40, z without the strongest bins.* A passing asteroid gives a peak that lives on a few bins; an object spreads over all. For each peak: z without its 2 (4) strongest bins over z. Keep as a cut if the limit that loses 1% of the injections removes at least 30% of the reversed peaks over 6.5. S23 1-2 slow, S19 1-2 fast.

**Test 38, written 16:30 before any run.** Does the slow floor of 5.0 (test 36) hold on a second field? S23 1-2 (sparse), 400 injections, seed 91, floors 6.0 and 5.0 only. Confirmed if at least 10 points more of the injections with true z 6.5 to 7.5 are found, places over 6.5 on reversed tracks grow by less than half, and none is added over 7.5. Otherwise the recommendation is weakened in the table. No other change.

**Test 2, peaks refined per tile** (written 08:40). Sector 19 camera 1 CCD 2, 256 injections of V 21 to 22.5 before star subtraction, plus one V 18.5 injection in half of the tiles. One search with 200 peaks per tile. The results for 12, 24, 50 and 100 follow from the grid rank of each peak, so cube, injections and seed are the same. Keep a larger number if blind recovery at V 21 to 22 rises by more than 2 sigma, or at all with no more reversed peaks above the threshold. Keep masking if it recovers injections in the bright tiles that 200 peaks do not.

**Test 3, rounding and grid step** (written 08:40). First by calculation: for random orbits, the share of the ideal S/N that the best grid track keeps, using the real shift tables. Then by blind recovery. Keep a scheme if it recovers more at equal running time and an equal number of reversed peaks.

**Test 4, star subtraction** (written 09:00, idea from the Fable adviser and test 2). 1500 injections of V 21.0 before subtraction, four strips of 128 rows. Vary the spline knots (now 1 day), the number of principal components (now 32), and shrink the spline part per pixel instead of removing it whole. Keep a variant if the median S/N rises by more than 3 sigma with no more noise beyond 4 sigma; then confirm with a blind search and reversed counts before saying "adopt".

## 31 and 32. Slow range: what the search and the cuts lose
300 injections of V 20.5 to 22.3 per field. Reachable means z over 7.5 on the true track.

| Field | reachable | found by the search | kept by the cuts | with the weighted test |
|---|---|---|---|---|
| S23 1-2 | 216 | 211 | 203 | - |
| S19 1-2 | 194 | 186 | 186 | - |
| all found over 7.5, S23 1-2 | - | 218 | 208 | 215 |
| all found over 7.5, S19 1-2 | - | 190 | 189 | 189 |

- By speed in S23 1-2: 53 of 65 reachable ones are kept at 1 to 2 px/day, 150 of 151 above 2. **So of the slowest objects (under 2 px/day, about 75 au and beyond) 18% are lost in that field: at most 8 of 65 by the cuts, the rest by the search.**
- Reason: in a slow track one or two of the eight segments often hold only 1 to 8% of the weight, because the track sits on a masked star. Such a segment can be 5 sigma off and spoil the chi-square. The weighted test multiplies each term by min(1, 8 x its share).
- The test was designed on the S23 losses. The other field had only one object to bring back, so the gain is shown on one field only; the false alarms were measured on six other fields.
- An error on the way: my first run for S19 compared with the peaks of S23 (same file name) and gave nonsense (23 of 171). It was seen at once and run again.

## 33. ZTF from one sector, on known faint objects
Frozen procedure of test 28, list of objects pushed first. The region comes from the one TESS track; the JPL orbit only scores.

| Object | TESS sector, z | images, nights | S/N, highest control | p | distance from JPL | S/N and r at the JPL place | |
|---|---|---|---|---|---|---|---|
| 2007 XV50 | S59, 12.1 | 20, 12 | 11.9, 7.5 | 0.006 | 1.1" | 13.4, r 21.4 | right |
| 2007 XV50 | S73, 11.5 | 12, 6 | 8.8, 6.9 | 0.006 | 1.1" | 12.3, 21.2 | right |
| 2018 PO175 | S59, 11.1 | 37, 17 | 8.4, 6.0 | 0.006 | 1.3" | 10.1, 21.9 | right |
| Chaos | S73, 11.4 | 4, 4 | 7.9, 6.3 | 0.006 | 1.0" | 10.8, 20.8 | right |
| Xewioso | S73, 8.5 | 20, 9 | 10.6, 7.3 | 0.006 | 1.1" | 12.8, 21.4 | right |
| 2026 XE3 | S19, 9.9 | 36, 13 | 8.8, 8.7 | 0.006 | 6.3" | 1.4 | see below |
| 2019 BX15 | S59, 9.2 | 20, 11 | 6.3, 6.5 | 0.012 | 1.0" | 6.5, 22.0 | just missed |
| 2019 BX15 | S73, 7.6 | 10, 6 | 5.4, 6.6 | 0.10 | 4.8" | 3.5, 22.4 | not found |
| 2018 RW137 | S73, 10.6 | 8, 4 | 4.6, 5.6 | 0.14 | 25" | 6.3, 21.7 | not found |
| 2006 UX184, fast | S19, 9.9 | 32, 15 | 5.6, 7.0 | 0.27 | 17" | 3.8, 21.9 | not found |

- 2026 XE3: its catalogue orbit rests on 33 observations of 2025 and 2026. Stacked on that orbit's motion there is one source of S/N 9.4, 7 arcsec west of the listed place. So the stack found the object, and the orbit is off six years earlier. By the written rule it is not "right".
- **My rule cannot be decided as written:** it spoke of objects with 40 images or more, and none of the ten has that many. What the table does show: slow objects of r 21.9 or brighter with 12 images or more were found in 4 of 4 cases, and Chaos (r 20.8) with only 4 images. So a slow peak that should be of r 21.9 or brighter and is not seen in 70 images is very probably false; the two "false" verdicts of test 28 stand on that and on their own injected sources.
- A fast object has a large region (200 arcsec here) and many trial tracks. For fast one-sector peaks a missing ZTF signal says little, unless r is under about 21.5.

## 34. False links
Every unexplained peak of both lists was put at a random place of its CCD with its own speed, and `linkall` was run: 15 sets for the slow lists (23 links), 10 for the fast ones (3 links). The sets hold twice the noise peaks of a real list, so the number of pairs is four times larger; the table gives a quarter. Of the 23 slow false links 9 have a fit probability over 0.05, 4 of those e under 0.6. All real slow links so far have a probability over 0.35, and e under 0.6. This cut was found after the fact, so use it to rank links, not to reject them. For the whole survey the expected number grows with the number of field pairs; run `python -m methods.falselinks` on its lists.

## 28. Reliability of one-sector peaks
All 13 forward peaks of the four gate fields with z of 7.5 or more and no known object. Peaks 2, 3 and 4 are real. Peak 1 (z 11.2) is open. The other nine, ZTF difference images around the sector, clip 4, at most 4 images per night and filter:

| Peak | z | V corrected | window | images | S/N, highest control | p | injected r 21.5 / 22.0 found | verdict |
|---|---|---|---|---|---|---|---|---|
| S19 1-1 slow (845, 1228) | 7.6 | 21.9 | 32 d | 71 | 6.0, 6.8 | 0.28 | 100% / 100% | probably false |
| S23 1-2 slow (997, 453) | 8.0 | 21.5 | 32 d | 76 | 6.0, 7.1 | 0.49 | 100% / 100% | false |
| S23 1-2 fast (1111, 1512) | 8.0 | 22.1 | 32 d | 52 | 6.0, 7.0 | 0.10 | 100% / 100% | probably false (r 22.3 to 22.8 not injected) |
| S19 1-4 fast (1214, 945) | 8.3 | 20.6 | 14 d | 14 | 4.8, 5.8 | 0.41 | 100% / 32% | false |
| S19 1-4 fast (160, 410) | 7.6 | 21.1 | 14 d | 14 | 4.2, 5.8 | 0.69 | 72% / 8% | probably false |
| S19 1-1 fast (1593, 499) | 7.7 | 22.1 | 14 d | 23 | 5.3, 6.2 | 0.12 | 92% / 12% | undecided |
| S23 1-2 fast (1070, 1473) | 7.6 | 22.1 | 14 d | 8 | 3.8, 5.2 | 0.82 | 88% / 32% | undecided |
| S19 1-1 slow (594, 1749) | 8.6 | 21.6 | 32 d | 32 | 5.4, 7.4 | 0.46 | 48% / 4% | undecided |
| S19 1-1 slow (407, 1862) | 7.6 | 21.8 | 32 d | 7 | 5.1, 6.5 | 0.44 | 4% / 0% | no test |
| **peak 1**, S19 1-1 fast (1840, 1506) | 11.2 | 21.6 | 14 d | 29 | 4.9, 6.6 | 0.25 | 84% / 12% | leans against, not decided (r about 21.5 to 21.9 expected) |

- *Corrected 15:15:* I first took r as V - 0.2 to V - 0.5. That was wrong, and the same slip as at 11:11. The three confirmed objects have r **fainter** than the corrected V by 0.2 (peak 2), 0.7 (peak 4) and more (peak 3). So r of V + 0.2 to V + 0.7 is expected, and the verdicts in the table are the ones after this correction. "False" now means: a source of the expected r would have been found in nearly every trial.
- Nothing among these nine was seen, but known objects with z 7.5 to 8.6 are real peaks too (2018 RW137 at 8.5, 2019 BX15 at 8.3). So this is not a reliability of all peaks in that range.
- Two to five false peaks agree with the 2.6 that the reversed counts predict (1.2 to 5.7). If all undecided and untestable ones were false too, it would be nine, and that would not agree. So the test is weak. My first sentence, that the reversed counts are too kind, is not shown by this test.
- **Corrected 15:11:** I first wrote that most open peaks under z 9 will be false. `results/OBJECTS.md` lists three confirmed ones at 8.2, 8.4 and 8.6, all slow, against 34 rejected peaks of z 8 or more. So a slow peak at 8 to 9 is worth testing; for fast peaks at 7.5 to 8.7 there is no confirmed case yet.

## 27. Strip loader
`python -m methods.strip SECTOR CAM CCD Y0 Y1 DIR`, then `strip.clean_strip(DIR, 'slow')` (or `'fast'`) and the forced stack or `stack.run(DIR, mode, only=[tiles inside the strip])`. Rows are widened to blocks of 128 plus 32 for the background, so the star subtraction is the same code on the same blocks; the background fit at the strip's edge differs a little, which explains the 3 to 4%. The first strip of a sector reads the header of every frame and saves time, quality flag and data offset; later strips of the same sector use that table (times differ between CCDs by seconds only). My rule asked for a factor 4 in time: met with the table (4.4), not for the first strip (3). The blind search inside a strip is test 30.

## 23. Background without the candidate's path
S19 1-4, slow range, a block of 160 px around each object. z of the true track, scaled by 400 displaced tracks treated the same way:

| | present | path left out |
|---|---|---|
| 2003 VS2 | 56.4 | 38.8 |
| Chaos | 15.1 | 11.3 |
| 2010 WD81 | 17.4 | 10.1 |
| 2018 RW137 | 9.5 | 6.5 |
| peak 4 | 8.5 | 6.3 |
| 2003 UP292 (missed by the blind search) | 7.5 | 7.3 |
| 2003 YO179 (missed) | 5.2 | 2.7 |
| 2024 XX49 (missed) | 0.4 | -0.2 |

More of the source's light is kept, but the noise of the displaced tracks doubles, because the background is then extrapolated under the source. This is expected: summing the residuals of a free linear fit along the track is already the joint fit of source and background. Only a better model of the background, or a prior on its size (tests 4 and 21), could add anything, and those gave 0 to 3%.
2003 UP292 has z 7.5 on its known orbit when the block is centred on it, while the blind list has nothing at 7.5. I did not follow this up.

## 17 and 20. Forced stacks and all-pairs links
Known objects treated as unknown: only their blind peaks in two sectors were used.

| Object, V | Fitted on | Forced in | z found | z on the JPL orbit | off by (px) | p | random places over z 4 |
|---|---|---|---|---|---|---|---|
| 2010 WD81, 21.2 | S19, S59 | S73 | 10.6 | 10.5 | 0.2 | 0.0005 | 1.4% |
| 2010 WD81 | S19, S73 | S59 | 14.1 | 13.9 | 0.2 | 0.0005 | 0.3% |
| 2007 XV50, 21.4 | S59, S73 | S86 | 6.9 | 7.1 | 0.4 | 0.001 | 1.1% |
| 2007 XV50 | S73, S86 | S59 | 11.8 | 12.1 | 0.1 | 0.0005 | 0.05% |
| 2007 XV50 | S59, S86 | S73 | 10.3 | 10.1 | 0.2 | 0.0005 | 1.0% |
| 2019 BX15, 22.2 | S59, S73 | S86 | 5.2 | 5.2 | 0.3 | 0.0035 | 1.5% |
| 2003 VS2, 19.6 | S19, S59 | S73 | 35.4 | 35.5 | 0.2 | 0.0005 | 0.4% |

- p is limited by the 2,000 random places (0.0005 is the smallest possible). Some of those places hold real objects or star residue; they were not removed.
- My rule had two parts. Position and strength passed in every case. The null part asked for under 1% over z 4; three of six fields are at 1.0 to 1.5%. So the bar must be z 5 or the measured p, not z 4.
- I asked for five objects; four could be tested (2003 VS2 was added at 13:40), all four pass. 2018 PO175 has no blind peak in S73 or S86.
- The orbits are drawn with errors of 4 arcsec and 0.6 arcsec/day per track.
- Sector 86 was loaded after the cut e < 0.9 was chosen. It added two links, both 2007 XV50, and no false one. That is a small but independent check.

## 19. Pooled view of the four gate fields
| | fields | over 6.5 | 7 | 7.5 | 8 | 9 |
|---|---|---|---|---|---|---|
| fast, reversed | 4 | 172 | 21 | 0 | 0 | 0 |
| fast, forward, no known object | 4 | 181 | 24 | 7 | 4 | 2 |
| slow, reversed | 4 | 24 | 4 | 0 | 0 | 0 |
| slow, forward, no known object | 4 | 36 | 10 | 6 | 3 | 2 |

- The reversed counts fall as exp(-4.6 +- 0.4 per unit z) in the fast range and exp(-3.3 +- 0.7) in the slow range. That predicts 1.7 (0.9 to 3.0) and 0.9 (0.3 to 2.7) false peaks over 7.5 in the four fields. None were seen, which is consistent.
- **Forward there are 13.** So either some are real, or there is a kind of false peak that only goes forward and that the reversed search cannot show. The survey report should say this and not use the reversed counts alone as the false-alarm rate for forward peaks. *Added 17:06:* tests 28 and 41 looked for such a kind of false peak and found no sign of it, with small numbers.
- For four fields, 0.1 expected false peaks is reached at z 8.1 fast (7.9 to 8.3) and 8.2 slow (7.8 to 9.0). For the whole survey the level is higher; the tool prints it.
- Known objects beyond 5.6 au on the chip most of the month (slow range): 5 of 5 found brighter than JPL V 21.5, 2 of 5 between 21.5 and 22.5.
- Tested on the gate fields only. I have not run it on survey fields.

## 18. Light of faint asteroids
`methods/asteroids.py` moves all 1.5 million catalogued orbits and gives pixel tracks to V 21.5: 1,000 to 5,000 per CCD, within about 1 px (median of the largest error) of the JPL tracks. For each peak I summed the light of all asteroids of V 19 to 21.5 that pass its track and compared it with 400 random tracks of the same speeds.
- Peak 1 (S19 1-1): 0.00. Peak 2: 0.06. Peak 3: 0.00. Peak 4: 0.05. S19 1-4 x 1214 y 945 (z 8.3): 0.64, more than 91% of random tracks. S23 1-2 x 1111 y 1512 (z 8.0): 0.30, more than 95%.
- In S19 1-4, near the ecliptic plane and with 5,000 asteroids, a random forward track gets 0.24 (median) to 0.82 (95%).
- The two S23 peaks at (1111, 1512) and (1070, 1473) have the same speed and lie 57 px apart. Not explained here; look at them together.
- Uncatalogued asteroids and brightness errors of the catalogue are not covered.

## 16. Flux scale
`vet.py` takes the sum of N over the sum of D along the track. For injected sources the median ratio to the true flux is 0.567 +- 0.007 in the fast range (S19 1-2, 256 sources, 68% between 0.47 and 0.66), 0.380 +- 0.011 in the slow range in S19 1-2 (267) and 0.420 +- 0.011 in S23 1-2 (271). It depends on speed because slow sources lose more to the splines and components. The fast value was measured with 2-day knots and the lead's version of 09:42. V - T = 0.65 and T 20.44 = 1 e/s are used on both sides, so they do not enter the injection ratio. They do enter the comparison with JPL magnitudes, which are themselves uncertain by about 0.3 mag.

## 15. Sparse field, Sector 23 camera 1 CCD 2
Same method, three strips, injections of V 21.0. Ratio of S/N to the present settings (which here include the fill of test 10):

| Fast, 275 pieces | all | 6-8 | 8-10 | 10-14 | 14-18 px/day |
|---|---|---|---|---|---|
| no fill, normal mask radius | 0.979 +- 0.003 | 0.985 | 0.978 | 0.968 | 0.988 |
| knot 1 d | 0.918 +- 0.007 | 0.82 | 0.89 | 0.94 | 0.97 |
| knot 3 d | 1.023 +- 0.007 | 1.01 | 0.99 | 1.01 | 1.08 |
| 16 components | 0.975 +- 0.005 | 0.96 | 0.99 | 0.95 | 1.00 |
| 64 px, 20 components | 0.995 +- 0.006 | 1.00 | 0.98 | 1.00 | 1.04 |

| Slow, 280 pieces | all | 1-2 | 2-3 | 3-4.5 | 4.5-6 px/day |
|---|---|---|---|---|---|
| no fill, normal mask radius | 0.978 +- 0.007 | 0.98 | 0.99 | 0.99 | 0.97 |
| knot 14 d | 0.963 +- 0.011 | 0.90 | 0.99 | 0.98 | 0.99 |
| knot 27 d | 0.976 +- 0.010 | 0.95 | 1.01 | 0.95 | 0.94 |
| 8 components | 0.696 +- 0.015 | 0.66 | 0.78 | 0.70 | 0.70 |
| blocks 256 px | 0.928 +- 0.014 | 0.93 | 0.96 | 0.98 | 0.95 |

The 1 to 4% gains seen in S19 for smaller or larger blocks and fewer components do not repeat, so they were noise or special to that field.

## 13 and 14. Slow range and block size
S19 1-2, 1500 injections of V 21.0 at 1 to 6 px/day, three strips, 274 track pieces, noise measured per speed class. Ratio of the median S/N to the present settings:

| Slow range | all | 1-2 px/day | 2-3 | 3-4.5 | 4.5-6 |
|---|---|---|---|---|---|
| knot 5 d | 1.015 +- 0.011 | 0.96 | 1.03 | 0.99 | 1.00 |
| knot 14 d | 1.020 +- 0.010 | 1.04 | 1.03 | 0.98 | 1.06 |
| knot 27 d | 1.008 +- 0.011 | 1.11 | 1.04 | 0.98 | 1.01 |
| 8 components | 0.968 +- 0.013 | 1.06 | 0.99 | 0.95 | 0.92 |
| 24 components | 0.951 +- 0.010 | 0.95 | 0.95 | 0.97 | 0.96 |
| none | 0.564 +- 0.011 | 0.60 | 0.61 | 0.57 | 0.57 |
| blocks 64 px | 1.009 +- 0.013 | 1.07 | 1.01 | 0.99 | 1.04 |
| blocks 256 px | 1.040 +- 0.015 | 1.08 | 1.06 | 1.01 | 1.03 |

Fast range: 64 px 1.015 +- 0.006, 64 px with 20 components 1.037 +- 0.006, 256 px 1.009 +- 0.005, 256 px with 48 components 0.981 +- 0.006. Not included: 1 to 2% error of each noise unit. Nothing reaches the 5% I asked for before the test, so the check on S23 1-2 was not made. S/N at V 21.0 in the slow range: 11.0 at 1 to 2 px/day, 13.4 at 2 to 3, 16.6 above.

## 12. Partner fields for Sectors 14 to 23
`FIELDS.csv` gives a second epoch only to the southern fields. For the 24 northern first-epoch fields the partners are Sectors 43 to 51, mostly n+27. `methods/north_partners.csv` ranks them by the share of objects each one adds (half weight for 6 to 18 px/day, half for 1 to 6). First: 49/1-3, 48/1-3, 50/1-3, 47/1-3, 49/1-4, 50/1-4, 48/1-4, 47/1-4. A peak in Sectors 20 to 23 can only be tested there. The same assumed population as in test 8.

## 9. Chance links between two sectors
Worker C tested wrong pairs of real-looking orbits. Most peaks between 6.5 and 7.5 are noise, so I drew random tracks of the search grid in S5 1-4 and in S32 1-4 or 1-3 and linked them with worker C's tool (same four conditions, errors 6 arcsec and 1 arcsec/day):

| Range | pairs | links | per pair |
|---|---|---|---|
| fast, S32 1-4 | 2,500 | 3 | 1.2e-3 |
| fast, S32 1-3 | 10,000 | 12 | 1.2e-3 |
| slow, S32 1-4 | 2,500 | 8 | 3.2e-3 |
| slow, S32 1-3 | 8,000 | 0 | under 4e-4 (95%) |

What this means with the counts of S19 1-2 (54 to 80 forward peaks over 6.5 and 6 to 11 over 7, depending on the version of the cuts):

| Both sectors | chance links per pair of CCDs (fast) |
|---|---|
| 6.5 and 6.5 | 3.5 to 8 |
| 7.0 and 7.0 | 0.04 to 0.15 |
| one peak of 7.5 against all over 6.5 | 0.1 |
| one peak of 7.5 against all over 7.0 | 0.012 |

- **The present list (6.5 in both sectors) cannot give fewer than 0.1 chance links.** Suggested: at least 7.5 in one sector and 7.0 in the other.
- Count over the whole survey: 20 peaks over 7.5, each tried in two later CCDs at 7.0, give about 0.5 chance links. So **a link of two sectors is not a confirmation**. It needs a third sector or ground images.
- Two filters do not help enough. Requiring e < 0.7 and i < 45 keeps 11 of the 23 links. Smaller errors (4 arcsec, 0.6 arcsec/day) gave 0 of 4,000 fast and 8 of 4,000 slow links. Errors of recovered injections at S/N 7 to 8.5 are 2.2 arcsec and 0.3 arcsec/day (68%, 19 objects), so this may be safe, but the loss of real pairs was not measured.
- Limits: one pair of fields, two years apart; pairs share tracks, so the errors are larger than counting suggests.

## 10. Movers masked before the star fit
Known movers got zero weight only after the fit, so the principal components had already learned them and spread their light over all bins of the block. Now their pixels are filled by interpolation in time first. Same injections, three strips of S19 1-2, 59 pieces in blocks crossed by movers brighter than V 14 and 312 in others:

| | on the path: S/N ratio | noise | elsewhere: S/N ratio | noise values beyond 4 sigma, elsewhere |
|---|---|---|---|---|
| before | 1 | 1.01 | 1 | 1.5e-3 |
| fill first | 1.060 +- 0.011 | 0.96 | 1.008 | 0.35e-3 |
| radius x 1.7 | 1.098 +- 0.013 | 0.93 | 1.007 | 0.35e-3 |
| x 2.5 | 1.171 +- 0.015 | 0.88 | 1.007 | 0.35e-3 |
| x 4 (chosen) | 1.209 +- 0.015 | 0.86 | 1.007 | 0.35e-3 |

Full blind run on the test 2 cube: 8 injections gained, 4 lost at 7.5; at an equal number of reversed peaks (10) 9 gained, 1 lost. That is about 2 sigma. The slow range was not tested with it.

## 7b and 11. PRF width and rotation
The same 1500 orbits at V 21.0, injected with a wider or narrower PRF. The true-track S/N falls about 1% for each 1% of extra width, because the light is spread over more noisy pixels. So the MAST model matters. Test on real stars: 282 isolated, unsaturated stars in one frame, model fitted with a free width. 242 good fits, median factor 0.991, middle half 0.966 to 1.006; 0.96 to 0.97 near the left middle and top. The error on the completeness is therefore under about 0.04 mag, and on the safe side. One frame of one field was tested, so pointing drift inside a bin is not included. Rotation (two maxima per turn) does not matter at a fixed mean flux.

## 7a. Orbits outside the assumptions
S19 1-2, current version, blind, z >= 7.5 after cuts, tracks at least 70% on the chip. 200 normal orbits; 150 that move west around the Sun; 150 with a radial speed of 0.6 to 1.0 times escape speed (the search assumes zero). All at 6 to 18 px/day.
- Radial speed does no harm: 149 of 149, S/N at equal brightness 3% lower.
- Retrograde: 10 of 149 missed, 5 +- 2 points less than normal. The rule for naming a limit was 10 points, so this passes, but it is worth one sentence.
- Bound objects at 2.5 to 4.4 au never move at 6 to 18 px/day at opposition (0 of 3000 random orbits), so that class was dropped.
- Side result, errors of recovered positions: at S/N 7 to 12 about 2.6 arcsec (68%) and 4.5 to 6 (95%) per axis; speed 0.3 and 0.6 to 0.9 arcsec/day. The linker assumes 6 and 1, which is safe.

## 6. Negative flux
Same cube as test 2, cleaned with the current version. Distinct peaks after cuts:

| | > 6 | > 6.5 | > 7 | > 7.5 |
|---|---|---|---|---|
| reversed, normal flux | 432 | 60 | 13 | 0 |
| reversed, negative flux | 1115 | 294 | 61 | 9 |
| forward, negative flux | 1288 | 388 | 144 | 83 (highest 47) |

The noise is not symmetric. The bright movers in this cube leave troughs along their forward tracks, which explains the last line. Why the negative side is wider on reversed tracks too is not tested; troughs of unmasked asteroids are my guess. Negative flux would therefore overstate the false alarms by about 5 times. Keep the reversed tracks as the only null.

**Current version on the test 2 cube: 170 of 256 found at 7.5** (V 21-21.5: 90/92, 21.5-22: 61/76, 22-22.5: 19/88), reversed 0 over 7.5. The version of 08:45 found 151. The gain comes from your speed-dependent noise unit and 2-day splines.

## 8. Which later field holds the same objects?
**Read this before fixing the order of the second-epoch fields.** `FIELDS.csv` lists the second epoch as "the same CCDs, 26 sectors later". The image headers say otherwise (centre of camera 1 CCD 4):

| Sector n | n+26 | n+27 |
|---|---|---|
| 1: RA 315.3, Dec -29.1 | 292.5, -33.6 | 320.3, -27.7 |
| 5: 59.7, +8.6 | 37.4, +2.5 | 64.9, +9.6 |
| 10: 186.6, -15.6 | 169.0, -7.9 | 192.7, -18.1 |

So the coordinates given for Sectors 27 to 39 in `FIELDS.csv` are about 17 to 23 deg off. The published repeats agree with n+27: TNO-1 in 7 and 34, TNO-3 in 20 and 47, TNO-4 in 1 and 28, Candidate-5 in 2 and 29.

Objects also move. I moved 4 million synthetic bound orbits (a 6 to 70 au, e under 0.5, inclination scale 15 deg; an assumed population) and counted where the objects of each first-epoch CCD are at the middle of every later sector up to 60, cameras 1 and 2. Medians for the 26 southern fields near latitude 12:

| Range | best later CCD | best two CCDs | same CCD, n+26 |
|---|---|---|---|
| 6 to 18 px/day | 0.31 | 0.52 | 0.00 |
| 1 to 6 px/day | 0.70 | 0.90 | 0.00 |

- If all 52 listed later fields are done, they hold 68% (fast) and 83% (slow) of the objects of the 52 southern first-epoch fields. The list is good; the order and the pairing need the change.
- Put the later CCDs straight after their first-epoch partners. Example: 5/1-4 goes with 32/1-4 (0.29) and 32/1-3 (0.26).
- The fields of Sectors 14 to 23 have no second epoch in the list. Their partners are mostly n+27 too (for example 20/1-3 with 47/1-3, 0.36).
- Fast objects of one field are spread over several CCDs, so **a missing second detection says little** unless the predicted CCD was searched.
- Table: `methods/second_epoch.csv` (four best CCDs per field). Code: `methods/second_epoch.py`. Not included: brightness changes and searched area lost to masks.

**Test 10, mask bright moving objects before the star fit** (written 09:45). Pixels within the mask radius of a known bright mover are replaced by values interpolated in time before splines and components are fitted, and still get zero weight afterwards. Keep it if S/N or noise tails improve in the blocks the comet crosses and nothing changes elsewhere (within 1%).

**Test 9, chance links between noise peaks** (written 09:35, idea from the second Fable round). Worker C measured wrong links with other real-looking orbits. The protocol links peaks down to 6.5, and most of those are noise. I draw noise tracks from the search grid of two paired fields, give them the errors measured on injections at S/N 6.5 to 7.5, and run `tools/c/link.py`. The present rule (under 0.1 chance links) can hold at 6.5 only if the chance per pair is under 0.1 / (number of pairs).

**Test 17, forced stack in a third sector** (written 11:10, idea from the third Fable round). Take known objects as if unknown: use only their blind peaks in two sectors, fit one orbit, draw 200 orbits from the fit, and read the best S/N along those paths in a third sector. Null: the same bundle of paths at 2,000 random offsets on the same CCD, and reversed. Keep it if at least 4 of 5 known objects are recovered with 70% or more of the z on their catalogue orbit and within 2 px, and if the null gives z of 4 or more in under 1% of cases.

**Test 29, price of the deeper asteroid mask** (written 14:41). The lead's test in S9 1-3 (masktest_result.txt): masking to V 21.5 instead of 19 cuts the forward peaks over 6.5 from 40 to 15 (reversed 19 to 12). Not tested there: the loss of signal. S19 1-4, about 5,000 asteroids to V 21.5, the densest gate field; 1500 injections of V 21.0, fast range, three strips; masks to V 19, 20.5 and 21.5, each filled before the fit (test 10). Recommend the deepest mask that costs less than 3% in S/N.

**Test 32, segment test weighted by the light each segment holds** (written 15:07, after the lost injections of test 31 in S23 1-2 were looked at). Slow range only: each term of the chi-square is multiplied by min(1, 8 x weight share), and only segments with over 6% of the weight count for "at most one negative". Judged on data not used to design it: a new set of 300 injections in S19 1-2, and the reversed slow lists of S19 1-4, S59 1-1, S59 1-4, S73 1-3, S73 1-4 and S86 1-4. Keep it if at least half of the reachable objects lost to the cuts come back, and the reversed peaks over 7.5 rise by no more than one per five fields.

**Test 36, a lower grid floor for the slow range** (written 15:54). 2003 UP292 has z 6.8 to 7.2 on its known orbit in S19 1-4 and is in no list: grid peaks under 6.0 are never refined, and the grid keeps only 75 to 90% of the S/N. S19 1-2, 400 injections of V 21.2 to 22.3 at 1 to 6 px/day, floor 6.0 against 5.0, forward and reversed. Counted: injections with z of 6.5 to 7.5 on the true track that the list over 6.5 holds; reversed peaks over 6.5 and 7.5; time. Recommend 5.0 if at least 10 points more of them are found, while the reversed peaks over 6.5 rise by less than half and those over 7.5 not at all.

**Test 33, known faint objects through the procedure of test 28** (written 15:16, idea of the fifth Fable round). All known objects with a blind peak of z 7.5 to 12.2 in the gate and follow-up fields whose cleaned cubes are still here: 2007 XV50 (S59, z 12.1; S73, 11.5), 2018 PO175 (S59, 11.1), 2019 BX15 (S59, 8.3; S73, 7.6), Chaos (S73, 10.2), 2018 RW137 (S73, 10.6), Xewioso (S73, 8.5), 2026 XE3 (S19 1-1, 9.9), 2006 UX184 (S19 1-2, fast, 9.9). Chaos and 2018 RW137 were in test 22 with other images. Orbit cloud from the one sector, ZTF within 32 days (14 if the region is over 300 arcsec), at most 4 images per night and filter, clip 4, 168 control regions. Right = p under 0.01 and within 3 arcsec of JPL. Also the S/N and r at the JPL place. **If 80% or more of those with 40 images or more pass, the word "false" in test 28 stands. Under half: every "false" there is withdrawn.**

**Test 31, ceiling of the slow search** (written 15:04). As in test 2: S23 1-2, 300 injections of V 20.5 to 22.3 at 1 to 6 px/day before star subtraction. How many have z over 7.5 on their true track, how many does the blind search return before and after the cuts, and at which step are the others lost? If the search or the cuts lose more than 5% of the reachable ones, the step is examined.

**Test 30, blind search inside a strip** (written 14:59). S59 1-4, rows 1536 to 1792 (one row of tiles), slow range: the blind list of the strip against the lead's list of the full CCD. Known there: 2018 PO175 (z 11.1) and 2019 BX15 (8.3). Keep it if every forward peak over 7 of the full list in those rows is found again within 1 px and 0.7 in z, with no new peak over 7.5.

**Test 28, how many one-sector peaks are real?** (written 14:15, before any of these peaks was looked at in ZTF here). All peaks of the four gate fields with z of 7.5 or more after cuts, no known object, not yet settled: fast S19 1-1 (1593, 499), S19 1-4 (1214, 945) and (160, 410), S23 1-2 (1111, 1512) and (1070, 1473); slow S19 1-1 (594, 1749), (407, 1862), (845, 1228), S23 1-2 (997, 453). Each: orbit cloud from its sector, ZTF within 32 days, `followup.ztf_stack` with clip 4, sources of r 21.5 and 22.0 injected for the depth. p under 0.01: "seen in ZTF", to be tested on another season. Otherwise "not seen", with the share of injected sources found beside it. With nine tests, 0.05 false passes are expected. *Changed 14:38: for the four fast peaks whose region is over 300 arcsec at 32 days the tool gives no answer; they are run once with 14 days.* *Added 14:51: peak 1 (S19 1-1, x 1840, y 1506), 32 days and, if the region is too large, 14 days, same statistic. Worker B's earlier stacks of it used an older image list and no clip.*

**Test 27, download only the rows that matter** (written 13:52). For a second sector the region of a peak is a strip along the rows. Fetch the header and only the needed rows of every frame (two HTTP range requests, at most 8 at a time), then the same binning, background, star subtraction and forced stack. Test on S59 1-4 with rows around 2010 WD81 and peak 4, for which the full-CCD values are known here (z 14.1 and 5.3), and S73 1-3 (z 10.6 for 2010 WD81). Keep it if z agrees within 5% and the time from nothing to z is at least 4 times shorter than the 17 to 20 minutes of the full CCD.

**Test 25, a cut that forgives one bad segment** (written 13:30, because the cuts threw out peak 2 in S59 at z 7.9 for one segment at -4.1). If a peak fails the cuts, take out the one segment that is most negative against the expectation, and apply the same cuts to the other seven, with z also computed without it; kept only if z from the seven is still 7.5 or more. Saved peaks only, no new search: injections (S19 1-2, 256 of test 2 and 500 of test 7) and all reversed lists at hand (S19 1-2, S73 1-3, S73 1-4, S86 1-4, S59 1-1). Keep it if at least 1% more injections are found and the reversed peaks over 7.5 rise by no more than one per five fields.

**Test 24, links in the fast range** (written 13:02, before `linkall` was run on any fast list with two epochs; I had seen the peak list of S59 1-1). `linkall fast 7.0` with e < 0.9 on the fast lists of S19 1-1, 1-2, 1-4, S23 1-2, S59 1-1, S59 1-4 if there, S73 1-3, S73 1-4 and S86 1-4. Pass if 2006 UX184 (z 9.9 in S19, 9.5 in S59) is linked and there is no reversed link. A link of peak 2 (S19 1-2, x 848, y 803) counts only together with a third sector or ground images. Below 7.0 the count of pairs is too large (test 9).

**Test 23, star background fitted with the candidate's own path left out** (written 12:56, idea of Astra through `NOTE-FOR-METHODS.md`). S19 1-4 slow, one block of 160 px around each object: 2003 YO179, 2003 UP292 and 2024 XX49 (missed), 2018 RW137, 2010 WD81, Chaos and peak 4 (found). For the true track and for 400 displaced tracks in the same block, both ways: (S) the present subtraction, (L) for each pixel the same basis is fitted without the bins in which the track is within 2.5 px, then the source is summed against that fit. Same weights, each scaled by the spread of its own displaced tracks. Expected from theory: no gain, because (S) already equals a joint fit of source and background. Keep L if the median z of the seven rises by 10% or more.

**Test 22, does the ZTF stack work from ONE sector?** (written 12:24, before any image list or pixel was loaded here; idea of the fourth Fable round). Peak 4 was found in ZTF with a three-sector orbit, so "ZTF first" for one-sector peaks is not tested. Five objects with blind slow peaks in S19 1-4: 2003 VS2, Chaos, 2010 WD81, 2018 RW137 and peak 4. For each: orbit cloud from the S19 track alone, ZTF difference images within 32 days, `followup.ztf_stack` as it is (A), and the same with single images clipped at S/N 4 instead of 8 (B). 168 control regions. Then random halves (5) and quarters (5) of the images, which stand for an object 0.38 and 0.75 mag fainter. The true orbit (JPL, or the final orbit of peak 4) is used only to score: "right" means the best track lies within 3 arcsec of it (median over the images).
- Keep "ZTF first" for one-sector peaks if peak 4 and 2018 RW137 both give p under 0.01 at the right place. If neither does, drop it: a second TESS sector must come first.
- **Added 12:37, after peak 4 and 2018 RW137 were run, before the other three:** statistic C = A with at most 4 images per night and filter (the deepest), then the best 90. Reason: the 90 deepest images of 2018 RW137 come from a few nights of ZTF repeat exposures; a star residue stays in place there and the controls reach S/N 34. C is judged on Chaos, 2010 WD81 and 2003 VS2, which were not looked at. Keep C if it passes where A fails and is not worse elsewhere.
- Prefer B if the highest control falls by 1 or more and the S/N of the objects by less than 10%.

**Test 21, Wiener-type star subtraction** (written 11:37). Each spline and component mode is subtracted with a factor between 0 and 1 per group of pixels: 1 - 1/(mean squared coefficient in units of its noise), the group being pixels of similar total power in the same block. That is the linear fit with the measured prior variance instead of a free fit. Slow range first (the free fit keeps only 40% of the light there), S23 1-2 and S19 1-2, with 16, 32 and 48 components. Keep it if S/N rises by 5% or more in both fields with no more noise beyond 4 sigma; then a full blind run with reversed counts decides.

**Test 18, asteroid light** (written 11:14). If the unexplained forward peaks over 7.5 have clearly more asteroid light than random tracks (over 1 in z), mask asteroids to V 21 and repeat the blind run. If not, drop.

**Test 13, star subtraction in the slow range** (written 10:35; block size added 10:42). S19 1-2, 1 to 6 px/day, 3 h bins, 1500 injections of V 21.0 before subtraction. Vary knots (now 9 days) and components (now 16), with the noise measured per speed class. Then repeat the best variant on the sparse field S23 1-2. Keep it if the median S/N rises by more than 3 sigma and 5% in some speed class, with no more noise beyond 4 sigma, and confirm with reversed counts.

**Test 12, partners of the northern fields** (written 10:25): geometry only, no threshold.

**Test 6, negative-flux null** (written 09:26). Same cube as test 2, cleaned with your current version, searched forward and reversed, then again with the sign of the flux changed. Useful as a second null if its counts over 6.5 and 7 agree with the reversed counts within Poisson errors. If it gives more, it shows troughs left by star subtraction and is worth looking at; it never replaces the reversed count.

**Test 7, injections the search was not built for** (written 09:26). S19 1-2, V 20.5 to 21.5 (clearly above the limit), 200 normal orbits, 150 moving west around the Sun, 150 with a radial speed of 0.6 to 1.0 of escape speed, 100 at 2.5 to 4.4 au from TESS. A class that is recovered 10 percentage points less often than the normal ones must be named as a limit in the report. PRF width (x 0.85, 1.15, 1.3) and rotation (0.3 and 0.8 mag peak to peak) are measured as S/N on the true track. A loss over 5% must be in the error of the completeness.

## 5. Faster grid search
The sums were limited by memory, not arithmetic. Three changes, no change in what is computed:
- The map is only used above `FLOOR` = 6. The variance sum and the score are now computed only where the numerator can reach the floor with the smallest allowed variance. Below the floor the map stays 0.
- Level 1 copies the region of a segment into one compact block and sums it in bands of 16 rows. Boxes are per velocity cell (Fable adviser).
- Inside `stack()` the tracks are taken in velocity order, so neighbours reuse sums that are still in the cache.
- `Tile.path` is written in nested form: 3.2 s to 1.3 s per tile for the track list, equal to 1e-11 px.

One tile, one sign: 10 to 12 s before, about 4 s now. Checked against `origin/lead` at 71595ea (fast range) and 940a6c3 (slow range). It has not been run on a complete field through `search/field.py`.

Side result: the noise unit of a tile comes from 9000 random tracks. A different draw changes it by 1.6 to 2.0% (1 sigma), which is 0.12 to 0.15 in `z` at the threshold. Peaks between about 7.3 and 7.7 can fall on either side by chance.

## 3. Rounding and grid step
Calculated without noise from the real shift tables, three tiles, 60 random orbits each (S19 1-2, 6 to 18 px/day). The number is the share of the ideal S/N kept by the best grid track; about a tenth of the loss also remains without rounding because the map is sampled at whole pixels.

| Scheme | tracks per tile | mean | lowest 10% |
|---|---|---|---|
| present | 25,657 | 0.752 | 0.705 |
| level 1 at half-pixel phase | 25,657 | 0.780 | 0.727 |
| the same at a third of a pixel | 25,657 | 0.788 | 0.732 |
| positions rounded once | 25,657 | 0.798 | 0.747 |
| no rounding | 25,657 | 0.854 | 0.788 |
| speed step 0.11 px/day | 41,519 | 0.764 | 0.721 |
| 0.11 and half-pixel | 41,519 | 0.791 | 0.749 |
| 0.18 and half-pixel | 15,567 | 0.760 | 0.694 |

The adviser's 92 to 95% for a single rounding was too optimistic. The step to a blind comparison was skipped: test 2 shows that at most 3 of 153 reachable injections are still lost by the grid.

## 4. Star subtraction
325 track pieces of V 21.0 in three strips of 128 rows (S19 1-2). S/N on the true track, with the noise measured per speed class. Ratio to 2-day knots and 32 components:

| Variant | all | 6-8 px/day | 8-10 | 10-14 | 14-18 |
|---|---|---|---|---|---|
| knot 1 d | 0.988 +- 0.006 | 0.928 | 0.989 | 1.018 | 0.971 |
| knot 3 d | 1.014 +- 0.004 | 1.005 | 1.043 | 1.003 | 1.005 |
| knot 5 d | 1.015 +- 0.006 | 0.969 | 1.048 | 0.995 | 0.995 |
| 24 components | 1.021 +- 0.005 | 0.993 | 1.032 | 1.030 | 1.024 |
| 16 components | 1.026 +- 0.005 | 1.041 | 1.058 | 0.992 | 0.987 |
| shrinkage, 1 d | 0.989 +- 0.006 | 0.974 | 1.000 | 0.983 | 0.982 |
| shrinkage, 2 d | 1.004 +- 0.005 | 1.009 | 1.019 | 1.003 | 0.972 |

The errors leave out the error of the noise unit itself, 1 to 2%, so none of the gains is secure. The best is worth 0.03 mag. The S/N now changes little with speed (18.4 at 6 to 8, 20.6 at 14 to 18). My first note, that slow objects lose 0.5 mag, was mostly an artefact of one noise unit for all speeds. Your speed-dependent unit removed it.

## 2. Peaks refined per tile
*This test used the version before your review fixes (one noise unit, 1-day knots). You now refine every peak over 6 with a limit of 250. That is at least as good; keep it.*

Sector 19 camera 1 CCD 2, 579 bins. 256 injections with V 21 to 22.5 plus 32 of V 18.5 (one in every second tile), all before star subtraction. Bright tiles and others are counted separately. Cuts as in `search/cuts.py`. One search with 200 peaks, then cut by grid rank.

| Peaks refined | all | V 21-21.5 | 21.5-22 | 22-22.5 | tiles with a bright mover | other tiles | distinct reversed peaks > 6.5 / > 7 / > 7.5 |
|---|---|---|---|---|---|---|---|
| 12 | 120/256 | 81/92 | 33/76 | 6/88 | 50/111 | 70/145 | 43 / 4 / 0 |
| 24 | 135 | 86 | 41 | 8 | 59 | 76 | 51 / 4 / 0 |
| 50 | 146 | 89 | 47 | 10 | 63 | 83 | 68 / 5 / 0 |
| 100 | 151 | 90 | 51 | 10 | 67 | 84 | 71 / 5 / 0 |
| 200 | 151 | 90 | 51 | 10 | 67 | 84 | 76 / 5 / 0 |

At an equal number of reversed peaks (10 per field, threshold 6.84 to 6.89) the recoveries are 125, 140, 151, 157, 159.

**The grid stage is then at its ceiling.** 153 of the 256 injections have S/N 7.5 or more on their true track; the blind search returns 150 of them with 200 peaks. So a better grid or rounding can add at most a few percent at this threshold (95% range of 150/153: 94 to 99.6%). It can mainly save time. This holds for the fast range and the version of 08:45; the slow range had no such test then; tests 31, 36 and 38 are it.

**Where the depth goes:** S/N at V 21.5 on the true track is 8.7 at 6 to 8 px/day, 10.1 at 8 to 10, 12.5 at 12 to 14 and 13.6 at 16 to 18. Slow objects lose about 0.5 mag against fast ones. Star subtraction is the likely cause (test 4).

## 1. Isolated Tracklet File
File of 24 December 2026, 08:27: 8.9 million observations; 1,262,522 tracklets since late 2017. A field is a circle with the area of the CCD. Slow means 5.0 to 16.5 arcsec/h with the rate known to 1.5 arcsec/h, at least 3 positions. "Loose" allows 2 positions and a poor rate. "Bright" means reported magnitude under 21.8, or none.

Mean number per field, Sectors 1 to 26:

| Window | all 416 fields, strict | strict and bright | loose and bright | camera 1, loose and bright |
|---|---|---|---|---|
| sector dates only | 0.05 | 0.02 | 0.08 | 0.26 |
| 15 days more on each side | 0.46 | 0.19 | 0.39 | 1.37 |
| 30 days more | 2.64 | 0.50 | 0.91 | 3.35 |

- In the weeks of the sector, 3% of fields hold one strict slow tracklet or more (15% within 15 deg of the ecliptic). The rule was to drop the idea below one per field and month.
- A field-wide match would therefore almost never confirm anything, and gives no reason to lower the threshold from 7.5 to 6.3.
- With wider windows many of the tracklets are main-belt asteroids near their stationary points (not separated here), and the track must be extrapolated.
- Not tested: the chance-match rate and the test on a known Centaur, because the first rule already failed. A look-up for a single good candidate may still be worth it.
- Code: `methods/itf.py`, `methods/itf_stats.py`, `methods/itf_loose.py`; table per field in `methods/itf_fields.csv`.
