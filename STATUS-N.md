# STATUS, survey worker N (24 Dec 2026)

Updated 19:03 UTC. 14 fields finished. **SURVEY FINISHED, all fields done; SURVEY-N.md is final. A19 is in four TESS sectors: S9, S35, S62 and S89 2-1 (926, 972), z 14.7, half a pixel from the place pushed before loading.** The ground-only orbit of the review on survey-e (eight DECam places, 2018 to 2020) passes within 7 arcsec of the S62 and S89 tracks, so ground and TESS show one object. One orbit for all: closest approach 20.10 au, a 245 au (244 to 246), tilt 108.24 deg. Place on 24 Dec 2026: RA 125.8232, Dec -40.2510 (2.4 arcsec). Places for unused DECam images of 2014, 2021 and 2023: under HAND-OVER below. The second link is the reported object GCT0028.

- Fields: part C of `FIELDS.csv`, from the middle of the fields nobody had claimed when I started, then one before, one after, and so on (`ORDER-N.csv`, fixed before the first field). A free field in `NEXT-FIELDS.md` (branch `linker`) goes first.
- Code: commit `0af6b87`, as `READY.md` names it, in a separate worktree. `search/` is not changed. Driver `tools/n/run_part.py`, tables `tools/n/status.py`.
- Nothing heavy runs beside a field: workers C and E lost fields to a full memory that way.
- Results go to `results/part-c/`. Known-object checks belong to session K, follow-up to F, G and the lead.
- **Check on Sector 19 camera 1 CCD 2 passed at 12:56 UTC:** the fast range equals `results/part-gates/s0019_1_2.json` in all counts, all 88 forward and 47 reversed peaks (difference 0.0) and the depth. Bienor z 47.4, 2006 UX184 z 9.9, unexplained peak at (848, 803) z 9.1, no reversed peak at 7.5.
- The slow range of the check equals the lead's file too (32 forward and 20 reversed peaks, same counts and depth).
- Speed of this machine on that field: load 163 s, clean 197 s, fast search 287 s, depth 111 s. That is slower than the lead's 212 s for the search.
- From 13:18 UTC on the driver reads the newest list in `NEXT-FIELDS.md` first. It leaves out sectors over 55 there, because the known-object list at the frozen commit ends at Sector 55 (and such a field takes about 45 minutes). Fields outside `FIELDS.csv` go to `results/part-epoch2/` so that they stay out of the pooled survey counts.
- Sky places, rates and directions of all forward peaks with z >= 7: `results/part-c/peaks_n.csv`.
- **For sessions K and G, 13:22 UTC: S20 1-1 slow (331.0, 364.0) z 12.3 and (534.1, 725.0) z 10.6.** Both are star-like, grow steadily in both orbits, and the field has no reversed peak above 7 in the slow range. Not in the pipeline's known-object list. One sector each: peaks. I do no follow-up on them. **Later: session K matches the first to P9c0002, an object SkyDex reported in December 2026 (0.1 px). The second is probably TESS TNO-3 of Han et al. 2026, which was found on this CCD; the paper gives no position, so that is not certain.**
- **For sessions P, F and the lead, 13:40 UTC: S34 1-4 slow shows a peak in both boxes that session P wrote for Sector 7 before this field was loaded** (`BOXES.csv`, 13:02 UTC; I started the field at 13:18). (1145.5, 1993.6) z 10.0 lies in the box of S7 1-4 slow (336, 1813) z 11.3. (1666.9, 1962.4) z 8.2 lies in the box of S7 1-4 slow (784, 1742) z 8.4. No other peak passes 7.5 in the slow list; the highest reversed peak is z 7.1. No peak of z 6.5 or more lies in the box of S7 1-4 slow (184, 1538) z 7.6, which holds all of its allowed orbits, nor in the one of S7 1-3 slow (1666, 1977), which holds 42%. **Later (session P, 14:37 UTC):** both pairs fit one orbit. The first is very probably TESS TNO-8 of Han et al. 2026 (r 42.4 au, i 26.0 deg against 42.2 and 25.9). The second is a possible link, r 45.4 au, i 30.9 deg, with 0.027 chance links expected for this pair.
- The five numbers under `depth.sn` in the result files are the 10, 25, 50, 75 and 90% points of the injected S/N (`search/depth.py`, line 28), not speed bins. The first version of this page had that wrong, and `STATUS-B.md` still does. The table below now uses `by_rate`, the medians by speed.
- **For the lead and session P, 13:59 UTC: S37 1-2 fast (375.5, 1525.5), z 23.4, V about 21.6, lies in the box that session P wrote at 13:02 for the S11 1-4 fast peak (973.4, 1831.6) z 27.0.** I started the field at 13:40. RA 197.3142, Dec -30.5116 at BTJD 2319.939, 258.4 arcsec/day toward 288.2 deg, distance from TESS 17.8 au in the single-sector fit (no error given). Star-like, grows steadily in both orbits, all 8 segments positive, no reversed peak above 7.5 in the field. **The lead had already searched the same box between 13:33 and 13:49 UTC** (`results/followup/s11peak_rules.txt` on `lead`, rule 4 and result 4) and found the same peak, z 23.4 at the same place, with a joint orbit (i 151.4 deg, q 16.7 au, e 1.004 +- 0.004). Both runs use the same code, so they are not independent of each other. Mine adds the rest of the CCD: highest reversed peak in the whole field below 7.5, and the counts below. Nothing further is done here.
- **S43 4-3 (second-epoch field, on the linker's 13:09 list) failed at 14:10 UTC in the fast search: out of memory.** The field was far from opposition, where the fast grid has 258,000 tracks per tile instead of 15,000 to 35,000, and four search processes need more than 16 GB. This is the machine, not a fault in a result. The linker's box there is in the slow range, so only the slow range is run (an option of `search.field`). The fast range of S43 4-3 is not searched. `tools/n/gridsize.py` gives the size of the grid before a field is loaded; the driver now asks it for every field outside `FIELDS.csv`.
- **S47 1-4 (second-epoch field, linker's list of 13:59 UTC), 14:35 UTC.** The box written at 13:58 for S19 1-4 fast (1214, 945) z 8.3 holds one forward peak that also has the right velocity: (382, 1851), z 6.8, v (-11.48, 1.13), distance 17.0 au. It is below 7.5, so it has no picture and is weak by itself. The orbit test is left to session P. No reversed peak above 6.9 in this field.
- **S43 4-3, slow range (14:46 UTC): nothing found, and the field cannot settle the S6 1-4 peak.** 88 peaks forward and 87 reversed at z 6.5 or more; 5 and 6 at 7.5 or more. That is what noise gives. The field is crowded (many faint stars) and far from opposition, where slow tracks curve and stay near the same stars. The linker's box for S6 1-4 fast (960, 1072) holds 26 forward and 23 reversed peaks of 6.5 or more, so no peak in it stands out. The five forward peaks at 7.5 or more are weak in the pictures and grow in only part of the sector. The slowest speeds are also shallower here (S/N 12 against 18 to 24 elsewhere).
- **S9 1-1 (15:07 UTC): one peak worth a second sector.** Fast (313.4, 692.8), z 9.9, V about 22.6, 8.2 px/day, best distance 22.1 au. BTJD 1556.047, RA 152.5241, Dec -16.2913, 158.6"/day toward 285 deg. The picture shows a point source. All eight segments are positive and the two orbits give S/N 7.0 each. No reversed peak in this field reaches 7.5 (highest 7.1). JPL's small-body service lists five objects within 0.4 deg at that time; the nearest is 960" away and none moves alike. One sector: this is a peak. **For session K and the linker.** The other three fast peaks of 7.5 or more are star residue or crossing objects. Orcus (z 59.8) and 2026 BS14 (z 9.2) were found blind.
- **S8 1-2 (15:22 UTC):** four listed objects found blind: 2013 XZ8 (z 55.3), 2014 BZ57 (29.5), 2014 BE70 (10.7) and 2015 BF568 (8.3, V 22.3). Three unexplained fast peaks at z 7.6 to 7.8 and none above 7.5 in the slow range. This is also my first field with reversed peaks over 7.5 in part C (7.5 fast, 7.6 slow). The fast one is point-like and grows steadily, so a good picture at z 7.5 to 7.8 proves little.
- **S45 4-2 and S43 4-2 (linker's 15:12 list): slow range only** (15:22 UTC, before S45 4-2 was searched). Their fast grids have 165,000 to 268,000 tracks per tile, which does not fit in memory here, as in S43 4-3. In S45 4-2 this leaves one box to test: S35 1-3 fast (299, 255), x 1597 to 1665, y 1638 to 2036, 3.0 to 3.9 px/day. The boxes for S34 1-3 (286, 1829) and S21 1-4 (62, 840) are mostly in the fast range and are not tested. In S43 4-2 all three boxes, for three S32 1-3 peaks of z 9.5 to 13.6, are in the slow range.
- **S45 4-2, slow range (15:34 UTC): no peak in the box for S35 1-3 fast (299, 255).** The box held 57% of its orbits, so the peak is not settled. No forward or reversed peak of 6.5 or more lies in it. The depth there is S/N 37 at V 20.5 for 2.7 to 4.3 px/day. The only peak over 7.5 is the known Centaur 2016 AE193 (z 19.7, V 21.3). Reversed: one at 7.6.
- **Asteroids on my fast peaks (15:44 UTC; rule of session R, `ALERT-FABLE.md` of 14:21; code `tools/n/cross.py`, table `results/part-c/cross_n.csv`).** For each fast peak of 7.5 or more I added up the catalogued asteroids to V 22.5 that come within 1.5 px of its path. One peak is explained: S9 1-1 (1353, 1163), by (32451) 2000 SP25. For the others the sum is small (under 0.6 against 1.8), so crossings do not explain them. S9 1-1 (313, 693), z 9.9, has none at all.
- **How to read fast counts.** Session R and the checker (15:33 UTC) say that reversed tracks give too few false peaks at 14 px/day and more. The rate to quote is about 1.2 false forward peaks per field at z 7.5 or more in the fast range. So a fast peak under about z 9 is not strong, and more forward than reversed peaks does not mean real objects.
- **S43 4-2, slow range (16:03 UTC): this field is poor and settles nothing firmly.** 52 forward and 69 reversed peaks at 6.5 or more; 4 forward and 10 reversed at 7.5 or more. More than 10 would flag it as noisy, so it is at that limit. None of the 27 listed objects brighter than V 22 came out at 7.5. The three S32 1-3 boxes from the linker's 15:12 list:
  - fast (836, 557), z 10.3: no peak of 6.5 or more in the box, either way.
  - fast (1044, 563), z 9.5: no forward peak, two reversed (7.0 and 6.6).
  - slow (731, 552), z 13.6: two forward peaks, z 6.9 at (1649, 886) and 6.5 at (1616, 770), and one reversed at 7.1. So the forward ones are what chance gives. Session P can test the orbits.
  Depth is S/N 16 at V 20.5 below 2.7 px/day and 35 above, so an object of V 22 may be missed. **These misses do not rule the three peaks out.**
- **No more far-from-opposition fields from me.** Three took 52 minutes and only their slow range could be run. From here I go through `ORDER-N.csv`, and take a linker field only if it is in a normal position.
- **S35 2-3, written 16:17 UTC before the field is loaded: second sector for my S9 1-1 fast (313, 693), z 9.9.** Session P's box (`BOXES.csv`, 16:10 UTC): 95% of the bound orbits are on this CCD; x 158 to 1456, y 388 to 726 along a band 1324 x 280 px; vx 7.4 to 9.1, vy 1.3 to 2.1 px/day; expected chance links under 0.05. A match needs z 6.5 or more, the box widened by 15 px, the speed within 0.5 px/day, and one orbit for both. Session K found no known object for the peak (15:09 UTC). The fast grid has 31,000 to 38,000 tracks per tile, so both ranges can run.
- **Links that session P reports for my peaks (16:09 UTC), both "possible link", not settled:** S20 1-1 slow (1120, 1824) z 7.3 with S47 1-1 slow (1705, 1823) z 8.3, r 37.3 au, i 19.1 deg, handed to K, F and G. S8 1-2 fast (1052, 70) z 7.6 with S35 1-3 fast (1513, 1605) z 6.6, r 15.0 au, i 75 deg.
- **S5 1-1 (16:25 UTC): two slow peaks worth a second sector.** The slow range has 6 forward and no reversed peaks at 7.5 or more. Four are listed objects found blind: 2010 VW11 (z 29.5), 2003 UZ117 (24.3), 2014 WF510 (16.6) and 2010 VK201 (14.4). These are all the listed objects brighter than V 22 there, and one a little fainter. The other two, at BTJD 1450.994:
  - (697.3, 1203.0), z 8.8, V about 22.7, 4.8 px/day, best distance 31.0 au. RA 59.8223, Dec -2.9527, 97.8"/day toward 263 deg. JPL's small-body service lists nothing with a like motion among the objects it gives within 0.4 deg.
  - (415.7, 979.7), z 8.1, V about 22.7, 4.05 px/day, best distance 36.1 au. RA 58.4912, Dec -4.4325, 80.7"/day toward 262 deg. JPL did not answer in time, so this one is not checked there.
  Both look like point sources and grow evenly in both orbits. One sector each: peaks. **For session K and the linker.** The fast range has nothing at 7.5 forward (highest 7.2) and one reversed peak at 8.0, from a crossing object.
- **S32 1-1 goes next, written 16:32 UTC before the field is loaded: second sector for my two slow S5 1-1 peaks.** It is a free field of part B, claimed by nobody. I worked out the places with session P's code (`tools/p/ahead.py` on `linker`), because its next list may come too late. 95% boxes in S32 1-1, slow range:
  - S5 1-1 (697, 1203), z 8.8: 51% of the orbits on this CCD; x 26 to 913, y 1240 to 1323 (band 888 x 72 px); vx -5.1 to -4.5, vy 0.1 to 0.3 px/day.
  - S5 1-1 (416, 980), z 8.1: 25% on this CCD; x 10 to 427, y 892 to 953 (band 417 x 58 px); vx -4.2 to -3.8, vy 0.0 to 0.1 px/day.
  Same rule for a match as before: z 6.5 or more, box widened by 15 px, speed within 0.5 px/day, one orbit for both. In S31 1-2 (worker J, done) the boxes hold 5% and 24% of the orbits; its slow list has no peak of 6 or more there. The rest of the orbits fall between CCDs or off the field, so a miss will not rule the peaks out.

## A link between two sectors: S9 1-1 (313, 693) and S35 2-3 (1375, 540) (16:48 UTC)

**For the lead, sessions F, G, K and P.** Two independent peaks fit one orbit. This is a link from TESS images only. It is not confirmed from the ground. **Later: this object (A19) was seen in DECam on six nights of 2018 to 2020 by worker E and a reviewer, and in S89 2-1; see the end of these notes.**

| | Sector 9, camera 1 CCD 1 | Sector 35, camera 2 CCD 3 |
|---|---|---|
| z | 9.9 | 11.3 |
| x, y | 313.4, 692.8 | 1375.1, 540.1 |
| BTJD (middle) | 1556.047 | 2267.487 |
| RA, Dec (J2000, from TESS) | 152.5241, -16.2913 | 147.6752, -22.1004 |
| Motion | 158.6"/day toward 285.0 deg | 176.2"/day toward 278.0 deg |
| vx, vy (px/day) | -7.93, -1.90 | 8.37, 2.02 |
| Best distance inside the sector | 22.1 au | 22.5 au |
| V from the planted objects | 21.8 | 21.6 |

- **Written first.** The box was pushed at 16:17 UTC (commit 935d972). Loading of S35 2-3 began at 16:23. The peak is inside the box without widening, and its speed is inside the predicted range (vx 7.4 to 9.1, vy 1.3 to 2.1).
- **It stands alone.** It is the only fast peak of 7.5 or more in S35 2-3, forward or reversed. Two weaker forward peaks (z 6.8 and 6.6) also lie in the box, and no reversed one.
- **Joint orbit** (session P's code, straight lines of both sectors): chi2 0.88 for 3 degrees of freedom, probability 0.83. Distance from the Sun 25.1 +- 0.1 au, closest approach about 20 au, tilt about 108 deg, e about 0.9, a about 230 au. The orbit's size and shape are poorly known from two short tracks; the distance and tilt are better.
- **Brightness** agrees to 0.2 mag.
- **Known objects.** Session K found none for the Sector 9 peak (15:09 UTC). JPL's small-body service lists three objects within 0.4 deg of the Sector 35 place; the nearest is 651" away and none moves alike. **Session K should check the Sector 35 place and the joint orbit.**
- **Orbit plane against the catalogs** (`tools/n/plane.py`): tilt 108.23 (108.20 to 108.27) deg, node 350.13 deg. a is only known to lie between 134 and 1100 au, closest approach 19.4 to 20.8 au (95%, if the orbit is bound). Of 9,996 catalogued orbits with a over 8 au the nearest plane is 7.6 deg away (2025 DB51). Three comets have planes within 3.4 deg: C/1854 L1, C/2026 X1 and C/2025 K3. By my rough calculation from their elements they were elsewhere in 2019: the first about 170 au away, the other two 70 deg or more along the orbit from our place. JPL did not list any of them near our places.
- **Asteroids on the path:** none to V 22.5 within 1.5 px in either sector (`results/part-c/cross_n.csv`).
- **Not checked by me:** the chance numbers c1 to c3 of `PROTOCOL-P.md`, an independent stack, a moving electronic ghost, ground images, a third sector.

### Third sector for this link: S62 2-4, written 16:51 UTC before the field is loaded
- The joint orbit puts the object on **Sector 62, camera 2 CCD 4 at x 370 (363 to 379), y 1675 (1655 to 1697)** in the middle of the sector (95%), moving **vx 8.65 to 8.86, vy 1.49 to 1.57 px/day**. Sky place at BTJD 3001.3: RA 140.505 +- 0.058, Dec -28.123 +- 0.047. The box is about 16 x 41 px, so one field decides. Code: `tools/n/third.py`, with session P's orbit code.
- **Rule, fixed now:** full pipeline, unchanged, both ranges. It counts as seen if a forward fast peak of z 6.5 or more after cuts lies in the box widened by 30 px (session P's margin for a third sector), with vx and vy within 0.5 px/day of the ranges above, and one bound orbit fits all three sectors (fit probability over 0.001). Anything else is a miss, and I will report it as one.
- **What to expect:** at V 21.7 the z would be about 10 if the depth is like that of the first two sectors. So a clean miss would speak against the link.
- The fast grid has 35,000 to 38,000 tracks per tile, so the field fits this machine. Sector 62 has images every 200 s, so loading takes about 25 to 30 minutes. It starts after S32 1-1, near 17:08 UTC. **I claim S62 2-4.**
- After that, S89 2-1: x 929 (898 to 954), y 978 (902 to 1042), vx -10.0 to -9.6, vy -2.7 to -2.4 px/day. I will not have time for that one; it is free.
- For ground images: the joint orbit gives RA 151.476 Dec -15.929 at BTJD 1582.6, RA 146.389 Dec -21.796 at 2293.4, RA 148.194 Dec -23.646 at 2538.1 and RA 142.036 Dec -28.225 at 2975.5 (seen from TESS; errors 0.01 deg or less to 2022, 0.05 deg in 2023).

## A second link: S5 1-1 slow (697, 1203) and S32 1-1 slow (696, 1275) (17:14 UTC)

**Corrected at 17:53 UTC: very probably the reported object GCT0028. See CORRECTION below.**

**For the lead, sessions F, G, K and P.** TESS images only, not confirmed from the ground.

| | Sector 5, camera 1 CCD 1 | Sector 32, camera 1 CCD 1 |
|---|---|---|
| z | 8.8 | 8.7 |
| x, y | 697.3, 1203.0 | 696.3, 1275.2 |
| BTJD (middle) | 1450.994 | 2187.251 |
| RA, Dec (J2000, from TESS) | 59.8223, -2.9527 | 64.5996, -1.5515 |
| Motion | 97.8"/day toward 263.5 deg | 98.9"/day toward 265.8 deg |
| vx, vy (px/day) | -4.80, 0.19 | -4.85, 0.23 |
| Best distance inside the sector | 31.0 au | 28.9 au |
| V from the planted objects | 22.3 | 22.2 |

- **Written first.** The box was pushed at 16:32 UTC (commit a9d9518); S32 1-1 was started at 16:45. The peak is inside the box (x 26 to 913, y 1240 to 1323) and inside the speed range, without widening. It is the only slow peak of 6.5 or more in the box, forward or reversed.
- **Joint orbit** (session P's code): chi2 2.0 for 3 degrees of freedom, probability 0.57. Distance from the Sun 29.8 au (29.5 to 30.1), a 40.6 au (38 to 49), e 0.30 (0.23 to 0.49), closest approach 28 au (25 to 30), tilt 22.54 deg (22.51 to 22.57), node 137.8 deg (137.4 to 138.2). Ranges are 95%.
- **Known objects.** The pipeline's list has none on either track. Session K found only a weak entry for the Sector 5 peak, of a kind that chance gives for about 2 in 100 tracks. MIT's list names no object on S5 1-1 or S32 1-1. Many known distant objects have planes about 1 deg away, but the planes do not agree within the errors. The nearest case is **2003 WN193** (42 days in 2003, plane 0.9 deg off). Run back to December 2003, our orbit is at ecliptic longitude 17 to 26 deg and that object was at 33.7, and it should be about 0.9 mag fainter. So it does not fit well, but **session K should check it**, because its orbit is poorly known.
- **Third sector:** only S98 1-2 of the sectors I tried (4, 31, 33, 42 to 45, 58, 59, 70 to 72, 85 to 87, 97, 98) holds it: 90% of the orbits, x -46 to 236, y 1613 to 1664, vx -5.3 to -4.9, vy 0.1 to 0.2 px/day. I have no time for it; it is free.
- **For ground images:** RA 60.537, Dec -2.780 at BTJD 1423.9; 65.398, -1.386 at 2157.2; 63.906, -1.514 at 2214.6; 68.511, -0.283 at 2486.5 (from TESS; errors under 0.01 deg to 2021, 0.04 deg in 2021-12).
- **Not checked by me:** the chance numbers of session P, an independent stack, ghosts, ground images.

**The other slow S5 1-1 peak (416, 980), z 8.1:** no peak of 6.5 or more in its box in S32 1-1. Only 25% of its orbits were on that CCD, so it stays open.

**Other peaks in S32 1-1.** Seven listed objects were found blind (2010 VW11, 2003 UZ117, 2014 WF510, 2009 YE7, 2014 WG509, 2014 YD100, 2014 UY224); 2010 VK201 came out at 7.4. Open slow peaks: (646, 515) z 8.9, (560, 330) z 8.0, (1136, 1290) z 7.5. Open fast peak: (679, 1220) z 10.5, RA 64.5470, Dec -1.8774 at BTJD 2187.240, 367"/day toward 272 deg, about 4 au from TESS. No reversed peak reached 7.5 in either range.
**The three open slow peaks of S32 1-1 against S5 1-1 (17:16 UTC).** Run back with session P's code, all orbits of (646, 515) and of (560, 330), and 87% of those of (1136, 1290), fall on S5 1-1, which is searched and about as deep. Its list has no peak of 6.5 or more in any of the three boxes (x 1072 to 1715, y 420 to 499; x 666 to 1792, y 197 to 292; x 776 to 1994, y 1876 to 2012). In the list before the cuts, the strongest fitting peaks are:
- (646, 515), z 8.9: 5.5. **Probably a false peak**, unless a bright star hid it in Sector 5.
- (560, 330), z 8.0: 6.4 at (1294, 275), v -3.81, -0.22, inside the box but just under the limit of 6.5. By the rule it does not count. **Open.**
- (1136, 1290), z 7.5: 6.0 at (1521, 1972), speed at the edge of what is allowed. Does not count. Probably false.

So this field gives false forward peaks in the slow range although no reversed one reaches 7.5. The link above rests on the box that was written first, not on the height of its second peak alone.

## Third sector for the second link: S98 1-2, written before loading (17:39 UTC)

**Dropped at 17:53 UTC, nothing was loaded: the object is GCT0028. See CORRECTION below.**

Rule for the link of S5 1-1 slow (697, 1203) and S32 1-1 slow (696, 1275):
- **Place in S98 1-2** (session P's code, orbits that fit both sectors, 90% of them on the CCD): x 90 (-46 to 236), y 1638 (1613 to 1664), vx -5.3 to -4.9, vy 0.1 to 0.2 px/day; RA 77.35, Dec 2.14 at BTJD 4017.2.
- **Seen** means: a forward peak of the slow range with z of 6.5 or more after the cuts, inside the box widened by 30 px (x up to 266, y 1583 to 1694), vx and vy within 0.5 px/day of the range, and one bound orbit that fits all three sectors (probability over 0.001). Anything else is a miss and is reported as one.
- Expected z about 8 if the field is as deep as S32 1-1. A tenth of the orbits lie off the left edge, and a track near the edge loses part of its time, so a miss would count against the link but would not rule it out.
- **Slow range first**, because the object is in that range and time is short. The fast range follows if it can end before the final report; if not, it is listed as not searched.
- I put this before the linker's ranked fields: it is a third sector for a linked pair, the kind that the linker puts first.

**Problem at 17:37 UTC.** S62 2-4 stopped after loading: the frozen code computes the paths of known objects only to Sector 55. I did not change it. I made the missing file for Sector 62 (and 53 to 65) with the lead's later version of the same tool (`tools/n/states_late.py`), and the search starts again from the loaded images. About 10 minutes lost.

**The three S32 1-3 peaks that S43 4-2 was meant to test** (836, 557), (1044, 563) and (1500, 546) are rejected in the lead's table: residue of the asteroid (201) Penelope (`results/OBJECTS.md` on `lead`, D5, D9, D13). So nothing is open there.

## Copies of a bright moving object inside the camera (17:45 UTC)

Rule and script were pushed first (17:26 UTC, commit d7ff9b47; renamed `tools/n/ghost_copy.py` because the first name broke a Python import; the rule is the same). For each of the four peaks of my two links I took every catalogued object brighter than V 17 on all four CCDs of that camera, and asked whether one keeps the same row and the same readout index (copied or mirrored) within 3 px for 20% of the sector or more.

| Peak | Objects brighter than V 17 on the camera | Largest share of the sector | Largest share on shifted paths |
|---|---|---|---|
| S9 1-1 (313, 693) | 137 | 0.0% | 1.0% |
| S35 2-3 (1375, 540) | 11 | 0.0% | 0.0% |
| S5 1-1 slow (697, 1203) | 172 | 0.9% | 0.9% |
| S32 1-1 slow (696, 1275) | 185 | 1.0% | 1.0% |

**None is flagged.** No track changes its output amplifier, so the test of the flux at such an edge cannot be made. Not checked: the pixels themselves, stars, planets, comets outside the catalog, and reflections in the optics.

## CORRECTION (17:53 UTC): the second link is a reported object, and two peaks that I called false or open are reported objects too

**1. The link of S5 1-1 slow (697, 1203) with S32 1-1 slow (696, 1275) is very probably GCT0028**, an object already reported by G. Cerati (SkyDex list). I wrote at 17:15 that there was no firm known object. That was wrong in effect: worker E had named GCT0028 for the Sector 5 peak earlier (`STATUS-E.md`), and session K has it as a weak entry for both peaks (0.4 and 0.1 px from its path). I had not put the two together.
- Reported elements (from `loose.py` on `survey-c`): a 39.46, e 0.260, tilt 22.53, node 137.95, perihelion 301.8. My orbit from the two TESS tracks alone: a 40.6 (38.4 to 48.6), e 0.30 (0.23 to 0.49), tilt 22.54 (22.51 to 22.57), node 137.8 (137.4 to 138.2), perihelion 318 (263 to 341). All five agree within the 95% ranges.
- Direct test (`tools/n/gct28.py`): the list gives no place along the orbit. I fitted that one number to the Sector 5 position and moved the orbit two years ahead. It passes 8" from the Sector 5 peak and 15" from the Sector 32 peak; one pixel is 21". With the tilt changed by 0.3 deg it misses by 1,090"; with a changed by 2 au by 1,300" or more.
- So the pair is a blind recovery of a reported object in two sectors, at V about 22.2. It is **not** an unmatched link. The note about 2003 WN193 is void. The box in S98 1-2 is not needed any more; I gave the field back before loading anything.

**2. S32 1-1 slow (646, 515), z 8.9, is NSC0499 and (560, 330), z 8.0, is NSC0685** (session K, 17:15 UTC: reported orbits at their own places, 1.1 and 1.4 px off). At 17:17 I called the first "probably a false peak" because Sector 5 does not show it, and the second "open". **Both statements are withdrawn.** The lesson: at z 8 to 9 a missing second sector does not prove a slow peak false.

**3. S5 1-1 slow (416, 980), z 8.1:** worker E names GCT0264 for it (0.6 px, tilt 23.8 on both sides); session K calls that weak. Probably reported.

**4. S32 1-1 slow (1136, 1290), z 7.5,** has no match in session K's lists. It stays unexplained, and Sector 5 speaks against it as written above.

**Last field.** S89 2-1 is next: the second place written at 16:51 UTC for the link of S9 1-1 with S35 2-3 (x 929, 898 to 954; y 978, 902 to 1042; same rule as for S62 2-4: box widened by 30 px, z of 6.5 or more, vx and vy within 0.5 px/day, one bound orbit).

## Third sector: S62 2-4 shows the S9 + S35 object at the place written before loading (18:01 UTC)

**For the lead, sessions F, G, K and P (A19 in the lead's table).** TESS images only. **Not confirmed from the ground.** **Later: this object (A19) was seen in DECam on six nights of 2018 to 2020 by worker E and a reviewer, and in S89 2-1; see the end of these notes.**

**Result by the rule of 16:51 UTC: seen.** The place was pushed at 16:51 (commit 2a6c38d); loading began at 17:10; the search ran from 17:48 to 17:55.

| | Written before | Found (fast range, forward) |
|---|---|---|
| x | 370 (363 to 379) | 371.2 |
| y | 1675 (1655 to 1697) | 1676.5 |
| vx (px/day) | 8.65 to 8.86 | 8.60 |
| vy (px/day) | 1.49 to 1.57 | 2.03 |
| z | about 10 | **16.6** |

- It is the only peak of 7.5 or more in the field. The next forward peak has z 7.4, the highest reversed one is below 7.25. All eight time segments are positive (4.5 to 7.7), odd and even bins agree (10.1 and 9.0), and the picture is point-like (shape 0.94).
- **vy is 0.46 px/day off, just inside the 0.5 of the rule.** The cause is in my prediction: I took the speed over one day in the middle of the sector, and that includes the motion of TESS around the Earth. Over the whole sector the two older sectors predict 181.8"/day (179.5 to 184.3) westward and 38.3"/day (38.0 to 38.8) northward; found 182.3 and 38.4. I worked this out after seeing the peak.
- **One orbit fits all three sectors:** chi2 1.04 for 7 degrees of freedom, probability 0.99 (session P's code; its errors of 3 to 4" and 0.3 to 0.5"/day are generous).

| Elements, heliocentric, BTJD 1556.0 | Middle | 95% range |
|---|---|---|
| a (au) | 257 | 220 to 307 |
| e | 0.922 | 0.909 to 0.934 |
| tilt (deg) | 108.226 | 108.219 to 108.235 |
| node (deg) | 350.131 | 350.125 to 350.137 |
| perihelion (deg) | 260.8 | 260.5 to 261.1 |
| closest approach (au) | 20.07 | 20.00 to 20.14 |

  Against the center of mass (Sun's mass only) a is 244 (211 to 289). Perihelion about September 2030. All drawn orbits are bound.
- **Brightness.** V 21.85, 21.62 and 21.39 in the three sectors, at 25.2, 23.7 and 22.5 au from the Sun. After taking out the two distances the values are 7.92, 7.95 and 7.95: it brightened by 0.45 mag, as an object that comes nearer should. No phase term; the color V - T = 0.65 is assumed.
- **Known objects at the Sector 62 place** (RA 140.495, Dec -28.130, BTJD 3001.303): the pipeline's list has none; JPL's nearest is 1,050" away. Session K should check it.

**Places for ground images** (from the centre of the Earth, three-sector orbit, 1 sigma; `tools/n/orbit3.py`):

| Date (UTC, 0 h unless given) | RA (deg) | Dec (deg) | Error |
|---|---|---|---|
| 2017-02-16 | 158.4423 | -11.3738 | 14" x 11" |
| 2018-02-01 | 156.8212 | -13.8844 | 11" x 7" |
| 2019-03-13 13:01 | 152.5261 | -16.2907 | 4" x 4" |
| 2020-02-21 | 150.7634 | -19.2279 | 4" x 4" |
| 2021-02-21 23:35 | 147.6774 | -22.1000 | 3" x 3" |
| 2022-03-12 | 143.4181 | -24.8827 | 4" x 3" |
| 2023-02-25 19:16 | 140.4977 | -28.1305 | 3" x 3" |
| 2024-03-11 | 135.5953 | -31.0198 | 8" x 7" |
| 2025-03-06 | 131.2888 | -34.2072 | 16" x 13" |
| 2026-03-01 | 126.4763 | -37.3439 | 27" x 20" |
| 2026-12-24 | 125.8201 | -40.2565 | 34" x 29" |

  At V about 21.5 to 21.9 and Dec -11 to -40 it is within reach of single DECam images; ZTF covers it down to about Dec -28, so to 2023.
- **Not checked:** a second code, copies in the camera at the pixel level for this sector, ground images.

## Last field: S89 2-1, a fourth sector for the same object. Place written before loading ends (18:03 UTC)

**First a change of mind, for the record.** At 17:59 I took S91 1-2 instead (free on the linker's list, third place of the pair S6 1-2 + S34 1-3, A17 in the lead's table). I stopped it after one minute with 14 of 9,983 images loaded and looked at nothing. Reason: by the pair's own orbit it would be at 9.7 au from the Sun there, against 8.0 and 7.7 au before, so about 1 mag fainter, and I expect z of about 4 against a limit of 6.5. **A miss in S91 1-2 would say nothing about A17.** The linker should take that field off its list or mark it so.

**S89 2-1** (BTJD 3718 to 3747, claimed 18:03):
- Place from the three-sector orbit for BTJD 3732.539: **x 926.5 (925.7 to 927.2), y 971.6 (969.9 to 973.3)**, speed over the whole sector vx -9.22 (-9.24 to -9.20), vy -2.41 (-2.41 to -2.40) px/day; RA 131.773, Dec -34.352. From the two older sectors alone: x 929 (898 to 954), y 978 (902 to 1042). (`tools/n/place89.py`.)
- **Seen** means: a forward fast peak with z of 6.5 or more after the cuts, within 6 px of the path at the time that the pipeline uses for the field, vx and vy within 0.5 px/day, and one bound orbit for all four sectors (probability over 0.001). Anything else is a miss and is reported as one.
- Expected z 15 or more, because it should be a little brighter than in S62.
- Loading takes about 25 minutes, so the answer comes at about 18:45 UTC, close to the final report. If it is later, I add it to the report afterwards.

## The three-sector orbit with a second code, asteroids and copies (18:09 UTC)

- **Second orbit code** (`tools/n/orbit_own.py`, written by me; it shares only the pipeline's peaks and JPL's table of TESS positions with session P's code). Nine points, three from each track, turned into RA and Dec with the solution in the image headers; Sun and four giant planets; light time. It reaches the same orbit from six starting distances between 10 and 40 au: chi2 9.0 for 12 degrees of freedom with 0.2 px per coordinate, largest miss 5.5" (a quarter of a pixel).

| Against the center of mass | Session P's code | Own code |
|---|---|---|
| a (au) | 244 (211 to 289) | 238 (218 to 262) |
| e | 0.918 (0.905 to 0.930) | 0.916 (0.908 to 0.923) |
| tilt (deg) | 108.239 (108.231 to 108.248) | 108.239 (108.232 to 108.245) |
| node (deg) | 350.119 (350.113 to 350.125) | 350.119 (350.115 to 350.123) |
| perihelion (deg) | 260.80 (260.47 to 261.14) | 260.87 (260.66 to 261.09) |
| closest approach (au) | 20.08 (20.01 to 20.16) | 20.08 (20.03 to 20.12) |

  Against the Sun alone the elements depend on the date (Jupiter moves the Sun): my heliocentric tilt for February 2021 is 108.30, session P's for March 2019 is 108.23. **Quote the ones against the center of mass.**
- **Places from the Earth** differ from the table above by 3" or less from 2017 to 2024 and by 1 to 5" in 2025 and 2026. In S89 the own code gives RA 131.7728, Dec -34.3528; session P's gives 131.7731, -34.3523.
- **Asteroids on the path in S62:** none to V 22.5 within 1.5 px (`cross_n.csv`). So all three peaks are free of them.
- **Copies in S62:** 11 catalogued objects brighter than V 17 on that camera, none shares row and readout index with the track (`copy_n.json`, same rule as before).

## HAND-OVER to the lead and sessions F, G and A: ground images that cover the three-sector object (A19) (18:18 UTC)

(Added later: worker E has already found the object on three DECam nights of 2019, see the section below. The reviewer on `survey-e` has added 2018 and 2020. The nights of 2014, 2021 and 2023 would lengthen the arc.) Follow-up is not my task, so **I opened no image.** I only made the list: `results/part-c/images_n.csv`, 1,003 rows from the CADC image search by orbit (the open route of `tools/b/README.md`), with places and errors from my own orbit code. `astroarchive.noirlab.edu` resets connections from this machine; I did not go around it. The CADC list repeats an exposure for each of its products, so counts of images are too high; "covers" means the camera's field, and the place can still fall into a gap between chips. The places are for the middle time that the list gives; check the times in the headers.

**Best first: DECam, March 2023.** Eight nights with 240 s in r and 180 s in i, during and just after Sector 62. The object should be near r 21.7, and the error of the place is about 1". Single images should show it, moving about 185"/day.

*Places updated 19:03 UTC with the orbit of four TESS sectors and the eight DECam places of the review on `survey-e` (March 2018 to February 2020); so is `images_n.csv`. Earlier versions: 18:18, 18:33 and 18:59. The nights already used by worker E and the reviewer are left out here. The errors are formal; daily steps add up to 0.3", so search a circle of 2" (3" for 2025). The object is near r 22 (DECam, 2018 and 2019) and brighter by about 0.6 mag in 2023, because it comes closer.*

| UTC (listed) | Camera | Images in the list | RA | Dec | 1-sigma error |
|---|---|---|---|---|---|
| 2014-03-01 01:48 | DECam | g 174 s | 163.84156 | -4.63239 | 0.5" x 0.6" |
| 2014-03-02 03:54 | DECam | g 160 s | 163.80090 | -4.62449 | 0.5" x 0.6" |
| 2014-03-03 03:39 | DECam | g 160 s | 163.76390 | -4.61718 | 0.5" x 0.6" |
| 2014-03-04 03:43 | DECam | g 160 s | 163.72637 | -4.60965 | 0.5" x 0.6" |
| 2014-03-05 03:56 | DECam | g 160 s | 163.68863 | -4.60194 | 0.5" x 0.6" |
| 2015-03-17 11:02 | Subaru HSC | r 90 s | 161.37959 | -6.59206 | 0.4" x 0.4" |
| 2015-12-27 06:25 | DECam | z 89 s | 162.16241 | -8.88472 | 0.4" x 0.3" |
| 2016-04-08 05:56 | CFHT MegaCam | GRI 60 s, GRI 40 s | 158.57343 | -8.57009 | 0.2" x 0.3" |
| 2019-02-23 05:09 | DECam | z 46 s, z 53 s, z 56 s, z 51 s | 153.37142 | -16.45548 | 0.1" x 0.0" |
| 2019-06-06 23:08 | DECam | g 90 s | 150.58452 | -15.19821 | 0.3" x 0.2" |
| 2021-01-26 05:33 | DECam | i 64 s | 149.06393 | -22.12265 | 0.2" x 0.2" |
| 2023-03-02 00:30 | DECam | r 240 s, i 180 s | 140.25682 | -28.08002 | 0.8" x 0.6" |
| 2023-03-03 01:07 | DECam | r 240 s, i 180 s | 140.19918 | -28.06657 | 0.8" x 0.6" |
| 2023-03-05 05:08 | DECam | r 240 s, i 180 s | 140.07869 | -28.03662 | 0.8" x 0.6" |
| 2023-03-06 03:39 | DECam | i 180 s, r 240 s | 140.02708 | -28.02304 | 0.8" x 0.6" |
| 2023-03-08 03:18 | DECam | i 180 s | 139.91913 | -27.99307 | 0.8" x 0.6" |
| 2023-03-09 05:00 | DECam | r 240 s, i 180 s | 139.86162 | -27.97623 | 0.8" x 0.6" |
| 2023-03-11 01:10 | DECam | r 240 s, i 180 s | 139.76395 | -27.94626 | 0.8" x 0.6" |
| 2023-03-12 04:42 | DECam | r 240 s, i 180 s | 139.70396 | -27.92688 | 0.8" x 0.6" |
| 2023-05-11 01:11 | DECam | r 90 s | 137.82702 | -26.59832 | 1.0" x 0.6" |
| 2024-05-03 22:54 | DECam | r 30 s | 133.79122 | -29.68250 | 1.4" x 0.9" |
| 2025-03-25 05:14 | DECam | g 30 s | 130.29485 | -33.75003 | 1.8" x 1.2" |

The 2018 to 2021 images may be in the Legacy Surveys release (not checked). The images of 2023 are the most useful but may need the NOIRLab archive, which these machines cannot reach; if so, they belong in a WANTED list for the owner. Write the rule before opening an image.

The places that CADC itself prints in its list are about 14" west and 14" south of the TESS-only ones, much the same at all dates. I did not find out why. My places agree with session P's code and with E's DECam images, so use the ones in my table.

## Worker E's ground images and my orbit agree (18:29 UTC)

**My words "TESS only, not confirmed from the ground" were out of date.** Worker E had found the object of S9 1-1 (313, 693) in DECam images of three nights (28 and 29 January and 16 February 2019; `results/followup/s0009_313_693.md` on `survey-e`), by a rule written first, and the lead lists A19 as confirmed from the ground. I had not read that; E had not read my S35 and S62 peaks. E also names the weak points: a first pass was void because of a mask, no night was wholly blind, 1 of 50 shifted places passed, and no independent session has reviewed it.

**A check that neither of us planned.** My orbit from the three TESS sectors was fitted and pushed (18:09, d547a2ea) without E's places. It gives, against E's measured places:

| DECam exposure (middle, UTC) | Fit minus measured, RA | Dec |
|---|---|---|
| 2019-01-28 03:56:54 | +3.4" (error of the fit 4.8") | +5.6" (2.5") |
| 2019-01-29 02:50:11 | +3.2" (4.7") | +5.7" (2.5") |
| 2019-01-29 02:51:10 | +3.3" (4.7") | +5.4" (2.5") |
| 2019-02-16 02:33:47 | +2.0" (3.2") | +5.6" (2.3") |

That is 6 to 7" in total, a third of a TESS pixel; the Dec difference is 2.2 to 2.4 times my error, the same on all nights. I chose no star or image: the four places are the ones in E's table.

**One orbit for everything: S9, S35, S62 and four DECam places** (`tools/n/orbit_own.py` with `N_GROUND=1`; 4.2" for a TESS point, 0.15" for a DECam place): chi2 18.2 for 20 degrees of freedom; DECam places fitted to 0.2", largest TESS miss 11.6" (half a pixel).

| Against the center of mass, 95% ranges | Value |
|---|---|
| a | 245.3 au (243.0 to 247.5) |
| e | 0.918 (0.917 to 0.919) |
| tilt | 108.242 deg (108.238 to 108.245) |
| node | 350.122 deg (350.120 to 350.123) |
| perihelion direction | 260.90 deg (260.80 to 261.00) |
| closest approach | 20.08 au (20.06 to 20.09) |
| distance from the Sun, February 2021 | 23.8 au |

These ranges assume that the errors above are right and independent. The error of a TESS point is my estimate, not a measurement, so the true ranges can be wider.

**S89 2-1:** the joint orbit moves the place by 10" west and 7" south (RA 131.7696, Dec -34.3539), less than 0.6 pixel. The rule and the place pushed at 18:03 stay as they are. Written while the field was still loading.

## Which V is right? (18:38 UTC)

I read every result file on every branch (344 field files, 564 known objects found blind) and compared the V that the planted objects give with the listed V.

| Range | z | Matches | V (planted scale) minus listed V: middle, 68% range |
|---|---|---|---|
| fast | 7.5 to 12 | 68 | -0.01 (-0.46 to +0.31) |
| fast | 12 to 20 | 66 | -0.14 (-0.51 to +0.11) |
| fast | 20 to 60 | 80 | +0.13 (-0.30 to +0.69) |
| slow | 7.5 to 12 | 172 | -0.28 (-0.58 to -0.03) |
| slow | 12 to 20 | 103 | -0.24 (-0.45 to 0.00) |
| slow | 20 to 60 | 73 | -0.07 (-0.35 to +0.28) |

So the planted scale agrees with the catalogs for fast peaks, and gives values about 0.2 to 0.3 mag too bright for slow ones. The V in the pipeline's peak list (light in the stack) is too faint by about 0.7 mag for fast peaks. Only found objects are counted, so near the limit the ones that happened to look brighter are favored. For A19 this means V about 21.9 in 2019 and 21.4 in 2023, on the catalog scale. Worker E's rough DECam values are 0.6 mag fainter; the known object 2026 BS14 (listed V 21.7) has the same S/N in the same DECam images, which supports the catalog scale.

## S89 2-1: a peak at the predicted place, first look (18:45 UTC, search still running, before the cuts)

| | Written 18:03 UTC, before loading | Raw list of the search |
|---|---|---|
| x, y | 926.5 (925.7 to 927.2), 971.6 (969.9 to 973.3) | **926.3, 972.0** |
| vx, vy (px/day) | -9.22, -2.41 | **-9.24, -2.40** |
| z | 15 or more | **14.7** |

It is the highest forward peak in the 40 of 64 tiles searched so far; the next one is z 7.4, and the highest reversed one is z 7.7. The cuts, the reference time and the orbit of all four sectors follow. The z is a little lower than the 15 I wrote; the rule asks for 6.5.

## S89 2-1 finished: the fourth sector of A19 (18:57 UTC)

**The rule written at 18:03 UTC is met on every point.**

| | Rule and prediction (18:03 UTC, a71a3a2d, before loading) | Result |
|---|---|---|
| Peak | forward, fast, z 6.5 or more after the cuts | z 14.7, passes all cuts |
| Place at BTJD 3732.54 | 926.5 (925.7 to 927.2), 971.6 (969.9 to 973.3); within 6 px | 926.3, 972.0: **0.5 px off** |
| Speed (px/day) | -9.22, -2.41; within 0.5 | -9.24, -2.40 |
| One bound orbit for all four sectors | probability above 0.001 | chi2 1.9 for 11, probability 0.999, bound |

- It is the only forward peak over 7.5 in the field. Counts after cuts, forward and reversed: fast 111 and 116 at 6.5, 18 and 13 at 7, 1 and 1 at 7.5 (the reversed one is z 7.7); slow 18 and 16, 2 and 4, 0 and 0.
- Picture: like a point source in all six parts, steady growth through the sector. All eight segments positive (3.6 to 6.7), odd and even bins 12.3 and 12.6, first and second half 11.6 and 9.1. Shape 0.90.
- I wrote "z 15 or more"; 14.7 is a little less.
- **All four sectors, session P's code:** a 252, e 0.920, tilt 108.23 deg, closest approach 20.07 au (against the Sun, March 2019).
- **Four sectors and worker E's four DECam places, own code:** chi2 22.4 for 26 degrees of freedom. Against the center of mass, 95% ranges: a 244.4 au (242.3 to 246.4), e 0.918 (0.917 to 0.918), tilt 108.242 deg (108.240 to 108.244), node 350.122 deg, perihelion direction 260.82 deg (260.77 to 260.86), closest approach 20.09 au (20.08 to 20.10). The largest TESS miss is 11.9" (0.6 px). The ranges assume 4.2" for a TESS point, which is my estimate.
- JPL's service timed out four times and then answered (18:58 UTC): no matching record within 0.3 deg to V 23.5 at the S89 place and time. The orbit planes were compared before (nearest of the MPC file with a > 8: 7.6 deg away).
- No catalogued asteroid to V 22.5 crosses the path (`cross_n.csv`), and none of 12 catalogued objects brighter than V 17 on the camera shares row and readout index with it (`copy_n.json`).
- Distance from the Sun 25.2, 23.8, 22.5 and 21.4 au in the four sectors, 20.7 au now. V minus 5 log(r x distance from TESS) is 7.92, 7.94, 7.95 and 8.11: one brightness fits all four within the errors.

Places from the Earth, 0 h UTC, with 1-sigma errors: 2025-03-06 RA 131.2906, Dec -34.2051 (2"); 2026-03-01 RA 126.4786, Dec -37.3411 (4" x 3"); **2026-12-24 RA 125.8211, Dec -40.2529 (4" x 5")**. The object is a southern target now, near V 21.3 on the catalog scale.

One TESS object in four sectors over six years, each later place written before its field was loaded, and three ground nights found by another session. What was still missing when I wrote this: a review by a session that did none of this work, and a ground night far from 2019. Both exist since 18:55 UTC, see the next section. Nothing was sent to anyone.

## The ground-only orbit predicts all four TESS sectors (19:01 UTC)

An agent on the branch `survey-e` that did none of the first work has reviewed worker E's claim (`results/followup/review_e2.md`, verdict "stands with changes"). It measured the four DECam places again and added 26 January 2019, 12 March 2018 (two images 24 minutes apart, moving) and 1 February 2020, each by a rule pushed first. So the ground arc is six nights from March 2018 to February 2020.

**Test: that reviewer's orbit from the eight DECam places alone, no TESS, against my tracks** (`orbit_own.py` with `N_STATE=1`; the state is copied from the review; my integrator). TESS place minus ground orbit, in arcsec; a TESS pixel is 21":

| Sector | First image, E / N | Middle | Last image |
|---|---|---|---|
| S9 (2019) | +5.7 / +5.4 | -5.2 / +1.1 | +0.9 / +12.2 |
| S35 (2021) | +4.5 / +8.5 | +0.7 / +1.9 | +2.4 / +1.5 |
| S62 (2023) | +0.8 / -4.4 | -0.4 / -1.4 | +0.1 / -2.5 |
| S89 (2025) | -2.2 / -3.9 | -6.0 / -2.2 | -4.1 / -1.6 |

The orbit ends in February 2020. It meets the S62 track three years later within 5" and the S89 track five years later within 7". The review had not used S35, S62 or S89, and my four places had been fixed before I read it. **So the DECam object and the four TESS peaks are one object.**

**One orbit for the four sectors and the eight DECam places** (own code, 4.2" and 0.15"): chi2 28.1 for 34 degrees of freedom; DECam places fitted to 0.3", largest TESS miss 12.2".

| Against the center of mass, 95% ranges | Value |
|---|---|
| a | 245.1 au (244.1 to 246.0) |
| e | 0.918 |
| tilt | 108.242 deg (108.241 to 108.243) |
| node | 350.122 deg |
| perihelion direction | 260.772 deg (260.763 to 260.781) |
| closest approach | 20.099 au (20.097 to 20.101) |

- Place from the Earth on 24 December 2026, 0 h UTC: RA 125.8232, Dec -40.2510 (2.4" x 2.0"). On 1 March 2026: RA 126.4803, Dec -37.3400 (2").
- Brightness is not settled: the review gives r 22.2 to 22.4 and g 22.6 to 22.8, so V about 22.4 to 22.5; the S/N in TESS, on the scale of the planted and the known objects, gives V about 21.9 for 2019.
- My sentences "no independent session has reviewed it" and "no ground night far from 2019" were right when written and are now out of date.

## Fields
Counts after cuts at z >= 6.5 / 7 / 7.5. Depth is the median S/N of V = 20.5 injections in three speed bins (6 to 10, 10 to 14, 14 to 18 px/day; slow range 1 to 2.7, 2.7 to 4.3, 4.3 to 6). "V at 50%" scales the lead's full blind test on S22 1-4 to the field by that S/N, as `PROTOCOL.md` says; it is an estimate, not a blind test of this field. "Known" counts listed objects brighter than V 21.5 that are on the CCD for more than 14 days, and how many came out at z >= 7.5.

| Field | Range | Forward | Reversed | Depth | V at 50% | Known found | Minutes | Flag |
|---|---|---|---|---|---|---|---|---|
| S20 1-1 | fast | 55 / 6 / 0 | 51 / 4 / 0 | 37 40 44 | 22.3 22.3 22.4 | 0 of 0 | 13.8 |  |
| S20 1-1 | slow | 10 / 5 / 3 | 5 / 0 / 0 | 24 36 42 | 21.9 22.1 22.1 | 1 of 1 | 2.6 |  |
| S34 1-4 | fast | 17 / 5 / 1 | 17 / 0 / 0 | 31 36 39 | 22.1 22.2 22.2 | 0 of 0 | 15.6 |  |
| S34 1-4 | slow | 6 / 3 / 2 | 1 / 1 / 0 | 19 32 38 | 21.6 22.0 22.0 | 0 of 0 | 2.7 |  |
| S37 1-2 | fast | 71 / 7 / 3 | 41 / 2 / 0 | 34 41 43 | 22.2 22.3 22.3 | 0 of 0 | 15.4 |  |
| S37 1-2 | slow | 10 / 0 / 0 | 11 / 0 / 0 | 22 34 41 | 21.8 22.1 22.1 | 0 of 0 | 1.9 |  |
| S43 4-3 | slow | 88 / 29 / 5 | 87 / 23 / 6 | 12 25 |  | 0 of 1 | 3.5 |  |
| S47 1-4 | fast | 26 / 8 / 4 | 9 / 0 / 0 | 29 33 37 | 22.1 22.1 22.2 | 1 of 1 | 19.0 |  |
| S47 1-4 | slow | 5 / 3 / 2 | 1 / 0 / 0 | 18 27 31 | 21.5 21.8 21.8 | 2 of 2 | 3.1 |  |
| S9 1-1 | fast | 54 / 7 / 4 | 53 / 2 / 0 | 34 40 43 | 22.2 22.3 22.3 | 0 of 0 | 13.6 |  |
| S9 1-1 | slow | 7 / 2 / 2 | 3 / 1 / 0 | 22 33 42 | 21.8 22.1 22.1 | 1 of 1 | 3.0 |  |
| S8 1-2 | fast | 43 / 10 / 5 | 48 / 4 / 1 | 31 37 40 | 22.1 22.2 22.2 | 1 of 1 | 11.4 |  |
| S8 1-2 | slow | 9 / 3 / 2 | 8 / 2 / 1 | 18 31 39 | 21.6 22.0 22.0 | 1 of 1 | 2.4 |  |
| S45 4-2 | slow | 50 / 9 / 1 | 45 / 6 / 1 | 18 37 |  | 1 of 1 | 11.5 |  |
| S43 4-2 | slow | 52 / 14 / 4 | 69 / 23 / 10 | 16 35 |  | 0 of 20 | 11.1 |  |
| S5 1-1 | fast | 43 / 1 / 0 | 42 / 7 / 1 | 39 45 47 | 22.4 22.4 22.4 | 0 of 0 | 15.1 |  |
| S5 1-1 | slow | 8 / 6 / 6 | 3 / 0 / 0 | 26 38 48 | 22.0 22.2 22.3 | 2 of 2 | 3.2 |  |
| S35 2-3 | fast | 64 / 4 / 1 | 66 / 9 / 0 | 31 35 39 | 22.1 22.1 22.2 | 0 of 1 | 19.0 |  |
| S35 2-3 | slow | 9 / 2 / 1 | 9 / 0 / 0 | 18 29 39 | 21.6 21.9 22.0 | 0 of 0 | 2.5 |  |
| S32 1-1 | fast | 61 / 15 / 6 | 35 / 3 / 0 | 36 43 46 | 22.3 22.4 22.4 | 0 of 0 | 20.3 |  |
| S32 1-1 | slow | 15 / 13 / 11 | 7 / 3 / 0 | 23 35 42 | 21.8 22.1 22.1 | 2 of 2 | 3.0 |  |
| S62 2-4 | fast | 74 / 6 / 1 | 76 / 7 / 0 | 39 44 46 | 22.4 22.4 22.4 | 0 of 0 | 15.2 |  |
| S62 2-4 | slow | 6 / 0 / 0 | 7 / 0 / 0 | 27 40 46 | 22.0 22.2 22.2 | 0 of 0 | 3.8 |  |
| S89 2-1 | fast | 111 / 18 / 1 | 116 / 13 / 1 | 30 36 36 | 22.1 22.2 22.1 | 0 of 0 | 46.8 |  |
| S89 2-1 | slow | 18 / 2 / 0 | 16 / 4 / 0 | 19 31 42 | 21.6 22.0 22.1 | 0 of 0 | 3.4 |  |

- Sum, fast, 7 fields, at 6.5 / 7 / 7.5 / 8: forward 344 / 51 / 19 / 8, reversed 287 / 22 / 2 / 0
- Sum, slow, 7 fields, at 6.5 / 7 / 7.5 / 8: forward 65 / 32 / 26 / 25, reversed 38 / 7 / 1 / 0
- Sum, slow, 7 second-epoch fields (kept out of the pooled counts), at 6.5 / 7 / 7.5 / 8: forward 228 / 59 / 13 / 4, reversed 234 / 56 / 17 / 4
- Sum, fast, 4 second-epoch fields (kept out of the pooled counts), at 6.5 / 7 / 7.5 / 8: forward 275 / 36 / 7 / 6, reversed 267 / 29 / 1 / 0

## Peaks at z >= 7.5
One sector each: these are peaks. "Known" is the pipeline's own list (`search/known.py`); the full check belongs to session K (`KNOWN.csv` on `known-desk`). V assumes V - T = 0.65.

| Field | Range | Direction | x, y | BTJD | vx, vy | delta au | z | V | shape | Known | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S20 1-1 | slow | fwd | 1536.9, 529.8 | 1855.70 | 4.20, 0.44 | 33.1 | 52.8 | 20.1 | 0.94 | (230965) 2004 XA192 V 19.7 |  |
| S20 1-1 | slow | fwd | 331.0, 364.0 | 1855.70 | 4.60, 0.20 | 30.7 | 12.3 | 22.1 | 0.88 | - | **Known: P9c0002** (SkyDex, December 2026). Its published place at BTJD 1855.71 is 0.1 px from this track (session K, 13:36 UTC). Found blind here. Not our find |
| S20 1-1 | slow | fwd | 534.1, 725.0 | 1855.70 | 3.81, 0.14 | 36.2 | 10.6 | 22.5 | 0.92 | - | Star-like, grows in both orbits. RA 124.6108, Dec +45.9931, 76.1"/day toward 287 deg. Session K: no firm match (weak: GCT0463). **MIT found TESS TNO-3 on this CCD (38.6 au), and this path fits 36.2 au, so it is probably that object**; the paper gives no position |
| S34 1-4 | fast | fwd | 667.0, 423.2 | 2241.41 | 14.40, 3.64 | 13.6 | 7.5 | 22.0 | 0.86 | - | Probable artefact: broad smear along the motion, uneven growth |
| S34 1-4 | slow | fwd | 1145.5, 1993.6 | 2241.44 | 3.56, 0.20 | 42.8 | 10.0 | 22.5 | 0.69 | - | **Fits one orbit with S7 1-4 slow (336, 1813)** z 11.3 (session P: r 42.4, a 43.6, e 0.03, i 26.0), in the box written before loading. **Very probably TESS TNO-8** of Han et al. 2026 (a 43.9, e 0.10, i 25.9, r 42.2), so already published |
| S34 1-4 | slow | fwd | 1666.9, 1962.4 | 2241.44 | 3.42, 0.24 | 54.4 | 8.2 | 22.6 | 0.82 | - | **Possible link with S7 1-4 slow (784, 1742)** z 8.4 (session P: r 45.4 +- 0.3, a 47.0, e 0.05, i 30.9; c1 0.027), in the box written before loading. No firm known object (session K). RA 115.5119, Dec +4.1602 |
| S37 1-2 | fast | fwd | 375.5, 1525.5 | 2319.94 | -12.22, -0.99 | 17.8 | 23.4 | 21.6 | 0.93 | - | **Second sector of the S11 1-4 fast peak (z 27.0)**, in the box written before loading; the lead found it too and follows it up. Joint orbit backward, i 151 deg. No known object (session K) |
| S37 1-2 | fast | fwd | 610.1, 1333.2 | 2319.94 | -16.39, -5.01 | 9.0 | 7.8 | 22.5 | 0.83 | - | Probable artefact: smeared, two of six parts carry it |
| S37 1-2 | fast | fwd | 1393.3, 1916.7 | 2319.94 | -17.01, -1.92 | 4.1 | 7.6 | 22.8 | 0.96 | - | Weak: growth in steps, two single bins of S/N 9 and 7 |
| S43 4-3 | slow | fwd | 37.7, 468.4 | 2486.54 | 0.78, -0.49 | 23.2 | 7.9 | 21.7 | 0.78 | - | Probably chance: crowded field, 5 forward against 6 reversed |
| S43 4-3 | slow | fwd | 1026.2, 1937.3 | 2486.54 | -1.35, -0.46 | 22.9 | 7.9 | 22.7 | 0.74 | - | Probably chance: crowded field, 5 forward against 6 reversed |
| S43 4-3 | slow | fwd | 1323.4, 479.2 | 2486.54 | -0.14, -2.52 | 20.7 | 7.7 | 22.1 | 0.91 | - | Probably chance: crowded field, 5 forward against 6 reversed |
| S43 4-3 | slow | fwd | 52.4, 1319.5 | 2486.54 | -1.19, -1.12 | 17.0 | 7.7 | 22.7 | 0.90 | - | Probably chance: crowded field, 5 forward against 6 reversed |
| S43 4-3 | slow | fwd | 1013.8, 713.2 | 2486.54 | -1.49, -0.31 | 18.0 | 7.5 | 22.7 | 0.83 | - | Probably chance: crowded field, 5 forward against 6 reversed |
| S43 4-3 | slow | rev | 1073.1, 669.8 | 2486.54 | 1.12, -0.12 | 17.0 | 8.4 | 22.4 | 0.89 | - | Probably chance: crowded field, 5 forward against 6 reversed |
| S43 4-3 | slow | rev | 1363.6, 421.1 | 2486.54 | 0.14, 2.23 | 20.5 | 7.8 | 22.4 | 0.84 | - | Probably chance: crowded field, 5 forward against 6 reversed |
| S43 4-3 | slow | rev | 830.3, 1951.7 | 2486.54 | 1.82, -0.56 | 18.0 | 7.7 | 22.4 | 0.92 | - | Probably chance: crowded field, 5 forward against 6 reversed |
| S43 4-3 | slow | rev | 504.4, 685.0 | 2486.54 | -0.94, -0.08 | 23.8 | 7.7 | 22.7 | 0.79 | - | Probably chance: crowded field, 5 forward against 6 reversed |
| S43 4-3 | slow | rev | 779.2, 1080.6 | 2486.54 | 2.74, 0.90 | 22.3 | 7.5 | 22.5 | 0.90 | - | Probably chance: crowded field, 5 forward against 6 reversed |
| S43 4-3 | slow | rev | 36.4, 463.8 | 2486.54 | 1.07, 0.82 | 47.0 | 7.5 | 21.8 | 0.80 | - | Probably chance: crowded field, 5 forward against 6 reversed |
| S47 1-4 | fast | fwd | 613.2, 1733.1 | 2593.38 | -8.72, 0.31 | 14.5 | 22.5 | 21.7 | 0.90 | (449097) 2012 UT68 V 21.3 |  |
| S47 1-4 | fast | fwd | 1404.8, 885.9 | 2593.38 | -7.97, 0.69 | 16.5 | 9.3 | 22.4 | 0.62 | (797068) 2010 XS58 V 21.9 |  |
| S47 1-4 | fast | fwd | 1282.7, 1127.3 | 2593.38 | -16.67, -0.54 | 5.6 | 8.6 | 22.4 | 0.95 | - | Star-like, but little signal between day 2585 and 2590 and steady growth after the gap; no star residue seen. No match in the pipeline list. For session K |
| S47 1-4 | fast | fwd | 284.1, 685.9 | 2593.38 | -12.77, 0.55 | 6.9 | 7.7 | 22.5 | 0.92 | - | Near the threshold; a single bin of S/N 7.6 and a jump there. Probably chance |
| S47 1-4 | slow | fwd | 2029.2, 444.4 | 2593.39 | -3.68, 0.28 | 39.5 | 26.0 | 20.5 | 0.90 | (20000) Varuna V 20.3 |  |
| S47 1-4 | slow | fwd | 1297.1, 616.8 | 2593.39 | -4.58, 0.01 | 31.3 | 24.4 | 21.0 | 0.96 | (523655) 2011 VJ24 V 20.9 |  |
| S9 1-1 | fast | fwd | 313.4, 692.8 | 1556.05 | -7.93, -1.90 | 22.1 | 9.9 | 22.6 | 0.90 | - | **Linked with S35 2-3 (1375, 540), z 11.3, in the box written before that field was loaded** (below). Star-like, even in both orbits (S/N 7.0 and 7.0), all eight segments positive. No known object (session K, 15:09 UTC). No catalogued asteroid to V 22.5 crosses its path. **Seen a third time in S62 2-4 (371, 1676), z 16.6** **Seen in DECam on six nights of 2018 to 2020 (worker E and its reviewer).** **Also in S89 2-1 (926, 972), z 14.7.** |
| S9 1-1 | fast | fwd | 596.4, 1829.7 | 1556.05 | -17.94, -3.01 | 7.1 | 7.7 | 21.5 | 0.83 | - | Drop: long smear in the first part; an asteroid brighter than V 16 passes within 3 px |
| S9 1-1 | fast | fwd | 1352.9, 1163.4 | 1556.05 | -17.17, 1.18 | 4.7 | 7.7 | 22.8 | 0.88 | - | **Drop: asteroid (32451) 2000 SP25, V 19.3, lies on the path for 0.6 days** near day 1562 and gives most of the S/N |
| S9 1-1 | fast | fwd | 932.3, 1085.5 | 1556.05 | -16.98, -1.22 | 4.7 | 7.5 | 22.8 | 0.94 | - | An asteroid trail in the last part adds about 2 to the S/N. Without it about 5. Probably chance |
| S9 1-1 | slow | fwd | 49.1, 1687.7 | 1556.07 | -3.30, -0.03 | 47.8 | 59.8 | 20.0 | 0.89 | (90482) Orcus V 19.0 |  |
| S9 1-1 | slow | fwd | 338.4, 1176.9 | 1556.07 | -3.32, 0.33 | 47.8 | 9.2 | 22.5 | 0.86 | 2026 BS14 V 21.6 |  |
| S8 1-2 | fast | fwd | 1893.8, 1002.0 | 1529.71 | -13.81, -1.67 | 8.2 | 55.3 | 19.6 | 0.98 | (459865) 2013 XZ8 V 19.1 |  |
| S8 1-2 | fast | fwd | 224.8, 1757.3 | 1529.71 | -7.81, -0.56 | 16.1 | 8.3 | 22.8 | 0.64 | (559239) 2015 BF568 V 22.3 |  |
| S8 1-2 | fast | fwd | 442.9, 536.8 | 1529.71 | -14.63, 2.28 | 10.2 | 7.8 | 22.4 | 0.89 | - | Uneven: the first four parts hold broad light beside the track. Weak. For session K |
| S8 1-2 | fast | fwd | 494.5, 1452.2 | 1529.71 | -15.93, -4.91 | 7.4 | 7.8 | 22.7 | 0.92 | - | Star-like, growth in both orbits, no star residue seen. But a reversed peak of 7.5 in this field looks the same. For session K and the linker |
| S8 1-2 | fast | fwd | 1052.4, 70.1 | 1529.71 | -11.33, 3.91 | 11.9 | 7.6 | 22.7 | 0.92 | - | Star-like but weak, growth in both orbits. Session P (16:09 UTC): **possible link** with S35 1-3 fast (1513, 1605) z 6.6 (r 15.0, a 32.6, e 0.58, i 74.9; c1 0.021). Not settled |
| S8 1-2 | fast | rev | 1703.1, 1758.9 | 1529.71 | 11.32, -2.55 | 9.2 | 7.5 | 22.7 | 0.89 | - | Looks like a point source with steady growth: what chance can give at this level. Two faint asteroids cross its path for 0.1 days |
| S8 1-2 | slow | fwd | 113.3, 1302.8 | 1529.71 | -3.89, -0.23 | 38.1 | 29.5 | 21.3 | 0.85 | (555632) 2014 BZ57 V 20.7 |  |
| S8 1-2 | slow | fwd | 1259.2, 674.5 | 1529.71 | -3.63, 0.02 | 40.1 | 10.7 | 22.4 | 0.89 | (543376) 2014 BE70 V 22.0 |  |
| S8 1-2 | slow | rev | 1260.3, 1151.8 | 1529.71 | 3.74, 0.22 | 54.1 | 7.6 | 22.8 | 0.86 | - | Uneven: two single bins of S/N 10 and 6 |
| S45 4-2 | slow | fwd | 1145.8, 127.9 | 2538.07 | 1.29, 3.31 | 18.1 | 19.7 | 21.7 | 0.84 | (514312) 2016 AE193 V 21.3 |  |
| S45 4-2 | slow | rev | 339.9, 695.9 | 2538.07 | -1.32, -1.29 | 19.6 | 7.6 | 22.4 | 0.85 | - | Stretched along the detector column, near a bright star |
| S43 4-2 | slow | fwd | 425.3, 67.1 | 2486.55 | 0.98, -0.67 | 20.3 | 8.5 | 22.6 | 0.86 | - | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | fwd | 159.4, 568.4 | 2486.55 | -1.40, -1.00 | 21.1 | 7.7 | 22.5 | 0.83 | - | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | fwd | 434.3, 660.1 | 2486.55 | 1.48, -1.81 | 21.1 | 7.8 | 22.8 | 0.87 | - | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | fwd | 973.2, 383.6 | 2486.55 | 0.01, -1.43 | 43.0 | 7.6 | 22.3 | 0.88 | - | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | rev | 412.0, 35.9 | 2486.55 | 1.00, 1.19 | 29.7 | 8.6 | 22.4 | 0.87 | - | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | rev | 1124.0, 2044.2 | 2486.55 | -1.87, -0.02 | 22.0 | 8.2 | 22.0 | 0.83 | - | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | rev | 637.6, 1963.3 | 2486.55 | -0.31, 1.03 | 19.5 | 8.2 | 22.5 | 0.79 | - | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | rev | 663.2, 620.8 | 2486.55 | -1.57, 0.81 | 20.3 | 8.0 | 22.9 | 0.84 | - | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | rev | 133.0, 7.8 | 2486.55 | -0.64, 2.13 | 33.1 | 7.9 | 22.4 | 0.87 | - | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | rev | 290.6, 604.0 | 2486.55 | -0.27, 2.49 | 17.7 | 7.8 | 22.8 | 0.84 | - | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | rev | 1026.1, 705.1 | 2486.55 | -1.15, 1.59 | 33.7 | 7.8 | 22.6 | 0.79 | - | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | rev | 1059.4, 2017.7 | 2486.55 | -1.03, 0.22 | 25.7 | 7.7 | 22.5 | 0.89 | - | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | rev | 232.6, 205.6 | 2486.55 | -2.31, 2.95 | 20.0 | 7.5 | 22.2 | 0.91 | - | Probably chance or star residue: 4 forward against 10 reversed here |
| S43 4-2 | slow | rev | 1026.4, 672.5 | 2486.55 | -1.05, 2.35 | 26.9 | 7.5 | 22.5 | 0.86 | - | Probably chance or star residue: 4 forward against 10 reversed here |
| S5 1-1 | fast | rev | 236.4, 1113.7 | 1451.00 | 9.82, 1.46 | 12.9 | 8.0 | 21.9 | 0.93 | - | Broad light from a crossing object in one part |
| S5 1-1 | slow | fwd | 1728.2, 282.8 | 1450.99 | -3.96, 0.03 | 35.2 | 29.5 | 21.3 | 0.96 | (471210) 2010 VW11 V 21.1 |  |
| S5 1-1 | slow | fwd | 1912.9, 1943.6 | 1450.99 | -3.77, -0.20 | 37.3 | 24.3 | 21.7 | 0.89 | (416400) 2003 UZ117 V 21.1 |  |
| S5 1-1 | slow | fwd | 1414.4, 1831.1 | 1450.99 | -4.56, -0.28 | 30.4 | 16.6 | 22.1 | 0.94 | (523766) 2014 WF510 V 22.0 |  |
| S5 1-1 | slow | fwd | 587.6, 109.9 | 1450.99 | -3.28, -0.02 | 50.2 | 14.4 | 22.3 | 0.91 | (523645) 2010 VK201 V 21.7 |  |
| S5 1-1 | slow | fwd | 697.3, 1203.0 | 1450.99 | -4.80, 0.19 | 31.0 | 8.8 | 22.7 | 0.94 | - | **Very probably GCT0028, reported by G. Cerati** (named first by worker E). Found again in S32 1-1 (696, 1275) in a box written before loading |
| S5 1-1 | slow | fwd | 415.7, 979.7 | 1450.99 | -4.05, 0.01 | 36.1 | 8.1 | 22.7 | 0.90 | - | Star-like. Probably GCT0264, a reported object (worker E, 0.6 px; session K calls it weak) |
| S35 2-3 | fast | fwd | 1375.1, 540.1 | 2267.49 | 8.37, 2.02 | 22.5 | 11.3 | 22.4 | 0.89 | - | **Second sector of S9 1-1 (313, 693), z 9.9.** The only fast peak of 7.5 or more in this field. One orbit fits both: chi2 0.9 for 3, r 25.1 au, i 108 deg. JPL lists nothing with a like motion there. Session P gives the grade. **Seen a third time in S62 2-4 (371, 1676), z 16.6** **Seen in DECam on six nights of 2018 to 2020 (worker E and its reviewer).** **Also in S89 2-1 (926, 972), z 14.7.** |
| S35 2-3 | slow | fwd | 869.4, 1272.7 | 2267.49 | 2.74, 0.20 | 55.3 | 7.7 | 22.5 | 0.90 | - | Uneven: most growth in two steps, stretched along the column. Probably chance |
| S32 1-1 | fast | fwd | 678.6, 1219.7 | 2187.24 | -17.76, 2.89 | 4.2 | 10.5 | 22.4 | 0.86 | - | **Star-like, steady growth, all parts positive.** Best distance 4.2 au from TESS, so about where the Trojans of Jupiter are. JPL lists 13 or more asteroids within 0.4 deg, none seen with a like motion. Session K (17:15 UTC): nothing known. Crossing asteroids give no more than a tenth of its height. Open |
| S32 1-1 | fast | fwd | 1962.3, 209.2 | 2187.24 | -13.68, 0.87 | 13.5 | 9.0 | 20.4 | 0.87 | - | Drop: smeared, gains in two short bursts |
| S32 1-1 | fast | fwd | 833.4, 1267.9 | 2187.24 | -11.50, 1.88 | 12.8 | 9.1 | 21.4 | 0.87 | - | Drop: smeared, gains when something bright crosses |
| S32 1-1 | fast | fwd | 1380.8, 499.6 | 2187.24 | -6.07, 0.30 | 22.5 | 9.1 | 22.7 | 0.71 | 2014 UY224 V 22.4 |  |
| S32 1-1 | fast | fwd | 1366.0, 333.7 | 2187.24 | -13.72, 5.11 | 8.3 | 7.8 | 21.9 | 0.88 | - | Drop: broad, one part gives most of it |
| S32 1-1 | fast | fwd | 1631.1, 785.3 | 2187.24 | -7.94, -0.14 | 14.6 | 7.7 | 22.6 | 0.93 | - | Star-like but uneven, no growth for 8 days |
| S32 1-1 | slow | fwd | 1536.1, 264.3 | 2187.25 | -3.97, 0.05 | 33.4 | 24.7 | 21.4 | 0.90 | (471210) 2010 VW11 V 21.1 |  |
| S32 1-1 | slow | fwd | 1550.4, 1747.0 | 2187.25 | -3.79, -0.23 | 40.1 | 21.0 | 21.7 | 0.83 | (416400) 2003 UZ117 V 21.1 |  |
| S32 1-1 | slow | fwd | 1276.7, 1591.4 | 2187.25 | -4.53, -0.22 | 31.8 | 12.8 | 22.2 | 0.90 | (523766) 2014 WF510 V 22.1 |  |
| S32 1-1 | slow | fwd | 1591.3, 249.8 | 2187.25 | -3.07, 0.11 | 52.3 | 10.5 | 22.3 | 0.79 | (386723) 2009 YE7 V 21.7 |  |
| S32 1-1 | slow | fwd | 2036.0, 1933.6 | 2187.25 | -3.39, 0.18 | 55.3 | 9.4 | 22.5 | 0.88 | (535020) 2014 WG509 V 22.3 |  |
| S32 1-1 | slow | fwd | 645.9, 515.0 | 2187.25 | -2.84, 0.14 | 52.3 | 8.9 | 22.9 | 0.84 | - | **NSC0499, a reported object** at its own place (1.1 px, session K) |
| S32 1-1 | slow | fwd | 696.3, 1275.2 | 2187.25 | -4.85, 0.23 | 28.9 | 8.7 | 22.6 | 0.88 | - | **Very probably GCT0028, reported by G. Cerati.** Same object as S5 1-1 (697, 1203); the reported orbit passes 15" from it (`tools/n/gct28.py`) |
| S32 1-1 | slow | fwd | 1687.1, 1124.7 | 2187.25 | -4.97, -0.22 | 34.9 | 8.6 | 22.6 | 0.91 | 2014 YD100 V 22.6 |  |
| S32 1-1 | slow | fwd | 1380.6, 499.5 | 2187.25 | -6.06, 0.31 | 22.2 | 8.1 | 22.5 | 0.87 | 2014 UY224 V 22.4 |  |
| S32 1-1 | slow | fwd | 559.6, 330.4 | 2187.25 | -4.00, 0.18 | 40.2 | 8.0 | 22.9 | 0.91 | - | **NSC0685, a reported object** at its own place (1.4 px, session K) |
| S32 1-1 | slow | fwd | 1135.7, 1290.5 | 2187.25 | -5.54, -0.80 | 23.2 | 7.5 | 22.8 | 0.90 | - | Star-like, at the threshold. No match in session K's lists; S5 1-1 holds 87% of its orbits and shows nothing: unexplained |
| S62 2-4 | fast | fwd | 371.2, 1676.5 | 3001.30 | 8.60, 2.03 | 22.0 | 16.6 | 22.1 | 0.94 | - | **Third sector of the S9 1-1 + S35 2-3 link, at the place written before loading** (1 px off). One orbit fits all three: chi2 1.04 for 7 **Seen in DECam on six nights of 2018 to 2020 (worker E and its reviewer).** **Also in S89 2-1 (926, 972), z 14.7.** |
| S89 2-1 | fast | fwd | 926.3, 972.0 | 3732.54 | -9.24, -2.40 | 20.9 | 14.7 | 22.0 | 0.90 | - | **Fourth sector of the S9 1-1 + S35 2-3 + S62 2-4 object, half a pixel from the place written before loading, with the predicted speed.** All eight segments positive. One orbit fits all four sectors (chi2 1.9 for 11) and the DECam places of six nights (worker E and its reviewer) |
| S89 2-1 | fast | rev | 1249.6, 259.0 | 3732.54 | 8.93, 2.16 | 12.9 | 7.6 | 22.5 | 0.96 | - |  |
