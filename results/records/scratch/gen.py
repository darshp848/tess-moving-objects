import csv,json,re,sys
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
OUT='/home/user/tess-moving-objects/results/'
C=['no','name','alias','status','blind_z','tess_sectors','tess_forced_or_blind','ground','nights_alone','nights_note','years','rule_first','orbit','a_au','e','i_deg','q_au','r_au','epoch','orbit_class','magnitude','known_check','reported_by_others','independent_review','failures','files']
A=[]
def add(**k): A.append(k)
add(name='S23 1-2 slow (729.4, 253.2)',alias='peak 3 / signal 3',status='confirmed from the ground',blind_z='10.2',
 tess='S23 z 10.2 blind. S50 1-2 (1306.5, 211.9) z 6.7 blind, inside a box written first; above the second-sector limit 6.5, below the survey limit 7.5; chance 0.028.',
 ground='DECam 11 images; SDSS 1 scan; Pan-STARRS 16 images in five one-night stacks; CFHT two one-night stacks.',
 nights='14',nn='DECam 8 nights (single images, 2017 to 2024); SDSS 1 (2004); Pan-STARRS 5 one-night stacks (2010 to 2014), three of which also show it in single images. CFHT 2020: 2 more one-night stacks, not in the count.',years='2004 to 2024',
 rule='Provable: S50 box (0544340, 10:24, before the load); the six nights of 2004 to 2014 (rule dc2ebca 13:16, result bf331b3 14:07). Typed in file only: the DECam rules of 2017, 2018, 2021 and the reviewer\'s 2024 prediction (peak3_rules.txt came in one commit with the results, 2f46341 11:22; the review came with its result, c92bb01 11:53). By the letter only 4 DECam nights passed; the others were too shallow to count or, in 2021, under an earlier rule.',
 a='45.6869 +- 0.0011',e='0.16362 +- 0.00002',i='27.87784 +- 0.00001',q='38.212 +- 0.001',r='42.182',ep='JD 2458941.25 TDB, heliocentric, DECam only, formal errors',cls='trans-Neptunian',
 mag='r 22.3 to 22.5, g 23.1 to 23.2, i 21.6 to 21.9, z 21.5 (Pan-STARRS AB system). V about 22.7, from g and r. TESS V with the fixed V - T = 0.65 reads too bright for this red object.',
 known='24 Dec: MPC orbit file of 23 Dec, 3,117 reported orbits (GCT, SkyDex, Giorgi), MPC isolated tracklets, JPL position service, JPL distant list, SkyBoT on the six old nights, Han et al. No match. Not checked: embargoed lists, newest MPECs, lists published after 24 Dec.',
 others='nothing found',review='Yes, two AI sessions: the lead\'s reviewer (peak3_review.md) and session R (blind re-measurement, 0.01 arcsec rms). No astronomer.',
 fail='2025-06-01 DECam: S/N 4.7, no decision. 2017-03-28: blended with a fixed star, fails. CFHT uneven: the deepest night gives 2.9 where 6.5 is expected. A ZTF result was withdrawn (three blank images carried 63% of the weight). LCO 3.9 and WFI 4.8 stay below the limit. 2011-03-25 passes narrowly. i about 0.3 mag brighter in 2024 than in 2021, not explained.',
 files='lead: results/followup/peak3_final.md, peak3.md, peak3_review.md, peak3_rules.txt; archive-hunt: results/followup/peak3_single_nights.md, results/archive/peak3/; fable-review: review/peak3/')
add(name='S17 1-3 slow (955.9, 1606.6)',alias='Sector 17 object',status='confirmed from the ground',blind_z='8.6',
 tess='S17 z 8.6 blind. S43 1-2 (1753.3, 328.8) z 8.0 blind (slow range), inside a box written first; joint orbit chi2 0.09 for 3.',
 ground='DECam 5 images; SDSS 2 scans; Pan-STARRS stacks and single images; ZTF 708 images of 2018 to 2020 (S/N 31).',
 nights='27',nn='7 nights with single images (2 SDSS, 5 DECam); 20 as one-night stacks (11 Pan-STARRS, 9 ZTF). In 8 of the 11 Pan-STARRS nights single images pass too (12 images). The six ZTF nights of 2019 belong to the arc the first orbit was made from.',years='2009 to 2024',
 rule='Provable: ZTF first test (ff00f73 12:04, result 1669ceb 12:09); ZTF seasons 2018 and 2020 (f0a8e90 12:26, result f18202b 13:35); DECam 2018 (68f917e 12:49, result fada96e 12:57); DECam 2023 and 2024, SDSS (places in dc2ebca, 6486001, 2239048 before the results); S43 box (7fa28ca 13:03, load 13:22). Weak proof: Pan-STARRS catalogue rule (e403373 13:26:53) came 27 seconds before the result (3d235d4 13:27:20).',
 a='33.280',e='0.3642',i='38.720',q='21.16',r='23.51',ep='JD 2458777.06, heliocentric, 27 nights; covariance in s17_orbit8.json, errors not printed in the note',cls='trans-Neptunian (a is over 30.07 au). It crosses Neptune\'s orbit. Not a Centaur by this definition.',
 mag='r 21.7 to 21.9, g 22.9, i 21.3 to 22.0, z 20.8 to 21.4 (tied to Pan-STARRS stars). Session R reads 0.08 to 0.19 brighter (Legacy Surveys tie), not resolved. ZTF r 22.37 without colour terms: about 0.5 fainter than the single images, not explained.',
 known='24 Dec: MPC orbit file, JPL elements, JPL position service at five DECam nights, SkyDex clone and GCT, MPC isolated tracklets, SkyBoT. Not 2026 WM7 (24.4 deg away). No match. Not checked: Giorgi table by session F, embargoed lists, newest MPECs.',
 others='nothing found',review='Yes, session R (AI): five DECam images measured blind, all pass, rms 0.02 arcsec. SDSS, Pan-STARRS and ZTF not reviewed. No astronomer.',
 fail='2010-11-23: S/N 5.6 but too narrow, fails. 2012-11-02 and 2013-09-09: 1.6 and 1.4 sigma fainter than expected. Pan-STARRS catalogue positions scatter more than their errors (chi2 85 for 24). 2018-09-02 06:00 image: in a chip gap, not a miss. S/N of 2023 image 12.9 (A) against 7.7 (R). Controls of A did not pass through every cut. Chance rate of the S43 link not measured with search.chance.',
 files='archive-hunt: results/followup/s0017_1_3_955_1606_single_nights.md, results/archive/RULES.txt; fable-followup: s0017_1_3_955_1606_F.md; survey-b: s0017_1_3_955_1606.md; lead: s17_second_sector.md; fable-review: review/s17/')
