# STATUS, linking desk (session P, 24 December 2026)

**Final state, 18:56 UTC. Start with `LINKS.md`, "Main results".** 317 peak lists of 162 CCD-sectors linked (last fetch 18:18 UTC). Fields run here: S47 1-1, S61 1-4, S33 1-1, S64 2-4, S65 1-1, S96 1-2 complete; S100 1-2 stopped early and S45 4-2 loaded for a forced sum only, neither counts as searched.

**For the lead: MIT Candidate-5 is very probably 2025 VS38** (section below). It is not in `REPORT.md` or `OBJECTS.md` as of 18:55 UTC.

- Branch `linker`. Rules `PROTOCOL-P.md` (12:46 UTC, before the first link). Results `LINKS.md`, `NEXT-FIELDS.md`, `BOXES.csv` (append only), `results/part-linker/links.json`.
- One round = `tools/p/round.sh`: all peak lists of all branches (z >= 6.5, both directions), all pairs of sectors, chance rates, next fields. Only new pairs of lists are computed.
- Survey fields run here use `search/` of `lead` at `e71511d`. Against `0af6b87` of READY.md only the loader (several processes, bit-identical bins, `c9206c4`) and the known-object list (later sectors) differ; cleaning, search and cuts are the same files.

## Tests, 12:45 to 13:03 UTC
| Test | Result |
|---|---|
| Geometry rebuilt from the pushed JSON, against the track ends saved by the search | at most 0.07 px in 70 lists (the saved ends are rounded to 0.1 px) |
| Fast linker against worker C's `link.fit`, 160 right and 480 wrong simulated pairs, 27 d to 6 years apart | same verdict in all 640; 157 of 160 right pairs link, 3 of 480 wrong ones |
| Known objects found in two or three sectors | all 13 pairs of 11 objects link (Makemake, 2003 VS2, 2010 WD81 three times, 2007 XV50, 2019 BX15, 2005 QU182, 2014 QX441, 2010 RO64, 2010 RN64, 2003 UT292, 2002 VE95). No link between two different known objects |
| Peaks 3 and 4 of the lead (confirmed from the ground) | both link again: chi-square 0.1 and 0.9 for 3, c1 about 0.035 and 0.05 (lead: 0.028 and 0.030) |
| S3 1-3 with S30 1-3 | the best link of the first run, c1 0.017. Worker C then showed that it is 2026 XB1 = GCT0204, reported by others |
| Expected chance before a field is searched, against c1 after it | rough: two pairs within a factor 2 to 3, two 7 and 17 times too low |
| Check field S19 1-2 on this machine (13:03 to 13:18) | same counts, same depth, all 88 fast and 32 slow peaks the same as the lead's |

**What this means.** A real pair of TESS peaks has c1 of 0.01 to 0.05, and the whole desk makes one or two chance links of that size. So a TESS pair alone can hardly pass the rule; a third sector or a ground image has to decide.

## For the lead, sessions F, G and K, 16:16 UTC: four new pairs without an identification
From the round of 16:09 UTC. Orbits come from the two TESS lines only. Session K's list says "none" for all eight peaks. None of the 3,117 recent reports has a matching orbit (nearest planes 0.95, 0.45, 5.0 and 2.7 deg, all with other a, e or perihelion). JPL's identification service shows only main-belt objects moving four times faster or more within 0.4 deg of the first peaks of N1, N2 and N4; for N3 it did not answer. **"None" is not "unknown to everybody".** No image was looked at.

