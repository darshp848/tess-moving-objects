# Object facts, extracted from the repo files

Extracted 25 December 2026 from the clone `tess-lead-view`. Nothing was measured, checked or judged here. All work described in the sources was done by AI sessions; no astronomer has checked it.

## How to read this file

Sources are given as branch:path:line. Four long paths are shortened:

| Short | Full path |
|---|---|
| MSG | main:assistant/report/mpc-final/message-MPCHLP-7734.md |
| SKY | main:assistant/report/skydex/tess-archive-distant-object-candidates.md |
| GPT32 | main:assistant/reviews-by-gpt/cloud-a32.md |
| GPT16 | main:assistant/reviews-by-gpt/cloud-a16-ground.md |

Age of the main files: main:FINDINGS.md (last commit 25 Dec 2026, 07:50 UTC) is newer than archive-hunt:ARCHIVE-HUNT.md (24 Dec, 19:15 UTC), which is newer than lead:results/OBJECTS.md. The per-object files mpc-1, mpc-2, mpc-3 (24 Dec, evening) are newer than OBJECTS.md on positions, magnitudes and orbits.

Tags for TESS detections:
- **[B]** blind first peak: found in the search output with no earlier prediction.
- **[BP]** peak of a blind search (whole CCD or strip) that lies at a place or in a box written down before from another sector or a ground orbit. The search did not use the prediction, but the choice of the peak did.
- **[F]** forced or targeted sum at a predicted place. Not blind.

z is the S/N of the TESS peak. Survey limit 7.5; limit for a second sector 6.5 (lead:results/OBJECTS.md:134). "Slow" and "fast" are the two search ranges. A field is sector, then camera-CCD, for example S23 1-2; the pair in brackets is the pixel place.
"computed" marks a number that I worked out from numbers in the source (mostly speed = hypot of vx and vy). One TESS pixel is 21 arcsec, so 1 px/day = 0.875 arcsec/hour (computed).

Two night counts are kept apart:
- **Nights that show it:** nights on which the record says the object is seen. FINDINGS counts nights of Mt Lemmon and Pan-STARRS here that are sums of several images of one night.
- **Nights reported:** nights with positions in the file sent to the Minor Planet Center (MPC).

---

## A1 (also "peak 3", "signal 3")

**TESS**
- S23 1-2 slow (729.4, 253.2), z 10.2 **[B]**. lead:results/OBJECTS.md:134
- S23 speed 3.50 px/day (computed). archive-hunt:results/part-gates/s0023_1_2_slow.json, peaks.fwd[1]
- S50 1-2 (1306.5, 211.9), z 6.7 (6.67) **[BP]**: "inside a box written first; above the second-sector limit 6.5, below the survey limit 7.5; chance 0.028". lead:results/OBJECTS.md:134
- S50 speed 3.59 px/day. lead:results/part-epoch2/README.md:5
- "Shifted bundles do as well in 3% of cases, so this link alone was not proof." lead:results/followup/peak3.md:45
- The orbit from ground images without TESS gives S/N 10.04 in S23 and 6.64 in S50. lead:results/followup/peak3.md:76

**Magnitude**
- TESS T 21.83 (S23), 22.20 (S50). lead:results/followup/peak3.md:81
- r 22.3 to 22.5, g 23.1 to 23.2, i 21.6 to 21.9, z 21.5; V about 22.7 from g and r. lead:results/OBJECTS.md:140
- r 22.33 to 22.50 per image. lead:results/followup/peak3_final.md:28-38

**Ground nights**
- Nights that show it: 27, 2004 to 2026, with the Dark Energy Camera (DECam), Bok, Mt Lemmon, Pan-STARRS, SDSS. main:FINDINGS.md:28
- Split: DECam 8, SDSS 1, Pan-STARRS 5 (one-night stacks), Mt Lemmon 11, Bok 2; two CFHT one-night stacks not counted. lead:results/OBJECTS.md:136
- Nights reported: 8 nights, 11 positions, all DECam, 2017 to 2024. lead:results/followup/peak3_final.md:5, 12-22
- Sent to the MPC on 24 Dec 2026, 15:36 UTC. main:FINDINGS.md:7

**How the ground images were found**
- Joint orbit of the two TESS sectors, then CFHT u stacks of June and July 2020: S/N 9.0; 200 shifted places reach 8.7 at most, p 0.005. lead:results/followup/peak3.md:43-50
- DECam 2021: "The orbit from TESS and CFHT alone predicts them to 0.5" and 0.2"" (predicted errors 1.7 to 3.7 arcsec). lead:results/followup/peak3.md:48
- Passes at 50 shifted places, for the seven tests: 2, 1, 0, 0, 0, 0, 0. lead:results/followup/peak3.md:57-66
- Mt Lemmon, 49 nights summed: S/N 27.8 (24.9 expected), 0 of 691 shifted sets as good. lead:results/OBJECTS.md:135
- Same sum counted again: none of 1,000, highest 7.5. archive-hunt:ARCHIVE-HUNT.md:29
- Bok, 23 March 2025: four single images at S/N 10 to 12; none of 4 x 1,000 empty places as high. archive-hunt:results/followup/peak3_single_nights.md:69

**Failed tests and doubts**
- "the order of the first camera rules cannot be proven; the Bok rule was changed after a first reading; second TESS sector below our limit". main:FINDINGS.md:28
- 1 June 2025 DECam S/N 4.7, no decision; 28 March 2017 blended, fails; CFHT uneven (2.9 where 6.5 is expected); a ZTF result was withdrawn (three blank images carried 63% of the weight); i about 0.3 mag brighter in 2024 than in 2021. lead:results/OBJECTS.md:144
- "Counted strictly, 4 images on 4 nights pass." lead:results/followup/peak3.md:68

**Known object?**
- No match. Embargoed lists and the newest circulars not checked. lead:results/OBJECTS.md:141-142
- Stricter check against published positions: "not in the lists named", strong. identity-3:identity/RESULT.md:15

---

## A2

**TESS**
- S17 1-3 slow (955.9, 1606.6), z 8.6 **[B]**. lead:results/OBJECTS.md:150
- S17 motion -6.19, -1.11 px/day = 6.29 px/day (computed). survey-b:results/followup/s0017_1_3_955_1606.md:3
- S17 in a second run of the search: z 7.76. refloor:REFLOOR.md:94
- S43 1-2 (1753.3, 328.8), z 8.0 slow, 7.8 fast **[BP]**: box written 13:02, field loaded 13:22. lead:results/followup/s17_second_sector.md:5-6
- S43 motion -0.85, 5.99 px/day = 6.05 px/day (computed). lead:results/followup/s17_second_sector.md:5-6
- Chance rate of the S17-S43 link not measured; the linker's estimate is below 0.001. lead:results/followup/s17_second_sector.md:9
- S57 1-4 (1198.0, 201.6), z 10.2 (10.23) **[BP]**: "blind, 0.1 px from the place pushed before". refloor:REFLOOR.md:10, 84
- S57 predicted motion -5.79, -0.61 px/day = 5.82 px/day (computed). refloor:refloor/RULES.md:29
- No second code was run on S57. refloor:REFLOOR.md:160

**Magnitude**
- TESS V about 22.2. survey-b:results/followup/s0017_1_3_955_1606.md:3
- r 21.7 to 21.9, g 22.9 (single images); ZTF r 22.37, "about 0.5 fainter than the single images, not explained". lead:results/OBJECTS.md:156
- r 21.5 to 22.0, g 22.8 to 22.9, i 21.1 to 22.0, z 21.1 to 21.3 (measured again, newer). mpc-1:mpc/A2.md:12
- ZTF, final: r 22.43. fable-followup:results/followup/s0017_1_3_955_1606_F.md:34