add(name='S19 1-4 slow (71.9, 1900.3)',alias='peak 4 / signal 4',status='confirmed from the ground (stacks only)',blind_z='9.8',
 tess='S19 z 9.8 blind. S73 1-3 (1917.7, 1536.9) z 8.5 blind, inside a box written first; chance 0.030 (lead), 0.048 (linker). S59 1-4: blind MISS where z 9.5 was expected; forced sum at the predicted place S/N 5.3 before the fit (5.7 after it).',
 ground='ZTF 704 images (S/N 33, first review); 550 later images on a frozen orbit (S/N 26, session R); Pan-STARRS 35 images on 18 nights (S/N 13.6); LCO 58 images (weak).',
 nights='7',nn='All seven are weak one-night stacks of 2 to 6 images, S/N 5.1 to 6.2 (5 Pan-STARRS, 2 ZTF). No single image counts.',years='2010 to 2026 (summed); single nights 2010 to 2022',
 rule='Provable: S73 and S59 boxes (0544340 10:24); forced S59 test (e44392f 11:28, result 11:48); single nights (b7f3ed4 13:31, result 575e23c 13:46). Typed in file only: the ZTF rules (peak4_rules.txt came with the results, 441b6a3 11:59) and the first review.',
 a='39.18 (39.19 +- 0.01 from ZTF)',e='0.103',i='16.80',q='35.14',r='35.34',ep='JD 2458828.43, heliocentric; formal errors, too small (the source drifts 0.25 to 0.5 arcsec after 2024)',cls='trans-Neptunian (a near the 3:2 resonance with Neptune; not computed)',
 mag='ZTF r 22.33, g 22.93 (lead); r 22.61, g 23.19 (first review); r 22.25, g 22.93 (session R). No colour terms. V 22.6 to 22.9. The three differ by up to 0.36 mag; not resolved.',
 known='24 Dec: MPC orbits at their last date, 3,117 reported orbits, JPL position service on four dates, MPC isolated tracklets (few exist near the path), GCT, SkyDex, Giorgi, Han et al. No match. Not checked: embargoed lists, MPEC texts.',
 others='nothing found',review='Yes, two AI sessions (peak4_review.md; review/peak4). No astronomer.',
 fail='Blind miss in S59. First ZTF window fails (p 0.012). Controls high in crowded sky: 9 of 600 empty places pass like 2012-12-31. One change after the first run of the single-night test (star list per image). Session R measured 2011-10-23 at 4.7 and 2013-11-28 at 3.4 and 4.2, below the limit. LCO McDonald block holds unexplained star light.',
 files='lead: results/followup/peak4.md, peak4_review.md; archive-hunt: peak4_single_nights.md; fable-review: review/peak4/; methods: METHODS.md')
add(name='S7 1-3 slow (1666.0, 1976.8)',alias='S7 1-3 object',status='confirmed from the ground',blind_z='8.2',
 tess='S7 z 8.2 blind. No second sector. S34 1-4: no peak (its box held 42% of the first orbits; the final orbit puts it 6 px from the CCD edge). S61 1-4 rule written, not run.',
 ground='DECam 15 images; ZTF 515 images of 2018 to 2023 (S/N 27.9).',
 nights='9',nn='9 DECam nights, 11 positions; 2 of the nights only as the sum of 2 or 3 images (2015-03-08, 2024-01-30). Nights that pass a rule by the letter: 4 (17 Oct, 3 Nov and 4 Nov 2018; 30 Jan 2024).',years='2015 to 2024',
 rule='Provable: rule 2 (ab4ef58 12:56; the test FAILED); rule 3 on 2018 images (9d3e337 13:07, result 13:21, pushed 13:30): pass; rule 7 on ZTF (61d61dc 13:53, result 14:14): pass. Typed in file only: rule 8 on 2024 (same commit as its result, 5289a0b 14:10) and rule 5.',
 a='41.601 +- 0.003',e='0.1276',i='18.473',q='36.291',r='38.80',ep='JD 2458503.67 TDB, heliocentric, ground only, formal errors',cls='trans-Neptunian',
 mag='r 22.4 to 22.5, g 23.5 to 23.6, z 22.15 (DECam and ZTF, no colour terms). V about 22.9.',
 known='24 Dec: MPC orbit file of 24 Dec, 3,117 reported orbits, JPL elements and positions, MPC isolated tracklets. Not 2025 XA26, not 2026 ES136. No match. Not checked: SkyBoT, SkyDex entries newer than the list used, embargoed lists, MPECs.',
 others='nothing found',review='No result yet. Worker D says a review has started.',
 fail='First DECam pair (27 and 28 Jan 2019) fails: 0.87 to 1.04 mag apart in one day, NOT explained. March 2015 fails its rule (15% of shifted places pass); used as a lead only. The test for "same place on other nights" was loosened after a look, in favour of the object; without that, November 2017 fails. ZTF controls reach 12.9.',
 files='survey-d: results/followup/s7_1_3_1666_1977.md, s7_1_3_1666_1977_orbit.json')
add(name='S7 1-4 slow (783.8, 1741.8)',alias='second S7 1-4 object',status='confirmed from the ground',blind_z='8.4',
 tess='S7 z 8.4 blind. S34 1-4 (1666.9, 1962.4) z 8.2 blind. Worker E\'s ZTF orbit had put it at (1667, 1962) in a file pushed at 13:21, before worker N\'s result at 13:39. Neither follow-up record knows this yet; no joint fit is on file.',
 ground='DECam 8 nights (2 of them from the NSC catalogue only); ZTF 217 images (worker E, S/N 21.5); ZTF on a DECam orbit, three seasons, S/N 10.0, 10.5, 16.3 (session F).',
 nights='8',nn='Single DECam exposures. 3 nights pass every clause of the rule (2016-03-03, 2020-02-03, 2020-03-17). 5 more show it but fail a clause, mostly depth.',years='2015 to 2023',
 rule='Provable: DECam rule T8 (3048a5c 13:30, result 348fbf9 13:58); ZTF seasons on the DECam orbit (T6c, 4a2ae6b 13:34); worker E\'s third rule (20a0343 12:32, result 999bb9c 13:09); the S34 place (968883b 13:21).',
 a='47.59 +- 0.14 (DECam); 47.613 +- 0.008 (ZTF)',e='0.064 +- 0.010',i='30.860 +- 0.006',q='44.54 +- 0.37',r='45.577',ep='JD 2458503.6 TDB, heliocentric, TESS + DECam, no ZTF; formal errors',cls='trans-Neptunian',
 mag='r 22.0 to 22.1, g 22.3 to 22.5, z 21.5 to 21.8 (DECam zero points less 0.10; no colour terms). ZTF r 22.13. V about 22.3.',
 known='24 Dec: MPC orbit file, MPC Distant.txt, 3,152 reported orbits, JPL elements, MPC isolated tracklets, Han et al. Not TNO-8. No match. JPL position service answered for few dates. Not checked: SkyBoT, embargoed lists, MPECs.',
 others='nothing found',review='No. Two sessions (E and F) worked with separate tools, but F looked at the places given by E\'s orbit. A review by session R is announced.',
 fail='E\'s first two rule versions failed; the third passed. E\'s blind control (2021 CK46) failed. S/N 3.8 on another night at the place of 2019-12-11 (limit 3.5). Session R warns that shuffled data give false peaks of z 8.1 and 8.5 at (809, 1741) and (845, 1740), next to this peak. The 2015 and 2016 pixels were not seen.',
 files='fable-followup: results/followup/s0007_1_4_784_1742.md, s0007_1_4_336_1813_rules_F.txt; survey-e: s0007_784_1742.md; survey-n: STATUS-N.md, results/part-c/s0034_1_4_slow.json')