| | First peak | Second peak | Orbit | T (limit 16.8) | Null links as good, (a) / (b) | Next test |
|---|---|---|---|---|---|---|
| **N1** | S20 1-2 fast (737.8, 731.7) z 13.1 | S47 1-1 fast (1366.5, 617.3) z 12.0 | r 14.9 au, a 27.1 +- 0.4, e 0.45, i 24.9, q 14.9: a Centaur orbit | 1.0 | 0 / 0 | Ground images. V about 21.5 in 2020 and 2022, Dec +48.7: ZTF should show it. No other CCD holds it for a whole sector |
| **N2** | S6 1-2 fast (203.4, 1338.8) z 8.5 | S34 1-3 fast (286.4, 1828.9) z 8.1 | r 8.0, a 12.2, e 0.37, i 19.8, q 7.7: a Centaur orbit | 7.3 | 0 / 0 | S46 3-2, S91 1-2 (boxes written). Both peaks move 15 px/day, where false peaks are common (session R), so check crossing asteroids first |
| **N3** | S9 1-3 fast (1667.5, 1818.4) z 8.5 | S36 1-2 fast (886.7, 734.9) z 9.5 | r 15.8, a 20.6, e 0.35, i 45.9, q 13.5: a Centaur orbit | 0.9 | 8.5 / 2.5 | S64 2-4 (box 74 x 44 px). Worker B called the first picture clean |
| **N4** | S20 1-2 slow (682.8, 333.8) z 9.7 | S60 1-1 slow (1180.6, 1404.0) z 8.9 | r 28.8, a 62 (57 to 73), e 0.56, i 38.5, q 27.7 | 0.5 | 8.5 / 2.5 | **S47 1-2: must be at (987, 847), box 9 x 7 px.** Worker J has claimed that field |

The null counts for N3 and N4 use only the strength of the peaks and the box, not the very good T. Of the 28 null links with a c3 this small, 21 have T over 8 and none is below 1.5 (this split was looked at afterwards and is no rule). N1 is the strongest unidentified link this desk has.
First places for ground work (line midpoints): N1 RA 104.8930 Dec +48.7058 at JD 2458855.667, moving -175.8, +18.9 arcsec/day; N2 RA 94.2067 Dec +0.9570 at JD 2458479.162, -304.4, +13.0; N4 RA 105.7062 Dec +50.9093 at JD 2458855.695, -104.3, -6.1. Orbit states: `results/part-linker/links.json`.

**N4: third sector found (16:36 UTC).** Worker J's S47 1-2 slow list holds (988.6, 845.9), z 10.4, 5.20 px/day, clean point source by J's note. The place pushed here at 16:11 UTC, from S20 and S60 only, was x 983 to 992, y 843 to 850, 4.8 px/day. It is the strongest unmatched peak of that field; 11 forward peaks of z 6.5 or more on the CCD give a chance of about 0.0002 for one in the box. **N4 is a linked candidate in three sectors, 2020, 2022 and 2023.**
Worker J found N1 and N4 at the same time by a separate route, with the same orbits (`STATUS-J.md`, links A and B), and finds that catalogued asteroids do not explain the first peak of N1. J's open point, the lists of recent reports against the joint orbits, is answered above: no match among 3,117.

**S64 2-4 for N3, claimed 16:32 UTC, before loading.** Place from the joint orbit: x 1755 to 1829, y 806 to 850 (95%), 10.7 px/day. Pass: forward peak of z >= 6.5 after cuts in the box widened by 30 px, speed within 0.5 px/day, and one orbit for all three sectors with probability over 0.001. Expected z: 8 to 9 if this camera is as deep as camera 1.

**N3: third sector found (17:12 UTC).** S64 2-4 fast (`results/part-p/s0064_2_4.json`): (1791.1, 829.4), **z 13.9**, inside the box (x 1755 to 1829, y 806 to 850) and 4 px from its centre. One orbit fits S9, S36 and S64: chi-square 0.95 for 7 (probability 0.996), every place within 1.3 arcsec, every speed within 0.3 arcsec/day. r 15.8 au in 2019, a 20.69, e 0.350, i 45.91, q 13.45: a Centaur orbit.
- **One part of the written rule failed, and the fault was mine.** I wrote 10.7 px/day; the peak moves 9.70. My tool gave the speed of the middle day, not the mean over the sector that the search measures. Corrected (`tools/p/third.py`), the same orbit gives 9.7. The orbit fit, which was also in the rule, uses the right speed and passes. The older boxes from `third.py` have the same small fault (up to 1 px/day for fast objects).
- Chance: 129 forward peaks of z 6.5 or more on this CCD, but only two of z 7.5 or more. One of those in the box widened by 30 px (134 x 104 px): 0.007; with the speed and the orbit fit much less.
- **N3 is a linked candidate in three sectors, 2019, 2021 and 2023, with z 8.5, 9.5 and 13.9.**

