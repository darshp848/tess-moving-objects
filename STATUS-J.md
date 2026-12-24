# STATUS, survey worker J
Updated 18:04 UTC, 24 Dec 2026.

- Fields: part A of `FIELDS.csv`, last to first inside each group (partner H runs first to last). Claims in `CLAIMS-J.csv`.
- Pipeline: `search/` at commit `0af6b87`, in its own worktree, nothing changed. Runner: `tools/j/run.py`.
- **Check field S19 1-2, fast range: identical to the lead's `results/part-gates/s0019_1_2.json`**: all counts, the depth, and all 55 forward and 34 reversed peaks that pass the cuts at z >= 6.5 (12:52 UTC). Slow range: also identical (13 and 11 peaks), 12:55 UTC.
- All peaks are one-sector peaks. Follow-up is left to sessions F, G and the lead, the known-object check to session K. The column "Picture" is my own look at the picture and is not a verdict.
- S27 1-3: the first try stopped when a request for TESS's position was reset (start of the search, after load and cleaning had finished). The second try went on from the finished steps with the same command.
- **14:48 UTC, order changed:** S39 1-1 and 1-2 (part A, group 4) are moved to the front. Session P's boxes for my S12 1-4 fast peak (529, 703), z 9.8, lie on them: 48% of the orbits on 1-1 (x 1235 to 2014, y 706 to 1131), 47% on 1-2 (x 16 to 1199, y 685 to 1153), 10.0 to 11.9 px/day. The boxes were written at 13:58 UTC (`BOXES.csv` on `linker`), before either field was loaded. A match needs z >= 6.5 inside the box widened by 15 px, the speed within 0.5 px/day, and one orbit for both.
- Session K found nothing for that peak. For the two slow peaks it lists only weak entries (S12 1-4: GCT0301, 2.7 px; S19 1-3: GCT0438, 12.9 px). Such entries turn up near shifted tracks too, so these are not matches.
- **Second-sector test of S12 1-4 fast (529, 703), part 1, 15:13 UTC: no match on S39 1-1.** One peak lies in the box with the right speed: (1606.6, 840.3), z 6.55, velocity (-10.08, -2.67). No single orbit fits both (chi-square 783 for 3 degrees of freedom, `tools/j/pair.py` with worker C's linker), and its own distance, 9.8 au, does not agree either. None of the 41 forward peaks of z >= 6.5 on that CCD links. This covers 48% of the orbits; S39 1-2 (47%) follows. The expected S/N there was only about 8, so a miss is weak evidence.
- S39 1-1, slow range: all three forward peaks over 7.5 (and most of the weaker ones) lie on pixel row 0. This is an effect of the CCD edge, not three objects.
- **15:14 to 15:32 UTC: no field ran.** My runner stopped on a file name on another branch that does not follow the field pattern, and I noticed only after 18 minutes. Fixed at 15:32. No result is affected.
- **Catalogued asteroids on the paths of my fast peaks** (session R's `review/reversed/crossing.py`, unchanged, radius 3 px, bright ones included; z gained is roughly 1.3 x dose; files in `results/part-a/checks-j/`): S20 1-2 (738, 732) dose 0.06; S12 1-4 (529, 703) dose 0.11: asteroids do not explain these two. S31 1-3 (198, 1107), z 8.1: dose 1.69, so about 2 of its 8.1 can come from asteroids.
- **S12 1-4 fast (529, 703), part 2, 15:54 UTC: no match on S39 1-2 either.** None of its 34 forward peaks of z >= 6.5 fits one orbit with it (six lie in the box). The two CCDs together hold about 95% of the orbits, and the expected S/N was about 8 to 9 (scaled by depth only, distance not included). This counts mildly against the peak. It stays one peak in one sector.
- Asteroids on the path, other fast peaks (same check): S27 1-3 (2035, 756) dose 168 and (849, 1077) dose 19: residue of bright asteroids. S27 1-3 (1533, 1955) 1.5 and S19 1-3 (435, 645) 1.1: partly explained.
- **Boxes for the S20 1-2 peaks, written 16:07 UTC before I looked at any list of those CCDs** (session P's cloud, `tools/j/ahead_j.py`, 95% ranges, files in `results/part-a/checks-j/box_*.json`). Match rule as before: z >= 6.5, box widened by 15 px, speed within 0.5 px/day, one orbit for both.
  - fast (738, 732) z 13.1: S47 1-1 49% (x 745 to 2020, y 537 to 642, 7.2 to 8.9 px/day, already searched by session P); S60 1-1 29% (x 38 to 1543, y 581 to 783, 6.7 to 11.1, already searched by the lead).
  - slow (683, 334) z 9.7: **S47 1-2 87%** (x 799 to 1972, y 748 to 878, 4.5 to 5.2); S60 1-1 51% (x 854 to 2017, y 1302 to 1486), S60 1-2 41%.
  - slow (435, 353) z 8.5: **S47 1-2 100%** (x 1106 to 1974, y 180 to 288, 3.0 to 3.4); S60 1-2 63%, S60 1-1 26% (x 1330 to 2040, y 526 to 634).
  - S47 1-2 is free. I run it next as a second-epoch field (`FOLLOWUP.md`, step 3).
- S12 1-4 slow (917, 1765), z 8.7: no match in S39 1-4 (worker E's list; 66% of the orbits, box of 13:58 UTC, tested 16:38 UTC with session P's `pair.py`). As a control, the same run links 2000 GN171 and 2010 GF65 with themselves between S12 1-4 and S39 1-4.
- 16:49 UTC: next field S44 2-3, a second-epoch run for S19 1-3 slow (53, 262), z 10.3, about 65 au. Session P's box of 13:58 UTC holds 100% of its orbits: x 902 to 972, y 64 to 752, 2.1 to 2.6 px/day. Same match rule as before.
- **S44 2-3 (second epoch, on the ecliptic): fast range abandoned at 17:15 UTC.** The search ended, but it left 15,084 forward and 8,666 reversed raw peaks from bright main-belt asteroids, and removing the duplicates would have used up the time left. No fast result exists for it. The slow range, which holds the box, is run on the same cube with the pipeline's own option `slow`.
- **Known objects that were missed, all my fields, V < 21.5** (checked 17:10 UTC): in the fast range near-Earth asteroids at 1.4 to 1.6 au (2021 LN8, 2015 TP237, 2020 OM92, 2014 AD17), which the grid does not hold (it starts at 4.5 au), and objects on the CCD for part of the sector (2015 PN291, 2006 VA, 2020 KY7, C/2020 S4). C/2024 C2 in S47 1-2 (V 21.0 by the list) was not found; not explained. In the slow range: **(28978) Ixion, V 19.4, in S39 1-3 was missed.** It ran 90 to 200 px from Alnasl (gamma Sgr, V 3.0), which lies just off the CCD edge, so that corner is probably blind. 2011 HP83 (V 20.7) had z 6.6 in S39 1-1 and nothing in S12 1-1; 2013 JW63 z 6.8 and 2002 GN32 nothing in S12 1-4 (both V 21.5). These are crowded, shallow fields. 2004 XA192 was on S47 1-2 for five days only.
- **S19 1-3 slow (53, 262), z 10.3: no match on S44 2-3** (17:25 UTC, `tools/j/pair_s19_s44.py`, on the peak lists before duplicate removal and local scaling). One peak lies in the box with the right speed: (956.6, 692.3), z 8.3, 69 au by its own path against 65 au in S19. No single orbit fits both: chi-square 19.8 for 3 degrees of freedom, probability 0.0002, below the fixed limit of 0.001, and the joint orbit would need 49 au. By the rule it is not a link. The box held 100% of the orbits, but the field is on the ecliptic and full of asteroids (20 distinct forward and 8 reversed peaks over 7.5 before local scaling), so its loss there may be larger than its depth says. This counts against the peak.
- S44 2-3, slow range: the final list was not made either. Duplicate removal was still running after 9 minutes, and I stopped it at 17:27 UTC once the box was answered. The raw slow peaks (z >= 6.5, before duplicate removal and local scaling) are in `results/part-a/checks-j/s0044_2_3_raw/`. The field counts as not done.
- 17:27 UTC: S98 1-4 started, a second-epoch field for session P's boxes of S32 1-3 slow (731, 552) z 13.6, fast (1044, 563) z 9.5 and (836, 557) z 10.3, written at 14:39 UTC and later.
- S69 1-1 (second epoch; eight slow boxes on `linker`, and the published TNO-11 as a control at x 1797 to 1931, y 1679 to 1694 from worker M): the first run stopped at 17:45 UTC after loading, because `search/known.py` at `0af6b87` knows sectors up to 55 only. Resumed at 17:47 on the same cube with `search/` of the lead's current commit. There `known.py` covers later sectors, `load.py` is faster (not used again here), and `clean.py` reads its asteroid mask limit from an environment variable that is not set on this machine, so the limit stays V 19. Stack, cuts, report, depth and the rest are byte-identical. (My first version of this line, pushed 17:48, wrongly called `clean.py` identical.)
- S98 1-4: I stopped it at 17:27; the lead has claimed it since.
- **Link A (N1) has been seen from the ground by the lead** (its `STATUS.md`, read 17:47 UTC). I did not check that work.

## For the lead and session K: MIT Candidate-5 (18:05 UTC)
**B24 in `results/OBJECTS.md` is very probably 2025 VS38** (11-day arc, November 2025), and is seen in a third sector, S69 1-1 slow (1719.6, 1410.6) z 8.2. Rule pushed first; all three parts pass; one orbit also fits its 14 original positions from station X05 with three TESS sectors. `results/part-epoch2/candidate5_is_2025VS38.md`.
**A method worth using on the other links:** JPL's place for a short-arc object is good only inside its own arc. Search JPL for a similar plane (tilt and node), then carry the TESS orbit to that date (`tools/j/vs38.py`, `tools/j/short_arc.py`). The planet table of `tools/c` starts in May 2018.

## For the lead and sessions F, G, K and Q: linked peaks of S20 1-2 (16:35 UTC)
Record with orbits, rules and times: `results/part-a/checks-j/s20_links.md`. No ground work done here. The lead has A (N1) and B (A15).

| | Peaks | Orbit | State |
|---|---|---|---|
| **B** | S20 1-2 slow (682.8, 333.8) z 9.7; S60 1-1 slow (1180.6, 1404.0) z 8.9; **S47 1-2 slow (988.6, 845.9) z 10.4, within 2 px of the place pushed before the search** | a 63, e 0.57, i 38.5, node 321.5, 28.8 au; chi-square 1.8 for 7 | Linked candidate, three sectors |
| **A** | S20 1-2 fast (737.8, 731.7) z 13.1; S47 1-1 fast (1366.5, 617.3) z 12.0 | a 27.0, e 0.45, i 24.9, node 25.6, 14.9 au; chi-square 0.6 for 3 | Linked candidate, two sectors |
| C | S20 1-2 slow (435.5, 352.7) z 8.5; S47 1-2 slow (1208.2, 258.5) z 7.8 | r 46, i 28.4, node 28.5; chi-square 0.15 for 3 | Possible link only: chance 0.066, not seen in S60 1-1, weak entry GCT0346 |

Known objects: nothing in JPL's database has the orbit of A or B; session K found nothing at the S20 places. Not compared yet: the lists of recent reports against the joint orbits.

Other open peaks: S12 1-4 fast (529.3, 703.4) z 9.8, not found again in S39 1-1 and 1-2 (95% of its orbits); S12 1-4 slow (917.3, 1765.0) z 8.7, not found in S39 1-4 (66% of its orbits); S19 1-3 slow (53.1, 262.4) z 10.3, not found again in S44 2-3 (100% of its orbits).


## Fields
Counts are forward/reversed at z 6.5, 7.0 and **7.5** after cuts. Depth is the median S/N of injections at V = 20.5. Known objects: V < 22, or found at z 7 or more.

| Field | Fast counts | Known, fast | Depth | Slow counts | Known, slow | Depth |
|---|---|---|---|---|---|---|
| 0012_1_4 | 26/20, 4/1, **2/0** | (471155) 2010 GF65 V 20.9 z 14.4 | 21 | 5/4, 4/1, **4/0** | (47932) 2000 GN171 V 20.9 z 15.0; (471155) 2010 GF65 V 20.9 z 13.0; 2013 JW63 V 21.5 z 6.8; 2002 GN32 V 21.5 not found; (523706) 2014 HF200 V 21.5 z 8.4 | 14 |
| 0019_1_3 | 20/18, 5/3, **4/0** | (503273) 2015 PN291 V 20.0 not found; (523746) 2014 UT114 V 20.7 z 31.5; (248835) 2006 SX368 V 21.6 z 9.2; (679995) 2022 YM7 V 22.2 z 7.8 | 30 | 8/1, 4/0, **4/0** | (470443) 2007 XV50 V 21.4 z 13.9; 2018 PO175 V 22.0 z 10.7 | 21 |
| 0039_1_3 | 24/27, 3/4, **1/0** | (440904) 2006 VA V 18.5 not found; (875354) 2003 HM57 V 20.1 z 12.0; 2021 LN8 V 20.3 not found; (463663) 2014 HY123 V 21.6 not found | 14 | 8/6, 2/2, **1/0** | (28978) Ixion V 19.4 not found; 2010 KZ39 V 20.7 z 15.5 | 10 |
| 0031_1_3 | 19/6, 5/0, **2/0** | (866819) 2015 TP237 V 18.6 not found; 2019 UH12 V 20.2 z 39.4 | 33 | 14/0, 9/0, **8/0** | (47171) Lempo V 19.8 z 45.7; (55637) Uni V 19.9 z 35.2; (144897) 2004 UX10 V 20.4 z 35.0; (341520) Mors-Somnus V 21.4 z 12.7; (145474) 2005 SA278 V 21.9 z 11.1; (523618) 2007 RT15 V 21.9 z 9.0; (26308) 1998 SM165 V 22.0 z 13.9; (613490) 2006 RJ103 V 22.2 z 8.4 | 25 |
| 0027_1_3 | 40/13, 9/0, **5/0** | 2020 KY7 V 20.2 not found; 2020 OM92 V 20.9 not found; 2024 OZ14 V 21.1 z 18.2; (120061) 2003 CO1 V 21.9 z 8.9; 2022 OU15 V 21.9 not found | 29 | 3/0, 1/0, **1/0** | (671593) 2014 NT86 V 21.4 z 13.1; 2025 MR351 V 22.0 not found | 19 |
| 0012_1_1 | 39/45, 4/5, **0/0** | C/2014 W2 (PANSTARRS) V 21.8 not found | 18 | 7/5, 2/1, **0/0** | 2011 HP83 V 20.7 not found; 2011 HO60 V 21.9 not found | 10 |
| 0018_1_1 | 52/49, 8/9, **1/1** | (860375) 2014 AD17 V 20.0 not found; 2020 VF1 V 20.2 z 40.9 | 25 | 3/3, 1/0, **0/0** | none | 17 |
| 0020_1_2 | 58/38, 6/3, **1/0** | none | 37 | 9/2, 4/0, **3/0** | 2018 RH138 V 21.9 z 9.2 | 30 |
| 0039_1_1 | 41/38, 4/3, **0/0** | none | 19 | 21/12, 10/3, **3/2** | 2011 HP83 V 20.8 z 6.6; 2011 HO60 V 21.9 z 7.3 | 13 |
| 0039_1_2 | 34/58, 6/3, **0/0** | none | 20 | 17/12, 5/2, **2/0** | 2026 ED138 V 19.6 z 32.2; 2026 GS28 V 21.6 not found; 2026 HA23 V 21.8 not found | 15 |
| 0031_1_2 | 64/33, 14/4, **3/1** | C/2020 S4 (PANSTARRS) V 20.4 not found; (418993) 2009 MS9 V 22.3 z 12.4 | 41 | 10/5, 6/2, **6/2** | (120348) 2004 TY364 V 20.3 z 48.2; 2017 OG69 V 21.8 z 9.7; (472262) 2014 QN441 V 22.0 z 14.0; (437360) 2013 TV158 V 22.1 z 11.4 | 34 |
| 0047_1_2 | 42/42, 4/4, **0/2** | C/2024 C2 (PANSTARRS) V 21.0 not found | 39 | 11/3, 4/0, **2/0** | (230965) 2004 XA192 V 19.7 not found | 31 |
| 0033_1_1 | 71/61, 7/8, **3/0** | C/2011 KP36 (Spacewatch) V 20.1 z 32.2 | 35 | 13/8, 8/1, **5/0** | (547893) 2010 WN75 V 21.6 z 16.5; 2012 VB116 V 22.0 z 10.4; (523764) 2014 WC510 V 22.1 z 9.4; (523761) 2014 WU509 V 22.1 z 10.1; 2012 YF12 V 22.3 z 7.7 | 30 |
| 0044_2_3 | not done | | | not done | | |
| 0098_1_4 | not done | | | not done | | |
| 0069_1_1 | 35/25, 7/1, **1/0** | 2026 SE12 V 21.8 z 18.6 | 38 | 6/2, 3/0, **3/0** | (523793) 2015 OV79 V 22.0 z 9.8 | 29 |

Total fast, 14 fields, forward/reversed: z 6.5 565/473, z 7.0 86/48, z 7.5 23/4.

Total slow, 14 fields, forward/reversed: z 6.5 135/63, z 7.0 63/12, z 7.5 42/4.

## Peaks at z >= 7.5 with no match in `search/known.py`, and all reversed peaks

| Field | Range | Search | x | y | BTJD | vx | vy | Delta au | z | V | shape | Known (search/known.py) | List of session K | Picture |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0012_1_4 | fast | fwd | 529.3 | 703.4 | 1639.32 | 9.73 | 3.60 | 13.8 | 9.8 | 21.6 | 0.93 | - | none (JPL sb_ident: nearest (2014 CZ23) at 162 arcsec (more than 3 px)) | Clean point source, odd and even bins agree, growth in both orbits with a pause in the middle; weak in part 1 and 4 of 6 |
| 0012_1_4 | slow | fwd | 917.3 | 1765.0 | 1639.32 | 4.61 | -0.18 | 33.1 | 8.7 | 22.0 | 0.90 | - | weak GCT0301, 2.7 px (also: GCT0409 (weak, 7.9 px), 2026 HT18 (weak, 9.1 px), 2026 HH17 (weak, 19.6 px); JPL sb_ident: nothing within 0.06 deg box) | Clean point source, odd and even bins agree, growth in both orbits |
| 0019_1_3 | fast | fwd | 435.3 | 644.9 | 1828.63 | -15.86 | -0.39 | 8.4 | 8.9 | 21.2 | 0.87 | - | none (JPL sb_ident: nearest (2014 QQ38) at 245 arcsec (more than 3 px)) | Smeared, most signal from two of six parts; asteroids on its path can give 1 to 1.5 of its z (dose 1.1) |
| 0019_1_3 | slow | fwd | 53.1 | 262.4 | 1828.64 | -3.29 | -0.08 | 64.6 | 10.3 | 22.0 | 0.85 | - | weak GCT0438, 12.9 px (JPL sb_ident: nothing within 0.06 deg box) | Point source in most parts, odd and even bins agree, steady growth with a gap in the middle; path crosses a star and starts near x 10 |
| 0031_1_3 | fast | fwd | 197.8 | 1107.4 | 2157.24 | 13.40 | 3.63 | 15.4 | 8.1 | 21.4 | 0.83 | - | none (JPL sb_ident: nothing within 0.06 deg box) | Broad and stretched; asteroids on its path can give about 2 of its z (dose 1.7) |
| 0027_1_3 | fast | fwd | 2034.9 | 755.9 | 2048.46 | 7.73 | -0.28 | 18.3 | 9.1 | 19.7 | 0.88 | - | none (Jupiter 10.7 deg; Saturn 10.31 deg; Pluto 9.48 deg; JPL sb_ident: nearest 21883 (1999 UC25) at 177 arcsec (more than 3 px)) | Residue of a bright asteroid: catalogued objects on its path (dose 168); one step at BTJD 2042 at the CCD edge |
| 0027_1_3 | fast | fwd | 848.9 | 1077.4 | 2048.46 | 17.80 | 1.01 | 4.6 | 7.7 | 22.4 | 0.90 | - | none (crossed by (262) Valda V 15.5 (0.64 px, 0.2 d)) | Residue: bright catalogued asteroid on its path (dose 19), stretched along the motion |
| 0027_1_3 | fast | fwd | 1533.4 | 1954.9 | 2048.46 | 12.07 | -4.37 | 8.5 | 7.6 | 22.9 | 0.92 | - | none | Small point source, weak in single parts; asteroids on its path can give about 2 of its z (dose 1.5) |
| 0018_1_1 | fast | rev | 123.3 | 1587.3 | 1802.85 | -13.39 | 2.27 | 6.6 | 7.6 | 20.4 | 0.81 | - | - |  |
| 0020_1_2 | fast | fwd | 737.8 | 731.7 | 1855.67 | 8.58 | -0.35 | 14.7 | 13.1 | 22.2 | 0.87 | - | none (JPL sb_ident: nothing within 0.06 deg box) | Clean point source in all six parts, odd and even bins agree, straight growth in both orbits. Best peak of this list |
| 0020_1_2 | slow | fwd | 682.8 | 333.8 | 1855.70 | 5.04 | 0.69 | 28.0 | 9.7 | 22.5 | 0.96 | - | none (JPL sb_ident: nothing within 0.06 deg box) | Clean point source, odd and even bins agree, straight growth in both orbits |
| 0020_1_2 | slow | fwd | 435.5 | 352.7 | 1855.70 | 3.31 | -0.07 | 52.5 | 8.5 | 22.7 | 0.93 | - | weak GCT0346, 2.4 px (JPL sb_ident: nothing within 0.06 deg box) | Point source, seen weakly in all six parts, straight growth; even bins stronger than odd (5.8 against 3.6) |
| 0039_1_1 | slow | fwd | 523.0 | -0.7 | 2375.78 | -4.70 | 0.30 | 27.1 | 8.9 | 20.9 | 0.81 | - | weak 2026 GS28, 26.0 px (JPL sb_ident: nothing within 0.06 deg box) | On pixel row 0: edge residue |
| 0039_1_1 | slow | fwd | 1197.7 | 0.8 | 2375.78 | -2.67 | -0.11 | 73.6 | 9.3 | 20.7 | 0.93 | - | none (JPL sb_ident: nearest (2008 BQ58) at 246 arcsec (more than 3 px)) | On pixel row 0: edge residue |
| 0039_1_1 | slow | fwd | 1259.7 | -0.1 | 2375.78 | -1.67 | 0.05 | 88.9 | 8.0 | 21.3 | 0.86 | - | none | On pixel row 0: edge residue |
| 0039_1_1 | slow | rev | 1292.7 | 7.5 | 2375.78 | 3.83 | -0.33 | 51.2 | 7.6 | 20.8 | 0.85 | - | - |  |
| 0039_1_1 | slow | rev | 1433.6 | 2.9 | 2375.78 | 3.17 | -0.12 | 54.2 | 8.1 | 21.0 | 0.87 | - | - |  |
| 0039_1_2 | slow | fwd | 2039.1 | 579.6 | 2375.78 | -1.92 | 0.24 | 81.5 | 8.6 | 22.1 | 0.85 | - | none (JPL sb_ident: nothing within 0.06 deg box) | At the CCD edge (x 2039), on the CCD for half of the sector, on a bright column streak: residue |
| 0031_1_2 | fast | fwd | 399.5 | 1802.5 | 2157.24 | -17.01 | -5.95 | 10.8 | 7.5 | 22.8 | 0.84 | - | none |  |
| 0031_1_2 | fast | rev | 277.8 | 745.7 | 2157.24 | 17.10 | -5.45 | 7.0 | 7.6 | 23.0 | 0.80 | - | - |  |
| 0031_1_2 | slow | fwd | 1091.3 | 2037.1 | 2157.27 | -2.49 | 0.18 | 77.4 | 7.6 | 22.7 | 0.82 | - | none | Near the CCD edge (y 2037), broad streaks in the second half: residue |
| 0031_1_2 | slow | rev | 82.0 | 765.8 | 2157.27 | 3.66 | 0.53 | 38.2 | 7.6 | 22.6 | 0.88 | - | - |  |
| 0031_1_2 | slow | rev | 39.3 | 759.4 | 2157.27 | 5.83 | 1.25 | 22.6 | 8.8 | 22.2 | 0.85 | - | - |  |
| 0047_1_2 | fast | rev | 959.5 | 351.2 | 2593.38 | -18.31 | -0.36 | 10.9 | 7.8 | 22.6 | 0.95 | - | - |  |
| 0047_1_2 | fast | rev | 1532.2 | 875.8 | 2593.38 | -14.56 | 1.62 | 10.8 | 7.5 | 22.6 | 0.93 | - | - |  |
| 0047_1_2 | slow | fwd | 988.6 | 845.9 | 2593.39 | 5.14 | 0.75 | 26.8 | 10.4 | 22.3 | 0.95 | - | none (JPL sb_ident: nothing within 0.06 deg box) | Clean point source, both orbits, odd and even agree. Link B, at the predicted place |
| 0047_1_2 | slow | fwd | 1208.2 | 258.5 | 2593.39 | 3.34 | -0.08 | 47.1 | 7.8 | 22.8 | 0.91 | - | weak GCT0229, 13.2 px | Small point source, odd bins stronger than even. Possible link C |
| 0033_1_1 | fast | fwd | 1708.1 | 1489.9 | 2214.66 | -10.89 | 3.18 | 11.8 | 16.5 | 18.3 | 0.84 | - | none (JPL sb_ident: nearest 749360 (2014 HO171) at 120 arcsec (more than 3 px)) | Long smear along the motion, a third of the signal in one jump at the end of the sector: residue, though no bright catalogued asteroid is on its path (dose 0.27) |
| 0033_1_1 | fast | fwd | 489.5 | 601.3 | 2214.66 | -13.95 | 2.55 | 8.1 | 7.6 | 22.6 | 0.95 | - | none | Small point source close to the threshold, uneven growth |
| 0069_1_1 | slow | fwd | 1719.6 | 1410.6 | 3196.29 | -3.79 | 0.22 | 34.8 | 8.2 | 22.7 | 0.85 | - | not yet | Small point source, both orbits. Third sector of MIT Candidate-5, very probably 2025 VS38 |
| 0069_1_1 | slow | fwd | 1929.7 | 1678.6 | 3196.29 | -5.27 | 0.03 | 23.0 | 7.6 | 22.7 | 0.64 | - | not yet | Small point source with a dark row beside it. TESS TNO-11 |

## Peaks at z >= 7.5 matched to a known object by `search/known.py`

| Field | Range | Search | x | y | BTJD | vx | vy | Delta au | z | V | shape | Known (search/known.py) | List of session K | Picture |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0012_1_4 | fast | fwd | 755.9 | 1094.7 | 1639.32 | 5.69 | 0.06 | 22.6 | 14.4 | 21.6 | 0.70 | (471155) 2010 GF65 V 20.9, 0.1 px | match (471155) 2010 GF65, 0.3 px |  |
| 0012_1_4 | slow | fwd | 1336.5 | 228.2 | 1639.32 | 4.86 | 0.09 | 30.0 | 15.0 | 21.1 | 0.85 | (47932) 2000 GN171 V 20.9, 0.1 px | match (47932) 2000 GN171, 0.2 px (also: GCT0161 (weak, 2.3 px), GCT0066 (weak, 12.7 px), GCT0657 (weak, 13.7 px)) |  |
| 0012_1_4 | slow | fwd | 756.0 | 1094.7 | 1639.32 | 5.69 | 0.07 | 22.4 | 13.0 | 21.3 | 0.80 | (471155) 2010 GF65 V 20.9, 0.2 px | match (471155) 2010 GF65, 0.3 px |  |
| 0012_1_4 | slow | fwd | 1665.6 | 148.8 | 1639.32 | 3.93 | 0.01 | 35.7 | 8.4 | 21.7 | 0.87 | (523706) 2014 HF200 V 21.5, 0.2 px | match (523706) 2014 HF200, 0.5 px (also: NSC0567 (match, 2.6 px), GCT0436 (weak, 0.2 px), 2026 EL145 (weak, 11.7 px)) |  |
| 0019_1_3 | fast | fwd | 1419.9 | 1553.3 | 1828.63 | -8.02 | -0.47 | 16.2 | 31.5 | 21.2 | 0.91 | (523746) 2014 UT114 V 20.7, 0.1 px | match (523746) 2014 UT114, 0.3 px |  |
| 0019_1_3 | fast | fwd | 1699.0 | 2044.2 | 1828.63 | -8.77 | -1.60 | 12.9 | 9.2 | 22.2 | 0.92 | (248835) 2006 SX368 V 21.6, 0.5 px | match (248835) 2006 SX368, 1.2 px |  |
| 0019_1_3 | fast | fwd | 45.6 | 728.0 | 1828.63 | -10.56 | 0.75 | 12.0 | 7.8 | 22.3 | 0.86 | (679995) 2022 YM7 V 22.2, 0.1 px | match (679995) 2022 YM7, 0.3 px |  |
| 0019_1_3 | slow | fwd | 1942.7 | 712.1 | 1828.64 | -3.26 | 0.19 | 42.4 | 13.9 | 21.8 | 0.78 | (470443) 2007 XV50 V 21.4, 0.1 px | match (470443) 2007 XV50, 0.2 px (also: GCT0307 (weak, 3.5 px), 2004 UE10 (weak, 30.9 px)) |  |
| 0019_1_3 | slow | fwd | 1387.9 | 1997.0 | 1828.64 | -3.66 | -0.09 | 36.3 | 10.7 | 22.4 | 0.70 | 2018 PO175 V 22.0, 0.1 px | match 2018 PO175, 0.2 px |  |
| 0019_1_3 | slow | fwd | 1456.4 | 1119.8 | 1828.64 | -4.54 | 0.35 | 32.8 | 7.5 | 22.6 | 0.87 | (681280) 2004 VV130 V 22.6, 0.1 px | match (681280) 2004 VV130, 0.1 px |  |
| 0039_1_3 | fast | fwd | 172.2 | 961.9 | 2375.75 | 8.33 | 0.48 | 13.6 | 12.0 | 20.7 | 0.70 | (875354) 2003 HM57 V 20.1, 0.0 px | match (875354) 2003 HM57, 0.2 px |  |
| 0039_1_3 | slow | fwd | 1988.2 | 1193.5 | 2375.78 | 3.16 | 0.22 | 41.1 | 15.5 | 21.4 | 0.73 | 2010 KZ39 V 20.7, 0.1 px | match 2010 KZ39, 0.2 px (also: GCT0575 (weak, 1.6 px), 2026 EN147 (weak, 5.3 px), 2026 EN147 (weak, 11.7 px)) |  |
| 0031_1_3 | fast | fwd | 1168.6 | 731.3 | 2157.24 | 14.93 | -6.49 | 8.8 | 39.4 | 20.6 | 0.98 | 2019 UH12 V 20.2, 0.2 px | match 2019 UH12, 0.4 px |  |
| 0031_1_3 | slow | fwd | 1559.0 | 164.0 | 2157.27 | 4.69 | -0.09 | 27.5 | 45.7 | 20.0 | 0.93 | (47171) Lempo V 19.8, 0.1 px | match (47171) Lempo, 0.2 px (Uranus 9.59 deg; also: NSC0124 (weak, 0.2 px), GCT0226 (weak, 14.2 px)) |  |
| 0031_1_3 | slow | fwd | 1255.6 | 350.5 | 2157.27 | 3.76 | 0.24 | 40.7 | 35.2 | 20.3 | 0.89 | (55637) Uni V 19.9, 0.1 px | match (55637) Uni, 0.2 px (Uranus 11.59 deg; also: GCT0584 (weak, 3.8 px)) |  |
| 0031_1_3 | slow | fwd | 1411.6 | 654.6 | 2157.27 | 3.77 | 0.04 | 35.3 | 35.0 | 20.7 | 0.90 | (144897) 2004 UX10 V 20.4, 0.1 px | match (144897) 2004 UX10, 0.1 px (also: NSC0113 (weak, 0.1 px), NSC0239 (weak, 6.0 px)) |  |
| 0031_1_3 | slow | fwd | 1532.7 | 626.6 | 2157.27 | 3.58 | 0.13 | 37.6 | 13.9 | 22.0 | 0.81 | (26308) 1998 SM165 V 22.0, 0.2 px | match (26308) 1998 SM165, 0.2 px (Uranus 11.59 deg; also: NSC0239 (weak, 0.5 px)) |  |
| 0031_1_3 | slow | fwd | 581.2 | 116.1 | 2157.27 | 5.10 | 0.32 | 28.9 | 12.7 | 21.6 | 0.83 | (341520) Mors-Somnus V 21.4, 0.1 px | match (341520) Mors-Somnus, 0.1 px (also: GCT0291 (weak, 8.3 px), GCT0042 (weak, 12.4 px)) |  |
| 0031_1_3 | slow | fwd | 903.0 | 1511.8 | 2157.27 | 3.92 | 0.18 | 51.7 | 11.1 | 22.3 | 0.93 | (145474) 2005 SA278 V 21.9, 0.3 px | match (145474) 2005 SA278, 0.5 px (also: NSC0042 (weak, 0.2 px), GCT0374 (weak, 0.8 px)) |  |
| 0031_1_3 | slow | fwd | 297.8 | 149.0 | 2157.27 | 4.65 | -0.09 | 29.2 | 9.0 | 22.0 | 0.95 | (523618) 2007 RT15 V 21.9, 0.2 px | match (523618) 2007 RT15, 0.3 px (also: GCT0210 (weak, 11.0 px), 2003 UH292 (weak, 55.3 px)) |  |
| 0031_1_3 | slow | fwd | 785.6 | 375.7 | 2157.27 | 4.96 | 0.00 | 26.8 | 8.4 | 22.5 | 0.93 | (613490) 2006 RJ103 V 22.2, 0.1 px | match (613490) 2006 RJ103, 0.5 px |  |
| 0027_1_3 | fast | fwd | 1032.8 | 565.8 | 2048.46 | 9.12 | 0.19 | 13.4 | 18.2 | 21.6 | 0.90 | 2024 OZ14 V 21.1, 0.2 px | match 2024 OZ14, 0.4 px (Saturn 9.34 deg; Pluto 11.5 deg; also: 2025 OD831 (weak, 43.8 px)) |  |
| 0027_1_3 | fast | fwd | 1008.8 | 1531.6 | 2048.46 | 7.33 | 0.53 | 18.1 | 8.9 | 22.6 | 0.78 | (120061) 2003 CO1 V 21.9, 0.1 px | match (120061) 2003 CO1, 0.3 px |  |
| 0027_1_3 | slow | fwd | 2006.5 | 371.2 | 2048.48 | 4.10 | -0.08 | 32.0 | 13.1 | 21.8 | 0.83 | (671593) 2014 NT86 V 21.4, 0.4 px | match (671593) 2014 NT86, 0.8 px (Jupiter 8.83 deg; Saturn 8.19 deg; Pluto 7.45 deg; also: GCT0382 (weak, 10.8 px), 2025 OX343 (weak, 5.9 px), 2025 MC402 (weak, 7.4 px)) |  |
| 0018_1_1 | fast | fwd | 1314.6 | 1686.1 | 1802.85 | 13.51 | 4.61 | 9.3 | 40.9 | 20.6 | 0.98 | 2020 VF1 V 20.2, 0.1 px | match 2020 VF1, 0.9 px |  |
| 0020_1_2 | slow | fwd | 1397.9 | 1248.9 | 1855.70 | 3.90 | -0.26 | 39.3 | 9.2 | 22.6 | 0.95 | 2018 RH138 V 21.9, 0.2 px | match 2018 RH138, 0.3 px (also: NSC0006 (weak, 9.0 px), GCT0389 (weak, 13.2 px)) |  |
| 0039_1_2 | slow | fwd | 1286.0 | 1563.1 | 2375.78 | -3.15 | 0.12 | 56.9 | 32.2 | 20.4 | 0.79 | 2026 ED138 V 19.6, 0.1 px | match 2026 ED138, 0.7 px (also: DCP0001 (match, 2.4 px), 2026 GZ25 (weak, 13.9 px), 2026 HB18 (weak, 8.7 px)) |  |
| 0031_1_2 | fast | fwd | 1230.9 | 1018.7 | 2157.24 | -9.39 | -2.43 | 17.0 | 12.4 | 22.4 | 0.92 | (418993) 2009 MS9 V 22.3, 0.1 px | match (418993) 2009 MS9, 0.4 px |  |
| 0031_1_2 | fast | fwd | 1028.7 | 1696.4 | 2157.24 | -10.40 | 0.79 | 11.9 | 7.6 | 22.9 | 0.78 | 2024 XA48 V 22.8, 0.2 px | match 2024 XA48, 0.5 px |  |
| 0031_1_2 | slow | fwd | 408.1 | 827.3 | 2157.27 | -3.79 | -0.01 | 36.2 | 48.2 | 20.6 | 0.91 | (120348) 2004 TY364 V 20.3, 0.1 px | match (120348) 2004 TY364, 0.2 px (also: NSC0333 (weak, 0.1 px), NSC0788 (weak, 0.1 px)) |  |
| 0031_1_2 | slow | fwd | 216.7 | 1590.6 | 2157.27 | -4.19 | -0.04 | 33.3 | 14.0 | 22.1 | 0.86 | (472262) 2014 QN441 V 22.0, 0.0 px | match (472262) 2014 QN441, 0.4 px (also: NSC0671 (weak, 0.2 px), NSC0782 (weak, 0.2 px), GCT0531 (weak, 0.9 px)) |  |
| 0031_1_2 | slow | fwd | 395.6 | 1169.6 | 2157.27 | -3.84 | -0.37 | 34.9 | 11.4 | 22.4 | 0.90 | (437360) 2013 TV158 V 22.1, 0.3 px | match (437360) 2013 TV158, 0.3 px (also: GCT0350 (weak, 0.5 px), NSC0661 (weak, 0.7 px), HSC0024 (weak, 0.7 px)) |  |
| 0031_1_2 | slow | fwd | 1468.5 | 676.0 | 2157.27 | -3.99 | -0.00 | 40.9 | 9.7 | 22.6 | 0.85 | 2017 OG69 V 21.8, 0.2 px | match 2017 OG69, 0.7 px (also: NSC0484 (weak, 0.4 px)) |  |
| 0031_1_2 | slow | fwd | 544.2 | 1253.0 | 2157.27 | -3.71 | -0.24 | 43.4 | 7.7 | 23.0 | 0.98 | (495190) 2012 VS113 V 23.1, 0.1 px | match (495190) 2012 VS113, 0.8 px (also: NSC0553 (weak, 0.8 px), NSC0778 (weak, 0.8 px), GCT0106 (weak, 6.3 px)) |  |
| 0033_1_1 | fast | fwd | 2036.5 | 1769.1 | 2214.66 | -11.70 | 0.63 | 13.6 | 32.2 | 19.2 | 0.95 | C/2011 KP36 (Spacewatch) V 20.1, 0.4 px | weak C/2011 KP36 (Spacewatch), 0.3 px (JPL Horizons for C/2011 KP36 (Spacewatch): 0.1 to 3.6 px; JPL sb_ident: nearest C/2011 KP36 (Spacewatch) at 7 arcsec (within 3 px; motion not compared)) |  |
| 0033_1_1 | slow | fwd | 266.0 | 284.5 | 2214.68 | -4.17 | 0.12 | 34.7 | 16.5 | 21.9 | 0.89 | (547893) 2010 WN75 V 21.6, 0.2 px | match (547893) 2010 WN75, 0.2 px |  |
| 0033_1_1 | slow | fwd | 1497.0 | 1757.9 | 2214.68 | -4.68 | -0.00 | 27.2 | 9.4 | 22.4 | 0.80 | (523764) 2014 WC510 V 22.1, 0.1 px | match (523764) 2014 WC510, 0.6 px |  |
| 0033_1_1 | slow | fwd | 343.2 | 1175.7 | 2214.68 | -3.26 | -0.05 | 53.3 | 10.4 | 22.5 | 0.68 | 2012 VB116 V 22.0, 0.1 px | match 2012 VB116, 0.3 px (also: 2006 SL371 (weak, 20.1 px)) |  |
| 0033_1_1 | slow | fwd | 241.8 | 1790.6 | 2214.68 | -3.76 | -0.02 | 53.0 | 10.1 | 22.5 | 0.85 | (523761) 2014 WU509 V 22.1, 0.3 px | match (523761) 2014 WU509, 0.4 px (also: GCT0019 (weak, 0.4 px), 2004 VM78 (weak, 7.5 px)) |  |
| 0033_1_1 | slow | fwd | 975.9 | 749.4 | 2214.68 | -3.61 | 0.15 | 39.7 | 7.7 | 22.6 | 0.83 | 2012 YF12 V 22.3, 0.1 px | match 2012 YF12, 0.8 px |  |
| 0069_1_1 | fast | fwd | 1093.5 | 1606.8 | 3196.26 | -8.79 | 0.01 | 12.5 | 18.6 | 21.8 | 0.89 | 2026 SE12 V 21.8, 0.1 px | not yet |  |
| 0069_1_1 | slow | fwd | 876.0 | 1827.6 | 3196.29 | -3.64 | -0.15 | 36.3 | 9.8 | 22.3 | 0.84 | (523793) 2015 OV79 V 22.0, 0.2 px | not yet |  |