add(name='S6 1-4 fast (959.9, 1071.9)',alias='S6 1-4 object',status='confirmed from the ground',blind_z='10.0',
 tess='S6 z 10.0 blind. S33 1-3 (1412.2, 168.7) z 6.7 blind, below the survey limit of 7.5; the ground orbit put it at (1412.3, 168.7), written before the list was read below 7.5.',
 ground='DECam 2 images (11 and 12 Jan 2019, S/N 47 and 44); ZTF 339 images of 2018 to 2021 (S/N 26); MPC isolated tracklet C1M76NP (Kitt Peak V00, 19 Dec 2025, by others).',
 nights='3',nn='2 DECam nights measured here; 1 night is the tracklet of another survey. ZTF only as sums (best single image 4.6).',years='2018 to 2025',
 rule='Provable: ZTF blind test B (rule f121956 12:30); ZTF seasons C, D, E (rule 5 in da4f2f2 13:30, results 13:37 to 14:05); tracklet test (61d61dc 13:53, result 13:57); S33 1-3 place (3f498d8 14:24:02, result 37 seconds later). Typed in file only: the DECam rule 3 (first commit together with its first result, ab4ef58 12:56).',
 a='20.276 +- 0.001',e='0.348',i='18.956',q='13.213',r='13.92',ep='JD 2458479.087 TDB, heliocentric; formal errors, too small',cls='Centaur',
 mag='ZTF r 22.05, g 22.86, i 21.54 (no colour terms); DECam VR 21.9. V about 22.4.',
 known='24 Dec: MPC orbit file of 23 Dec, 3,117 reported orbits, JPL position service for one night, MPC isolated tracklets. No orbit matches. Not checked: SkyBoT, embargoed lists, MPECs, newer MPC files.',
 others='YES: unlinked tracklet C1M76NP of Dec 2025. Another survey has measured it.',review='No result yet. Worker D says a review has started.',
 fail='First DECam result was "nothing there"; the mask had removed the moving source. The source patches were seen before the corrected test. Without the shape test 7 of 400 shifted places pass (limit under 4). First ZTF look says nothing. S33 1-4: no match, the object was on the next CCD. Two planned known-object controls were not finished. Shifted places reach 11.7 in test E, not studied.',
 files='survey-d: results/followup/s6_1_4_960_1072.md, .json; results/part-d/s0033_1_3.json')
add(name='S19 1-2 fast (848.3, 803.2)',alias='peak 2 / signal 2',status='linked candidate (three sectors; ZTF sums)',blind_z='9.1',
 tess='S19 z 9.1 blind. S73 1-4 (417.7, 1790.3) z 9.0 blind, in a region written at 09:39. S59 1-1 (622, 2007): z 8.3 forced at the predicted pixel; the blind list held it at z 7.9 but the cuts threw it out.',
 ground='ZTF 454 images of 2018 to 2024 (S/N 34.9); 183 later images predicted (S/N 13.3, shifted places 3.5 at most). MPC isolated tracklets by others: G37 (21 Dec 2025) and V00 (17 Jan 2026), 7 positions within 0.9 arcsec.',
 nights='0 measured here; 2 by others',nn='No night in our own images shows it alone. The two tracklet nights were found by comparing the orbit with the MPC file; no rule was written first.',years='2018 to 2026',
 rule='Provable: S73 region (5879797 09:39); S59 place (8464a29 13:05:01, result 55 seconds later); ZTF windows (c109e5f 13:06, result 87f7c1d 13:10): two of three pass. The long ZTF prediction test used the default split of the peak 4 code; its rule is not a separate commit.',
 a='27.563 +- 0.001',e='0.3568',i='31.512',q='17.728',r='20.575',ep='JD 2458828.506 TDB, heliocentric; formal errors, too small',cls='Centaur',
 mag='ZTF r 22.09, g 22.86 (no colour terms). V about 22.4. Tracklets G 21.4 to 21.7.',
 known='24 Dec: MPC orbits, 3,117 reported orbits (GCT, SkyDex, Giorgi), MPC isolated tracklets. No orbit matches. JPL position service not on file. Newer SkyDex pages, embargoed lists, MPECs not checked.',
 others='YES: unlinked tracklets LA10352 (G37) and C1M26YP (V00). Others have measured it.',review='Running (session R, claimed 14:24). No result.',
 fail='ZTF December 2019 fails (p 0.012). Worker B\'s first ZTF try saw nothing (shallow). The margins over the controls are small in two windows. The methods session writes "confirmed from the ground"; by the words of FOLLOWUP.md that needs two nights, so it is not used here.',
 files='methods: METHODS.md, results/followup/peak2_years.json, peak2_itf.json; lead: results/part-epoch2/README.md')