**Corrected after the run, 24 December 2026, by the session in the owner's app:** `epoch_jd_tdb` in `orbits.json` was too early by the light time (0.04 to 0.21 days) for all nine orbits. The state belongs to the reference time itself (`tools/c/link.py`, `model`). With the corrected epochs each orbit meets its place table within 0.01 arcsec; before, it missed by 4 to 8. The place tables were right. GPT-6.3 Astra noticed the disagreement.

**For ground work on N1 to N4 and A13 (S20 1-1):** `results/part-linker/orbits.json` (barycentric state, covariance, elements) and `results/part-linker/ephem_N1.csv` and so on (place every 10 days from 2018 to 2026 with the 1-sigma ellipse). They rest on TESS lines only. Errors near the TESS dates are 3 to 15 arcsec for N3 and N4; allow at least twice that. N3 is a southern object now (Dec -44 in January 2024, -53 in March 2025), so DECam; N1 and N4 are northern (Dec +36 to +51), so ZTF, Pan-STARRS, CFHT.

**N2, forced sum in S45 4-2: rule written 17:13 UTC, before the images are loaded.** Worker N searched this field in the slow range only, because its fast grid does not fit in memory. The joint orbit of S6 and S34 puts N2 at x 1710 to 1740, y 1308 to 1384 (95%), 12.6 px/day. The field is loaded and cleaned with the unchanged pipeline, and `tools/p/forced.py` sums along 400 orbits of the joint fit, places within 3 px of each. Control: the same sum at 400 shifts of 40 to 400 px. **Pass: S/N >= 5, at most 1% of the controls as high, and one orbit for the three sectors.** A source as bright as V 22 should give S/N of about 8 or more; if the sensitivity printed by the script is below 6 for V 22, a miss says nothing. Brightness is compared at the right distance this time.

**N2, result (17:28 UTC): seen in a third sector by the forced sum.** S45 4-2: best S/N 5.1 at (1728.2, 1333.5), close to the middle of the box; none of 400 shifted controls is as high (99% of them are below 4.3). Flux 0.17 +- 0.03 e/s; expected from the two peaks at the distance of 2021: 0.24 (V 22.7). All parts of the rule pass. It is a forced detection at S/N 5, not a blind one. **N2 is a linked candidate in two sectors with support in a third.**