**Ground nights**
- Nights that show it: 33, 2009 to 2024, five telescopes. main:FINDINGS.md:29
- Split: SDSS 2, DECam 5, Pan-STARRS 11, ZTF 9, Mt Lemmon 6. lead:results/OBJECTS.md:152
- Nights reported: 13 nights, 15 positions, 18 Oct 2009 to 9 Nov 2024, stations 645, F51, W84. MSG:12
- Before the final selection: 21 positions on 14 nights. mpc-1:mpc/A2.md:5

**How the ground images were found**
- ZTF images within 13 days, searched around the TESS track, rule written first: S/N 7.3 at 1 arcsec E, 2 arcsec N of the TESS place; best of 24 empty regions 4.9. survey-b:results/followup/s0017_1_3_955_1606.md:15
- Later ZTF windows: S/N 8.9, 7.7, 7.8 against 300 shifted places with maxima 4.2, 3.3, 3.7. survey-b:results/followup/s0017_1_3_955_1606.md:43-46
- Seven ZTF seasons predicted, each p 0.003 of 300 shifts. fable-followup:results/followup/s0017_1_3_955_1606_F.md:21-31
- DECam: an orbit fitted without DECam predicts five places to 0.06 to 0.4 arcsec; 0 of 1,000 shifted places pass in each 2018 image. archive-hunt:ARCHIVE-HUNT.md:50
- Mt Lemmon, 43 nights summed: S/N 24.8 (26.3 expected), none of 545 shifted sets, highest 5.2. archive-hunt:ARCHIVE-HUNT.md:26
- TESS not used in the reported orbit; tracks of S17 and S43 lie 2 and 5 arcsec from it on average. mpc-1:mpc/A2.md:23

**Failed tests and doubts**
- "brightness differs by up to 0.5 mag between telescopes, not explained". main:FINDINGS.md:29
- 23 Nov 2010: S/N 5.6 but too narrow, fails; 2 Nov 2012 and 9 Sept 2013 are 1.6 and 1.4 sigma fainter than expected; Pan-STARRS catalogue positions chi-square 85 for 24. lead:results/OBJECTS.md:160
- "five of the 15 images are faint (S/N 5.4 to 6.4), all of them Pan-STARRS warps". MSG:13

**Known object?**
- No match; not 2026 WM7, not TNO-6. lead:results/OBJECTS.md:157-158
- Stricter check: "not in the lists named", strong. identity-3:identity/RESULT.md:12

---

## A5

**TESS**
- S7 1-4 slow (783.8, 1741.8), z 8.4 **[B]**. lead:results/OBJECTS.md:198
- S7 speed 3.35 px/day (computed). survey-e:results/part-c/s0007_1_4_slow.json
- S7 in a second run of the search: z 8.27. refloor:REFLOOR.md:93
- S34 1-4 (1666.9, 1962.4), z 8.2 **[BP]**: within 0.1 px of a place from the ZTF orbit pushed 13:21 before; 3.42 px/day. survey-e:results/followup/s0007_784_1742.md:39
- S61 1-4 (1960.0, 1876.7), z 6.8 **[BP]**; 3.46 px/day. lead:results/part-epoch2/README.md:14
- S61, second run (newer, disagrees): 6.46. "By the letter this is a miss that counts against it in S61 (6.46, limit 6.5; 91% of the planted objects pass). But a blind peak is 0.2 px from the place, and the forced score passes the rule written before". Forced sum 6.44 [F], highest of 300 copies 3.58. refloor:REFLOOR.md:114, 88, 13
- S88 1-4: nothing found; forced sum 5.13 [F]; weak test. refloor:REFLOOR.md:91

**Magnitude**
- TESS V 22.5; ZTF r 22.13, g 22.67, V about 22.4. survey-e:results/followup/s0007_784_1742.md:17
- r 22.0 to 22.3, g 22.3 to 22.8, z 21.5 to 21.9. lead:results/OBJECTS.md:204
- Means, measured again (newer): r 22.03, g 22.39, z 21.81. mpc-2:mpc/A5.md:16

**Ground nights**
- Nights that show it: 21, 2015 to 2026. main:FINDINGS.md:31 (newer)
- Nights that show it: 16, 2015 to 2023. lead:results/OBJECTS.md:39, 200 (older)
- Reason for the change: "8 DECam nights as before, and 13 Mt Lemmon nights instead of 8". archive-hunt:ARCHIVE-HUNT.md:150
- Nights reported: 8 nights, 13 positions, 3 March 2016 to 28 Jan 2023, station W84. MSG:15
- Two more images of 8 March 2015 were measured but not added, because the second session could not fetch them. report-3:report-3/HOW.md:18, 22

**How the ground images were found**
- ZTF from the set of orbits allowed by TESS. The first two versions of the rule failed, the third passed; season B S/N 15.3, highest of 200 shifted places 8.3, p 0.005. survey-e:results/followup/s0007_784_1742.md:22-32
- DECam at places of the ZTF orbit: 0 to 1 of 50 shifted places pass. fable-followup:results/followup/s0007_1_4_784_1742.md:28-42
- ZTF seasons on the DECam orbit: S/N 10.0 (highest of 400: 4.0), 10.5 (of 200: 5.09), 16.3 (5.14). fable-followup:results/followup/s0007_1_4_784_1742.md:64-68
- Mt Lemmon, 45 nights summed: S/N 26.9 (25.4 expected); 1 of 1,000 shifted sets as high; without places on bright sources 0, highest 3.7. archive-hunt:ARCHIVE-HUNT.md:132 (newer; lead:results/OBJECTS.md:199 has 22 nights, S/N 21.2)
- The TESS peaks of S7, S34, S61 lie 0.31, 0.24, 0.27 pixel from the orbit of the ground positions alone. mpc-2:mpc/A5.md:12

**Failed tests and doubts**
- "only three camera nights pass every condition; a test on a known object failed; two sessions disagree about one night (28 January 2023, S/N 15.3 or 7.1); the Mt Lemmon sum fails one clause". main:FINDINGS.md:31
- On the disagreement, session mpc-2 says "the higher value is right" (it finds 14.6; the second program 14.2) and explains the 7.1. mpc-2:mpc/A5.md:20 (FINDINGS still lists it as open)
- Clause of Mt Lemmon: no shifted set may be as high as the real one; one in 1,000 is, on a bright source; the count without such sources was chosen afterwards. main:FINDINGS.md:46
- The control object 2021 CK46 failed. lead:results/OBJECTS.md:208
- "the first night (2016 March 3) was reduced from raw data with a program made for this project, has no asteroid check of its time, and a star lies 4 arcsec away". MSG:16

**Known object?**
- No match; not TNO-8. lead:results/OBJECTS.md:205-206
- Stricter check: "not in the lists named", strong. identity-3:identity/RESULT.md:13

---

## A11

**TESS**
- S18 1-3 slow (867.1, 1973.5), z 9.6 **[B]**. lead:results/OBJECTS.md:294
- S18 speed 4.02 px/day (computed). survey-e:results/part-c/s0018_1_3_slow.json
- S18 in a second run of the search: z 9.02. refloor:REFLOOR.md:95
- S58 1-4 (195.6, 1620.7), z 15.1 **[BP]**: place from the ZTF orbit pushed 17:24, result 18:00. refloor:REFLOOR.md:9, 85
- S58 speed 3.98 px/day (computed). refloor:results/part-refloor/s0058_1_4_r1536_slow_floor5.json
- S58 forced sum 16.15 [F], highest of 300 copies 2.76. refloor:REFLOOR.md:106, 109
- S85 1-4 (1471.1, 1564.6), z 8.0 **[BP]**. refloor:REFLOOR.md:89
- S85 speed 4.11 px/day (computed). refloor:results/part-refloor/s0085_1_4_r1536_slow_floor5.json
- S85 forced sum 9.45 [F], highest of 300 copies 2.47. refloor:REFLOOR.md:107

