# SURVEY, worker M

Written 19:02 UTC, 24 December 2026, by an AI session. No astronomer has checked it. I sent nothing to anyone.

**Short answer.** 14 CCD-sectors searched with the lead's frozen pipeline, 1998 square degrees counted once per sector. 42 forward peaks reach z 7.5 without an object in the pipeline's own list. Of these, 12 belong to known or already published objects, 13 have a plain cause (star residue, asteroid trail, streak) or sit at the threshold with uneven signal, and 17 stay open. Each open one is a peak in one sector, not a discovery, unless the text says that a second sector fits. "Unmatched" means: not in the lists named here. It does not mean that nobody has found it.

**What came out, with its status.**
- **One linked candidate confirmed from the ground: A24** (S1 1-1, S28 1-2, S69 1-4; a Centaur orbit, 18.4 au from the Sun in 2018).
- **One linked candidate with a real comet-like source on its orbit: A20** (S1 1-2 and worker B's S29 1-1; 12.2 au in 2018). The rules written before the look were not passed.
- **One linked candidate in four TESS sectors, two of them predicted, that DECam does not show (this counts strongly against a star-like object; a spread-out one is not excluded): A18** (S28 1-1, S68 1-2, S96 1-1, S106 1-2; 24.2 au in 2020, near-parabolic).
- **One linked candidate in two sectors, found late and little checked: pair G** (S95 1-2 with S106 1-2; 7.8 au in 2025). It has no A number. Pair H, same fields, 9.8 au, is a weak link.
- One sector each of three linked candidates of others: A16 (S36 1-2, session P), A17 (S34 1-3, session P) and A31 (S13 1-2, worker H). The A numbers are those of the lead's list (`results/OBJECTS.md` on `lead`).
- Objects of other teams seen again: TNO-4 (four sectors), TNO-9, TNO-11 and probably Candidate-1 of Han et al. 2026, comet 167P/CINEOS, and the catalogued objects in the last table.
- Nothing here is called new. Lists were searched on 24 December 2026 and no match was found; that is all it means.

**What was searched.** Speeds of 1 to 18 px/day (about 21 to 380 arcsec per day), forward orbits only. Backward orbits serve as the control and are not searched for objects.

**How many false peaks to expect.** In the slow range the reversed count is the measure. In the fast range it is too kind: session S found about 1.2 false forward peaks of z 7.5 and more per field in shuffled images, against 0.5 reversed ones (`ALERT-FABLE.md`, 15:27 UTC). So most fast peaks below z 9 in one sector may be false, and their surplus over reversed ones is no sign of real objects.

## Peaks that fit one orbit in two or more sectors
Except where the table says otherwise, the box was pushed before the search of the second sector ended. Grades are session P's where it has given one. "See below" points to the section on ground images.

| Peaks | Joint orbit | State |
|---|---|---|
| S1 1-2 slow (81, 1340) z 16.0, S28 1-1 slow (1947, 1299) z 12.4, S68 1-2 slow (665, 1479) z 14.9 and S95 1-2 slow (1749, 1374) z 13.4 | r 42.28 +- 0.08 au (2018), a 41.71 +- 0.31, e 0.014 +- 0.005, i 22.69; chi-square 3.9 for 11, probability 0.97 | **Already published: TESS TNO-4 (Han et al. 2026)**, a 41.47, e 0.018, i 22.71. The last three were found in boxes written before. It serves as the known answer for this way of linking |
| **S9 1-3 fast (1667, 1818) z 8.4 (found by another worker), S36 1-2 fast (887, 735) z 9.5 and S64 2-4 fast (1791, 829) z 13.9 (session P)** | r 15.8 au (2019), a 20.7, e 0.35, i 45.9, q 13.5; chi-square 0.95 for 7, probability 0.996 | **Linked candidate in three sectors, session P's N3.** P's box held; P states that the speed in its own rule was wrong and why (`STATUS-P.md` on `linker`, 17:12 UTC). Not confirmed from the ground |
| **S1 1-2 fast (90, 635) z 33.1 and S29 1-1 fast (875, -1) z 30.2 (worker B's field; B found the link)** | r 12.20 +- 0.02 au (2018), a 25.0 +- 0.3, e 0.52, i 27.8, q 12.0; chi-square 0.4, probability 0.94 | **Linked candidate** (session P's N6). The link was found after a look, and worker B's own box in S1 was missed. B's test in S97 was neither pass nor fail. A comet-like source moves along the orbit in DECam images of 2017, see below |
| **S28 1-1 slow (526, 1089) z 18.1, S68 1-2 slow (630, 923) z 20.2, S96 1-1 slow (651, 733) z 11.1 and S106 1-2 slow (693, 761) z 14.9** | From the center of mass, August 2020, fit without the bound limit: r 24.20 +- 0.02 au, moving outward, q 22.85 +- 0.03, 1/a 0.00027 +- 0.00018 per au (near-parabolic; unbound not excluded), i 27.08, node 76.30; chi-square 17.1 for 10, probability 0.07. With the bound limit: 21.7 for 11, probability 0.03 | S96 and S106 each found the peak in a box written before; about 0.001 chance peaks expected in each. **Linked candidate in four sectors, not seen from the ground.** DECam counts strongly against a star-like object; a spread-out one is not excluded, see below |
| **S1 1-1 fast (1338, 471) z 9.0, S28 1-2 fast (127, 1046) z 8.1 and S69 1-4 fast (1066, 1675) z 8.8** | r 18.43 +- 0.03 au (2018), a 22.3 +- 0.2, e 0.33, i 30.1, q 14.9; chi-square 4.3 for 7, probability 0.74 | **Linked candidate in three sectors.** S69 found the peak in the box written before; 0.004 chance peaks expected there. Session P gives the same grade (N5). **Confirmed from the ground** on 11 DECam nights, see below |
| S1 1-2 slow (1612, 1786) z 7.8 and S28 1-2 slow (2039, 1543) z 7.5 | r 24.8 au, a 41 +- 2, e 0.41, i 21.7, node 87.0; chi-square 3.7, probability 0.30 | **Already published: TESS TNO-11 (Han et al. 2026)** = GCT0331 of SkyDex, a 39.01, e 0.364, i 21.64, node 86.9. The paper lists S69, S96 and S107, not S1 and S28 |
| **Pair G: S95 1-2 fast (145, 1177) z 11.9 and S106 1-2 fast (906, 146) z 8.7** | r 7.82 +- 0.02 au (2025), a 10.72 +- 0.09, e 0.280, i 27.48, q 7.71; chi-square 0.5 for 3, probability 0.92 | **Linked candidate in two sectors.** Found in a box written before; about 0.002 chance links expected at this strength. Crossing asteroids add nothing in S106. No known object. Not checked from the ground. `results/followup/m_pairGH.md` |
| **Pair H: S95 1-2 fast (1518, 1557) z 9.9 and S106 1-2 fast (1963, 364) z 7.4** | r 9.81 +- 0.04 au (2025), a 16.7 +- 0.3, e 0.42, i 21.62, q 9.79; chi-square 0.0 for 3 | **Weak link.** Box written before and met, but crossing asteroids may give 1.3 of the 7.4 in S106, and the rest would fail the rule's 6.5. No known object. Decider: S107 1-4, x 1269, y 493, 12.2 px/day, not searched. `results/followup/m_pairGH.md` |
| S1 1-2 slow (682, 604) z 10.1 and S28 1-2 slow (756, 1702) z 7.2 | r 24.8 au, a not measured, e near 1, i 56; chi-square 1.6, probability 0.66 | Weak: the second peak is below 7.5 and its speed is a little outside the box. Decider: S92 4-2 |

## Ground images
Each search was done by a helper of this session (also an AI). Images: public Dark Energy Camera (DECam) exposures through the Legacy Surveys viewer. The complete list of exposures (`astroarchive.noirlab.edu`) could not be reached. Orbits are measured from the Sun unless it says otherwise.

- **Pair A (A24, N5): confirmed from the ground.** The rule was pushed at 17:15 UTC, before any pixel. 14 images on 11 nights from July 2014 to July 2023 pass; each night after the first was predicted before it was opened. With the TESS tracks: a 22.210 +- 0.002 au, e 0.3310, i 30.130, node 7.910, q 14.859 au (August 2018); r 22.3 to 23.0. I fitted the 14 places again with other code and without TESS: the same orbit, scatter 0.05 arcsec. A second helper with other code, who did not know the object, then picked the true path blind out of 16 (22.5 against 4.7 for the best decoy, limit 5.6). Its places agree with the first ones within 0.06 arcsec in all 14 images (`results/followup/m_pairA_blind/`). Both helpers used the same 14 images. Four more images hold a source at the place and fail the rule (a flag, two widths, a faint fixed source); one control asteroid of four was 3.8 arcsec off. No match on 24 December 2026 in JPL's service and database, the MPC's isolated tracklets, 3,117 reported orbits, the tables of Zenodo 25157200 or Han et al. 2026. That does not show that nobody has it. `results/followup/m_pairA.md`.
- **S1 1-2 (90, 635) (A20, N6): linked candidate, comet-like, not confirmed as the TESS source.** Every rule written before the first look failed or could not be tested: no point source of the TESS brightness is there. After the look, a faint core (r 22.7 to 23.0) with light to one side was found moving along the orbit on ten images of seven nights, September and October 2017. A second helper with other code then picked the true path blind out of 25 (16.7 against 3.9 for the best decoy, limit 5.6). So the moving source is real. Its link with the TESS peaks rests on the orbit alone, and the Sector 29 track had to be shifted by 35 arcsec (it runs along the chip edge). Orbit from the center of mass: a 25.02, e 0.519, i 27.82, q 12.03 au; formal errors are too small. No comet or asteroid of JPL or the MPC matches. `results/followup/m_s1bright.md`.
- **Pair E (A18, session P's N8):** **not seen from the ground. The images count strongly against a star-like object as bright as in TESS on this orbit; they do not prove that it is absent.** 11 images on 8 nights from 2017 to 2021 were looked at (one night too shallow to count) and none passed. The two main looks used wide regions that allow 13 arcsec of error in the TESS sky map in each sector, with the rule pushed before: 19 November 2021 (z) is empty and excludes a star-like object down to V 22.5; 4 June 2017 (r) has no pass and excludes it to about V 22.3. TESS gives about V 21.7 and 21.3 for those dates. The chance to miss such an object in both is about 2 to 3%, by the shares of planted stars found and the orbits allowed by all four sectors. **A spread-out source of 10 arcsec is not excluded on either night,** and the orbit is near-parabolic, as for a comet. TESS pixels are 21 arcsec wide and cannot tell the two apart. **After these looks S106 1-2 showed the peak too** (18:43 UTC): predicted x 694, y 760, 4.2 px/day, V 22.0 to 22.1; found 693.0, 760.7, 4.16 px/day, V 22.05, z 14.9, the only forward slow peak above 7.5 there (none reversed). So TESS says real and DECam says no star-like source. A comet with a wide coma would fit both; that is an idea, not a result. The four-sector orbit fits less well than the one of three (probability 0.03 to 0.07), and the DECam places were predicted without S106; 97.7% or more of the four-sector orbits lie inside both wide regions, so nothing had to be searched again. No match on 24 December 2026 in JPL's service at all four places, the MPC file, 3,117 reported orbits or Han et al. 2026. The best next test: two exposures of 23 August 2024 that could not be reached. `results/followup/m_pairE.md`.

## Fields done

14 CCD-sectors, 143 square degrees each, 1998 in all (sky seen twice counts twice). Counts are forward:reversed after cuts. "50% limit" is the V magnitude at which half of the planted objects are found, for three speed groups (6 to 10, 10 to 14, 14 to 18 px/day; slow: 1 to 2.7, 2.7 to 4.3, 4.3 to 6). It is the full blind test of Sector 22 camera 1 CCD 4 scaled with the depth measured in each field, not a full test in each field. "Known" counts catalogued objects brighter than V 22 and farther than 4.5 au from the Sun that are on the CCD for more than 18 days: found at z of 7.5 or more, of all. Objects seen on one opposition only are left out unless found, because their computed places are not good enough.

| Field | Part | Range | Ecl. lat. | 6.5 | 7 | 7.5 | 8 | 50% limit, V | Known | Noisy |
|---|---|---|---|---|---|---|---|---|---|---|
| s0005_1_2 | B | fast | -24.1 | 78:31 | 10:3 | 2:0 | 2:0 | 22.2 / 22.3 / 22.4 | 2 of 3 | no |
| s0005_1_2 | B | slow | -24.1 | 11:8 | 9:2 | 5:0 | 5:0 | 21.8 / 22.1 / 22.2 | 3 of 3 | no |
| s0027_1_4 | B | fast | -11.66 | 36:23 | 10:4 | 5:1 | 3:0 | 21.7 / 21.8 / 21.9 | 1 of 2 | no |
| s0027_1_4 | B | slow | -11.66 | 6:1 | 4:1 | 3:0 | 3:0 | 21.2 / 21.5 / 21.7 | 0 of 1 | no |
| s0028_1_4 | C | fast | -11.66 | 29:6 | 4:0 | 1:0 | 1:0 | 21.9 / 22.0 / 22.0 | 0 of 0 | no |
| s0028_1_4 | C | slow | -11.66 | 5:0 | 4:0 | 1:0 | 1:0 | 21.4 / 21.9 / 21.9 | 1 of 2 | no |
| s0017_1_2 | B | fast | 24.1 | 58:36 | 7:4 | 2:1 | 1:0 | 22.0 / 22.1 / 22.1 | 1 of 1 | no |
| s0017_1_2 | B | slow | 24.1 | 3:6 | 1:0 | 1:0 | 1:0 | 21.4 / 21.9 / 21.9 | 1 of 1 | no |
| s0008_1_1 | B | fast | -24.13 | 42:43 | 4:1 | 1:0 | 1:0 | 22.1 / 22.2 / 22.3 | 0 of 0 | no |
| s0008_1_1 | B | slow | -24.13 | 9:8 | 1:2 | 1:0 | 1:0 | 21.6 / 22.0 / 22.0 | 1 of 1 | no |
| s0034_1_3 | C | fast | -11.64 | 32:20 | 10:4 | 5:1 | 4:0 | 22.2 / 22.2 / 22.3 | 0 of 0 | no |
| s0034_1_3 | C | slow | -11.64 | 11:0 | 7:0 | 6:0 | 4:0 | 21.7 / 21.9 / 22.0 | 2 of 2 | no |
| s0036_1_2 | B | fast | -24.1 | 43:37 | 4:2 | 1:0 | 1:0 | 22.3 / 22.4 / 22.4 | 0 of 0 | no |
| s0036_1_2 | B | slow | -24.1 | 8:4 | 3:0 | 2:0 | 2:0 | 21.8 / 22.2 / 22.2 | 0 of 0 | no |
| s0001_1_1 | B | fast | -24.13 | 95:72 | 17:8 | 7:0 | 5:0 | 22.3 / 22.3 / 22.4 | 1 of 1 | no |
| s0001_1_1 | B | slow | -24.13 | 5:9 | 0:2 | 0:0 | 0:0 | 21.7 / 22.1 / 22.2 | 0 of 0 | no |
| s0018_1_2 | B | fast | 24.09 | 72:33 | 9:3 | 4:0 | 4:0 | 22.1 / 22.1 / 22.2 | 2 of 2 | no |
| s0018_1_2 | B | slow | 24.09 | 5:4 | 1:1 | 0:0 | 0:0 | 21.5 / 21.9 / 21.9 | 0 of 0 | no |
| s0009_1_2 | B | fast | -24.1 | 66:45 | 9:5 | 2:0 | 0:0 | 22.3 / 22.3 / 22.4 | 0 of 0 | no |
| s0009_1_2 | B | slow | -24.1 | 9:4 | 3:1 | 2:0 | 1:0 | 21.8 / 22.1 / 22.2 | 1 of 1 | no |
| s0013_1_2 | B | fast | -24.1 | 34:25 | 6:6 | 2:0 | 1:0 | 22.0 / 22.0 / 22.1 | 1 of 2 | no |
| s0013_1_2 | B | slow | -24.1 | 3:3 | 2:1 | 2:0 | 1:0 | 21.2 / 21.7 / 21.7 | 0 of 0 | no |
| s0001_1_2 | B | fast | -24.1 | 80:70 | 11:8 | 3:2 | 2:0 | 22.0 / 22.1 / 22.2 | 0 of 0 | no |
| s0001_1_2 | B | slow | -24.1 | 12:6 | 4:0 | 4:0 | 2:0 | 21.4 / 21.8 / 21.8 | 0 of 0 | no |
| s0028_1_1 | B | fast | -24.13 | 67:45 | 9:5 | 3:1 | 1:0 | 22.1 / 22.2 / 22.3 | 0 of 0 | no |
| s0028_1_1 | B | slow | -24.13 | 6:4 | 4:0 | 3:0 | 2:0 | 21.5 / 22.0 / 22.0 | 0 of 0 | no |
| s0028_1_2 | C | fast | -24.1 | 72:50 | 8:3 | 3:0 | 3:0 | 22.1 / 22.2 / 22.3 | 0 of 0 | no |
| s0028_1_2 | C | slow | -24.1 | 7:3 | 3:2 | 1:0 | 0:0 | 21.5 / 22.0 / 22.1 | 0 of 0 | no |

**6 to 18 px/day, 14 fields:** 804:536 at 6.5, 118:56 at 7, 41:6 at 7.5, 29:0 at 8, 20:0 at 9. Median 50% limits 22.11 / 22.19 / 22.29. Known objects found 8 of 11.

**1 to 6 px/day, 14 fields:** 100:60 at 6.5, 46:12 at 7, 31:0 at 7.5, 23:0 at 8, 20:0 at 9. Median 50% limits 21.52 / 21.95 / 21.98. Known objects found 9 of 11.

## Second-epoch fields (not in the counts above)

Run only to test a box that was pushed before loading. Code: commit `e71511d`, which differs from `0af6b87` in the loader and in the known-object list for sectors after 55; cleaning, search and cuts are the same files. The result against the box is in the table of pairs.

| Field | Range | 6.5 | 7 | 7.5 | 8 | Forward peaks of z 7.5 and more |
|---|---|---|---|---|---|---|
| s0068_1_2 | fast | 77:43 | 13:1 | 2:0 | 2:0 | (415.7, 1116.0) z 9.4, 16.2 px/day, asteroid streaks and a jump in the last days; (1041.7, 1098.2) z 8.9, 12.6 px/day, most of the signal from a few days with bright blobs |
| s0068_1_2 | slow | 4:0 | 3:0 | 3:0 | 3:0 | (629.8, 922.7) z 20.2, 5.0 px/day, **A18, linked candidate in four sectors** (S28 1-1 (526, 1089), S68 1-2 (630, 923), S96 1-1 (651, 733), S106 1-2 (693, 761)): 24.2 au, perihelion 22.8, size of the orbit not measured, i 27.05; no known object; not seen from the ground; (664.8, 1479.4) z 14.9, 3.4 px/day, TESS TNO-4 (Han et al. 2026), 4 px from the place written before; (1075.8, 1386.7) z 9.9, 3.2 px/day, unmatched, clean; no partner in S28 1-2 where all of its bound orbits fall |
| s0069_1_4 | fast | 26:11 | 9:0 | 4:0 | 2:0 | (1398.6, 1009.5) z 26.4, 13.4 px/day = 2022 OA5; (1066.2, 1675.2) z 8.8, 8.4 px/day, **A24, linked candidate in three sectors, confirmed from the ground** (S1 1-1 (1338, 471), S28 1-2 (127, 1046), S69 1-4 (1066, 1675)): 18.4 au, a 22.3, e 0.33, i 30.1; no known object; (1426.0, 335.7) z 7.7, 16.2 px/day, asteroid streaks through the source; (349.0, 1567.8) z 7.6, 16.1 px/day, point-like but a streak early in the sector lifts it; above 14 px/day: weak |
| s0069_1_4 | slow | 5:1 | 4:0 | 3:0 | 2:0 | (316.0, 1271.0) z 11.3, 3.5 px/day = (523726) 2014 MJ70; (588.3, 2001.5) z 8.4, 4.9 px/day, unmatched, clean point source; weak idea 2025 VE39 (8-day arc, session K). One sector; (378.9, 1708.7) z 7.9, 3.7 px/day, unmatched, odd 5.6 and even 3.2; weak idea GCT0346 of SkyDex (session K). One sector |
| s0096_1_1 | fast | 40:33 | 6:2 | 1:0 | 0:0 | (1905.2, 767.1) z 7.6, 8.4 px/day, at the threshold; reversed peaks reach 7.25 here. One sector |
| s0096_1_1 | slow | 3:5 | 2:1 | 1:0 | 1:0 | (651.1, 732.9) z 11.1, 4.9 px/day, **A18, linked candidate in four sectors** (S28 1-1 (526, 1089), S68 1-2 (630, 923), S96 1-1 (651, 733), S106 1-2 (693, 761)): 24.2 au, perihelion 22.8, size of the orbit not measured, i 27.05; no known object; not seen from the ground |
| s0095_1_2 | fast | 54:43 | 9:2 | 2:0 | 2:0 | (145.2, 1176.6) z 11.9, 15.0 px/day, **pair G, linked candidate in two sectors** (S95 1-2 (145, 1177), S106 1-2 (906, 146)): 7.8 au, a 10.7, e 0.28, i 27.5; not checked from the ground. `results/followup/m_pairGH.md`; (1518.5, 1556.9) z 9.9, 11.9 px/day, **pair H, weak link** (S95 1-2 (1518, 1557), S106 1-2 (1963, 364)): 9.8 au, a 16.7, e 0.42, i 21.6; asteroids may give 1.3 of the z in S106; not checked from the ground. `results/followup/m_pairGH.md` |
| s0095_1_2 | slow | 4:1 | 1:0 | 1:0 | 1:0 | (1748.5, 1373.7) z 13.4, 3.5 px/day, TNO-4 of Han et al. 2026, fourth sector, in the box written before |
| s0106_1_2 | fast | 334:161 | 71:23 | 18:4 | 6:0 | (2036.9, 742.4) z 9.5, 15.2 px/day, not looked at one by one: crowded with asteroid trails; (1426.1, 1336.0) z 9.2, 13.8 px/day, not looked at one by one: crowded with asteroid trails; (1299.3, 1947.3) z 8.9, 14.5 px/day, not looked at one by one: crowded with asteroid trails; (905.7, 146.4) z 8.7, 12.7 px/day, **pair G, linked candidate in two sectors** (S95 1-2 (145, 1177), S106 1-2 (906, 146)): 7.8 au, a 10.7, e 0.28, i 27.5; not checked from the ground. `results/followup/m_pairGH.md`; (1430.1, 1357.2) z 8.7, 15.0 px/day, not looked at one by one: crowded with asteroid trails; (1240.0, 541.9) z 8.1, 15.0 px/day, not looked at one by one: crowded with asteroid trails; (777.4, 1864.1) z 7.8, 14.0 px/day, not looked at one by one: crowded with asteroid trails; (1153.5, 517.4) z 7.8, 18.3 px/day, not looked at one by one: crowded with asteroid trails; (929.3, 1558.9) z 7.8, 18.4 px/day, not looked at one by one: crowded with asteroid trails; (1072.2, 666.9) z 7.7, 18.1 px/day, not looked at one by one: crowded with asteroid trails; (1423.4, 962.2) z 7.7, 16.2 px/day, not looked at one by one: crowded with asteroid trails; (325.7, 259.2) z 7.7, 18.4 px/day, not looked at one by one: crowded with asteroid trails; (1181.2, 538.2) z 7.6, 9.5 px/day, not looked at one by one: crowded with asteroid trails; (916.3, 1547.4) z 7.6, 17.7 px/day, not looked at one by one: crowded with asteroid trails; (1149.8, 586.2) z 7.6, 8.5 px/day, not looked at one by one: crowded with asteroid trails; (1619.8, 1424.8) z 7.5, 12.6 px/day, not looked at one by one: crowded with asteroid trails; (1267.1, 808.8) z 7.5, 14.1 px/day, not looked at one by one: crowded with asteroid trails; (314.2, 1681.1) z 7.5, 17.9 px/day, not looked at one by one: crowded with asteroid trails |
| s0106_1_2 | slow | 9:13 | 2:1 | 1:0 | 1:0 | (693.0, 760.7) z 14.9, 4.2 px/day, **A18, linked candidate in four sectors**, in the box written before (x 694, y 760, 4.2 px/day) |

Known objects not found at 7.5: s0005_1_2 fast C/2011 F1 (LINEAR) V 21.8, no peak; s0027_1_4 fast 2025 NP607 V 21.7, no peak; s0027_1_4 slow 2025 NU191 V 21.7, no peak; s0028_1_4 slow (523674) 2013 MA12 V 21.8, z 7.2; s0013_1_2 fast C/2026 M3 (MASTER) V 21.5, no peak. Left out because of a one-opposition orbit (arc): s0028_1_4 2010 LN68 V 20.1 (1 days); s0034_1_3 2026 GZ20 V 21.7 (7 days); s0034_1_3 2026 GV23 V 21.9 (7 days); s0009_1_2 2011 GN27 V 21.0 (2 days).

Claimed but not finished: none.

## Forward peaks with z of 7.5 or more and no known object in the pipeline's own list

| Field | Range | x, y | BTJD | vx, vy | px/day | delta | z | V | shape | What I saw |
|---|---|---|---|---|---|---|---|---|---|---|
| s0001_1_2 | fast | 89.7, 635.1 | 1339.251 | -9.62, -1.18 | 9.7 | 11.7 | 33.1 | 20.1 | 0.93 | **A20, linked candidate**: one orbit fits it and worker B's S29 1-1 fast (875, -1) z 30.2 (12.2 au, a 25.0, e 0.52, i 27.8). Link found after a look; worker B's test in S97 was neither pass nor fail |
| s0028_1_1 | slow | 526.5, 1089.4 | 2074.500 | -5.28, -0.41 | 5.3 | 26.7 | 18.1 | 21.5 | 0.93 | **A18, linked candidate in four sectors** (S28 1-1 (526, 1089), S68 1-2 (630, 923), S96 1-1 (651, 733), S106 1-2 (693, 761)): 24.2 au, perihelion 22.8, size of the orbit not measured, i 27.05; no known object; not seen from the ground |
| s0001_1_2 | slow | 80.8, 1340.2 | 1339.254 | -3.35, -0.04 | 3.4 | 38.1 | 16.0 | 22.1 | 0.88 | **TESS TNO-4 (Han et al. 2026)**; second sector S28 1-1 (1947, 1299) |
| s0027_1_4 | fast | 80.4, 1173.7 | 2048.464 | 11.21, -3.72 | 11.8 | 14.1 | 13.7 | 21.6 | 0.88 | probably a streak along the detector columns, not an object: `results/part-b/s0027_1_4_x80_y1174.md` |
| s0027_1_4 | slow | 819.6, 1979.6 | 2048.485 | 4.43, -0.10 | 4.4 | 34.8 | 12.5 | 22.0 | 0.83 | **TESS TNO-9 (Han et al. 2026)**, second sector of the S13 1-3 object (995, 1995): a recovery |
| s0028_1_1 | slow | 1947.2, 1298.5 | 2074.500 | -3.36, -0.01 | 3.4 | 47.0 | 12.4 | 22.3 | 0.81 | **TESS TNO-4 (Han et al. 2026)**; found in the box written for S1 1-2 (81, 1340) |
| s0013_1_2 | slow | 73.4, 1988.4 | 1668.179 | -3.84, 0.28 | 3.9 | 32.1 | 11.7 | 22.0 | 0.84 | **A31, linked candidate** in S13, S27 (z 7.7) and S67 (worker H's pair; third sector in a box written before): see the lead's list. Clean point source, both orbits, V about 22.0. No ground image |
| s0027_1_4 | slow | 740.1, 1969.5 | 2048.485 | 3.97, 0.11 | 4.0 | 31.5 | 10.6 | 22.3 | 0.82 | probably Candidate-1 of Han et al. 2026, second sector of the S13 1-3 object (869, 1928): not our find |
| s0001_1_2 | slow | 682.3, 604.2 | 1339.254 | -5.79, 1.60 | 6.0 | 22.8 | 10.1 | 22.2 | 0.90 | **unmatched so far; a faint one-sided streak moves with it: comet or instrument, not decided.** One sector |
| s0001_1_2 | fast | 682.5, 604.6 | 1339.251 | -5.78, 1.64 | 6.0 | 23.3 | 9.7 | 22.6 | 0.80 | same source as in the slow range (682, 604) |
| s0018_1_2 | fast | 170.5, 2029.1 | 1802.854 | 7.74, 0.38 | 7.8 | 17.9 | 9.6 | 22.5 | 0.82 | **is comet 167P/CINEOS** (session K, 0.6 px; I checked with JPL: within 8 arcsec, V 22.2). I first had it as unmatched |
| s0036_1_2 | fast | 886.7, 734.9 | 2293.457 | -9.58, -2.45 | 9.9 | 14.9 | 9.5 | 22.6 | 0.90 | **A16 (session P's N3), linked candidate in three sectors**, with S9 1-3 fast (1667, 1818) z 8.4 and S64 2-4 fast (1791, 829) z 13.9: r 15.8 au, a 20.7, e 0.35, i 45.9. Found here in the box written beforehand |
| s0036_1_2 | slow | 274.2, 1801.5 | 2293.481 | -5.26, -0.37 | 5.3 | 29.5 | 9.2 | 22.6 | 0.92 | **is 2026 GR20** (10-day arc): one orbit fits its MPC positions and this track, controls fail (`results/part-b/ident/`) |
| s0034_1_3 | fast | 1074.7, 8.7 | 2241.414 | 17.85, -2.42 | 18.0 | 6.3 | 9.1 | 20.8 | 0.86 | star residue at the CCD's edge: drop |
| s0001_1_1 | fast | 1338.5, 470.8 | 1339.250 | -7.31, 0.74 | 7.3 | 18.7 | 9.0 | 22.8 | 0.84 | **A24, linked candidate in three sectors, confirmed from the ground** (S1 1-1 (1338, 471), S28 1-2 (127, 1046), S69 1-4 (1066, 1675)): 18.4 au, a 22.3, e 0.33, i 30.1; no known object |
| s0018_1_2 | fast | 477.9, 1287.9 | 1802.854 | 18.15, -3.71 | 18.5 | 8.2 | 8.7 | 22.4 | 0.95 | unmatched, point-like; an asteroid trail in part 5 gives about 1 of z. One sector |
| s0034_1_3 | fast | 1343.0, 1127.7 | 2241.414 | 6.42, 0.01 | 6.4 | 21.5 | 8.5 | 22.7 | 0.88 | **is 2026 EH139** (97-day arc): one orbit fits its MPC positions and this track, controls fail (`results/part-b/ident/`) |
| s0034_1_3 | slow | 1133.3, 641.7 | 2241.444 | 4.63, 0.23 | 4.6 | 28.1 | 8.5 | 22.7 | 0.88 | **is 2026 GZ20** (7-day arc): one orbit fits its MPC positions and this track, controls fail (`results/part-b/ident/`) |
| s0027_1_4 | fast | 262.3, 326.7 | 2048.464 | 9.62, 3.66 | 10.3 | 15.5 | 8.3 | 20.6 | 0.85 | smeared star residue: drop |
| s0001_1_1 | fast | 809.7, 795.5 | 1339.250 | -17.76, -2.36 | 17.9 | 5.2 | 8.2 | 22.6 | 0.89 | bright asteroid trail in parts 1 and 2: drop |
| s0028_1_1 | fast | 1127.5, 1789.4 | 2074.485 | -15.40, 3.19 | 15.7 | 13.6 | 8.2 | 20.9 | 0.84 | asteroid streaks in two parts |
| s0008_1_1 | fast | 1863.2, 1172.3 | 1529.709 | -15.42, 0.59 | 15.4 | 5.9 | 8.1 | 22.6 | 0.92 | **unmatched, clean point source, steady growth; no known asteroid crosses its path.** One sector |
| s0028_1_2 | fast | 126.7, 1046.1 | 2074.485 | -7.55, 0.94 | 7.6 | 16.7 | 8.1 | 22.8 | 0.77 | **A24, linked candidate in three sectors, confirmed from the ground** (S1 1-1 (1338, 471), S28 1-2 (127, 1046), S69 1-4 (1066, 1675)): 18.4 au, a 22.3, e 0.33, i 30.1; no known object |
| s0034_1_3 | fast | 286.4, 1828.9 | 2241.414 | 15.25, -2.00 | 15.4 | 6.8 | 8.1 | 22.6 | 0.81 | **A17 (session P's N2), linked candidate**, with S6 1-2 fast (203, 1339) z 8.5: see the lead's list. Clean point source, steady growth |
| s0001_1_2 | slow | 1690.6, 639.4 | 1339.254 | -2.17, -0.24 | 2.2 | 71.6 | 7.9 | 20.9 | 0.82 | straylight edge, two parts only: drop |
| s0009_1_2 | fast | 544.8, 1746.2 | 1556.042 | -18.52, 0.08 | 18.5 | 4.8 | 7.9 | 22.8 | 0.94 | unmatched, point-like; above 14 px/day and z below 8.5, and (880) Herba crosses its path: weak. One sector |
| s0001_1_1 | fast | 1539.8, 334.6 | 1339.250 | -10.23, 2.49 | 10.5 | 12.2 | 7.9 | 22.8 | 0.90 | **unmatched, clean point source, even growth, no asteroid on the path.** One sector |
| s0028_1_1 | fast | 691.5, 1151.1 | 2074.485 | -8.59, -1.49 | 8.7 | 23.6 | 7.8 | 21.2 | 0.85 | bright blobs in two parts, no steady source |
| s0001_1_2 | slow | 1611.5, 1785.8 | 1339.254 | -5.43, -0.37 | 5.4 | 24.3 | 7.8 | 22.6 | 0.85 | **TESS TNO-11 (Han et al. 2026)** = GCT0331 of SkyDex by its elements; second sector S28 1-2 (2039, 1543) |
| s0027_1_4 | fast | 386.0, 51.5 | 2048.464 | 15.62, -1.43 | 15.7 | 4.5 | 7.8 | 22.2 | 0.87 | above 14 px/day and z below 8.5: may be lifted by crossing asteroids (`ALERT-FABLE.md`) |
| s0013_1_2 | slow | 362.8, 2043.3 | 1668.179 | -5.40, 0.23 | 5.4 | 26.8 | 7.8 | 21.8 | 0.72 | at the CCD's edge, smeared background: drop |
| s0028_1_1 | fast | 922.1, 20.9 | 2074.485 | -17.11, -0.13 | 17.1 | 6.8 | 7.8 | 22.6 | 0.96 | asteroid trail gives about 1.2 of the z; weak |
| s0009_1_2 | fast | 1601.7, 1569.4 | 1556.042 | -11.02, 0.49 | 11.0 | 20.6 | 7.7 | 22.1 | 0.85 | smeared star residue, odd and even bins differ: drop |
| s0027_1_4 | fast | 1897.5, 1285.1 | 2048.464 | 13.64, -0.51 | 13.6 | 5.3 | 7.6 | 21.9 | 0.88 | at the threshold, uneven segments: probably chance |
| s0013_1_2 | fast | 978.1, 1541.5 | 1668.151 | -7.86, 0.20 | 7.9 | 13.4 | 7.6 | 22.6 | 0.84 | **is 2025 NJ560** (36-day arc): one orbit fits its MPC positions and this track, controls fail (`results/part-b/ident/`) |
| s0001_1_2 | fast | 847.9, 1539.2 | 1339.251 | -9.67, -1.28 | 9.8 | 14.4 | 7.6 | 22.8 | 0.95 | most of the signal after BTJD 1345; 81% of its orbits fall on S28 1-2, nothing there fits: weak |
| s0017_1_2 | fast | 422.8, 1614.7 | 1777.193 | 15.42, 3.01 | 15.7 | 8.6 | 7.6 | 22.7 | 0.90 | an asteroid trail in part 5 gives most of the S/N: drop |
| s0034_1_3 | slow | 1343.2, 1127.5 | 2241.444 | 6.44, 0.01 | 6.4 | 22.0 | 7.6 | 22.6 | 0.92 | **is 2026 EH139** (97-day arc): one orbit fits its MPC positions and this track, controls fail (`results/part-b/ident/`) |
| s0028_1_1 | slow | 47.2, 122.0 | 2074.500 | -3.42, 0.02 | 3.4 | 46.4 | 7.5 | 22.2 | 0.88 | straylight around it, at the threshold. One sector |
| s0028_1_2 | slow | 2038.9, 1543.1 | 2074.500 | -5.52, -0.26 | 5.5 | 26.8 | 7.5 | 22.3 | 0.84 | **TESS TNO-11 (Han et al. 2026)** = GCT0331 of SkyDex by its elements; found in the box written for S1 1-2 (1612, 1786) |
| s0001_1_1 | fast | 818.1, 1633.8 | 1339.250 | -15.18, 4.46 | 15.8 | 4.9 | 7.5 | 22.7 | 0.89 | two asteroid trails: drop |
| s0034_1_3 | fast | 101.7, 1446.0 | 2241.414 | 10.50, -2.07 | 10.7 | 10.2 | 7.5 | 22.4 | 0.87 | smeared, star residue: drop |

## Reversed peaks with z of 7.5 or more

| Field | Range | x, y | BTJD | vx, vy | px/day | delta | z | V | shape | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| s0017_1_2 | fast | 375.5, 1511.7 | 1777.193 | -16.55, 6.55 | 17.8 | 7.8 | 7.9 | 22.6 | 0.86 |  |
| s0028_1_1 | fast | 1694.9, 1054.1 | 2074.485 | 13.08, 2.58 | 13.3 | 8.4 | 7.6 | 22.7 | 0.93 |  |
| s0034_1_3 | fast | 220.5, 17.4 | 2241.414 | -16.13, 3.69 | 16.5 | 7.3 | 7.6 | 21.8 | 0.90 |  |
| s0001_1_2 | fast | 1527.7, 398.7 | 1339.251 | 17.98, -0.12 | 18.0 | 6.9 | 7.6 | 22.5 | 0.86 |  |
| s0027_1_4 | fast | 1922.5, 1665.4 | 2048.464 | -13.50, -3.73 | 14.0 | 6.9 | 7.6 | 22.3 | 0.95 |  |
| s0001_1_2 | fast | 1878.3, 131.9 | 1339.251 | 8.53, 0.20 | 8.5 | 14.7 | 7.5 | 20.8 | 0.83 |  |

## Known objects found blind

| Field | Range | x, y | BTJD | vx, vy | px/day | delta | z | V | shape | Object |
|---|---|---|---|---|---|---|---|---|---|---|
| s0005_1_2 | slow | 861.4, 1579.3 | 1450.985 | -3.44, 0.16 | 3.4 | 39.7 | 55.4 | 20.3 | 0.91 | (229762) G!kun\|\|'homdima |
| s0028_1_4 | fast | 1785.6, 1320.5 | 2074.485 | 18.39, 1.96 | 18.5 | 6.3 | 46.2 | 19.9 | 0.98 | (145627) 2006 RY102 |
| s0017_1_2 | slow | 44.6, 766.2 | 1777.193 | 3.11, -0.01 | 3.1 | 43.7 | 30.2 | 21.1 | 0.86 | (202421) 2005 UQ513 |
| s0005_1_2 | slow | 1719.2, 1164.6 | 1450.985 | -5.03, -0.02 | 5.0 | 28.0 | 27.7 | 21.3 | 0.94 | (523644) 2010 VX11 |
| s0005_1_2 | slow | 564.5, 497.0 | 1450.985 | -6.40, -0.19 | 6.4 | 19.4 | 24.5 | 21.3 | 0.98 | (600217) 2011 QY100 |
| s0005_1_2 | fast | 564.5, 497.1 | 1450.985 | -6.40, -0.20 | 6.4 | 19.8 | 24.5 | 21.7 | 0.86 | (600217) 2011 QY100 |
| s0018_1_2 | fast | 303.1, 986.8 | 1802.854 | 14.83, 0.70 | 14.8 | 12.6 | 20.9 | 20.9 | 0.93 | C/2013 US10 (Catalina) |
| s0008_1_1 | slow | 692.0, 1360.4 | 1529.712 | -4.05, 0.25 | 4.1 | 33.5 | 18.2 | 21.7 | 0.88 | (523773) 2014 XS40 |
| s0028_1_2 | fast | 752.4, 356.6 | 2074.485 | -11.50, -1.01 | 11.5 | 15.6 | 16.3 | 21.5 | 0.89 | C/2011 J2 (LINEAR) |
| s0009_1_2 | slow | 93.3, 503.6 | 1556.046 | -3.49, 0.01 | 3.5 | 42.4 | 15.9 | 22.0 | 0.75 | (673087) 2015 AJ281 |
| s0001_1_1 | fast | 387.3, 1900.0 | 1339.250 | -11.46, -0.41 | 11.5 | 9.8 | 15.8 | 21.9 | 0.94 | (773892) 2022 SJ21 |
| s0005_1_2 | fast | 1342.6, 1496.9 | 1450.985 | -15.52, -0.39 | 15.5 | 7.5 | 14.4 | 18.6 | 0.92 | C/2011 KP36 (Spacewatch) |
| s0013_1_2 | fast | 147.1, 1118.5 | 1668.151 | -9.93, -0.69 | 10.0 | 12.0 | 13.2 | 21.9 | 0.93 | (328884) 2010 LJ109 |
| s0005_1_2 | slow | 338.5, 1850.8 | 1450.985 | -3.37, 0.12 | 3.4 | 46.4 | 12.9 | 22.4 | 0.94 | (535020) 2014 WG509 |
| s0034_1_3 | slow | 1602.1, 1601.4 | 2241.444 | 3.73, -0.19 | 3.7 | 35.4 | 12.7 | 22.3 | 0.88 | 2026 ES136 |
| s0001_1_1 | fast | 1505.8, 1979.2 | 1339.250 | -6.94, -1.20 | 7.0 | 20.0 | 12.5 | 22.3 | 0.86 | (523709) 2014 JD80 |
| s0017_1_2 | fast | 1711.9, 1167.5 | 1777.193 | 8.09, 1.34 | 8.2 | 16.2 | 12.3 | 22.1 | 0.87 | 2017 SX398 |
| s0034_1_3 | slow | 1087.6, 1508.6 | 2241.444 | 3.33, 0.17 | 3.3 | 48.2 | 12.3 | 22.4 | 0.88 | (670857) 2014 BD70 |
| s0027_1_4 | fast | 880.8, 15.1 | 2048.464 | 6.46, -0.49 | 6.5 | 21.3 | 12.0 | 22.0 | 0.81 | (55576) Amycus |
| s0027_1_4 | slow | 881.0, 15.3 | 2048.485 | 6.44, -0.49 | 6.5 | 18.3 | 12.0 | 21.7 | 0.93 | (55576) Amycus |
| s0028_1_4 | slow | 88.5, 378.1 | 2074.500 | 3.74, 0.06 | 3.7 | 39.4 | 11.8 | 22.0 | 0.82 | 2010 PU75 |
| s0028_1_2 | fast | 1386.2, 1590.2 | 2074.485 | -11.21, -0.21 | 11.2 | 10.4 | 11.5 | 22.3 | 0.95 | (773892) 2022 SJ21 |
| s0018_1_2 | fast | 419.8, 625.9 | 1802.854 | 17.45, -1.87 | 17.6 | 5.5 | 11.2 | 22.0 | 0.96 | 2019 TL8 |
| s0034_1_3 | slow | 1413.4, 861.0 | 2241.444 | 4.11, 0.04 | 4.1 | 34.3 | 10.9 | 22.3 | 0.77 | (672947) 2014 YD50 |
| s0001_1_1 | fast | 753.0, 1060.1 | 1339.250 | -16.53, 2.27 | 16.7 | 6.4 | 9.5 | 22.5 | 0.98 | 2014 HY195 |
| s0036_1_2 | slow | 1686.9, 1488.7 | 2293.481 | -3.16, 0.03 | 3.2 | 47.6 | 8.7 | 22.6 | 0.92 | 2015 DZ250 |
| s0005_1_2 | slow | 765.4, 1965.0 | 1450.985 | -4.04, -0.22 | 4.0 | 32.5 | 8.2 | 22.8 | 0.82 | (856771) 2011 VZ24 |
| s0034_1_3 | fast | 569.0, 247.2 | 2241.414 | 10.51, -0.51 | 10.5 | 10.3 | 8.1 | 22.7 | 0.71 | 2021 CP5 |
| s0009_1_2 | slow | 1753.5, 2022.7 | 1556.046 | -3.45, -0.04 | 3.5 | 40.9 | 7.8 | 22.8 | 0.88 | 2014 FX71 |
| s0034_1_3 | slow | 1099.2, 1942.0 | 2241.444 | 3.80, -0.10 | 3.8 | 52.2 | 7.7 | 23.0 | 0.89 | 2026 AV33 |

## How it was done
- Pipeline commit `0af6b87`, as `READY.md` names it, in its own worktree. No threshold and nothing in `search/` was changed.
- Fields: the free ones of part B from the middle outwards. The order (`tools/m/order.json`) was written at 12:44 UTC, before any field was loaded. A free field of `FIELDS.csv` that the linking desk named in `NEXT-FIELDS.md` went first, also when it was in part C. Those fields were picked because a peak from another sector should show up there, so they are not a random sample. S28 1-1 was moved forward (15:30 UTC) and S28 1-2 was added from part C (15:53 UTC) for the same reason: peaks of my own S1 fields should show up there.
- Second-epoch fields (sectors after 55) were each run to test one box. They ran at commit `e71511d`. It differs from `0af6b87` only in the loader and in the list of known objects (compared with `git diff`). They are listed apart and are not in the survey counts.
- Joint orbits come from session P's code (branch `linker`). Formal errors only. A review on `main` (`assistant/uncertainty/trail.md`) found that errors of the TESS sky map are partly assumed, with misses up to about 13 arcsec in one place, so the true errors may be larger.
- Known answer first: Sector 19 camera 1 CCD 2 gave the lead's result to the last digit in both speed ranges (12:55 UTC).
- For every unmatched peak of z 7.5 or more: the picture was looked at, comets within 2 degrees and bodies beyond 3.5 au within 12 arcmin were listed, and for fast peaks the reviewer's test for crossing asteroids was run.

## Problems
- S28 1-4 failed once, when JPL Horizons dropped a connection while I had a second query open. The second try went on from the saved steps. After that I kept JPL queries away from the step of a field that asks JPL itself. My helpers and I did send some while images were loading.
- S27 1-4 fast (80, 1174): I first took the steady speed ratio to Saturn as proof of stray light. Control objects show the same steadiness, so it proves nothing. The note was corrected. What remains is a separate stack of the raw rows that shows a band along the columns. The cause is not known.
- The five `depth.sn` numbers in the result files are percentiles, not speed groups. My first status page had this wrong. The limits here use the medians by speed.
- S1 1-1 fast (1338, 471): I first pushed that no fast peak of S28 1-1 joins it, although that test had been cut off by its time limit. I then tested all 67 fast peaks one by one. None fits. The note was corrected at 16:14 UTC.
- Two pairs were first noted as unmatched. Both are published objects (TNO-4 and TNO-11 of Han et al. 2026). Corrected at 16:33 UTC.
- Found on proofreading and corrected at 18:35 UTC: S18 1-2 fast (170.5, 2029.1) is comet 167P/CINEOS, which session K had matched at 15:04 UTC and I had missed. TNO-9 and Candidate-1 were swapped in my notes for S27 1-4; the fits say which is which (chi-square 4.7 and 1.2 for 3, against 236 and 366 the other way). I had called TNO-4 "probably" GCT0112 of SkyDex; a review noted on the lead's list contradicts that. All peaks in the table were then compared with session K's `KNOWN.csv`.
- S28 1-1 slow (526, 1089): I first counted its absence in S1 1-1 against it. The joint orbit with S68 puts it off that CCD. Corrected at 16:47 UTC.
- Some marks were first stamped with an estimated time and were corrected from the machine's clock.
- Three questions to JPL's identification service got no answer in time: S1 1-2 (81, 1340) and (683, 605), S28 1-2 (2039, 1543). For S28 1-2 (127, 1046) only the comet half answered.
- At 14 px/day and more, crossing main-belt asteroids can lift forward peaks and not reversed ones (`ALERT-FABLE.md`). Reversed counts are then too kind. Peaks there with z below 8.5 are not called strong.
- The slow search of the frozen pipeline is known to lose weak sources: it follows up only grid peaks above 6.0. In a test on `methods`, 33 of 46 planted objects of true S/N 6.5 to 7.5 were found, and 42 with a lower floor. My fields have the old floor.
- The 50% limits assume one color (V - T = 0.65) for every object. That number was measured on one object. For A24, V from TESS was about 0.4 mag too bright against DECam.
- Several ground images of pair E were looked at twice, first with other regions, so the later looks are not fully blind. The helper's first test for spread-out light and its difference test were faulty; both are marked so in `m_pairE.md`.
- Between 17:15 and 17:23 UTC the machine ran out of memory and one process was killed. It belonged to the helper for pair E and had used 5.1 GB. The search went on and no result file is incomplete.

- S106 1-2, fast range: 18 forward and 4 reversed peaks of z 7.5 or more. Most lie near bright asteroids and move the way asteroids do. They were not looked at one by one. I first called the two links with S95 (pairs G and H) weak for this reason. Pictures, a measured chance rate and the test for crossing asteroids do not support that word for G, and it was withdrawn for G at 19:01 UTC.

## What was not checked
- Completeness was not measured in these fields. The limits are scaled from one full blind test in Sector 22 camera 1 CCD 4.
- The full known-object check, with objects announced since November 2026, is session K's work (`KNOWN.csv` on `known-desk`). I compared my peaks with its list of 18:35 UTC, and used the pipeline's list and the nearest comets and distant bodies myself. Weak matches there are named in the table or are not clear.
- Pairs G and H: no ground image, no test for camera copies or map errors. Session K has not seen them.
- Ground images were looked at only for A24, A20 and A18. Many listed exposures were not opened. The places of A24 and A20 were measured twice, by two helpers of this session. A18 has no place from the ground.
- I made no test for a copy made inside the camera. Session `safeguards` did (`SAFEGUARDS.md` on its branch): no copy found for A18 (S28, S68) and A20 (S1, S29; one brief flag in S29). It also finds that an e near 1, as for A18, is typical of chance links and rare among true ones. That was written before the third sector of A18 was known to it, as far as its text shows. A24 and S96 1-1 were not tested for copies.
- The errors of the TESS sky map are not in the joint orbits. For A18 they matter most. No TESS peak was stacked with separate code, except S27 1-4 fast (80, 1174).
- Known objects on the CCD for less than 18 days are not in the "Known" column. Missed known objects were named in `STATUS-M.md`, but the reason for each miss was not studied.
- Linking to other sectors is session P's work. I tested the strongest unmatched peaks only, not all of them.
- Peaks between z 6.5 and 7.5 were not looked at one by one.
- The rest of part B that is not in the table was not searched by me. `CLAIMS-*.csv` on the other branches say who did which field.