N2 in S46 3-2 (18:37 UTC, worker D's field): no match in the box. Expected there: V 22.5, which at this field's depth is a z of only 4 to 5. The miss says nothing.

## Round of 17:23 UTC: more pairs (17:28 UTC)
| | Peaks | Orbit | What it is |
|---|---|---|---|
| **MIT Candidate-5** | S2 1-1 slow (430.0, 931.8) z 8.6; S29 1-1 slow (538.8, 989.0) z 7.7 | r 37.1 +- 0.3, i 24.1, a 46.9, e 0.30; T 2.3 | **Already published by Han et al. 2026** (r 36.9, i 24.0, the same two CCD-sectors), without ground confirmation. Found here blind, with other code. This is the test asked for in `BRIEF.md`, goal 2: **the two signals are in our data as well and fit one orbit.** Same photons, so it confirms their search, not yet the object. Session K names it too. Third-sector boxes: S69 1-1, S96 1-2 |
| TESS TNO-4 | S1 1-2 slow (80.8, 1340.2) z 15.9; S28 1-1 slow (1947.2, 1298.5) z 12.4 | r 42.4, a 42.0, e 0.04, i 22.7 | Already published (Han et al.: a 41.5, e 0.02, i 22.7, r 42.2) |
| **N5** | S1 1-1 fast (1338.5, 470.8) z 9.0; S28 1-2 fast (126.7, 1046.1) z 8.1; **S69 1-4 fast (1066.2, 1675.2) z 8.8** | one orbit for all three: chi-square 4.3 for 7 (0.74), r 18.4, a 22.3, e 0.33, i 30.1, q 14.9: a Centaur orbit | **Linked candidate in three sectors, 2018, 2020 and 2023.** Worker M had the S1 and S28 pair (pair A). Session K: none for all three peaks. The S69 place (x 935 to 1104, y 1612 to 1702, 8.5 px/day) was computed before I opened that list, but not pushed before, so nobody can check that. NSC0300 (Giorgi) has nearly the same plane (0.26 deg) and a 21.8, but e 0.48, another perihelion and H 7.2, which would make it 2 mag brighter: it does not fit as listed; its positions should be compared |
| N6 | S1 1-2 fast (89.7, 635.1) z 33.1; S29 1-1 fast (874.7, -0.7) z 30.2 | r 12.2, a 25.0, e 0.52, i 27.8, q 12.0; T 3.1 | With worker B, who found the pair first and did not see it at full brightness in Sector 97. Both peaks sit at a CCD edge |
| A6 | S6 1-4 fast (959.9, 1071.9); S46 1-4 fast (720.6, 975.5) z 11.4 | a 20.1, e 0.34, i 19.0 | The confirmed Centaur; S46 lies in the box written at 14:41 UTC (x 713 to 733, y 939 to 1001), after worker D had claimed the field |
| **N7** | S11 1-1 slow (1893.9, 1620.4) z 7.2; S38 1-1 slow (1887.8, 1399.4) z 8.2 | r 27.9, a 39.8, e 0.32, i 24.2; T 1.1 | Possible link. Session K has only weak ideas (2026 EQ145, 2025 JK12, both more than 30 px off). **Deciding test: S65 1-1, x 1859 to 1947, y 1465 to 1481, 4.8 px/day, claimed here at 17:28 UTC, box pushed before loading.** Pass: z >= 6.5 in the box widened by 15 px and one orbit for three sectors |

**N7, result (18:06 UTC): no match.** S65 1-1 slow (`results/part-p/s0065_1_1_slow.json`) has no peak of z 6.5 or more in the box widened by 15 px, and the list before the cuts has nothing there at the right speed either (one z 5.6 peak 21 px off with 2.9 px/day). **The miss is weak evidence:** at V 22.05, expected from the first two peaks, this field gives a z of only about 6.7. N7 stays "possible link" and gets no support.

## MIT Candidate-5 in a third TESS sector (18:01 UTC)
Worker J searched S69 1-1. Its slow list holds **(1719.6, 1410.6), z 8.2, 3.80 px/day**, inside the box pushed here at 17:28 UTC from Sectors 2 and 29 (x 1698 to 1799, y 1407 to 1420, 3.9 px/day; J claimed the field at 17:28:04, the box went up at 17:28:19, before the frames had been loaded).
- One orbit for S2, S29 and S69: chi-square 3.6 for 7 (0.82); every place within 2 arcsec; r 36.96 +- 0.11 au in 2018, **a 44.0, e 0.16, i 24.05, q 36.8 au**. Expected V in S69: 22.1.
- Chance: 6 forward peaks of z 6.5 or more on the CCD, so 0.002 for one inside the box as written (0.008 for the box widened by 15 px), before speed and orbit.
- Han et al. 2026 list Sectors 2 and 29 only and could not confirm it from the ground (`LITERATURE.md`). **The find is theirs. What is added here: both their signals recovered blind with other code, and a third sector that they do not list, five years after the first.** It is still seen by TESS only.
- Orbit and places by date: `results/part-linker/orbits.json` and `ephem_MIT5.csv`. Further boxes from S2 and S69: S96 1-2 x 877 to 915, y 1450 to 1454; S107 1-4 x 191 to 245, y 1186 to 1223.

**Fourth sector for Candidate-5, S96 1-2, claimed 18:07 UTC, written before loading.** The orbit of S2, S29 and S69 puts it at **x 895.4, y 1451.9** (95%: 894.0 to 896.7, 1451.4 to 1452.4; peaks themselves scatter by up to 1 px more), 3.87 px/day, V 22.1. Pass: a forward peak of z >= 6.5 after cuts within 3 px of that place, speed within 0.5 px/day, one orbit for four sectors with probability over 0.001. A peak that reaches 6.5 only before the local noise scaling will be reported but does not pass. Expected z about 7 to 8, so a miss would be weak evidence.

## Two more objects in three sectors (18:19 UTC), found by the workers, graded here
Worker N and worker M ran these fields and saw the links themselves; this desk gives the joint fit and the chance rate. Session K lists no known object for any of the six peaks. TESS only, no image looked at here.

| | Peaks | One orbit for all three | Null links as good |
|---|---|---|---|
| **N8** (worker M's pair E) | S28 1-1 slow (526.5, 1089.4) z 18.1; S68 1-2 slow (629.8, 922.7) z 20.2; S96 1-1 slow (651.1, 732.9) z 11.1 | chi-square 7.5 for 7 (0.38); r 24.2 au in 2020, i 27.05, q 22.8, e 0.95 to 1.01: near-parabolic, the size of the orbit is open. V about 21.5 | none |
| **N9** (worker N) | S9 1-1 fast (313.4, 692.8) z 9.9; S35 2-3 fast (1375.1, 540.1) z 11.3; S62 2-4 fast (371.2, 1676.5) z 16.6 | chi-square 1.0 for 7 (0.99), every place within 0.5 arcsec; r 25.2 in 2019, **i 108.2 (backward)**, q 20.1, e 0.92, a about 260. V about 22.5 | none |

S62 lies 1 px from the place worker N wrote before loading (`STATUS-N.md`). **Added 18:57 UTC: a fourth sector for N9.** Worker N's S89 2-1 holds (926.3, 972.0), z 14.7, the only fast peak over 7.5 there. The orbit of the first three sectors puts it at (926.5, 971.6). One orbit for all four: chi-square 1.9 for 11, a 252, e 0.920, i 108.23, q 20.07. N8 and N9 match no plane in the 3,117 recent reports within 0.7 and 8 deg.

**Result for S96 1-2 (18:48 UTC): not found, but the known-object list solved the case.** No peak lies within 15 px of the place, cut peaks included. Expected z was only about 7, so the miss is weak. While looking, the pipeline's own list of known objects showed **2025 VS38 at (894.9, 1453.2), 3.81 px/day, 37.0 au**: 1.4 px from the place written before, (895.4, 1451.9).

## MIT Candidate-5 is very probably 2025 VS38 (18:48 UTC)
- 2025 VS38 is in the MPC and JPL lists with 14 observations over 11 days, 15 to 26 November 2025, quality code 9. Its orbit (a 68, e 0.59, both without errors) is close to useless for other years: in Sector 2 it is 3,800 arcsec off. That is why neither our known-object checks nor session K found it for the peaks of 2018 and 2020. In November 2025 its place is good.
- **Test** (`tools/p/check_vs38.py`): the orbit of S2, S29 and S69 alone, which knows nothing of 2025 VS38, carried two years ahead to 15, 21 and 26 November 2025. 2025 VS38 is 26 to 27 arcsec away on all three dates. The 1-sigma ellipse there is 21 x 7 arcsec: chi-square 1.6 for 2. So they agree in place and in motion.
- Orbit plane: i 24.045, node 54.05 (54.0 to 54.1) from TESS; i 24, node 54.2 listed. Distance 37 au and V 22.3 to 22.5 agree too.
- **Meaning.** Han et al. 2026 list Candidate-5 without ground confirmation. If this holds, ground observers have seen it, seven years after its first TESS signal. The find in TESS is Han et al.'s; the designation belongs to those who reported 2025 VS38. What this desk adds is the third TESS sector and the connection between the two.
- **Not done:** a joint fit with the 14 ground positions themselves, and a search of the literature for somebody who has already said this. For the lead and session K. Whether to tell anyone is the owner's decision; nothing was sent.
- **The same check for the unidentified links, done 18:49 UTC** (`tools/p/lastobs.py`): each orbit against the 7,780 objects of today's MPC orbit file that reach 8 au or more and were last observed between 2018 and 2026, **each at the date of its last observation**, when even a short arc gives a good place. The known answer comes out: 2025 VS38 is the only object within 1.5 deg of the Candidate-5 orbit, 0.5 arcmin off. **N1, N2, N3, N4, N5, N8, N9 and A13 (S20 1-1): no match.** Within 1.5 deg there are 3 objects for N2 and 3 for N5, all at least 20 arcmin off (chi-square over 400) and at other distances. Not covered: comets, objects last seen before 2018, reports that are not in the MPC orbit file (compared by orbit plane only), N6 and N7.

## S61 1-4: predicted places, written 15:29 UTC while the frames were loading (no image or peak of this field seen)
| Object | From | Place at mid-sector | px/day | Expected |
|---|---|---|---|---|
| TESS TNO-8 (published; the control) | joint orbit S7 + S34 | (1371, 1881), 95% within 18 x 6 px | 3.5 | z about 10 |
| A5, S7 1-4 (784, 1742) | joint orbit S7 + S34 | (1961, 1876), 95% within 17 x 8 px | 3.4 | z about 8 |
| A4, S7 1-3 (1666, 1977) | ground orbit of worker D alone (`s7_1_3_1666_1977_orbit.json`); in S7 it gives (1665.9, 1977.1) for the peak at (1666.0, 1976.8) | (347.4, 1837.3), error under 1 px | 3.67 | z about 8. So far this object has one TESS sector only |

Pass: a forward peak of z >= 6.5 after cuts within the 95% range plus 3 px (A4: within 3 px), speed within 0.5 px/day. A place that fails this but looks bright gets no second chance by eye. A miss at an expected z of 8 is not strong evidence.

**Result, 16:07 UTC** (`results/part-p/s0061_1_4_slow.json`; 5 forward and 1 reversed peak at z >= 6.5 in the slow range):
| Object | Found | Verdict |
|---|---|---|
| TNO-8 | (1369.1, 1881.3), z 10.2, 3.60 px/day: 1.9 px from the place | **pass** (control) |
| A5, S7 1-4 (784, 1742) | (1960.0, 1876.7), z 6.8, 3.46 px/day: 1.2 px from the place | **pass: third TESS sector** (S7 z 8.4, S34 z 8.2, S61 z 6.8). Five peaks of z 6.5 or more on the whole CCD, so the chance of one within this 23 x 14 px box is about 0.0004 |
| A4, S7 1-3 (1666, 1977) | no peak of z 6.5 or more in the final list. In the list before the local noise scaling: (347.7, 1837.2), z 7.2, 3.73 px/day, **0.3 px from the place** | **Fails the rule as written**, because the scaling for rough surroundings takes z below 6.5. It passes all cuts and all 8 time segments are positive (S/N 2.0 to 3.9 each). Peaks of raw z 5.5 or more occur 62 times on the CCD, so one within 3 px of a given place has a chance of about 0.0004. Read it as support for the ground orbit in a second TESS sector, not as a blind detection. Written after looking |

## For sessions K, F and G, 14:32 UTC: three objects in S20 1-1 and S47 1-1, two of them already published
This desk ran S47 1-1 (claimed 13:59) after writing boxes for the two strong peaks of S20 1-1 (13:58 UTC, commit `2fa72d5`). Both boxes hold a strong peak. All 120 pairs of the two slow lists were tried; three link, each with chi-square 0.5 to 0.6 for 3 and T about 1 (limit 16.8).

| | S20 1-1 slow | S47 1-1 slow | Orbit from the two lines | What it is |
|---|---|---|---|---|
| 1 | (331.0, 364.0) z 12.3 | (830.6, 576.2) z 10.1 | r 33.1 au, a 39.5, e 0.22, i 29.04 | **Already published: P9c0002** (SkyDex, 10 Dec 2026). Same place in S20 within 1 arcsec, same plane within 0.04 deg |
| 2 | (534.1, 725.0) z 10.6 | (1179.9, 886.4) z 11.8 | r 39.4, a 52.6, e 0.29, i 27.16 | **Already published, very probably: TESS TNO-3** of Han et al. 2026 (a 53.99, e 0.311, i 27.13, r 39.7; found in the same two CCD-sectors) |
| 3 | (1120.5, 1823.7) z 7.3 | (1704.9, 1823.1) z 8.3 | r 37.3 +- 0.4, i 19.11, node 27.6; a 52 to 142, e 0.29 to 0.81 (95%) | **Linked candidate. Not identified so far** |

So 1 and 2 are a blind test passed on objects others found first. **Object 3 needs a full known-object check (K) and ground images (F or G).** RA 117.959, Dec +40.840 at JD 2458855.69 (line midpoint), moving 80 arcsec/day; V about 22.2. The box rule did not cover it, because its S20 peak is below 7.5.
Checked for object 3 by this desk at 14:32: JPL `sb_ident` within 0.4 deg (12 objects, all moving more than eight times as fast); Han et al. Tables 1 and 3 as listed in `LITERATURE.md` (no match by distance, inclination and CCD); the 3,117 recent reports by orbit plane. There **HSC0857** (Giorgi, Zenodo 25157200) has the same plane within 0.04 deg. Its listed orbit (a 43.7, e 0.07, H 7.9) keeps it beyond 40.5 au and near V 24, so it does not fit as listed, but short-arc orbits can be wrong. Open until someone compares its measured positions.
Not checked: MPC orbit file and isolated tracklets, comets beyond JPL's list, images.

## For the lead, 14:17 UTC: the bright peak of S11 1-4 is in Sector 37 too, on one orbit; boxes for a third sector
Worker N searched S37 1-2 after its box was written here (13:02 UTC). The S37 1-2 fast peak (375, 1525), z 23.4, and S11 1-4 fast (973.4, 1831.6), z 27.0, fit one orbit: chi-square 5.8 for 3 (probability 0.12), T 6.5 with brightness (0.13 mag apart) and in-sector distances (15.7 and 17.8 au fitted, 16.5 and 17.6 on the orbit). 71 pairs were tried, one links.
**Orbit from the two lines: r 17.5 au in 2019, i 151 deg (backward), perihelion about 16.7 au, eccentricity close to 1.** The size of the orbit is not measured: the fit stops at the edge of bound orbits. Known-object status: session K and the lead. The ghost test of `ADVICE.md` 14:00 still has to be done; a ghost would hardly follow one Sun-bound orbit over two years on two CCDs.

**Rule for a third sector, written before any image of these CCDs was loaded** (`tools/p/third.py`, cloud of the joint fit):

| CCD | x, 95% | y, 95% | speed px/day | Expected z |
|---|---|---|---|---|
| **S100 1-2** | 1036 to 1077 | 204 to 240 | 9.4 | about 20, if the brightness and depth are alike |
| S101 1-4 | 1886 to 1938 | 915 to 944 | 10.8 | about 20 |

Pass: a forward peak with z >= 7.5 inside the box widened by 30 px (15 px as usual, doubled because an orbit just over the bound limit is not in the cloud), speed within 0.5 px/day, and one orbit for all three sectors (fit probability over 0.001). This desk runs S100 1-2 itself after S47 1-1; S101 1-4 is free.

**14:56 UTC, S100 1-2: the blind test fails so far.** The search has finished the rows of the box. No peak of z 7.5 or more lies in it. The nearest is z 6.0 at (1042.3, 212.6), 9.84 px/day, inside the box and the speed range but under the limit. S100 looks along the ecliptic and is full of bright slow asteroids (peaks up to z 166), so the depth at this place has to be measured before the miss says anything.
**Rule for a forced sum, written now, before it is made:** sum the cleaned S100 images along the paths of 400 orbits of the joint fit, places within 3 px of each path. Give the best S/N, the flux against the flux in S11 and S37, and the sensitivity there. The control is the same sum moved by 40 to 400 px, 400 times. It counts as seen if S/N >= 5 and at most 1% of the controls reach it. If the expected S/N is under 7, a miss says nothing.

**Result, 15:00 UTC: not seen in Sector 100, but the miss is weak evidence. Read the correction below; the "about 20" in the table above was wrong for the same reason.**
- Forced sum over the orbit cloud: best S/N 3.2, reached or passed by 33 of 100 shifted controls. Flux 0.11 +- 0.04 e/s.
- The joint fit was held at the edge of bound orbits. Without that wall it gets better (chi-square 1.5 instead of 5.8, eccentricity 1.004, perihelion 16.71 au, i 151.4; worker E finds the same) and the place moves by only 8 px. Sum along that orbit, 12 px and 0.6 px/day around it: S/N 4.3; twelve controls of the same size give 3.8 to 4.4.
- **The images are good enough.** 35 known slow objects of V 19.3 to 22.3 on the same CCD, summed the same way, come out at their predicted places with the flux their V calls for (V 21.5: S/N 16 to 26; V 22.2: about 10).
- **Correction, 15:05 UTC (my mistake in the version of 15:00).** I compared with the brightness of 2019 and 2021 (V 20.8, S/N 35) and forgot that the object is farther away in 2026: 22.6 au from the Sun and 22.0 from TESS, against 17.5 and 16.5 in 2019. Session `fable-s11` has this right (`review-s11/RULES.md`, 15:02): with r^-2 delta^-2 and its own flux of 0.69 to 0.89 e/s the expected flux is **0.30 e/s, V about 22.4, S/N about 8 here**, not 35.
- So the finding is weaker than I first wrote: **expected about 0.30 e/s, measured 0.11 to 0.15 +- 0.04 e/s, no higher than chance places.** That is 4 sigma below the plain distance law. It says the object is at least about half a magnitude fainter than the law, or not at this place. It does not show that the S11 and S37 link is wrong: a comet can fade faster with distance.
- My predicted place, (1066, 214), and theirs, (1076, 206) at another reference time, agree along the path. Session `fable-s11` runs its own test of S100 and S101 with injected sources and a pass line written before loading. **That test decides, not this one.** S101 1-4 is therefore still worth having.
- The blind search of S100 1-2 was stopped after 36 of 64 tiles (rows 0 to about 1150, the box included). It was only wanted for this test, and the many Trojans on this ecliptic field would fill its peak list. It has no result file and is **not** a searched field.
- Script: `tools/p/forced.py`, `tools/p/forced_free.py`. Checked on the cleaned pixels of the pipeline, not on raw frames.

## For the lead and session G, 13:34 UTC: both S13 1-3 slow peaks come back in Sector 27
Worker M searched S27 1-4 after its boxes were written here (13:02 UTC; claimed by M at 13:13). `tools/p/pair.py`, all 18 pairs of S13 1-3 slow (z >= 7.5) with S27 1-4 slow (z >= 6.5) tried, two link:

| | S13 1-3 slow | S27 1-4 slow | Orbit from the two TESS lines only | chi2 for 3 | Orbit of session G from the ground |
|---|---|---|---|---|---|
| p1 | (868.5, 1928.2), z 8.7 | (740.1, 1969.5), z 10.6 | r 33.75 +- 0.21 au, i 18.6, a 60, e 0.49 | 1.2 | r 33.90, i 18.5, a 52.7, e 0.36 |
| p2 | (994.7, 1995.3), z 8.7 | (819.6, 1979.6), z 12.5 | r 30.40 +- 0.17 au, i 16.7, a 39.9, e 0.27 | 4.7 | r 30.48, i 16.7, a 39.6, e 0.25 |

G's orbits do not use Sector 27. Carried there, they pass 1 arcsec (p1) and 6 arcsec (p2) from the two peaks, and the speeds agree within 0.5 arcsec/day (`tools/p/orbit_at_peak.py`; one pixel is 21 arcsec). So the ground orbits, two TESS sectors 13 months apart and two separate codes agree for both objects.
The known-object checks are session G's and K's; for p2 they are still open. The chance rate of the two links follows with the next round. The third peak there, (1527.8, 1959.3), has no partner at z >= 6.5 in S27 1-4.