add(name='S2 1-3 fast (1545.5, 1356.0)',alias='Sector 2 source',status='linked candidate (three sectors)',blind_z='28.7',
 tess='S2 z 28.7 blind. S43 2-1: S/N 7.9, targeted search on the orbit, AFTER the test was changed. S44 1-4: S/N 12.5, targeted at the predicted place, rule first; shifted places 3.0 at most. Neither later sector is a blind survey hit.',
 ground='ZTF sums only: September 2018 S/N 7.7 to 8.5; Aug to Dec 2021 S/N 6.7; Jul to Dec 2020 S/N 8.2.',
 nights='0',nn='No night shows it alone. Sums of many nights only.',years='2018, 2020, 2021',
 rule='Provable: S44 test (rule 5 in 08549e9 13:10, result 13:19): pass; ZTF 2020 (rule 11 in c3b5a1b 14:05, result 14:25): pass, after six blank images were dropped. Typed in file only: S43 (changed rule and result in one commit, e3ed800 13:01) and ZTF 2021 (rule 8 and result in 5d4f3c3 13:41).',
 a='8.80 +- 0.05',e='0.178',i='12.44',q='7.23 (from a and e)',r='7.30 (Sept 2018)',ep='not printed; no state vector in the repository',cls='Centaur',
 mag='TESS V 21.3 (V - T = 0.65), or as bright as V 20.7 by session R\'s comparison with a known object. ZTF r 22.2 to 22.5 for the point-like part, 20.5 in 20 arcsec. TESS sees about five times more light than ZTF.',
 known='24 Dec: MPC orbits, 4,099 JPL comets (two-body), reported lists, MPC isolated tracklets, session K. No match. All checks used the Sector 2 place, not the three-sector orbit.',
 others='nothing found',review='Partly: session R rebuilt the Sector 2 data and the ZTF offset with its own code. Its test of Sector 44 has a rule (14:30) and no result yet.',
 fail='ZTF test of other weeks fails (2.8 where 5.6 expected). ZTF Nov 2018 to 2019 fails three times (last 4.4 against 4.5). CFHT 11 Aug 2019 fails every rule. The sentence "no compact body to r 24.5" is withdrawn (14:31): a faint source of r 22 to 23 lies 1.3 arcsec from the later place, beside a star; found after looking, not a pass. ZTF peak lies 8 to 12 arcsec from the TESS place, not explained. "Stretched" is not shown in 2021. Ghost test unfinished for outputs 2 and 3.',
 files='lead: results/followup/s2peak_rules.txt; survey-b: results/part-b/s0002_1_3_peak_x1545.md; fable-review: review/s2/, REVIEW-FABLE.md')
add(name='S11 1-4 fast (973.4, 1831.6)',alias='Sector 11 object',status='linked candidate (two sectors)',blind_z='27.0',
 tess='S11 z 27.0 blind. S37 1-2 (375.5, 1525.5) z 23.4 blind, in a box written first. Run by the lead and by worker N with the same code: not two detections.',
 ground='DECam 23 May 2018: nine frames in 18 minutes, spread-out source, S/N 13.9 to 16.6. VST 18 March 2019: S/N 4.7, second look at the same frame.',
 nights='1 (rule not provable)',nn='23 May 2018 passes at p 0.00997 against a limit of 0.01. 18 March 2019 passes only at the second measurement (first p 0.08).',years='2018 to 2021',
 rule='Provable: S37 box (7fa28ca 13:03 linker; rule 4 in 5d4f3c3 13:41, result 13:49): pass; rule 7 on 18 March (3e88c0a 13:54): did NOT pass. Typed in file only: rules 5, 6 and rule 8 (23 May 2018); rule 8 and its result came in one commit, c3b5a1b 14:05.',
 a='not measured',e='1.004 +- 0.004 (lead, TESS); +- 0.010 (Astra); 0.998 in the orbit file, which adds ground positions',i='151.40 +- 0.01',q='16.71 +- 0.06 (TESS, Astra); 16.74 (file)',r='17.51 (2019)',ep='JD 2458610.238 TDB (time the light left)',cls='retrograde and near-parabolic, q 16.7 au. Bound or unbound is not decided.',
 mag='TESS V about 20.8 to 21.3 (S11), 21.6 (S37, worker N, V - T = 0.65). Ground: about 0.3 of the TESS light, profile 3 to 5 arcsec wide.',
 known='24 Dec: MPC orbits, 4,099 JPL comets, JPL query for i 145 to 157 and q 14 to 20 au, reported lists, tracklets, session K. No match. The place of 2018 to 2021 on the joint orbit was not run through the tracklet file.',
 others='nothing found',review='Running (fable-s11). Step 1 done: both peaks seen with its own cleaner, z 20.8 and 20.9, and the parallax fits the distances (factors 0.97 +- 0.17 and 1.15 +- 0.12). Its first cleaner gave only z 3.3 and was replaced after that look (null spread 5.8). DECam part not done. Astra (AI) reviewed the logic at 14:25.',
 fail='All point-source tests of Feb, March, June, July, Aug 2019 fail. The "spread light" idea came after those failures. 24 Aug 2016: 7.6 expected, 2.1 found, a miss. 7 April 2017, 2 Feb 2020, 1 March 2021: weaker than expected, no pass. The two February positions were "NOT accepted" in result 5 and are still in the fitted orbit. Rule 8 had four sets; sets C and D were not reported under rule 8. The DECam search of worker E also fails (no counterpart; its control passes). ZTF 2021 has only 21 images and can hardly decide. A clean DECam test (13 July 2018, rule 12, pushed 14:32) is open. Comet control: 2014 UN271 found, C/2019 E3 not measurable.',
 files='lead: results/followup/s11peak.md, s11peak_rules.txt, s11peak_orbit.json; survey-e: s0011_973_1832_rules.txt; survey-n: results/part-c/s0037_1_2.json; linker: STATUS-P.md; fable-s11: review-s11/')
add(name='S17 1-4 fast (1315.5, 548.4)',alias='S17 1-4 source',status='linked candidate (one sector + ZTF sums of one season)',blind_z='8.7',
 tess='S17 z 8.7 blind. No second sector tried.',ground='ZTF 290 images of September to November 2019 (S/N 22.7).',
 nights='0',nn='No single image and no single night is reported. Time-window sums only.',years='2019',
 rule='Provable: ZTF rule (3b7ae4a 12:33, result 2b05b77 12:52): days 13 to 25 and 25 to 45 predicted, pass. 2020 season (6d67fa7 13:53): no decision.',
 a='42.86 +- 0.13',e='0.8821 +- 0.0004',i='7.472',q='5.055',r='5.123',ep='MJD 58776.670 TDB, heliocentric; formal errors',cls='q is just below 5.2 au and a is 42.9 au: not a Centaur here. By the rule "otherwise" it falls under trans-Neptunian, but its orbit is comet-like and it was 5.1 au from the Sun.',
 mag='ZTF r 22.0 near opposition (no colour terms), fading to 22.4 at day -32. TESS V 22.2.',
 known='24 Dec: MPC orbits, JPL comets and asteroids by place and elements, MPC Distant.txt, SkyDex and GCT, MPC isolated tracklets. No match. Not checked: Giorgi table, embargoed lists, MPECs.',
 others='nothing found',review='No blind review. Session G refitted the orbit with its own code but used worker B\'s image loader.',
 fail='Days -68 to -46: 1.7 where 3.7 to 8.8 is expected. 2020 season: nothing (too shallow to count). Fades faster than distance explains. Shape and coma not studied.',
 files='survey-b: results/followup/s0017_1_4_1315_548.md; fable-followup-2: s0017_1_4_1315_548_G.md')