**Magnitude**
- TESS V 22.4; ZTF r 22.20, g 22.93, i 21.65, V about 22.5. survey-e:results/followup/s0018_867_1974.md:17
- DECam r 22.01 and 22.08, g 22.90 and 23.03, z 21.16 to 21.58. mpc-2:mpc/A11.md:12-18
- CFHT r 22.18 to 22.27. link-1:link/RESULT.md:17-23

**Ground nights**
- Nights that show it: 19, 2018 to 2024. main:FINDINGS.md:32 (newer)
- Split: 3 DECam and 16 Mt Lemmon. archive-hunt:ARCHIVE-HUNT.md:129
- Nights that show it: 16. lead:results/OBJECTS.md:296 (older)
- These counts leave out the single images of 2010 to 2017, which the same FINDINGS line names under doubts.
- Nights reported: 10 nights, 14 positions, 6 Oct 2010 to 4 Nov 2018, stations F51, 809, T14, W84. MSG:50
- First version of the file: 7 positions on 4 nights; held back at first because the 2014 night was not tied to 2018. mpc-final:mpc-final/RESULT.md:11, 30

**How the ground images were found**
- ZTF from the set of orbits allowed by TESS: forward tests S/N 9.8, 16.5, 17.8, 13.6; highest of 200 shifted places 4.4, 4.2, 4.0, 3.4; p 0.005 each. survey-e:results/followup/s0018_867_1974.md:22-27
- DECam 2018 at places of the ZTF orbit, within 0.5 arcsec; 1 to 2 of 50 shifted places pass. survey-e:results/followup/s0018_867_1974.md:36-40
- Mt Lemmon, 43 nights summed: S/N 30.6 (26.1 expected); 1 of 1,000 shifted sets as high; without places on bright sources 0, highest 3.4. archive-hunt:ARCHIVE-HUNT.md:129 (newer; lead:results/OBJECTS.md:295 has 32 nights, S/N 27.0)
- Images of 2010 to 2017: "The places of all images were found with an orbit that includes sums and TESS. The search was not blind." link-1:link/RESULT.md:88
- Orbit test: no group of nights can be moved by more than 0.42 arcsec at 3 sigma (limit 10). mpc-final-2:mpc-final-2/RESULT.md:15

**Failed tests and doubts**
- "the rule for the camera nights was borrowed from another object; the Mt Lemmon sum fails one clause, see note 2; the images of 2010 to 2017 that tie 2014 to 2018 have one position per night, and two of them are faint". main:FINDINGS.md:32
- "The two oldest images are faint (Pan-STARRS 2010, S/N 5.7; ESO 2.2m 2011, S/N 7.2) and show the object brighter than the CFHT images predict." MSG:53
- A second control was not run. lead:results/OBJECTS.md:304

**Known object?**
- No match. First check called weak (its old place was uncertain by minutes to degrees). identity-3:identity/RESULT.md:17
- Repeated with the better orbit (newer): "This check is strong; the old one was weak." a14-blind:a14-blind/a11/RESULT-A11.md:5, 18-30
- Nearest tracklet 2007 TN463, 137 arcsec. a14-blind:a14-blind/a11/RESULT-A11.md:35
- The CFHT images of 28 January and 15 February 2012 belong to program 11BF25, a survey for distant objects: "that team may have seen this object before me". MSG:54

---

## A13

**TESS**
- S20 1-1 slow (1120.4, 1823.7), z 7.3 **[B]**, "below the survey limit of 7.5". lead:results/OBJECTS.md:326
- S20 speed 3.85 px/day (computed). survey-n:results/part-c/s0020_1_1_slow.json
- S47 1-1 slow (1704.9, 1823.1), z 8.3 **[B]**. lead:results/OBJECTS.md:326
- S47 speed 3.84 px/day (computed). linker:results/part-p/s0047_1_1_slow.json
- The link: "Found among 120 pairs after both lists existed; pairs this good are expected many times over the whole survey (linker). The ground carries the case." lead:results/OBJECTS.md:326

**Magnitude**
- V or T from TESS: not found.
- r 22.3 to 22.6, z 21.9 to 22.1. lead:results/OBJECTS.md:332
- r 22.1 to 22.7, z 21.9 to 22.1 (measured again, newer). mpc-1:mpc/A13.md:11

**Ground nights**
- Nights that show it: 12, 2015 to 2024, single images up to S/N 39. main:FINDINGS.md:33
- Split: nine nights 2015 to 2017 (Mosaic3 on the Mayall, 90Prime on the Bok, CFHT) and three Mt Lemmon nights 2020 to 2024. lead:results/OBJECTS.md:328
- Nights reported: 7 nights, 10 positions, 24 Nov 2015 to 24 Nov 2017, stations 695, T14, U90. MSG:18

**How the ground images were found**
- Orbit from two TESS sectors, then ZTF. Season 1: S/N 12.3, 0 of 2,000 shifted searches as good, best 11.3. Windows 3a: 10.3 (0; best 5.0). 3b: 18.5 (0; best 5.8). identity-2:IDENTITY-2.md:45-50
- ZTF season 2: S/N 3.9, 56 of 2,000 as good, **fails**. identity-2:IDENTITY-2.md:45-50
- Single nights: 0 or 3 of 200 shifted regions. identity-2:IDENTITY-2.md:56-66
- Mt Lemmon, 36 nights summed: S/N 17.2 (19.5 expected), 0 of 1,000, highest 3.0. archive-hunt:ARCHIVE-HUNT.md:130 (newer; lead:results/OBJECTS.md:327 has 30 nights, S/N 16.1)
- Later sum of Pan-STARRS images of 2010 to January 2015 along the old orbit: S/N 13.4 at +0.9 sigma; one clause failed (2 of 300 control tracks as high). arcs-1:arcs/RESULT.md:87-89

**Failed tests and doubts**
- "only four of the first nine nights passed the wide, blind rule; one planned test failed". main:FINDINGS.md:33
- "arc of two years; one weak image (S/N 6) on the first night; asteroids hint at a clock error of about 13 s in one Mayall image (under 0.01 arcsec)". MSG:19
- 26 January 2016 is the weakest night (not in the reported file: too narrow, may be a cosmic ray). mpc-1:mpc/A13.md:25

**Known object?**
- No match; not HSC0857 (85 to 87 degrees apart). lead:results/OBJECTS.md:333
- Stricter check: "not in the lists named", strong. identity-3:identity/RESULT.md:14

---

## A14 (Centaur; also "N1")

**TESS**
- S20 1-2 fast (737.8, 731.7), z 13.1 **[B]**. lead:results/OBJECTS.md:342
- S20 speed 8.59 px/day (computed). survey-j:results/part-a/s0020_1_2.json
- S47 1-1 fast (1366.5, 617.3), z 12.0 **[B]**. lead:results/OBJECTS.md:342
- S47 speed 8.49 px/day (computed). linker:results/part-p/s0047_1_1.json
- 7.4 arcsec/hour. lead:results/followup/n1.md:63
- "Joint orbit chi2 0.6 for 3. No third sector holds it." lead:results/OBJECTS.md:342

**Magnitude**
- TESS T about 21.6, V about 22.1. lead:results/followup/n1.md:16
- r 21.7 (Bok/BASS 2018), 22.66 (CFHT 2009). lead:results/followup/n1.md:16
- r 21.65 to 21.79 (2018), 22.64 to 22.90 (2009) (measured again, newer). mpc-1:mpc/A14.md:11
- CFHT 2009 r average 22.75. a14-blind:a14-blind/RESULT.md:44
- "r in 2009 is up to 0.3 mag fainter than in the older notes (22.6). The cause was not found." mpc-1:mpc/A14.md:48

