# Outside review of `LINKS-H.md` (two pairs of worker H)

Written 24 December 2026, 18:46 UTC, by an AI session (Claude) that did not make the work. No astronomer has checked this. Nothing was sent to anyone. One core, under 1 GB of memory.

## Verdicts

| | Verdict | Main reason |
|---|---|---|
| Pair 2: S13 1-2 (73, 1988), S27 1-1 (120, 2026), S67 1-4 (529, 1565) | **Linked candidate. I could not break it.** TESS only, no ground image. | My own orbit code gives one orbit for all three (chi-square 2.0 for 6). Each peak lies where the other two say. The box was pushed 6 s before the load began. No match in MPC, JPL, SkyDex tables or the MPC isolated tracklets. |
| Pair 1: S10 1-1 (630, 773), S37 1-1 (1216, 995) | **Possible link, not more.** | One orbit fits (my probability 0.13, H's 0.26). But 0.2 to 0.4 chance links are expected for H's whole attempt, not "0.1 or fewer". No third sector. |

"No match" means: not in the lists named below, on 24 December 2026.

## 1. Orbit with my own code

Code: `myfit.py` in my scratch folder (not in the repository; about 60 lines). It does not use `tools/c/link.py`. Model: two-body motion around the center of mass of the solar system (Sun plus planets as one mass), light time, TESS position from the table in `tools/c/ephem.py`. Input: for each peak the sky line that session P's `lite.py` makes from the peak (place at mid-sector, sky rate, errors 4 arcsec and 0.5 arcsec/day). So the fit is mine; the conversion from pixels to sky is not. Elements below are barycentric, so they differ a little from H's heliocentric ones.

| Fit | chi-square / dof | prob. | r (au) | a | e | i | node | q |
|---|---|---|---|---|---|---|---|---|
| S13 + S27 | 0.67 / 2 | 0.71 | 35.84 | 47.5 | 0.35 | 24.37 | 328.13 | 30.8 |
| S13 + S67 | 1.42 / 2 | 0.49 | 35.88 | 43.2 | 0.20 | 24.43 | 327.97 | 34.8 |
| S27 + S67 | 0.85 / 2 | 0.65 | 36.15 | 43.1 | 0.17 | 24.45 | 327.91 | 36.0 |
| all three | 2.01 / 6 | 0.92 | 35.97 | 43.2 | 0.18 | 24.44 | 327.95 | 35.3 |
| S10 + S37 (pair 1) | 4.05 / 2 | 0.13 | 21.48 | 54.1 | 0.63 | 24.66 | 268.92 | 19.8 |

These agree with H's numbers (three sectors: 43.5, 0.19, 24.41, 35.3; pair 1: 53.8, 0.63, 24.65, 19.8). Pair 1's fit probability is 0.13 in my fit against 0.26 in H's. Both are acceptable.

**Each peak predicted from the other two** (observed minus predicted, at mid-sector; 95% range from 200 orbits drawn from the fit):

| Predicted | From | Miss | 95% range of the prediction | Sky rate predicted / seen (arcsec/day, east, north) |
|---|---|---|---|---|
| S67 | S13 + S27 | 412 arcsec east, 232 north = 19.6 and 11.0 px | about +-1300 by +-700 arcsec (+-63 by +-34 px) | -79.6, -6.2 / -81.1, -5.7 |
| S27 | S13 + S67 | 10 and 8 arcsec = 0.5 and 0.4 px | +-92 by +-45 arcsec (+-4.4 by +-2.1 px) | -80.0, +2.2 / -79.7, +2.0 |
| S13 | S27 + S67 | 30 and 12 arcsec = 1.4 and 0.6 px | about +-160 by +-80 arcsec | -81.0, -4.0 / -81.6, -3.6 |

**Direction.** S13 + S27 alone predict motion to the west in S67 (-79.6 arcsec/day in RA). The S67 peak moves west (-81.1). In all three sectors the motion on the sky is west, as it must be near opposition. In pixels this is smaller x on CCDs 1-1 and 1-2 (S13: x from 127 to 19) and larger x on CCD 1-4 (S67: x from 476 to 582). The known object 2025 NE203 on the same S67 CCD also moves to larger x (+4.97 px/day) in the forward list. All 21 forward peaks of that list have positive vx.

**Is excusing the clause legitimate?** Yes, with one condition on wording. The clause "moving to smaller x" was a wrong translation of the orbit into pixels, not a prediction of the orbit. The orbit itself, without S67, gives the direction that was found. No forward peak on that CCD could have passed the clause as written, so the clause did not help the peak either. But the file should keep saying that the rule as written was not passed in one clause, and the result should be called "passed on five of six clauses; the sixth was written with the wrong sign". H's file does say this. OBJECTS.md on `lead` says it too.

## 2. Was the box pushed before loading?

Yes, by 6 seconds. This is tight but it holds.
- Commit 0083425c: 18:03:12 UTC. It holds the box (x 478 to 601, y 1548 to 1590), the widened box and the rule. The rule sentence in today's file is unchanged from that commit (checked with `diff`).
- Push: the reflog of `origin/survey-h` has the push of 0083425c at 18:03:13 UTC (1798135393).
- `/home/user/logs/s0067_1_4.log` was created at 18:03:19.9 UTC and last written at 18:26:10. Its timers (load 1071 s, known objects 81, clean 81, search 38, depth 78) add up to that span. The field data folder and result JSON were created at 18:26:10.
- No other branch has a file for S67 1-4 before commit 8fd2e9b1 (18:28).
- The box itself was computed at 17:57 UTC (`thirdA.log`, `thirdB.log`), not 18:03 as the table header says. This is earlier, so it does no harm.
- Not checkable: whether anyone looked at S67 1-4 images by another route before 18:03. I found no trace of it.

## 3. Is the chance estimate fair?

**Pair 2, third sector.** H: 9 good forward peaks on the CCD, widened box 183 by 102 px, so 0.040 peaks expected in the box; 18 of 400 random places there also give one orbit; together about 0.002. I get the same from the same counts (0.040 times 0.045 = 0.0018). This ignores the speed test, which makes it smaller. One field was loaded for this test, so there is no factor for several tries. The estimate was made after the look, as H says. Peaks are not spread evenly over a CCD, so take it as an order of size.

A second number, not in H's file: S13 + S67 alone put S27 within +-4.4 by +-2.1 px. The S27 list has 6 good forward peaks. The chance that one of them lies in that area is about 6 times 37 / 4.2 million = 5e-5.

**The first step (pairs from H's 12 peaks against 299 lists).** Here H's summary is too kind. H's own trial gives 0.017 chance links per peak (1 of 60 rounds) for each peak of pair 1, and session P's count gives 0.03. Twelve peaks were tried (plus one by a slip). That is 0.2 to 0.4 chance links for the whole attempt if the other peaks behave alike. "No chance link in 4 rounds for all of them" only limits the number to under 0.75 (95%). So "of the order of 0.1 or fewer" is not supported. For pair 2 the first step matters little now, because the third sector is a separate test.

The 12 peaks were picked after their pictures were seen. That is a choice of inputs, not of results, and I do not count it against the links.

Not re-run by me: `chance_all.py`, `link_mine.py` and the free search of the S67 peak against 315 lists. I read the code and the logs only (`/home/user/logs/chance_all.log`, `link.log`). The numbers in the file match the logs.

## 4. Is it a known or reported object?

Checked by me, with the orbit (pair 2: i 24.44, node 327.95; pair 1: i 24.66, node 268.92):

| List | What I did | Pair 2 | Pair 1 |
|---|---|---|---|
| MPC `MPCORB.DAT` of 23 Dec 2026 (local copy, 1.6 million orbits) | all orbits with a over 30 au in the same plane (tilt within 0.5 deg, node within 2 deg; for pair 1 within 1.5 deg) | none | 2026 FH34 only |
| JPL SBDB, query of 18:35 UTC | a over 25 au (pair 1: 15 au), tilt within 0.5 deg, node within 1.5 deg | 0 objects | 2026 FH34 only |
| JPL `sb_ident`, 0.25 deg half-width, at the three mid-sector places and dates | every listed object | 10, 7 and 7 objects, all main-belt asteroids; nearest 304, 93 and 337 arcsec. The one at 93 arcsec in S27, 2015 PT139, has a = 3.03 au and crosses in hours | not done |
| MPC isolated tracklet file, downloaded 18:36 UTC (8.9 million lines; file dated 24 Dec 18:27) | geocentric path of the three-sector orbit from June 2018 to December 2026; tracklets within 30 arcsec or 1.5 times the 95% radius (18 to 78 arcsec) | **none.** Nearest: 434 arcsec (19 June 2026, F51, moving 160 arcsec/day, so a nearer body) | none within 600 arcsec in 2018 to 2022. After 2022 the two-sector orbit is uncertain by 0.6 to 1.9 deg, so the test says nothing there (171 lines inside) |
| SkyDex (GitHub clone, last commit 18:28 UTC), which holds the GCT list | 93 CSV tables with tilt and node, 5,510 rows: orbit pole within 1 deg | none | none |
| Han et al. 2026, tables in `LITERATURE.md` | by tilt, distance and CCD | none. But see below | none |
| `results/OBJECTS.md` on `lead` (18:33 UTC) | search for the same peaks, sectors and elements | it is A31 there, taken from H's file. No other row has this plane or these peaks. C79 and C80 are other peaks of the S67 list | it is A32 there |

**2026 FH34 and pair 1.** Its plane is 0.27 deg from pair 1. JPL has a 16-day arc for it (30 March to 15 April 2026, condition code 9), so its a, e and distance are poorly known. But its observed place in March 2026 was RA 173.6, Dec -24.7. Pair 1 was at RA 177.7 in 2019 and 187.7 in 2021, moving east, and my orbit puts it near RA 219 in 2026. So it is another object. H's reason ("38 au") rests on the poor orbit; the place in 2026 is the firmer reason.

**A point H did not write.** Han et al. list Candidate-1 and Candidate-7 on S94 1-3 and S105 1-3. These are the same CCDs where pair 2 should be at about the same brightness. Their list has no object with tilt 24.4 deg there. So either that search missed it, or it is not there. `LITERATURE.md` records one other miss by that search. This is a reason to load S94 1-3 or S105 1-3, with the box written first.

Not checked: SkyDex and GCT entries that give only positions or text and no orbit table; tracklets before June 2018 (my Earth table starts there); embargoed lists; the eight Han candidates beyond tilt, distance and CCD, since the paper prints no positions; SkyBoT.

## 5. Brightness and the S27 peak

- By the S/N-based estimate that H used, V is 21.30, 21.93, 21.22. S27 is 0.63 mag fainter than S13 and 0.70 mag fainter than S67, a factor 1.8 to 1.9. This fails the flux clause of `PROTOCOL.md` (factor 1.6) for the pairs that hold S27. H says so for S13 and S27.
- By the flux measured in the pictures (`vet.flux` 0.424, 0.312, 0.388) the difference is 0.33 and 0.24 mag, a factor 1.36 and 1.24. This passes. So the size of the brightness problem depends on the estimator. The S/N-based one is hurt by a crowded field. H's file gives only the larger number.
- The S27 picture shows a point-like core with a dark spot beside it. All eight parts are positive; the last two are weak (1.5 and 1.0). The running S/N grows through the sector.
- **Could the S27 peak be star residue while S13 and S67 link by themselves?** S13 and S67 do link by themselves (chi-square 1.4 for 2, a 43.2, e 0.20). But that orbit puts the object in S27 within 0.5 px of the S27 peak, with the right speed and direction. A residue peak at that place by chance has odds of about 5e-5. So I do not think it is residue. If one still drops S27, what is left is a two-sector possible link, and S67 was then found from a box that used S27. That would not be a clean test any more.
- S13 and S67 alone agree in brightness (21.30 and 21.22).

## Errors and weak statements found in `LINKS-H.md`

1. The direction clause of the S67 rule had the wrong sign (H reports this). Excusable, see section 1.
2. "Of the order of 0.1 chance links or fewer are expected for my whole attempt" is too low. H's own numbers give 0.2 to 0.4 for 12 peaks; the 4-round test only gives under 0.75.
3. The table header says the boxes were computed at 18:03 UTC. The logs say 17:57. Harmless.
4. Only the larger brightness difference (0.59 mag) is given. The picture flux gives 0.33 mag. Both should be in the file. S27 against S67 (0.70 mag by the same estimate) is not given.
5. "Eight of eight segments positive" for S67: true, but two of the eight carry almost no data (weights 0.6 and 0.3 against 14 to 32). In effect six of six.
6. 2026 FH34 is ruled out for pair 1 with its distance of 38 au, which comes from a 16-day arc. The conclusion is right; the reason should be its observed place in 2026.
7. Han et al. Candidates 1 and 7 on S94 1-3 and S105 1-3 are not named as a test of pair 2.
8. Pair 1: OBJECTS.md (A32) now cites a DECam pair from session E with a chance of 0.2 and a failed follow-up test. `LINKS-H.md` does not have this. I did not review that DECam work. On the TESS evidence alone, pair 1 is a possible link.

No error was found in the orbit numbers, the box, the times of commit and push, or the peak values, which I compared with the logs and JSON files.

## What I ran

- `myfit.py`: own fit of pairs and triple (30 s). `eph.py`: geocentric path and 95% radius from 60 drawn orbits. `itfm.py`: match with the MPC tracklet file. `sky.py`: pole search in SkyDex tables. All in my scratch folder, not committed.
- Session P's `third.track` and `lite.Lite.track` only to turn peaks into sky lines.
- Requests: one download from minorplanetcenter.net, one clone from github.com, ten queries to ssd-api.jpl.nasa.gov and ssd.jpl.nasa.gov (one of them refused for a format error), one at a time, generic client name, no personal details.
- Read: `git show 0083425c`, reflog of `origin/survey-h`, `/home/user/logs/s0067_1_4.log`, `thirdB.log`, `chance_all.log`, `link.log`, the three result JSONs, the S27 picture.

## What I could not check

- The pixel-to-sky step (WCS, time stamps, the distance-dependent path shape) is shared with H and P. An error there would be common to all fits. The known object 2025 NE203 in the S67 list (within 1 px) argues against a large one.
- Planet pulls are left out of my fit. For 36 au over four years the effect is well under 1 arcsec; for pair 1 under 1 arcsec too.
- The chance trials were not repeated.
- No ground image was looked at. No further TESS sector was loaded.
- `CORRECTIONS.md` on `checker` (local copy of the branch, not fetched again): a search for these peaks, A31, A32 and `LINKS-H` gave no line. I did not read the rest.
