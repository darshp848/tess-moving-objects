# STATUS, worker E (24 Dec 2026)

Updated 18:35 UTC. Running part C, last to first in each group, on commit 35ee0c5 (`search/` unchanged). Check field S19 1-2 equalled the lead's result.

## Notes
- 0013_1_3 and 0007_1_4 failed on the first try at 10:57 and 11:00: my own vetting ran beside them and the machine ran out of memory. Not a fault of the pipeline. Both are run again with the same command.
- Side work (tool E) and its tests: `results/tool-e/README.md`.
- **Known object listed in the wrong place:** 2025 NP607 is at (935.6, 1279.4) in the list from `search/known.py`, but tool D matches it to the peak at (954.2, 1281.8), z 8.9, within 0.4 px. So this peak is a known object, found blind. Objects with positions off by this much in `known.py` can look unmatched.
- **Sector 7 camera 1 CCD 4, slow range, z 11.3 at (336, 1813): probably TESS TNO-8 of Han et al. 2026, so not new.** They list TNO-8 in this CCD and sector (S/N 7.7, r 42.2 au, i 25.9 deg, V 21.6). For r = 42 au this path gives i about 24 deg and close to circular speed. This rests on distance, inclination and field only, because the paper gives no position in our table. The peak at (784, 1742), z 8.4, fits r 45 au and i 30 deg, so it is the second choice for TNO-8; if it is not, it is unexplained. Sector 34 camera 1 (CCD 3 or 4) sees this sky again.
- **Sector 20 camera 1 CCD 4:** seven known objects found blind (six in the list of `known.py`, and comet C/2005 L3 (McNaught) through tool D, z 7.9, within 2 px, stack is elongated). Fast peaks z 12.6 (2038, 732) and z 9.5 (1547, 200) are smeared residue beside the bright asteroids (87) Sylvia and (363) Padua: drop them. Left unmatched: z 7.6 at (487, 1692).
- From s0011_1_4 on the fields run on commit 0af6b87, as READY.md asks. The fields before it ran on 35ee0c5; only the slow-range segment test differs.
- Follow-up of the peaks assigned to E in FOLLOWUP.md is under way in `results/followup/` (two Opus subagents).
- Slow-range test of 10:50 UTC applied to the five fields run before it (from the JSON files, no local scaling). Peaks that pass only now, z >= 7.5: Sector 13 1-3 forward 2 (z 10.2 at (1370, 104), 9.7 at (1309, 117)) and reversed 4 (z 11.0 at (1332, 126), 8.6 at (1279, 120), 8.1 at (1384, 122), 7.6 at (522, 62)). Five of these six lie in one disturbed patch at x 1279 to 1384, y 104 to 126: residue. Nothing added at 7.5 in the other four fields. The table below keeps the counts of the original run.
- **FOR THE LEAD, strongest unmatched peak of this part: Sector 11 camera 1 CCD 4, fast range, z 27.0 at (973.4, 1831.6), 13.2 px/day**, RA 211.267 Dec -30.087 at BTJD 1610.34, V about 21. Point source, steady growth in both orbits, no reversed peak above 7 in the field. No match in `known.py`, and none in tool D (without the list of recently reported objects). The refined distance is 15.7 au, which at this speed means a backward orbit (i about 140 to 150 deg); a nearer forward orbit has to be ruled out. One sector so far: a peak. Follow-up started 12:35 UTC.
- S11 1-4 z 27 peak, separate code (12:50 UTC): S/N 18.8, reversed 4.0 (E scale, forward orbits only in that check). With distance, place and rate free the best undivided S/N is 28.3 at 14 to 17 au, against 25.8 at 10 au, 23.2 at 8.5 au and 21.4 at infinity (spread 1.28). So the separate code also prefers about 15 au and hence a backward orbit. Same photons, so this is no second detection.
- Tool D was run again on the S11 1-4 z 27 peak with the list of recently reported objects (SkyDex repository, Zenodo 25157200, JPL-only objects; 3,152 orbits): still no match.
- S7 1-4 (336, 1813): the ZTF follow-up finds it in two seasons on the published orbit of TESS TNO-8 (see `results/followup/s0007_336_1813.md`). Already published by Han et al. 2026.
- S1 1-3: comet C/2012 K1 (PANSTARRS) found blind at z 14.9.
- **FIELDS.csv gives wrong sky positions for the second-epoch sectors** (found by the follow-up agent from image headers: S39 1-3 is at RA 264.9 Dec -34.9, the table has 290.7 -33.8). The fields run are right; only the table is off, so do not use it to choose which sector sees a peak again. Second-epoch boxes for E's peaks: `results/followup/predictions_e.json`.
- S7 1-4 (783.8, 1741.8): confirmed from the ground in ZTF under the third version of the rule (217 images, 2018 to 2021; a 47.6, e 0.066, i 30.9, r 45.6 au). Not TNO-8. No match in the lists checked. Two earlier versions of the rule failed, see the record. S34 1-4 (part C) should show it near x 1667, y 1962.
- S32 1-3: six known distant objects found blind in the slow range, down to V 22.4. The four peaks near row 550 (x 1500, 1045, 836 fast; 731 slow, V about 19) are smeared residue of the asteroid (201) Penelope, V 12.1. (274, 189) is star residue. Drop all five. Left unmatched: z 7.9 at (1628, 1922) and z 7.8 at (1179, 806).
- **S11 1-3 (220, 582) and S39 1-4 (1292, 144) are the known object 2025 MT437.** Found blind in both sectors (z 8.1 and 8.3) and missed by tool D. Separate code gave S/N 9.7 in S11. The other S11 1-3 peak, (1377, 303), gets 3.9: not supported.
- **Tool D misses some objects of 2025 with short arcs.** "Nothing" in the table below is therefore weaker than it looks. `results/followup/code_e/recent.py` compares places in 2025 once an orbit is known.
- **S1 1-3 (677, 1697): linked candidate** (one TESS sector and the unlinked MPC tracklet P10IKok of 7 Aug 2018; chance below 1 in 1000 by shifted tracks; r 7.2 au).
- **Request to the lead:** the sky of Sector 13 returns in Sector 27, camera 1 CCD 4 (part B), not Sector 39. Expected there: (740, 1969) and (819, 1980).
- S37 1-2 is run ahead of its group: it should hold the S11 1-4 z 27 peak if that is real (box written 14:12 UTC in `results/followup/predictions_s0011_973.json`, expected z about 17 to 67).
- **FOR THE LEAD: the S11 1-4 z 27 peak has a partner in Sector 37 camera 1 CCD 2: z 23.4 at (375.5, 1525.5), found blind, 14:52 UTC.** The box and speeds were pushed at 14:12 UTC, before that CCD was claimed (14:35). It is the only passing peak, forward or reversed, inside box and speed range; both fits put it near 16 to 18 au on a backward orbit (i about 130 to 150 deg). No match in tool D in either sector. Joint fit, ground images and a fuller known-object check are being made; until the joint fit passes, these are two peaks.
- S18 1-3 slow (867, 1974): passes both deciding ZTF seasons (`results/followup/s0018_867_1974.md`).
- S37 1-3: both unmatched fast peaks, z 8.2 (1570, 1010) and z 7.7 (1895, 387), are broad, not point-like: residue likely.
- **S7 1-4 (784, 1742) is also in Sector 34 1-4:** the orbit from ZTF put it at x 1667, y 1962; worker C's blind slow search has a peak at (1666.9, 1962.4), z 8.2 (their joint fit: chi2 0.1 for 3). The two times are in the git history: prediction on `survey-e`, result on `survey-c`.
- **S18 1-3 (867, 1974): confirmed from the ground** (486 ZTF images; all four forward tests passed under one rule; a 54.3, e 0.355, i 16.9, r 35.4 au, r mag 22.2). No match in the lists checked. Review asked for.
- S13 1-1: 2025 LK15 found blind at z 16.9 (probably TESS TNO-7 of Han et al.).
- Group 2 is finished by the C and E pair; E is in group 3, last to first.
- S6 1-2 (crowded): slow z 11.6 at (548, 1259) and fast z 8.5 at (203, 1339) look point-like and steady; ZTF follow-up started 15:40 UTC. This field also has three reversed slow peaks over 7.5 (the first gets most of its S/N from a few bins at the end), so its weaker forward peaks deserve little weight.
- **CORRECTION FOR THE LEAD, Sector 13 objects (independent Fable review, `results/followup/review_e.md`): all three are very probably objects of Han et al. 2026.** S13 1-3 (995, 1995) = TESS TNO-9, published (i 16.70, q 29.8 equal). (869, 1928) = probably their Candidate-1, which had no ground confirmation in the paper: the DECam images give it one. (1528, 1959) = probably Candidate-3, and only a linked candidate. Our records had not compared with the tables in `LITERATURE.md`.
- Review of the ZTF objects: S7 1-4 (784, 1742) and S18 1-3 (867, 1974) stand. Unused ZTF seasons show both (S/N 7.4 to 10.5, and 15.9). No match in MPC, reported lists or the Han et al. tables, by the checks named in the records.
- S11 1-4 and S37 1-2: one near-parabolic backward orbit fits both (q 16.7 au, i 151 deg): linked candidate. Ground images are not clear so far: a diffuse glow below the written threshold in March 2021 images.
- S7 1-2: five known objects (six with 2026 EC176) found blind (Thereus z 35, 2014 WY535, 2026 AW33, 2012 UE185, 2026 EK122). Unmatched in both speed ranges: (303, 888), z 8.8 fast and 8.5 slow, V about 22.2, about 22 au. It is very probably the known object 2026 EC176: a shift of 0.16 deg along its 55 day orbit fits the path to 1.4 px, with equal V (22.1) and inclination (24 deg).
- S6 1-1: six known objects found blind (z 8.1 to 15.3). Unmatched: fast (661, 1825) z 8.1, steady and point-like, ZTF check started 16:15 UTC; slow (622, 1526) z 8.0, gains most of its S/N late and beside a dark patch: weak.
- S20 1-4: separate code gives 2.7 and 3.8 for the two residue peaks and 4.5 for (487, 1692): none supported.
- S11 1-1: Dziewanna z 47 and 2010 EL139 z 15.7 found blind.
- **S11 1-4 / S37 1-2, state 16:20 UTC: linked candidate; worker E does not use "confirmed from the ground" yet.** Both TESS tracks fit one orbit (chi2 2.9 for 36 numbers; q 16.73 au, e 0.999, i 151.4 deg, r 17.5 and 18.6 au; flux ratio 0.70, predicted 0.77). 2 of 60 randomly placed tracks also fit, so the fit alone is not selective; the S/N of 27 and 23 carries the weight. DECam: four nights on the orbit pass one rule (summed S/N 11.1, 300 shifted copies at most 7.6), but the search for a star-like source failed, and both tests on images not used in the fit failed. The light is spread out, as for a distant comet. No match in the lists checked. Details: `results/followup/s0011_973_1832.md`.
- S10 1-2: fast z 9.9 at (1435, 1788) is the known comet C/2013 U2 (Holvorcem), 2 to 5 px from its listed place; the stack shows a long tail. Three weak unmatched peaks (z 7.5 to 7.6).
- **S20 1-1: two published objects found blind.** (331, 364) z 12.3 is P9c0002 (SkyDex; published S/N 9.8 in this sector): our RA 127.0043 Dec +47.4982 against the published 127.0033 +47.4983, about 2 arcsec. (534, 725) z 10.6 is very probably TESS TNO-3 (published S/N 8.7): r 39.7 au gives i 27.4 deg, published 27.1. No reversed slow peak above 7.
- S8 1-2: 2013 XZ8 z 55, 2014 BZ57 z 30, 2014 BE70 z 10.7, 2015 BF568 z 8.3 found blind; three weak unmatched fast peaks, z 7.6 to 7.8.
- S6 1-2 (548, 1259), z 11.6: passes both deciding ZTF seasons (`results/followup/s0006_548_1259.md`), identity check under way.
- S9 1-1: Orcus z 60 and 2026 BS14 z 9.2 found blind. Unmatched fast peak z 9.9 at (313, 693), about 22 au, steep orbit (i between about 55 and 115 deg): steady and point-like, ZTF check started 17:12 UTC. Three more unmatched at z 7.5 to 7.7.
- Limit of the E check: the known object 2025 MT437 in S39 1-4 (z 8.3) gets only 5.6 and so counts as "not supported" under the 6.0 rule. "Not supported" is not evidence against a peak near the limit.
- S5 1-1: 2010 VW11, 2003 UZ117, 2014 WF510 and 2010 VK201 found blind (z 14 to 30). The two unmatched slow peaks are probably already reported objects: (697, 1203) z 8.8 = GCT0028 (0.4 px, V 22.2, i 22.5 against 22.7 deg from the track) and (416, 980) z 8.1 = GCT0264 (0.6 px, V 22.5, i 23.8 against 23.8). Those orbits have no published place along the orbit; 0 of 40 shifted tracks got such a match in each case.
- S6 1-1 fast (661, 1825): ZTF does not decide it (S/N 3.0 against 4.5 in the forward test; the control object of V 22.0 also failed there). Still a one-sector peak. Boxes for Sector 33 1-1 (41% of the orbits) and 1-2 (54%) were written before either CCD was looked at: `results/followup/predictions_s0006_661.json`.
- **S6 1-2 slow (548, 1259): confirmed from the ground in ZTF on the second try** (273 images, S/N 26.4; a 40.9, e 0.111, i 32.7, r 41.0 au; r mag 21.95). The first run with the unchanged method failed (8 usable images); the changed search was written down before later images were listed, and the pass limits stayed the same. The last two forward tests gave 13.1 and 18.1 against 4.7 and 4.5 at 200 shifted places. No match in the lists checked. No independent review yet. S6 1-2 fast (203, 1339): not decided. (1123, 1111): not followed up.
- S38 1-2: slow z 10.0 at (902, 1743) is NSC0474 (reported by Giorgi, Zenodo 25157200; 0.8 px off), not in the MPC file. Fast z 14.0 is comet C/2017 F2 (PANSTARRS).
- S6 1-1 fast (661, 1825): **no partner in Sector 33.** The one peak in the box (S33 1-2, z 6.6) fails the joint fit (chi2 173.5), and S33 1-1 has no forward peak in the box. The two CCDs hold 95% of the orbits, so this counts mildly against the peak.
- **S9 1-1 (313, 693): seen in DECam on three nights of 2019 on one orbit (i 107 deg, r 25 au).** It meets the written rule; no image was fully blind and one of 50 shifted places passed too. Fable review running. Box for S35 camera 2 CCD 3: `results/followup/predictions_s0009_313.json`.
- The survey run stopped at 18:16 UTC with 26 fields. Report: `SURVEY-E.md`.