**Ground nights**
- Nights that show it: 13, 2009 to 2026, three telescopes, S/N up to 51. main:FINDINGS.md:34
- Split: 5 CFHT and Bok/BASS nights, 8 Mt Lemmon nights. lead:results/OBJECTS.md:344
- Nights reported: 11 nights, 29 positions, 13 Dec 2009 to 18 Jan 2021, stations T14, F51, 695, I41, G96. MSG:64
- Before the added images: 21 positions on 5 nights. mpc-1:mpc/A14.md:5

**How the ground images were found**
- ZTF (test Z1) at places from the TESS-only orbit: S/N 8.7, highest of 120 shifted places 4.6. lead:results/followup/n1.md:31-41
- CFHT 2009: a pair 30 arcsec along the predicted line (1 sigma 27.7) and 0.5 arcsec across it; 0 of 50 shifted lines hold a pair. lead:results/followup/n1.md:21, 53
- BASS 2018 within 0.03 to 0.15 arcsec. lead:results/followup/n1.md:24-26
- Mt Lemmon, 42 nights summed: S/N 22.9 (24.1 expected), 0 of 1,000, highest 3.2. archive-hunt:ARCHIVE-HUNT.md:128
- Separate test, 77 other Pan-STARRS images: S/N 13.9; 0 of 222 and 0 of 1,000 decoys as high (highest 6.0); 220 of 220 planted objects found. a14-blind:a14-blind/RESULT.md:10, 18
- Reviewer of that test: S/N 13.7, 0 of 1,000. a14-blind:a14-blind/RESULT.md:51
- Not all of those images were new: "Some of these images had been looked at before." MSG:68

**Failed tests and doubts**
- "2 of 11 tests failed; the reported positions tie 2009 to 2018 only with two sets of faint images (S/N 5 to 7); a sum of 77 other images supports the link". main:FINDINGS.md:34
- The two failures: ZTF test Z2 (9 images, S/N 4.0) and CFHT test C1 (4 of 50 shifted places pass, 2 allowed). lead:results/OBJECTS.md:352
- "without the single one of 24 October 2012 the object would miss the added rule". mpc-final-2:mpc-final-2/RESULT.md:48
- CFHT 17 December 2020 lies 4 sigma off and is not in the file. MSG:69

**Known object?**
- No match. lead:results/OBJECTS.md:349-350
- Stricter check: "no match found", **weaker**, because its place is uncertain by minutes of arc outside 2009 to 2018; 19 tracklets inside the wide limits, about 21 expected by chance, none fits. identity-3:identity/RESULT.md:16

---

## A19 (backward orbit)

**TESS**
- S9 1-1 fast (313.4, 692.8), z 9.9 **[B]**. lead:results/OBJECTS.md:422
- S9 speed 8.15 px/day (computed). survey-e:results/part-c/s0009_1_1.json
- S35 2-3 fast (1375.1, 540.1), z 11.3 **[BP]**. lead:results/OBJECTS.md:422
- S35 speed 8.61 px/day (computed). survey-n:results/part-epoch2/s0035_2_3.json
- S62 2-4 fast (371.2, 1676.5), z 16.6 **[BP]**. lead:results/OBJECTS.md:422
- S62 speed 8.84 px/day (computed). survey-n:results/part-epoch2/s0062_2_4.json
- S89 2-1 (926.3, 972.0), z 14.7 **[BP]**, 0.5 px from the place written before; motion -9.24, -2.40 = 9.55 px/day (computed); four sectors fit one orbit with chi-square 1.9 for 11. survey-n:STATUS-N.md:330-333

**Magnitude**
- V about 21.9 in 2019, 21.4 in 2023, on the catalogue scale. survey-n:STATUS-N.md:312
- TESS V 22.1 to 22.6; DECam r 22.1 to 22.4, i 21.9. lead:results/OBJECTS.md:428
- r 22.02 to 22.23, g 22.45 and 22.70, i 21.87, z 21.71 (measured again, newer). mpc-3:mpc/A19.md:10-17

**Ground nights**
- Nights that show it: 6, March 2018 to February 2020, S/N 12 to 26, DECam. main:FINDINGS.md:38 (newer)
- Nights that show it: 5. lead:results/OBJECTS.md:424 (older). Three in the first record: survey-e:results/followup/s0009_313_693.md:5
- Nights reported: 6 nights, 8 positions, 12 March 2018 to 1 Feb 2020, station W84. MSG:21
- Found later, accepted, **not submitted**: 6 positions on 5 nights, 3 April 2013 to 26 Jan 2021. MSG:79
- On SkyDex with those: 14 positions on 11 nights, 2013 to 2021. SKY:211
- Session arcs-1 had 15 more positions on 9 nights, March 2012 to January 2021; 6 of the 15 were accepted. arcs-1:arcs/RESULT.md:6; report-3:report-3/HOW.md:13-18

**How the ground images were found**
- Region from the S9 orbit, then DECam 28 and 29 January 2019; 16 February 2019 predicted (2.5 by 2.1 arcsec; 1 of 50 shifted places). survey-e:results/followup/s0009_313_693.md:24
- Second session, places written first: 26 January 2019 (S/N 11.7), the pair of 12 March 2018 (S/N 16.7 and 21.7; 126 arcsec E, 22 S of the place, ellipse 155 by 43), 1 February 2020 (S/N 26, 0.04 arcsec across the line; 14 of 50 shifted ellipses hold some source). survey-e:results/followup/review_e2.md:34-56
- TESS compared afterwards with the orbit of the ground positions: S9 -5.2, +0.1; S35 -4.7, +0.5; S62 +1.2, +0.1 arcsec. mpc-3:mpc/A19.md:48

**Failed tests and doubts**
- "the first search of the camera images found nothing and was run again after an error in its star mask was corrected; one of the first three nights was not wholly blind". main:FINDINGS.md:38
- The control object came out 4 arcsec off the JPL place. lead:results/OBJECTS.md:432
- "the size of the orbit depends on the first and last nights (a is good to about 1 au, the formal error is 0.24); two more images of the first night were left out at a chip edge; one telescope, 1.9 years". MSG:22
- "four of its five added nights (2013 to 2021) have a single faint position, found near a predicted place; five clearer images of March 2014 were left out because the archive flags the pixels; one telescope". SKY:228

**Known object?**
- No match; not C/2026 X1. survey-e:results/followup/review_e2.md:62-68
- Stricter check: "not in the lists named", strong, "with one doubt: the orbit hangs on its first and last night. Tried again without either: still no match". identity-3:identity/RESULT.md:8
- That stricter check came only after the object had been reported; "it should have come first". main:FINDINGS.md:79 (also for A24, A27, A32)

---

## A24 (Centaur)

**TESS**
- S1 1-1 fast (1338.5, 470.8), z 9.0 **[B]**. lead:results/OBJECTS.md:490
- S1 speed 7.35 px/day (computed). survey-m:results/part-b/s0001_1_1.json
- S28 1-2 fast (126.7, 1046.1), z 8.1 **[BP]**, box pushed first. lead:results/OBJECTS.md:490
- S28 speed 7.60 px/day (computed). survey-m:results/part-b/s0028_1_2.json
- S69 1-4 fast (1066.2, 1675.2), z 8.8 **[BP]**; 8.38 px/day. survey-m:STATUS-M.md:86

**Magnitude**
- TESS V 22.8. lead:results/OBJECTS.md:496. V about 22.5 for S69. survey-m:STATUS-M.md:86
- DECam r 22.3, g 23.4 (2018). lead:results/OBJECTS.md:496
- r per image from 22.91 (2014) to 22.27 (2023). survey-m:results/followup/m_pairA.md:33-46
- Measured again (newer), only 2023 has comparison stars: r 22.34 +- 0.09 (17 July), z 21.42 to 21.75. mpc-2:mpc/A24.md:36