add(name='S18 1-3 slow (867.1, 1973.5)',alias='S18 1-3 source',status='linked candidate (one sector + ZTF sums); record unfinished',blind_z='9.6',
 tess='S18 z 9.6 blind. No second sector tried.',ground='ZTF: days 33 to 60 S/N 9.8, rest of season 16.5, days 200 to 470 S/N 17.8 (controls 4.4 at most).',
 nights='0',nn='Sums only.',years='2019 to 2021',
 rule='Provable: rules 4128157 13:00; first results 1e8dc1b 13:59; next season b66cdfa 14:13. The rule asks for BOTH later seasons; the last one is still open.',
 a='not on file',e='not on file',i='not on file',q='not on file',r='about 33 (fit distance of one sector)',ep='-',cls='probably trans-Neptunian; orbit not published in the repository',
 mag='TESS V 22.4 (V - T = 0.65).',
 known='Only the one-sector check: weak ideas GCT0287 and GCT0301. The comparison with the fitted orbit is not on file. THIS CHECK IS NEEDED FIRST.',
 others='open (GCT0287, GCT0301 not excluded on file)',review='No.',fail='The record is a three-line draft. Controls are still running.',
 files='survey-e: results/followup/s0018_1_3_rules.txt, s0018_867_1974.md (draft)')
add(name='S1 1-3 fast (676.8, 1697.3)',alias='S1 1-3 source',status='linked candidate (one sector + one night by others)',blind_z='9.1',
 tess='S1 z 9.1 blind, 17.0 px/day. No second sector run (S30 2-4 holds 81%).',ground='MPC isolated tracklet P10IKok (Pan-STARRS F51, 7 Aug 2018, four positions).',
 nights='1 (by others)',nn='No image was measured here.',years='2018',
 rule='Not a prediction: tool D had named the tracklet before the test. Chance below 1 in 1000 by shifted tracks.',
 a='14.7 (13.8 to 16.7)',e='0.52 (0.48 to 0.60)',i='29.0 (27.8 to 30.0)',q='7.0 (6.7 to 7.2)',r='7.15 +- 0.14',ep='August 2018; 68% ranges',cls='Centaur (if the link holds)',
 mag='Tracklet w 22.0. TESS V 22.4, corrected to 22.0.',
 known='Tool D with MPC orbits, comets, reported lists, tracklets; by elements with the improved orbit. No match. 2025 places not decisive (region 8 deg long). SkyBoT not checked.',
 others='YES: the tracklet is Pan-STARRS\' own, unlinked.',review='No.',fail='Three DECam images of 12 July 2018 could not be reached. No other tracklet of 2017 to 2019 fits.',
 files='survey-e: results/followup/s0001_677_1697.md, s0001_rules_e.txt')
add(name='S20 1-1 slow (1120.4, 1823.7)',alias='S20 1-1 / S47 1-1 link',status='peak with a second-sector link; the linking desk writes "linked candidate"',blind_z='7.3',
 tess='S20 z 7.3 blind, below the survey limit of 7.5. S47 1-1 slow (1704.9, 1823.1) z 8.3 blind. Joint orbit chi2 0.5 to 0.6 for 3. Found among 120 pairs; the box rule did not cover it. No chance rate on file.',ground='none',nights='0',nn='-',years='2020, 2022',
 rule='None. The link was found after both lists existed (de9f7a2 14:32).',a='52 to 142',e='0.29 to 0.81',i='19.11',q='not on file',r='37.3 +- 0.4',ep='95% ranges, two TESS lines only',cls='trans-Neptunian, if real',mag='V about 22.2 (TESS).',
 known='24 Dec 14:32: JPL position service, Han et al. tables, 3,117 reported orbits by orbit plane. HSC0857 (Giorgi) has the same plane within 0.04 deg but a listed distance over 40.5 au: OPEN. MPC orbit file and isolated tracklets not checked.',others='open (HSC0857)',review='No.',fail='No image of the ground. Chance level not given.',
 files='linker: STATUS-P.md, results/part-p/s0047_1_1_slow.json; survey-n: results/part-c/s0020_1_1_slow.json')