- **S37 1-1 (1216, 995), z 10.1: linked candidate with S10 1-1 (630, 773), z 8.2**, and two DECam sources of March 2021 (`results/followup/s0037_1_1_rules.txt`). One orbit: a about 54, e 0.64, i 24.7, r 20.7 au. A further DECam test of July 2021 was not passed. S37 1-1 (1869, 962), z 10.1: open; separate stack 8.5; no partner in the S10 box.


## Fields
Counts are forward/reversed at z 6.5, 7.0 and **7.5** after cuts. Depth is the median S/N of injections at V = 20.5. Known objects: on the CCD at mid-sector, V < 22 or found.

| Field | Fast counts | Known, fast | Depth | Slow counts | Known, slow | Depth |
|---|---|---|---|---|---|---|
| 0012_1_3 | 25/25, 3/3, **2/0** | 2003 HM57 V 20.4 z 19.3; 2010 EO65 V 21.3 not found | 14 | 3/6, 1/0, **1/0** | 2010 KZ39 V 20.7 z 7.6 | 8 |
| 0013_1_3 | 38/28, 8/5, **4/1** | Amycus V 20.9 z 8.6; 2022 OU15 V 21.9 z 9.6; 2025 NP607 V 21.9 not found | 24 | 14/4, 6/0, **3/0** | 2025 NU191 V 21.8 not found | 16 |
| 0007_1_4 | 21/15, 4/2, **4/0** | 2013 WV107 V 20.3 z 35.2; 2014 WW508 V 22.3 z 7.1 | 33 | 8/3, 4/1, **4/1** | 2021 CK46 V 22.1 z 7.8 | 25 |
| 0011_1_3 | 37/27, 7/5, **4/1** | 2010 EU65 V 21.4 z 13.1; 2014 CN23 V 21.7 z 9.6 | 28 | 3/5, 3/0, **2/0** | Goibniu V 19.9 z 43.9; 2004 EW95 V 20.9 z 22.1; 2025 MY349 V 21.8 not found; 2014 GF54 V 22.1 z 7.4 | 21 |
| 0020_1_4 | 43/21, 10/2, **6/0** | 2005 UN524 V 21.5 z 19.5; 2010 XS58 V 21.8 z 9.0 | 31 | 7/3, 5/1, **4/0** | 2011 VJ24 V 20.9 z 24.3; 2014 WD510 V 21.8 z 12.1; 2014 WQ509 V 22.1 z 7.9; 1998 XY95 V 22.1 z 10.0 | 25 |
| 0011_1_4 | 37/14, 6/0, **3/0** | 2019 DN V 20.9 not found; 2013 AZ60 V 21.2 z 19.4; 2012 GM12 V 22.3 z 9.4 | 30 | 6/2, 4/0, **3/0** | 2011 FX62 V 21.2 z 26.5; 2001 FZ173 V 21.4 z 16.2; 2014 GH54 V 21.9 not found; 2012 EE18 V 22.2 z 4.1; 2012 HX87 V 22.3 z 9.1 | 23 |
| 0018_1_3 | 15/11, 4/1, **1/0** | 2019 UW4 V 21.0 not found; 2010 RG43 V 21.2 not found; 2011 UD63 V 21.2 z 17.6 | 26 | 4/4, 3/1, **2/0** | 2002 TC302 V 20.4 z 39.8; 2014 US224 V 21.4 z 6.2 | 17 |
| 0001_1_3 | 47/25, 8/1, **2/0** | C/2012 K1 (PANSTARRS) V 20.2 z 14.9; C/2014 Y1 (PANSTARRS) V 21.5 not found | 33 | 5/3, 1/0, **0/0** | 2014 MC70 V 22.1 z 7.2 | 23 |
| 0039_1_4 | 29/20, 9/1, **2/0** | 2010 GF65 V 20.9 z 14.5 | 22 | 5/7, 2/2, **2/1** | 2010 GF65 V 20.9 z 13.2; 2000 GN171 V 20.9 z 17.5; 2013 JW63 V 21.4 not found; 2014 HF200 V 21.5 not found; 2002 GN32 V 21.5 not found | 15 |
| 0032_1_3 | 39/21, 12/1, **6/0** | - | 30 | 10/4, 7/1, **7/0** | 1996 TL66 V 21.3 z 19.4; 2010 VQ11 V 21.7 z 14.1; 2004 XR190 V 21.9 z 9.7; 2014 UU224 V 21.9 z 11.5; 2007 TG422 V 22.4 z 7.9; 2014 RQ63 V 22.4 z 7.7 | 25 |
| 0032_1_4 | 19/8, 1/2, **1/1** | 2007 VM301 V 19.0 z 10.0; 2005 RL43 V 21.8 z 14.0 | 33 | 6/1, 5/1, **5/0** | 2005 RR43 V 20.2 z 36.4; 2005 RL43 V 21.8 z 14.4; 2010 VX224 V 22.2 z 9.0 | 25 |
| 0037_1_3 | 52/18, 11/2, **4/0** | 2013 FN28 V 21.5 z 13.7; 2014 XQ40 V 21.9 z 13.9 | 36 | 10/3, 8/1, **8/0** | 2003 FY128 V 20.8 z 22.6; 2013 FN28 V 21.5 z 14.7; 2011 GZ61 V 21.7 z 10.6; 2014 GK65 V 21.7 z 14.9; 2015 GZ89 V 22.0 z 10.2 | 27 |
| 0037_1_2 | 71/41, 7/2, **3/0** | - | 39 | 10/11, 0/0, **0/0** | 2026 EL143 V 22.3 z 6.4 | 31 |
| 0013_1_1 | 29/37, 4/8, **0/0** | - | 23 | 9/6, 3/0, **1/0** | 2025 LK15 V 20.7 z 16.9; 2026 HU18 V 21.8 not found | 13 |
| 0006_1_2 | 69/56, 10/5, **3/0** | - | 28 | 18/18, 2/4, **2/3** | 2010 XT58 V 21.9 not found | 20 |
| 0007_1_2 | 69/47, 7/2, **2/0** | Thereus V 20.2 z 35.0 | 39 | 12/9, 6/1, **5/0** | 2026 AW33 V 21.7 z 11.6; 2014 WY535 V 21.8 z 13.1; 2026 EK122 V 22.0 z 8.2; 2012 UE185 V 22.1 z 10.6 | 34 |
| 0011_1_1 | 69/48, 6/8, **0/0** | - | 33 | 15/4, 3/1, **2/1** | Dziewanna V 19.7 z 47.1; 2010 EL139 V 21.2 z 15.7 | 25 |
| 0006_1_1 | 59/53, 6/6, **1/1** | 2010 TH V 22.0 z 6.8 | 33 | 15/16, 7/3, **7/0** | 2010 WN75 V 21.6 z 15.3; 2012 VB116 V 22.0 z 8.9; 2014 WC510 V 22.1 z 8.1; 2014 WU509 V 22.1 z 9.8; 2012 YF12 V 22.3 z 10.5; 2012 XW159 V 22.5 z 9.0 | 24 |
| 0010_1_2 | 81/46, 8/0, **3/0** | - | 39 | 7/1, 3/0, **1/0** | - | 29 |
| 0008_1_2 | 43/48, 10/4, **5/1** | 2013 XZ8 V 19.1 z 55.3; 2015 BF568 V 22.3 z 8.3 | 36 | 9/8, 3/2, **2/1** | 2014 BZ57 V 20.7 z 29.5; 2014 BE70 V 22.0 z 10.7 | 27 |
| 0020_1_1 | 55/51, 6/4, **0/0** | - | 40 | 10/5, 5/0, **3/0** | 2004 XA192 V 19.7 z 52.8 | 33 |
| 0009_1_1 | 54/53, 7/2, **4/0** | - | 38 | 7/3, 2/1, **2/0** | Orcus V 19.0 z 59.8; 2026 BS14 V 21.6 z 9.2; 2024 GF30 V 21.7 not found | 30 |
| 0005_1_1 | 43/42, 1/7, **0/1** | - | 43 | 8/3, 6/0, **6/0** | 2010 VW11 V 21.1 z 29.5; 2003 UZ117 V 21.1 z 24.3; 2010 VK201 V 21.7 z 14.4; 2014 WF510 V 22.0 z 16.6 | 34 |
| 0038_1_2 | 85/67, 11/8, **2/1** | 2021 NJ4 V 21.5 not found | 28 | 17/7, 3/0, **1/0** | - | 21 |
| 0033_1_1 | 71/61, 7/8, **3/0** | C/2011 KP36 (Spacewatch) V 20.1 z 32.2 | 35 | 13/8, 8/1, **5/0** | 2010 WN75 V 21.6 z 16.5; 2012 VB116 V 22.0 z 10.4; 2014 WC510 V 22.1 z 9.4; 2014 WU509 V 22.1 z 10.1; 2012 YF12 V 22.3 z 7.7 | 30 |
| 0037_1_1 | 68/56, 9/7, **4/0** | 2013 XZ8 V 18.8 z 52.7; 2025 GE V 20.6 z 38.4 | 40 | 6/5, 2/0, **1/0** | - | 31 |