**Ground nights**
- Nights that show it: 11, 2014 to 2023, DECam. main:FINDINGS.md:35
- Three more nights failed their rule, though they show it. lead:results/OBJECTS.md:492
- The review found it in 23 further exposures. lead:results/followup/a24_review.md:24
- Nights reported: 17 nights, 28 positions, 18 July 2014 to 31 July 2023, station W84. MSG:24. (This is more than the "11 nights", because images were added after that count.)
- Found later, accepted, **not submitted**: 2 positions on 24 August 2024. MSG:81. On SkyDex with those: 30 positions on 18 nights. SKY:212

**How the ground images were found**
- The orbit from three TESS sectors alone predicted 15 September 2018: the source lies 2.5 arcsec from the middle of a region of 12.6 by 36.8 arcsec; each later night was predicted before the look. survey-m:results/followup/m_pairA.md:14-20
- 0 of 200 shifted regions pass, except 1 of 200 for the first image. survey-m:results/followup/m_pairA.md:48
- The ground orbit passes the TESS peaks of S1, S28, S69 at 0.32, 0.28, 0.13 pixel. mpc-2:mpc/A24.md:33

**Failed tests and doubts**
- "three more nights failed their rule, though they show it". main:FINDINGS.md:35
- The control object 2024 SM51 failed. survey-m:results/followup/m_pairA.md:25
- "11 of 17 nights have one image; asteroids tested the time on 4 of the 17 nights". MSG:25
- "one of the two added images of 2024 lies 0.23 arcsec (2.3 sigma) off the earlier orbit". SKY:229

**Known object?**
- No match. NSC0300 has a similar orbit plane but lies 75 to 108 degrees away. lead:results/followup/a24_review.md:33-36
- SkyBoT gave no answer for one night. SKY:188
- Stricter check: "not in the lists named", strong. identity-3:identity/RESULT.md:9

---

## A27

**TESS**
- S3 1-1 slow (2022.9, 1983.5), z 11.7 **[B]**. lead:results/OBJECTS.md:538
- S3 motion -3.75, 0.23 px/day = 3.76 px/day (computed). survey-c:results/followup/s0003_1_1_2023_1984_ground.md:81
- S30: falls between the CCDs. One TESS sector only. survey-c:results/followup/s0003_1_1_2023_1984_ground.md:82

**Magnitude**
- TESS V 22.3; ground r 21.63 to 21.95, V 22.1 to 22.3. survey-c:results/followup/s0003_1_1_2023_1984_ground.md:25-44
- r 21.92 to 22.12, g 22.38 to 22.64, i 21.61 to 22.02, z 21.46 to 21.72 (measured again, newer). mpc-3:mpc/A27.md:10-27

**Ground nights**
- Nights that show it: 10, 2015 to 2020, S/N 11 to 30; "an 11th (August 2017, S/N 34 to 42) by GPT-6.3 Astra only". main:FINDINGS.md:37
- By the written rules nine nights pass. lead:results/OBJECTS.md:540
- Nights reported: 10 nights, 17 positions, 27 Dec 2015 to 22 Nov 2020, stations T14 (CFHT) and W84 (DECam). MSG:27. The reported nights include August 2017, which mpc-3 also measured. mpc-3:mpc/A27.md:12-14

**How the ground images were found**
- The TESS track alone (region 23 to 30 arcsec, 1 sigma) led to eight images of September 2018; one source passes in every image; 0 to 5 of 50 shifted places pass. survey-c:results/followup/s0003_1_1_2023_1984_ground.md:49-57
- Later nights: 0 of 50 (trial position 9 October 2019: 2). survey-c:results/followup/s0003_1_1_2023_1984_ground.md:49-57
- TESS compared afterwards: the S3 track lies 0.3 arcsec E and 5.1 N of the ground orbit. mpc-3:mpc/A27.md:53

**Failed tests and doubts**
- "one TESS sector only". main:FINDINGS.md:37
- The order of rules 2 to 4 rests on typed times. lead:results/OBJECTS.md:541
- r changes from 21.6 to 22.0, not explained. lead:results/OBJECTS.md:548
- 9 October 2019 did not meet its rule. survey-c:results/followup/s0003_1_1_2023_1984_ground.md:69
- "the shutter times of the three CFHT images differ by 3 seconds between two header fields (0.002 arcsec)". MSG:28

**Known object?**
- No match; not GCT0028; the DES list was not reached. lead:results/OBJECTS.md:545
- Stricter check: "not in the lists named", strong. identity-3:identity/RESULT.md:10

---

## A32

**TESS**
- S10 1-1 fast (630.0, 773.1), z 8.2 (slow 7.0) **[B]** in the search of worker H. lead:results/OBJECTS.md:615, 618
- S10, how it was tied to S37: worker E pushed a narrow box (from S37 and a DECam pair) at 18:26, before opening H's list. survey-e:results/followup/s0037_1216_995.md:29. So the peak itself is blind; the link is [BP].
- S10 speed 6.20 px/day (computed). survey-h:results/part-a/s0010_1_1.json
- S37 1-1 fast (1215.6, 994.7), z 10.1 (slow 8.1) **[B]**; 6.22 px/day (computed). survey-e:results/part-c/s0037_1_1.json
- GPT's own code: S/N 8.5 and 9.7 for S10 and S37 against 170 displaced tracks. GPT32:17
- S64 at the predicted place **[F]**: 5.9 and 5.8, excluded. GPT32:17

**Magnitude**
- TESS V 22.6 (S37). lead:results/OBJECTS.md:624
- r 22.56 (2018), 22.35 to 22.42 (2019), 21.98 (2024), 21.63 (2025). GPT32:26-42
- r 22.43 and 22.34 (29 Jan 2019), z 21.86 and 22.09 (2019) (Claude). mpc-3:mpc/A32.md:10-13
- i 23.12 and 23.37 (CFHT, 2005). arcs-1:arcs/RESULT.md:34-35

**Ground nights**
- Nights that show it: 12, May 2018 to April 2025, S/N 6 to 46, DECam. main:FINDINGS.md:39 (newer)
- "linked candidate", 0 nights. lead:results/OBJECTS.md:617-620 (older; FINDINGS says so itself)
- Nights reported: 11 nights, 14 positions, 29 Jan 2019 to 18 April 2025, station W84. MSG:30
- 5 May 2018, the first of the 12 nights, is not in the file: it fails a rule at the chip side. mpc-3:mpc/A32.md:27
- Found later, accepted, **not submitted**: 2 positions of 15 April 2005, station T14. MSG:80. On SkyDex with those: 16 positions on 12 nights. SKY:214

**How the ground images were found**
- First pair (March 2021) was weak: one of 30 x 13 sources fits, but 20% of shifted orbit sets also hold a pair. survey-e:results/followup/s0037_1216_995.md:27-33
- The two TESS sectors alone predict both sources, off by 5.6 arcsec (1 sigma 15 by 3). survey-e:results/followup/s0037_1216_995.md:27-33
- 29 January 2019, the deciding night: 0 of 50 shifted places. 24 February 2019: 0 of 50. 5 May 2018: 1 of 50. survey-e:results/followup/s0037_1216_995.md:27-33
- The orbit from 2018 to 2021 predicts 2022, 2024 and 2025 within 0.3, 0.9 and 1.5 arcsec. GPT32:5

**Failed tests and doubts**
- "seven of the twelve nights were measured by one session only, and only that session's own clock shows that it locked its numbers before comparing; images of 25 July 2021 were too shallow to tell". main:FINDINGS.md:39
- The test of 25 July 2021 failed (11 of 50 shifted places pass) and 12 July 2019 was called a miss; the later sessions measured 12 July 2019 at S/N 6.2. survey-e:results/followup/s0037_1216_995.md:28, 34; mpc-3:mpc/A32.md:23
- GPT's first right ascensions were 0.076 to 0.125 arcsec wrong; corrected. GPT32:3
- "eight of the 14 images were measured by two GPT sessions, none by Claude". MSG:31