B=[ # name, z, identity, how sure, evidence, files
('S13 1-3 slow (994.7, 1995.3)','8.7','TESS TNO-9 (Han et al. 2026)','firm','Four elements agree within the errors of the paper; same CCDs. Seen on 8 DECam nights 2019 to 2024. Second sector S27 1-4 (819.6, 1979.6) z 12.5. Session R agrees.','fable-followup-2: s0013_1_3_995_1995.md; fable-review: review/s13/'),
('S13 1-3 slow (868.5, 1928.2)','8.7','Candidate-1 (Han et al. 2026, TESS only)','very probable, not proven','Tilt, distance and both CCDs agree; the paper prints no positions. Seen in DECam 2018 to 2024 (8 nights by G\'s review). Second sector S27 1-4 (740.1, 1969.5) z 10.6. Test in S94 and S105 not done.','fable-followup-2: s0013_1_3_869_1928.md; fable-review: review/s13/'),
('S13 1-3 slow (1527.8, 1959.3)','7.8','Candidate-3 (Han et al. 2026, TESS only)','very probable, not proven','Elements, distances and all three CCDs agree. Five DECam nights 2019 to 2022 on one orbit; one position was chosen among six, so one clean predicted night. S67, S95, S105 not searched.','fable-followup-2: s0013_1_3_1528_1959_rules_G.txt; survey-e: s0013_1528_1959.md'),
('S7 1-4 slow (335.8, 1813.4)','11.3','TESS TNO-8 (Han et al. 2026)','firm on elements, no position in print','a, e, i, r, sector and CCD agree. DECam 5 nights 2015 to 2020, ZTF four seasons. S34 1-4 (1145.5, 1993.6) z 10.0 blind; session F\'s orbit gives about (1140, 1994).','fable-followup: s0007_1_4_336_1813.md; survey-e: s0007_336_1813.md; survey-n'),
('S30 1-3 fast (793.7, 1341.5)','11.6','GCT0088 (G. Cerati, SkyDex; listed as not sent to the MPC)','firm','Elements agree; three DECam nights and ZTF. A Centaur (a 24.2, q 12.4).','survey-c: s0030_794_1341_ground.md'),
('S3 1-3 slow (373.7, 1776.3)','8.4','2026 XB1 = GCT0204 (G. Cerati; MPC)','firm','DECam orbit 2015 to 2018 predicts the MPC positions of December 2026. Also linked to S30 1-3 (48, 1741). Session R agrees.','fable-followup: s0003_1_3_374_1776.md; survey-c; fable-review: review/s3/'),
('S6 1-3 slow (101.5, 665.3)','8.0','DP2-U001 (SkyDex) and probably Candidate-6 (Han et al. 2026)','firm for DP2-U001, probable for Candidate-6','Place to about 1 px, speed, direction, brightness. S45 not looked at.','survey-d: s6_1_3_102_665_candidate6.md'),
('S1 1-4 slow (950.2, 1504.3)','8.9','GCT0130 (G. Cerati)','firm','Its published orbit, fixed at this peak, predicts the S28 1-4 peak (949.6, 1470.5), z 6.7, to 2.1 px.','survey-d: s1_1_4_slow_two_peaks.md'),
('S1 1-4 slow (307.8, 1153.9)','8.7','2025 NA550 (Rubin, 34-day arc)','probable, not tested','1.3 px after a shift of 0.19 deg along its orbit. Not seen in S28 1-4, where z near 7 is expected.','survey-d: s1_1_4_slow_two_peaks.md'),
('S11 1-3 fast (220.1, 582.0)','8.1','2025 MT437 (MPC, 22-day arc)','firm','Orbit from TESS (S11, S39), DECam, CFHT and two tracklets gives its 2025 places to 1 arcsec. Second sector S39 1-4 (1292.0, 144.1) z 8.3 blind.','survey-e: s0011_220_582.md'),
('S13 1-3 fast (954.2, 1281.8)','8.9','2025 NP607 (MPC)','firm','Within 0.4 px in worker D\'s tool; the pipeline list had it 19 px away.','survey-e: STATUS-E.md'),
('S7 1-3 fast (1910.4, 1125.2)','10.6','2026 EH139 (Rubin, MPC)','firm','Joint orbit through 14 MPC places in S7, and again in S34 1-3 fast (1343.0, 1127.7) z 8.5. One orbit through both sectors was not tried; a trend of 0.74 arcsec/day is left in S7.','fable-followup: s0007_1_3_1910_1125.md; survey-m'),
('S7 1-3 slow (921.4, 1774.2)','9.6','2026 ES136 (Rubin, MPC, 39-day arc)','probable','Joint orbit fits, but the error region is 37 arcmin long. Session F writes "already known"; session R says that is too firm.','fable-followup: s0007_1_3_921_1774.md; fable-review: REVIEW-FABLE.md'),
('S34 1-3 slow (1133.3, 641.7)','8.5','2026 GZ20 (MPC, 7-day arc)','firm','0.1 arcmin off its path. One orbit fits 11 MPC places and the TESS track; three moved controls fail.','survey-m: STATUS-M.md'),
('S20 1-1 slow (331.0, 364.0)','12.3','P9c0002 (SkyDex, 10 Dec 2026)','firm','Published place in S20 matches to 1 arcsec, same plane to 0.04 deg. Second sector S47 1-1 (830.6, 576.2) z 10.1, in a box written first.','linker: STATUS-P.md; survey-n'),
('S20 1-1 slow (534.1, 725.0)','10.6','TESS TNO-3 (Han et al. 2026)','very probable','r 39.4, a 52.6, e 0.29, i 27.16 against 39.7, 53.99, 0.311, 27.13; same two CCD-sectors. Second sector S47 1-1 (1179.9, 886.4) z 11.8, in a box written first. No position in print.','linker: STATUS-P.md; survey-n'),
('S10 1-4 slow (1273.4, 1886.3)','7.7','2026 ER137','probable','Within 15 px, similar rate.','survey-c: STATUS-C.md'),
('S20 1-4 fast (1768.9, 50.5)','7.9','C/2005 L3 (McNaught)','firm','Within 2 to 3 px; found by worker D\'s tool, not by the pipeline list.','survey-e: STATUS-E.md; known-desk: KNOWN-DIFF.md'),
]
Cc=[
('S28 1-3 fast (1479.7, 1957.5)','14.9','Clean point source. No ZTF image. DECam rule by session G pushed 14:11, no result. Session K not run. r about 16 au, i 38 to 62 deg if real.','survey-b'),
('S28 1-3 fast (194.3, 1343.6)','12.2','Clean point source, 17.9 px/day. DECam rule by session G, no result. Session K not run.','survey-b'),
('S47 1-1 fast (1366.5, 617.3)','12.0','Not vetted, no picture note, no known-object check on file.','linker'),
('S19 1-1 fast (1839.7, 1506.5)','11.2','Peak 1. Second program gives only 6.7 to 7.0. ZTF does not decide. No good second sector.','lead, methods, survey-b'),
('S36 1-4 fast (792.1, 791.9)','10.9','Clean point source. No match in six lists. Ground search running (worker C).','survey-c'),
('S19 1-3 slow (53.1, 262.4)','10.3','Point source in most parts; the path crosses a star near the CCD edge. Session K not run.','survey-j'),
('S12 1-4 fast (529.3, 703.4)','9.8','Clean point source. Session K not run. No follow-up claimed.','survey-j'),
('S38 1-3 fast (1649.6, 1521.6)','8.8','Clean, but nothing in S11, which held 95% of its orbits: counts against it.','survey-d'),
('S12 1-4 slow (917.3, 1765.0)','8.7','Clean point source. Session K not run. No follow-up claimed.','survey-j'),
('S19 1-1 slow (593.6, 1749.0)','8.6','No follow-up on file. Weak idea GCT0013.','lead'),
('S9 1-3 fast (1667.5, 1818.4)','8.5','8.4 in the survey run. Clean. ZTF: no test possible at first try; second try not reported.','survey-b, lead'),
('S9 1-3 fast (1741.6, 287.3)','8.5','Appears only in the rerun with the deeper asteroid mask. Not vetted.','lead (part-masktest)'),
('S43 1-2 fast (1047.2, 1450.1)','8.4','18.2 px/day, below z 8.5: the asteroid warning applies. Not vetted.','lead (part-epoch2)'),
('S33 1-3 fast (746.0, 485.9)','8.4','Clean point source. No match in S6 1-3 (shallow). S46 1-4 is run next.','survey-d'),
('S38 1-4 slow (1231.4, 1319.6)','8.3','Clean, but no match in S11 1-4, which held 96% of its orbits: counts against it.','survey-d'),
('S19 1-4 fast (1213.5, 945.0)','8.3','Faint asteroid light on its path is higher than on 91% of random tracks. Weak.','lead, methods'),
('S8 1-1 fast (1863.2, 1172.3)','8.1','Clean, 15.4 px/day. In reach of ZTF, not tried.','survey-m'),
('S7 1-4 fast (301.0, 25.1)','8.1','Second program 2.3. Two deep DECam nights show nothing: counts against it. A weak link to S73 1-4 is at chance level.','survey-e, fable-followup-2, linker'),
('S8 1-4 fast (1531.8, 1059.8)','8.1','Doubtful: stretched along the rows. S34 1-3 shows no partner.','survey-b'),
('S34 1-3 fast (286.4, 1828.9)','8.1','Clean, 15.4 px/day; the asteroid warning applies.','survey-m'),
('S23 1-2 fast (1110.7, 1511.9)','8.0','Faint asteroid light on its path is higher than on 95% of random tracks. Weak.','lead, methods'),
('S36 1-2 fast (886.7, 734.9)','9.5','Field finished at 14:36. Not vetted, no known-object check yet.','survey-m'),
('S36 1-2 slow (274.2, 1801.5)','9.2','Field finished at 14:36. Not vetted, no known-object check yet.','survey-m'),
('S37 1-3 slow (1444.0, 1010.8)','8.9','Field just finished. Not vetted.','survey-e'),
('S47 1-4 fast (1282.7, 1127.3)','8.6','Star-like, uneven growth, 16.7 px/day. No match in the pipeline list. Session K not run.','survey-n'),
('S37 1-3 fast (1570.4, 1009.7)','8.2','Field just finished, 16.2 px/day. Not vetted.','survey-e'),
('S7 1-4 fast (1659.2, 1290.0)','8.0','17.2 px/day; the asteroid warning applies. Four deep VR images would decide; not reachable.','survey-e, fable-followup-2'),
]
D=[
('S27 1-4 fast (80.4, 1173.7)','13.7','Probably a streak along the detector columns. A source on top of it is not excluded.'),
('S32 1-3 slow (730.9, 552.2)','13.6','Residue of asteroid (201) Penelope.'),
('S36 1-3 fast (767.4, 1158.6)','12.9','Broad, dark lobes, uneven. Not seen in 16 ZTF images that would show it.'),
('S20 1-4 fast (2037.6, 731.5)','12.6','Residue of asteroid (87) Sylvia.'),
('S32 1-3 fast (1499.5, 546.3)','12.1','Residue of (201) Penelope.'),
('S36 1-4 fast (1707.7, 2035.2)','11.6','CCD edge, smear, asteroid (409) Aspasia crosses.'),
('S21 1-3 slow (868.4, 425.5)','11.2','Smear, asteroid (83) Beatrix crosses.'),
('S28 1-3 slow (1893.5, 170.4)','10.9','Streak along the rows, star residue.'),
('S32 1-3 fast (835.7, 556.9)','10.3','Residue of (201) Penelope.'),
('S9 1-4 fast (699.8, 810.0)','9.9','Residue of asteroid (85) Io.'),
('S3 1-3 fast (315.1, 432.0)','9.8','NOT SEEN in two DECam z images deep enough to show it. Cause not found.'),
('S33 1-4 fast (1252.7, 335.0)','9.5','Residue: steps, dark patches, wide.'),
('S32 1-3 fast (1044.5, 562.7)','9.5','Residue of (201) Penelope.'),
('S20 1-4 fast (1546.8, 200.2)','9.5','Residue of asteroid (363) Padua.'),
('S34 1-3 fast (1074.7, 8.7)','9.1','Star residue at the CCD edge.'),
('S27 1-3 fast (2034.9, 755.9)','9.1','One step beside a bright streak at the CCD edge.'),
('S9 1-3 fast (767.2, 1800.8)','9.1','Smeared; the signal comes from the last two days.'),
('S19 1-3 fast (435.3, 644.9)','8.9','Smeared; two of six parts carry it.'),
('S4 1-3 slow (1870.5, 316.8)','8.8','Broad smear, star residue.'),
('S35 1-4 fast (1286.7, 1926.2)','8.6','Smeared; asteroid (445) Edna crosses.'),
('S38 1-3 fast (1126.7, 857.5)','8.5','Residue: asteroid 1999 CA4 and comet C/2020 J1 cross.'),
('S18 1-4 fast (1802.3, 1039.8)','8.5','Residue; asteroid (1746) Brouwer crosses.'),
('S17 1-3 fast (540.2, 964.6)','8.4','Smeared; the signal comes from the last days.'),
('S27 1-4 fast (262.3, 326.7)','8.3','Smeared star residue.'),
('S30 1-3 fast (565.0, 1535.9)','8.2','Half of the sector masked, stripes.'),
('S30 1-3 slow (267.0, 105.2)','8.2','Two peaks on one strip, very low weight.'),
('S32 1-3 fast (273.5, 188.5)','8.2','Star residue.'),
('S1 1-4 fast (1122.7, 1220.9)','8.1','Wide; most of the signal in the first sixth (worker D). Session G still calls it a peak, not tested.'),
('S31 1-3 fast (197.8, 1107.4)','8.1','Broad, wider than a star; probably bright asteroids.'),
('S7 1-3 fast (1868.2, 338.2)','8.1','Star residue (worker D). Session G: three deep DECam nights show nothing; a saturated star spoils the sharp test.'),
('S47 1-1 slow (262.5, 740.6)','8.1','Lies in a strip at x 253 to 275 that holds many failed peaks of the same CCD. My reading of the list; no picture was made.'),
('S38 1-4 fast (1021.5, 1328.2)','8.0','Star residue, long streaks.'),
('S8 1-4 fast (424.4, 186.5)','8.0','Bright and dark pairs beside stars, asteroid (236) near (worker B). Session G still calls it a peak and wants two VR images.'),
('S2 1-3 slow (1622.7, 1511.5)','8.0','NOT SEEN in ZTF, where 21 of 24 planted sources of r 22.2 are found.'),
]
# completeness check against machine list
R=json.load(open(S+'pk.json')); tot=set(); miss=[]; extra={'S47 1-1 slow (1704.9, 1823.1)','S37 1-2 fast (375.5, 1525.5)','S34 1-4 slow (1145.5, 1993.6)','S34 1-4 slow (1666.9, 1962.4)','S27 1-4 slow (819.6, 1979.6)','S27 1-4 slow (740.1, 1969.5)','S47 1-1 slow (1179.9, 886.4)','S47 1-1 slow (830.6, 576.2)','S73 1-4 fast (417.7, 1790.3)','S73 1-3 slow (1917.7, 1536.9)','S34 1-3 fast (1343.0, 1127.7)','S39 1-4 fast (1292.0, 144.1)','S43 1-2 slow (1753.3, 328.8)'}
def P(s): m=re.match(r'(S\d+ \d-\d) (fast|slow) \(([\d.-]+), ([\d.-]+)\)',s); return (m[1],m[2],float(m[3]),float(m[4]))
L=[P(x['name']) for x in A]+[P(t[0]) for t in B+Cc+D]+[P(t) for t in extra]
used=set()
for k,v in R.items():
    f,m=k.split('|')
    for d,x,b,p in v:
        if d!='fwd' or not x.get('good') or x['z']<8 or x.get('known'): continue
        h=[q for q in L if q[0]==f and q[1]==m and abs(q[2]-x['x'])<5 and abs(q[3]-x['y'])<5]
        if h: used.add(h[0]); 
        else: miss.append((f,m,round(x['x'],1),round(x['y'],1),round(x['z'],2)))