Totals at z >= 7.5, known objects included: fast 69 forward, 7 reversed; slow 79 forward, 7 reversed.

## Forward peaks at z >= 7.5 with no match in `search/known.py`
One sector each: these are peaks, nothing more. Tool D includes 3,152 recently reported orbits (rebuilt here 12:45 UTC) for fields checked after that time. "E stack" is the S/N from my separate code and whether it passes the rule fixed at 10:13 UTC (calibrated on fast tracks only).

| Field | Range | x | y | BTJD | vx | vy | Delta au | z | Tool D | E stack |
|---|---|---|---|---|---|---|---|---|---|---|
| 0012_1_3 | fast | 1561.3 | 1530.1 | 1639.51 | 14.04 | 0.32 | 9.8 | 7.6 | nothing | 4.9 no |
| 0013_1_3 | fast | 954.2 | 1281.8 | 1668.90 | 8.83 | -0.07 | 14.5 | 8.9 | MATCH 2025 NP607, WEAK C/2005 G2 (SOHO) | 6.0 yes |
| 0013_1_3 | fast | 1868.0 | -1.0 | 1668.90 | 16.77 | 3.79 | 5.2 | 7.6 | nothing | 7.0 yes |
| 0013_1_3 | slow | 868.5 | 1928.2 | 1668.93 | 4.06 | 0.15 | 33.4 | 8.7 | WEAK 2025 NA550 | 5.2 no |
| 0013_1_3 | slow | 994.7 | 1995.3 | 1668.93 | 4.48 | -0.03 | 36.2 | 8.7 | WEAK 2025 NA550, REPORTED GCT0436, CROSS (38270) Wettzell | 7.1 yes |
| 0013_1_3 | slow | 1527.8 | 1959.3 | 1668.93 | 4.59 | 0.37 | 29.6 | 7.8 | REPORTED GCT0409 | 7.0 yes |
| 0007_1_4 | fast | 301.0 | 25.1 | 1503.87 | 10.32 | -1.69 | 20.9 | 8.1 | nothing | 2.3 no |
| 0007_1_4 | fast | 1659.2 | 1290.0 | 1503.87 | 17.03 | 2.53 | 5.3 | 8.0 | nothing | 5.8 no |
| 0007_1_4 | fast | 1711.7 | 1679.4 | 1503.87 | 14.41 | -0.37 | 8.3 | 7.6 | CROSS (3202) Graff | 2.6 no |
| 0007_1_4 | slow | 335.8 | 1813.4 | 1503.89 | 3.52 | 0.19 | 38.0 | 11.3 | WEAK 2016 CG438, WEAK 2025 XA26, WEAK 2026 EN123 | 7.8 yes |
| 0007_1_4 | slow | 783.8 | 1741.8 | 1503.89 | 3.34 | 0.24 | 41.1 | 8.4 | WEAK 2025 XA26, WEAK 2026 EO130, WEAK 2015 BQ646 | 6.0 no |
| 0007_1_4 | slow | 183.9 | 1537.5 | 1503.89 | 3.91 | -0.03 | 37.3 | 7.6 | WEAK 2015 VY227, WEAK 2017 BO239, WEAK 2026 AY33 | 4.7 no |
| 0011_1_3 | fast | 220.1 | 582.0 | 1610.34 | 9.30 | -0.21 | 13.3 | 8.1 | nothing | 9.7 yes |
| 0011_1_3 | fast | 1377.3 | 303.2 | 1610.34 | 14.44 | 0.94 | 10.5 | 7.8 | nothing | 3.9 no |
| 0020_1_4 | fast | 2037.6 | 731.5 | 1855.67 | -16.28 | 3.04 | 12.2 | 12.6 | CROSS (87) Sylvia | 2.7 no |
| 0020_1_4 | fast | 1546.8 | 200.2 | 1855.67 | -14.39 | 1.20 | 9.2 | 9.5 | CROSS (363) Padua | 3.8 no |
| 0020_1_4 | fast | 1768.9 | 50.5 | 1855.67 | -8.39 | -0.48 | 16.8 | 7.9 | MATCH C/2005 L3 (McNaught) | not run |
| 0020_1_4 | fast | 487.0 | 1692.4 | 1855.67 | -7.15 | 1.29 | 16.8 | 7.6 | nothing | 4.5 no |
| 0011_1_4 | fast | 973.4 | 1831.6 | 1610.34 | 13.17 | 1.42 | 15.7 | 27.0 | nothing | 17.8 yes |
| 0018_1_3 | slow | 867.1 | 1973.5 | 1802.86 | -4.02 | -0.11 | 32.5 | 9.6 | REPORTED GCT0287, REPORTED GCT0301 | 6.5 yes |
| 0001_1_3 | fast | 676.8 | 1697.3 | 1339.25 | 15.97 | 5.76 | 6.0 | 9.1 | nothing | error |
| 0039_1_4 | fast | 1292.0 | 144.1 | 2375.75 | 9.16 | -0.85 | 11.8 | 8.3 | nothing | 5.6 no |
| 0032_1_3 | fast | 1044.5 | 562.7 | 2187.24 | 7.86 | 0.18 | 27.9 | 9.5 | CROSS (201) Penelope | not run |
| 0032_1_3 | fast | 835.7 | 556.9 | 2187.24 | 12.30 | 0.44 | 18.7 | 10.3 | CROSS (201) Penelope | not run |
| 0032_1_3 | fast | 1499.5 | 546.3 | 2187.24 | 18.31 | -1.21 | 12.8 | 12.1 | WEAK 2014 EN105, CROSS (201) Penelope | not run |
| 0032_1_3 | fast | 273.5 | 188.5 | 2187.24 | 9.07 | 1.11 | 12.8 | 8.2 | nothing | not run |
| 0032_1_3 | fast | 1628.1 | 1921.7 | 2187.24 | 16.61 | 3.52 | 4.6 | 7.9 | nothing | not run |
| 0032_1_3 | fast | 1179.0 | 806.3 | 2187.24 | 9.78 | 1.59 | 10.9 | 7.8 | nothing | not run |
| 0032_1_3 | slow | 730.9 | 552.2 | 2187.25 | 4.29 | 0.18 | 49.2 | 13.6 | REPORTED 2025 NA562, REPORTED V003, CROSS (201) Penelope | not run |
| 0032_1_4 | slow | 1985.8 | 15.7 | 2187.25 | 2.09 | 0.12 | 96.6 | 8.3 | nothing | not run |
| 0037_1_3 | fast | 1570.4 | 1009.7 | 2319.94 | 16.23 | -0.26 | 14.0 | 8.2 | nothing | not run |
| 0037_1_3 | fast | 1894.6 | 387.1 | 2319.94 | 16.12 | -1.63 | 8.4 | 7.7 | nothing | not run |
| 0037_1_3 | slow | 1444.0 | 1010.8 | 2319.97 | 6.31 | -0.14 | 33.0 | 8.9 | WEAK 2025 KS53, CROSS (407) Arachne | not run |
| 0037_1_3 | slow | 553.5 | 1789.0 | 2319.97 | 4.43 | -0.54 | 29.2 | 7.6 | WEAK 2014 FZ69, WEAK 2026 ER145, REPORTED GCT0018 | not run |
| 0037_1_2 | fast | 375.5 | 1525.5 | 2319.94 | -12.22 | -0.99 | 17.8 | 23.4 | nothing | not run |
| 0037_1_2 | fast | 610.1 | 1333.2 | 2319.94 | -16.39 | -5.01 | 9.0 | 7.8 | nothing | not run |
| 0037_1_2 | fast | 1393.3 | 1916.7 | 2319.94 | -17.01 | -1.92 | 4.1 | 7.6 | nothing | not run |
| 0006_1_2 | fast | 203.4 | 1338.8 | 1479.17 | -14.47 | 0.35 | 6.5 | 8.5 | nothing | not run |
| 0006_1_2 | fast | 769.6 | 1978.1 | 1479.17 | -17.17 | 5.47 | 9.4 | 7.8 | nothing | not run |
| 0006_1_2 | fast | 1866.7 | 912.4 | 1479.17 | -9.44 | 1.45 | 22.0 | 8.0 | nothing | not run |
| 0006_1_2 | slow | 548.0 | 1259.1 | 1479.16 | -3.69 | 0.33 | 49.5 | 11.6 | WEAK 2006 SL371, WEAK 2026 AP33, REPORTED GCT0156 | not run |
| 0006_1_2 | slow | 1123.2 | 1110.9 | 1479.16 | -3.10 | -0.01 | 55.6 | 8.2 | WEAK C/2007 X3 (SOHO) | not run |
| 0007_1_2 | fast | 303.1 | 887.6 | 1503.86 | -5.73 | 0.04 | 21.5 | 8.8 | WEAK 2026 EC176 | not run |
| 0007_1_2 | slow | 302.9 | 887.7 | 1503.89 | -5.72 | 0.05 | 21.9 | 8.5 | not run | not run |
| 0006_1_1 | fast | 661.3 | 1824.6 | 1479.17 | -9.50 | -0.95 | 12.0 | 8.1 | nothing | not run |
| 0006_1_1 | slow | 621.8 | 1526.3 | 1479.16 | -3.02 | 0.12 | 67.2 | 8.0 | nothing | not run |
| 0010_1_2 | fast | 1435.2 | 1788.0 | 1582.56 | -12.32 | -2.64 | 8.7 | 9.9 | NEAR C/2013 U2 (Holvorcem) | not run |
| 0010_1_2 | fast | 1476.7 | 1239.0 | 1582.56 | -17.91 | -0.80 | 4.8 | 7.6 | nothing | not run |
| 0010_1_2 | fast | 729.0 | 896.3 | 1582.56 | -17.23 | -0.42 | 4.4 | 7.5 | nothing | not run |
| 0010_1_2 | slow | 82.8 | 630.7 | 1582.56 | -1.67 | -0.16 | 89.7 | 7.6 | nothing | not run |
| 0008_1_2 | fast | 442.9 | 536.8 | 1529.71 | -14.63 | 2.28 | 10.2 | 7.8 | not run | not run |
| 0008_1_2 | fast | 494.5 | 1452.2 | 1529.71 | -15.93 | -4.91 | 7.4 | 7.8 | not run | not run |
| 0008_1_2 | fast | 1052.4 | 70.1 | 1529.71 | -11.33 | 3.91 | 11.9 | 7.6 | not run | not run |
| 0020_1_1 | slow | 331.0 | 364.0 | 1855.70 | 4.60 | 0.20 | 30.7 | 12.3 | REPORTED P9c0002 | not run |
| 0020_1_1 | slow | 534.1 | 725.0 | 1855.70 | 3.81 | 0.14 | 36.2 | 10.6 | REPORTED GCT0463 | not run |
| 0009_1_1 | fast | 313.4 | 692.8 | 1556.05 | -7.93 | -1.90 | 22.1 | 9.9 | nothing | not run |
| 0009_1_1 | fast | 596.4 | 1829.7 | 1556.05 | -17.94 | -3.01 | 7.1 | 7.7 | nothing | not run |
| 0009_1_1 | fast | 1352.9 | 1163.4 | 1556.05 | -17.17 | 1.18 | 4.7 | 7.7 | nothing | not run |
| 0009_1_1 | fast | 932.3 | 1085.5 | 1556.05 | -16.98 | -1.22 | 4.7 | 7.5 | nothing | not run |
| 0005_1_1 | slow | 697.3 | 1203.0 | 1450.99 | -4.80 | 0.19 | 31.0 | 8.8 | REPORTED GCT0028, REPORTED GCT0045 | not run |
| 0005_1_1 | slow | 415.7 | 979.7 | 1450.99 | -4.05 | 0.01 | 36.1 | 8.1 | REPORTED GCT0264 | not run |
| 0038_1_2 | fast | 480.0 | 436.8 | 2347.21 | -16.89 | -0.30 | 4.9 | 8.0 | nothing | not run |
| 0038_1_2 | slow | 901.6 | 1743.2 | 2347.24 | -3.42 | -0.27 | 40.5 | 10.0 | WEAK 2025 JJ12, WEAK 2026 GQ26, WEAK 2026 GP28 | not run |
| 0033_1_1 | fast | 1708.1 | 1489.9 | 2214.66 | -10.89 | 3.18 | 11.8 | 16.5 | CROSS (313) Chaldaea | not run |
| 0033_1_1 | fast | 489.5 | 601.3 | 2214.66 | -13.95 | 2.55 | 8.1 | 7.6 | nothing | not run |
| 0037_1_1 | fast | 1215.6 | 994.7 | 2319.94 | -6.21 | 0.36 | 22.1 | 10.1 | nothing | 9.5 yes |
| 0037_1_1 | fast | 1868.8 | 962.3 | 2319.94 | -9.36 | -0.62 | 14.3 | 10.1 | nothing | 8.4 yes |
| 0037_1_1 | slow | 1215.5 | 994.8 | 2319.97 | -6.22 | 0.37 | 22.5 | 8.1 | nothing | 8.0 yes |