**Known object?**
- No match; nearest 2026 GA21, 1.20 degrees. GPT32:68
- Stricter check: "not in the lists named", strong. identity-3:identity/RESULT.md:11

---

## A35 (= signal C76)

**TESS**
- S69 1-4 slow (588.3, 2001.5), z 8.4 (8.45) **[B]**. open-1:open/C76.md:1; lead:results/OBJECTS.md:757
- S69 speed 4.86 px/day (computed). survey-m:results/part-epoch2/s0069_1_4_slow.json
- S107 1-3 at the predicted place **[F]**: S/N 6.3 (limit 6); none of 600 moved orbits as high (3.3 at most). "narrow pass, and no second program has repeated it". open-1:open/C76.md:39
- S1 1-3 at the predicted place **[F]**: S/N 5.94, "just under the limit, so by the letter not passed"; none of 600 as high (3.5 at most). open-1:open/C76.md:41

**Magnitude**
- TESS V 22.8 in S107 (22.6 expected), 22.6 in S1. open-1:open/C76.md:39-41. V for S69: not found.
- r 22.4 to 22.6. open-1:open/C76.md:47
- r 22.40 to 22.61. three-1:three/RESULT.md:137-142

**Ground nights**
- open-1: 11 images on 11 nights, June 2019 to September 2024, DECam only. open-1:open/C76.md:5
- three-1 (newer): 16 positions on 14 nights, 19 Sept 2013 to 4 Sept 2024, DECam and VST. three-1:three/RESULT.md:7, 42, 57
- Nights reported: 10 nights, 11 positions, 1 Sept 2016 to 4 Sept 2024, stations W84 and X11. MSG:93

**How the ground images were found**
- Four nights of July 2023 near the sector: 0 of 300 moved orbit sets hold any chain of three. open-1:open/C76.md:34
- August and September 2024 predicted: 0 of 1,000 moved regions hold such a pair. open-1:open/C76.md:35
- Weaker nights: 19 Nov 2020 1 of 100; 7 Nov 2020 3 of 100 (limit 2, so not passed); 1 Oct 2019 16 of 100. open-1:open/C76.md:36
- Chance of the whole chain under 0.003. open-1:open/RESULT.md:30
- 1 September 2016, not opened before: S/N 47, 0.5 arcsec from the place; 0 of 300 moved regions. three-1:three/pred/A35.md:41; three-1:three/RESULT.md:23
- VST, 20 November 2018: S/N 5.7, 5.7, 5.1, within 0.17 arcsec; 1, 0, 0 of 1,000 moved regions. three-1:three/pred/A35.md:17
- The orbit of the ground positions passes 3.9 arcsec from the TESS track. mpc-final-4:mpc-final-4/RESULT.md:72

**Failed tests and doubts**
- "one of the two VST positions is at the limit (S/N 5.0 to 5.9), and the source looks 30% broader than stars in one image of 2024". main:FINDINGS.md:82
- 8 August 2014 frame badly chosen, 19 September 2013 weak. three-1:three/REVIEW.md:6
- "The two X11 positions are faint (S/N 5 to 7), and 9 of the 10 nights have a single position." MSG:97
- "Six weaker positions (2013 to 2023) are not in the file. They agree with the orbit." MSG:98

**Known object?**
- None in the lists; no tracklets; not 2025 VE39 (232 arcsec away in August 2024, one orbit does not fit both). mpc-final-4:mpc-final-4/RESULT.md:68-69; MSG:99
- Its best image belongs to program 2016B-0288, a search for distant objects: "that team may already have it without having published it". mpc-final-4:mpc-final-4/RESULT.md:3, 63-64

---

## A36 (= P4)

**TESS**
- S83 1-3 slow (2014.0, 1917.3), z 8.5 **[B]**. survey-p:survey-p/RESULT.md:56
- S83 speed 3.34 px/day (computed). survey-p:results/part-p/s0083_1_3_slow.json. The survey table gives -3.33, 0.25 px/day. survey-p:survey-p/peaks.csv:289
- S56 **[F]**: "did not pass its test: S/N 2.3 where 4.5 was expected". mpc-final-5:mpc-final-5/RESULT.md:109; survey-p:survey-p/RESULT.md:72
- One TESS sector only.

**Magnitude**
- V near 22.5. survey-p:survey-p/RESULT.md:6. V 23.0 in the pipeline table. survey-p:survey-p/peaks.csv:289
- r 22.17, 22.24, 22.22; i 22.15; g 22.76, 22.55, 22.63. mpc-final-5:mpc-final-5/RESULT.md:119-124 (newest)
- The same r and i images in the older file: 22.24, 22.39, 22.28 and 22.21. mpc-final-5:mpc-final-5/RESULT.md:119-122

**Ground nights**
- survey-p: DECam 2015, 2017 (four nights), 2024. survey-p:survey-p/RESULT.md:61
- p4-1 (newer): 13 positions on 9 nights, three telescopes (SDSS, CFHT, DECam). p4-1:p4/RESULT.md:9
- Nights reported: 8 nights, 11 positions, 3 Sept 2000 to 26 Aug 2024, stations 645, T14, W84. MSG:106
- Weak support from 18 Mt Lemmon nights added up. survey-p:survey-p/RESULT.md:63

**How the ground images were found**
- The 2024 DECam spot was weak: 0.6 such spots expected by chance. survey-p:survey-p/RESULT.md:66
- 2017: 0 of 279 shifted copies have spots on two of three nights, "under 1 in 200". survey-p:survey-p/RESULT.md:71
- Old images: each place pushed before the look; sources 0.1, 0.9, 0.1, 0.1 arcsec from it. p4-1:p4/RESULT.md:8
- 0 or 1 of 1,000 moved regions as good. p4-1:p4/RESULT.md:19-23
- Last check: 0 of 1,000, and 0 of about 199,950 for the Sloan images. mpc-final-5:mpc-final-5/RESULT.md:75-77
- The TESS track lies 4.9 arcsec from the orbit. mpc-final-5:mpc-final-5/RESULT.md:107

**Failed tests and doubts**
- "The first count gave four agreed positions, and the rules ask for five." main:FINDINGS.md:88
- "without the two faint Sloan images of 3 September 2000 it would narrowly miss one of the rules (10.6 arcsec, limit 10); a test in a second TESS sector did not confirm it; and other teams may already have it". main:FINDINGS.md:88
- Two of the 13 positions were left out because the reviewer doubts them. main:FINDINGS.md:88
- More doubts (first program rejects two; Sloan i image of 2001; CFHT B brightness; measurements not independent). p4-1:p4/RESULT.md:103-111
- "The three positions from the Sloan survey (2000 and 2001) are faint (S/N about 7 to 8)." MSG:110

**Known object?**
- No match in the lists. Other teams searched images that hold it, or a catalogue made from such images. p4-1:p4/RESULT.md:10; mpc-final-5:mpc-final-5/RESULT.md:97-103
- Six of the 11 positions come from DECaLS images (program 2014B-0404): "They may already have this one." MSG:109

---

# Secondary objects