print('unassigned',sorted(set(miss))); print('not in machine list',[q for q in L if q not in used])
print(len(A),len(B),len(Cc),len(D),len(used))
STAMP=sys.argv[1]
with open(OUT+'OBJECTS.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['group','no','name','alias','status','blind_z','tess','ground','nights_alone','nights_note','years','rule_before_look','a_au','e','i_deg','q_au','r_au','epoch_frame','orbit_class','magnitude','known_check','measured_or_reported_by_others','independent_review','failures_contradictions','files'])
    for n,x in enumerate(A,1): w.writerow(['A',f'A{n}',x['name'],x['alias'],x['status'],x['blind_z'],x['tess'],x['ground'],x['nights'],x['nn'],x['years'],x['rule'],x['a'],x['e'],x['i'],x['q'],x['r'],x['ep'],x['cls'],x['mag'],x['known'],x['others'],x['review'],x['fail'],x['files']])
    e=lambda g,n,name,st,z,**k: w.writerow([g,f'{g}{n}',name,k.get('al',''),st,z]+['']*14+[k.get('kn',''),k.get('ot',''),'',k.get('fa',''),k.get('fi','')])
    for n,t in enumerate(B,1): e('B',n,t[0],'reported by others: '+t[3],t[1],al=t[2],kn=t[4],ot=t[2],fi=t[5])
    for n,t in enumerate(Cc,1): e('C',n,t[0],'peak, open',t[1],fa=t[2],fi=t[3])
    for n,t in enumerate(D,1): e('D',n,t[0],'tested and rejected',t[1],fa=t[2])
pre=open(S+'pre.md').read().replace('@@STAMP@@',STAMP); 
for t,g in (('NA',A),('NB',B),('NC',Cc),('ND',D)): pre=pre.replace('@@'+t+'@@',str(len(g)))
o=[pre]
o.append('## A in short\n\n| | Peak | Status | Blind z | TESS sectors | Nights that show it alone | a, e, i, q | Class | Others have it? | Independent review |\n|---|---|---|---|---|---|---|---|---|---|')
sect={0:'S23, S50 blind',1:'S17, S43 blind',2:'S19, S73 blind; S59 forced',3:'S7 only',4:'S7, S34 blind',5:'S6, S33 blind (6.7)',6:'S19, S73 blind; S59 forced',7:'S2 blind; S43, S44 targeted',8:'S11, S37 blind',9:'S17 only',10:'S18 only',11:'S1 only',12:'S20 (7.3), S47 blind'}
short=lambda s: re.sub(r' \+-.*','',s.split(' (')[0])
rv=['two AI sessions','session R (DECam part)','two AI sessions','started, no result','announced','started, no result','running','partly (Sector 2)','running (step 1 passes)','no','no','no','no']
for n,x in enumerate(A):
    orb='not on file' if x['a']=='not on file' else ('a open, e near 1, i 151.4, q 16.7' if n==8 else ', '.join(short(x[k]) for k in 'aeiq'))
    cl=['trans-Neptunian','trans-Neptunian','trans-Neptunian','trans-Neptunian','trans-Neptunian','Centaur','Centaur','Centaur','retrograde, near-parabolic','comet-like, q 5.06','open','Centaur, if real','trans-Neptunian, if real'][n]
    o.append(f"| A{n+1} | {x['name']} | {x['status']} | {x['blind_z']} | {sect[n]} | {x['nights']} | {orb} | {cl} | {x['others'].split(':')[0].split(' (')[0]} | {rv[n]} |")
o.append('\n'+open(S+'mid.md').read())
o.append('## A, object by object\n')
for n,x in enumerate(A,1):
    o.append(f"### A{n}. {x['name']}, {x['alias']}\n"); 
    for t,k in (('Status','status'),('TESS','tess'),('Ground','ground')): o.append(f"- **{t}:** {x[k]}")
    o.append(f"- **Nights alone:** {x['nights']}. {x['nn']} Years: {x['years']}.")
    o.append(f"- **Rule before the look:** {x['rule']}")
    o.append(f"- **Orbit:** a {x['a']} au; e {x['e']}; i {x['i']} deg; q {x['q']} au; r {x['r']} au. {x['ep']}.")
    for t,k in (('Class','cls'),('Magnitude','mag'),('Known-object checks','known'),('Measured or reported by others','others'),('Independent review','review'),('Failures and contradictions','fail'),('Files (branch: file)','files')): o.append(f"- **{t}:** {x[k]}")
    o.append('')
o.append('## B. Peaks that are objects reported by others\n\nThe search found them blind, but the main catalogue match did not name them. The finds belong to the people named.\n\n| | Peak | z | Object | How sure | Evidence | Files |\n|---|---|---|---|---|---|---|')
for n,t in enumerate(B,1): o.append(f"| B{n} | {t[0]} | {t[1]} | {t[2]} | {t[3]} | {t[4]} | {t[5]} |")
o.append('\n## C. One-sector peaks of z 8 or more, still open\n\nA peak is not an object. Session R finds that most fast peaks at 14 px/day or more with z below 8.5 are probably false.\n\n| | Peak | z | State | Branch |\n|---|---|---|---|---|')
for n,t in enumerate(Cc,1): o.append(f"| C{n} | {t[0]} | {t[1]} | {t[2]} | {t[3]} |")
o.append('\n## D. Peaks tested and rejected (z 8 or more)\n\nMost were rejected from the picture alone, by the worker who ran the field. Two were rejected because ground images do not show them (D11, D34); D3 failed both ways.\n\n| | Peak | z | Reason |\n|---|---|---|---|')
for n,t in enumerate(D,1): o.append(f"| D{n} | {t[0]} | {t[1]} | {t[2]} |")
o.append('\n'+open(S+'post.md').read())
open(OUT+'OBJECTS.md','w').write('\n'.join(o)+'\n')