## A3 (also "peak 4", "signal 4")
- S19 1-4 slow (71.9, 1900.3), z 9.8 **[B]**. lead:results/OBJECTS.md:166
- S19 speed 4.08 px/day (computed). archive-hunt:results/part-gates/s0019_1_4_slow.json
- S73 1-3 (1917.7, 1536.9), z 8.5 **[BP]**; 4.09 px/day. lead:results/part-epoch2/README.md:7
- S59 1-4: missed by the survey search. lead:results/part-epoch2/README.md:8
- S59, search with a lower floor (newer): z 6.2 at 0.3 px from the place [BP], under the limit of 6.5; forced 7.5 to 8.8 [F], seen before its rule was written. lead:results/OBJECTS.md:166; refloor:REFLOOR.md:12, 86
- ZTF r 22.25 to 22.61, V 22.6 to 22.9. lead:results/OBJECTS.md:172
- Ground: ten weak nights, S/N 5.1 to 6.2, each a sum of one night; "no single image shows it". main:FINDINGS.md:41
- Mt Lemmon, 24 nights summed: S/N 16.7 (14.6 expected), 0 of 664, highest 3.0. archive-hunt:ARCHIVE-HUNT.md:27
- No match with a known object. lead:results/OBJECTS.md:173-174

## A4
- S7 1-3 slow (1666.0, 1976.8), z 8.2 **[B]**. lead:results/OBJECTS.md:182
- S7 speed 3.77 px/day (computed). survey-d:results/part-d/s0007_1_3_slow.json
- S61 1-4 (347.8, 1837.3): a miss in the survey search by its rule. lead:results/OBJECTS.md:182
- S61, search with a lower floor (newer): z 6.90 [BP], forced 7.68 [F]. refloor:REFLOOR.md:87, 112
- S61 predicted motion 3.67, -0.155 px/day. survey-d:results/followup/s7_1_3_1666_1977.md:203
- S88 1-3 (1692.8, 1898.0), z 6.95 **[BP]**, forced 8.0 [F]. refloor:REFLOOR.md:11, 90
- r 22.4 to 22.5, V about 22.9. lead:results/OBJECTS.md:188
- Nights that show it: 6, 2015 to 2019, DECam. main:FINDINGS.md:30. (lead:results/OBJECTS.md:184 says "Years: 2015 to 2024".)
- Doubts: "brightness jumps by almost 1 mag in a day, not explained; several nights failed their rule". main:FINDINGS.md:30
- Mt Lemmon sum: S/N 13.0 (15.9 expected), 3 of 1,000 shifted sets as high. archive-hunt:ARCHIVE-HUNT.md:131, 142
- No match with a known object. lead:results/OBJECTS.md:189-190

## A16 (Centaur)
- S9 1-3 fast (1667.5, 1818.4), z 8.5 (8.4 in the survey run) **[B]**. lead:results/OBJECTS.md:374
- S9 speed 9.40 px/day (computed). survey-b:results/part-b/s0009_1_3.json
- S36 1-2 fast (886.7, 734.9), z 9.5 **[BP]**; 9.89 px/day (computed). lead:results/OBJECTS.md:374; survey-m:results/part-b/s0036_1_2.json
- S64 2-4 fast (1791.1, 829.4), z 13.9 **[BP]**; 9.69 px/day (computed). lead:results/OBJECTS.md:374; linker:results/part-p/s0064_2_4.json
- TESS V 22.6 to 22.8. lead:results/OBJECTS.md:380
- Ground: r 22.04 (16 April 2023), g 22.88 (14 Feb 2019), by GPT. GPT16:13-14
- The same two images by the lead session: r 21.75, g 22.9. lead:results/followup/a16_check.md:9-10
- Nights that show it: 8, 2017 to 2023, ten DECam images. main:FINDINGS.md:36
- How found: GPT's rule 17:52 UTC, then the look. The two deciding places lie 2.1 and 1.3 arcsec from the prediction from TESS alone that was published at 17:12 UTC. main:FINDINGS.md:44
- Chance: 0 of 1,999 shifted searches reach the target's 12.28; highest 9.77. GPT16:18
- "5 to 7% of random places nearby hold something as bright, so one image alone means little." lead:results/followup/a16_check.md:14
- Against: images of 30 March 2021 and 29 January 2024 show nothing that counts; at constant brightness both would miss it about one time in eight. main:FINDINGS.md:44
- Not reported to the MPC as far as the files say (not in the lists of main:FINDINGS.md:7 or MSG).
- No match with a known object. lead:results/followup/a16_check.md:15

## A21
- S6 1-2 slow (548.0, 1259.1), z 11.6 **[B]**; no second sector. lead:results/OBJECTS.md:454
- S6 speed 3.71 px/day (computed). survey-e:results/part-c/s0006_1_2_slow.json
- ZTF r 21.95, V about 22.3. lead:results/OBJECTS.md:460
- Ground: "only sums of many ZTF images, now in seven seasons, 2018 to 2025"; no single image or night. main:FINDINGS.md:42
- Forward tests: S/N 9.1, 13.1, 18.1; controls 5.3 at most. lead:results/OBJECTS.md:455
- Second session: seasons at 5.8, 5.4, 8.1, 7.3; controls 3.7. survey-e:results/followup/review_e2.md:12
- Doubts: "no single image or night; passed at the second try; one TESS sector; the first orbit was off by more than its stated errors". main:FINDINGS.md:42
- No match with a known object. lead:results/OBJECTS.md:461-462

## A29 (Centaur)
- S32 1-2 fast (814.7, 1533.2), z 8.3 **[B]**; motion -7.71, 1.26 px/day = 7.81 (computed); V 22.8. survey-d:results/followup/s32_1_2_815_1533.md:5
- S5 1-2 fast (758.9, 696.6), z 6.8, below the survey limit **[BP]**; motion -7.47, 1.13 px/day = 7.55 (computed). survey-d:results/followup/s32_1_2_815_1533.md:12
- Chance of the link: 0.039 +- 0.004 expected (limit 0.05); the width used was chosen after the match had been seen. survey-d:results/followup/s32_1_2_815_1533.md:59
- r 22.5 to 22.7. lead:results/OBJECTS.md:576
- Nights that show it: 3, 2018 and 2019, DECam. main:FINDINGS.md:40
- 0 of 260 sets of shifted places have two nights. lead:results/OBJECTS.md:572
- Doubts: "hours old; weak second TESS signal; the claimed order of the rules was corrected". main:FINDINGS.md:40
- No match with a known object. lead:results/OBJECTS.md:577

## A9 (unresolved)
- S11 1-4 fast (973.4, 1831.6), z 27.0 **[B]**; 13.2 px/day. survey-e:STATUS-E.md:14
- S37 1-2 (375.5, 1525.5), z 23.4 **[BP]**; motion -12.2, -1.0 px/day = 12.24 (computed). lead:results/followup/s11peak.md:39
- S100 and S101 (2026) **[F]**: 5.1 in one program (0 of 400 copies), 4.3 in a second (3% of copies as high): disputed. lead:results/OBJECTS.md:262
- TESS V 20.8 (S11), 21.6 (S37), 23.1 (2026). lead:results/OBJECTS.md:268
- Ground: one night, 23 May 2018, a faint source with about 0.11 of the light that TESS sees. lead:results/OBJECTS.md:263-264
- "moves backward on a nearly parabolic orbit"; "We do not know what it is." main:FINDINGS.md:57
- No match with a known object. lead:results/OBJECTS.md:269-270

## P1 (unresolved)
- S83 1-4 fast (1539.9, 144.3), z 11.0 **[B]**; 13.4 px/day; V 21.8. survey-p:survey-p/RESULT.md:79-86
- S70 1-3 fast (706.3, 1273.3), z 11.5 **[BP]** (box pushed 02:36, field searched 05:18); 10.5 px/day; V 22.1. survey-p:survey-p/RESULT.md:79-86
- Chance links: 0 in 65,200 tries. Second code: S/N 12.4 and 7.3. survey-p:survey-p/RESULT.md:79-86
- Ground: 0 nights. DECam 26 August 2024 shows nothing where S/N 31 to 54 is expected; Mt Lemmon shows nothing. survey-p:survey-p/RESULT.md:89
- "Status: a link between two TESS sectors that the ground contradicts." survey-p:survey-p/RESULT.md:93
- "The two results contradict each other, so it is not called an object." main:FINDINGS.md:89
- No match with a known object. survey-p:survey-p/RESULT.md:91

---

# Places where files disagree

1. **A36 names two things.** open-1:open/RESULT.md:24-26 uses A36, A37, A38 for signals C25, C35, C44. main:FINDINGS.md:88 (newer) uses A36 for P4, and that is what was reported. Use P4.
2. **Leftover signals.** main:FINDINGS.md:81-86 says three more objects, and of the other 61 signals 17 false, 4 known, 40 open. The final open-1:open/RESULT.md:5-12 (commit 584879f7, 25 Dec 04:35 UTC) says six seen again, 24 false, 4 known, 30 open. The FINDINGS file has a later commit, but this text in it was written before the final count.
3. **A5 in S61.** z 6.8, a pass (lead:results/part-epoch2/README.md:14), against 6.46, a miss by the letter (refloor:REFLOOR.md:13, 88; newer).
4. **A5, 28 January 2023.** main:FINDINGS.md:31 lists S/N 15.3 or 7.1 as open. mpc-2:mpc/A5.md:20 settles it for the higher value.
5. **A32 status.** "linked candidate", 0 nights (lead:results/OBJECTS.md:617-620, older) against 12 nights (main:FINDINGS.md:39). The 12 nights begin May 2018; the reported file begins 29 January 2019.
6. **Night counts, older against newer.** A5 16 / 21. A11 16 / 19. A19 3 / 5 / 6. A35 11 / 14. A36 6 (survey-p) / 9 (p4-1).
7. **Nights "seen" against nights reported.** A24 11 seen but 17 reported. A11 19 seen (2018 to 2024) but the 10 reported nights begin in 2010. These are different sets of nights, not subsets.
8. **Positions before and after the final selection.** A2 21 on 14, then 15 on 13. A5 14, then 13. A11 7 on 4, then 14 on 10. A14 21 on 5, then 29 on 11. A24 29, then 28. A27 18, then 17. A32 6 on 5, then 14 on 11. (mpc-1, mpc-2, mpc-3 files against MSG.)
9. **Submitted against SkyDex.** SkyDex counts include 10 positions that were not submitted: A19 14 on 11 (submitted 8 on 6), A24 30 on 18 (28 on 17), A32 16 on 12 (14 on 11). SKY:211-214; MSG:77-81
10. **Magnitudes.** A2 r 21.5 to 22.0 in single images, 22.37 to 22.43 in ZTF. A14 r in 2009 22.6 (older) or 22.64 to 22.90. A16 r on 16 April 2023 22.04 (GPT) or 21.75 (lead). A36 r and i changed in the last check (22.24 to 22.17, 22.39 to 22.24, 22.28 to 22.22, i 22.21 to 22.15).
11. **A16.** lead:results/OBJECTS.md:373 says 8 nights, line 376 of the same file says "Nights alone: 0" (older text).
12. **Orbit size.** A13 68.8 au (main:FINDINGS.md:33) or 69.8 au (MSG:18): different epochs and data. A11 54.3 (main:FINDINGS.md:32) or 54.2 (MSG:50). A19 about 260 (main:FINDINGS.md:38), 257 (lead:results/OBJECTS.md), 264.8 (MSG:21). A36 41.6 (survey-p) or 41.35 (MSG:106). Orbit elements change with the epoch; quote the epoch.
13. **A11 known-object check.** Weak in identity-3:identity/RESULT.md:17, strong in a14-blind:a14-blind/a11/RESULT-A11.md:5 (newer).

---

# Compact table

"Blind" holds only first peaks [B]. "On predicted track" holds [BP] unless marked F (forced sum). Nights: seen = nights that show it; reported = positions / nights sent to the MPC. Best z is over [B] and [BP] peaks. px/day are mostly computed.

| Object | Sectors (blind) | Sectors (on predicted track) | Best z | px/day | r mag | Ground nights seen | Reported pos / nights |
|---|---|---|---|---|---|---|---|
| A1 | S23 (10.2) | S50 (6.7) | 10.2 | 3.5 to 3.6 | 22.3 to 22.5 | 27 | 11 / 8 |
| A2 | S17 (8.6) | S43 (8.0), S57 (10.2) | 10.2 | 5.8 to 6.3 | 21.5 to 22.0; ZTF 22.4 | 33 | 15 / 13 |
| A5 | S7 (8.4) | S34 (8.2), S61 (6.8 or 6.46) | 8.4 | 3.4 to 3.5 | 22.0 to 22.3 | 21 | 13 / 8 |
| A11 | S18 (9.6) | S58 (15.1), S85 (8.0) | 15.1 | 4.0 to 4.1 | 22.0 to 22.3 | 19 | 14 / 10 |
| A13 | S20 (7.3), S47 (8.3) | none | 8.3 | 3.8 to 3.9 | 22.1 to 22.7 | 12 | 10 / 7 |
| A14 | S20 (13.1), S47 (12.0) | none | 13.1 | 8.5 to 8.6 | 21.7 (2018), 22.6 to 22.9 (2009) | 13 | 29 / 11 |
| A19 | S9 (9.9) | S35 (11.3), S62 (16.6), S89 (14.7) | 16.6 | 8.2 to 9.6 | 22.0 to 22.4 | 6 | 8 / 6 (14 / 11 with unsubmitted) |
| A24 | S1 (9.0) | S28 (8.1), S69 (8.8) | 9.0 | 7.4 to 8.4 | 22.3 to 22.9 | 11 | 28 / 17 (30 / 18 with unsubmitted) |
| A27 | S3 (11.7) | none | 11.7 | 3.8 | 21.6 to 22.1 | 10, and an 11th by GPT | 17 / 10 |
| A32 | S10 (8.2), S37 (10.1) | S64 F (5.9, excluded) | 10.1 | 6.2 | 21.6 to 22.6 | 12 | 14 / 11 (16 / 12 with unsubmitted) |
| A35 | S69 (8.4) | S107 F (6.3); S1 F (5.94, not passed) | 8.4 | 4.9 | 22.4 to 22.6 | 14 (three-1) | 11 / 10 |
| A36 = P4 | S83 (8.5) | S56 F (2.3, failed) | 8.5 | 3.3 | 22.2 | 9 (p4-1) | 11 / 8 |
| A3 | S19 (9.8) | S73 (8.5), S59 (6.2; F 8.8) | 9.8 | 4.1 | 22.3 to 22.6 | 10 weak one-night sums, no single image | not reported |
| A4 | S7 (8.2) | S61 (6.9), S88 (6.95) | 8.2 | 3.7 to 3.8 | 22.4 to 22.5 | 6 | not reported |
| A16 | S9 (8.5) | S36 (9.5), S64 (13.9) | 13.9 | 9.4 to 9.9 | 21.75 or 22.04 | 8 | not reported |
| A21 | S6 (11.6) | none | 11.6 | 3.7 | 21.95 | 0 (ZTF sums, 7 seasons) | not reported |
| A29 | S32 (8.3) | S5 (6.8) | 8.3 | 7.6 to 7.8 | 22.5 to 22.7 | 3 | not reported |
| A9 | S11 (27.0) | S37 (23.4); S100+S101 F (5.1 or 4.3, disputed) | 27.0 | 12.2 to 13.2 | not found | 1, at 0.11 of the TESS light | not reported |
| P1 | S83 (11.0) | S70 (11.5) | 11.5 | 10.5 to 13.4 | not found | 0 (ground contradicts it) | not reported |

"Not reported" means: not in the lists of submissions in main:FINDINGS.md:7 or MSG.
