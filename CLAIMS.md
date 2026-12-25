# What the owner has been told

The owner does not work in this field and cannot spot mistakes in it. The checker session (`tasks/checker.md`) tests these statements. New ones are added at the end with a time. "Doubt" says where the writer is least sure.

## 24 December 2026, up to 09:35 UTC
| # | Statement | Doubt |
|---|---|---|
| 1 | Centaurs are icy bodies between Jupiter and Neptune; the search looks at about 7 to 22 au, or 5.5 to 30 au for Gaia. | definition of a Centaur; whether 5.5 au is a fair inner limit |
| 2 | Single TESS images reach about magnitude 19. Adding a month of images reaches about 22. | |
| 3 | Big ground surveys have covered most of the sky. A recent new search of Pan-STARRS1 data found one new Centaur. | which paper, and whether "one" is right |
| 4 | Less than one undiscovered Centaur is expected in every three fields we search (0 to 0.35 per field, magnitude under 21.5). | the estimate is our own |
| 5 | Most Centaurs as bright as magnitude 20.5 are already known. | no source was given |
| 6 | MIT searched TESS for slower, farther objects (1 to 6 pixels per day) and found eleven new ones and eight candidates. | |
| 7 | An object was reported this month in a field MIT had already searched (P9c0002). Single-author report. | |
| 8 | Our first test found 98% of planted objects at V 21.0 to 21.25, 84% at 21.5 to 21.75, 50% at 21.75 to 22.0 and 28% at 22.0 to 22.25, in one field on which the method was tuned. That is about as deep as MIT at slower speeds, though measured differently. | the comparison with MIT |
| 9 | We found no published wide-area blind TESS search below the single-image limit that reports how complete it is at 6 to 18 pixels per day. Nguyen 2024 included these speeds on one small area. Powell 2026 used a neural network with no speed limit. Woods 2021 reached magnitude 19. | newer papers |
| 10 | Gaia's release of December 2026 has a log of nearly everything its camera detected on board, 2014 to 2020, also what matches no known star. | |
| 11 | Gaia's log reaches about magnitude 20.5; Gaia covers the whole sky, and it is strong in the Milky Way, where ground surveys are weakest. | the last part for Centaurs |
| 12 | Others searched the log at 30 to 150 au (Gao, one new object), 25 to 150 au (Sharma, none) and beyond about 25 au (West-Roberts, none). **Session A has since read West-Roberts: 38 to 1,550 au.** | corrected to the owner at 09:40 |
| 13 | "I found no search closer than 25 au." **Session A has since found that the Gaia team's own processing reaches part of that range (up to about 27 au) within single visits.** | corrected to the owner at 09:40 |
| 14 | Gaia looks 45 to 135 degrees from the Sun, so an object's apparent motion there is smaller than at the point opposite the Sun. | |
| 15 | To show fewer than 0.1 false objects per sky, about 30 empty trial skies are needed; five only show fewer than 0.6. | |
| 16 | An unexplained signal at magnitude about 22 in one month of images fits an orbit about 12 au from the Sun on average. Most signals like that turn out to be false. It could be a camera artifact. | "most": is there a published rate? |
| 17 | Seen from different places on Earth, an object 6 au away shifts by up to about 1.5 arcseconds. | |
| 18 | A TESS detection in one month can never be more than a hint; it needs a second month or a ground image. | common practice? |

## 09:40 UTC
| # | Statement | Doubt |
|---|---|---|
| 19 | The search found 2006 UX184 (magnitude 22) without being told where it was. That is near the faintest it can see. | |
| 20 | There are two unexplained signals, each seen in only one month of images. They are hints, not discoveries. | |
| 21 | Glossary given: a Centaur is an icy body orbiting the Sun between Jupiter and Neptune; TESS images one patch of sky for about a month at a time; Gaia mapped nearly two billion stars; the full Moon is about 1,800 arcseconds across; the naked eye stops near magnitude 6. | |

## Withdrawn or corrected to the owner, 10:00 UTC, after the checker's first two rounds
- **#8** withdrawn: the recovery percentages are old and read too high. New ones come with the new gate run.
- **#12** Sharma used another Gaia table, not the on-board log.
- **#14** wrong: near 45 degrees from the Sun a Centaur can appear to move faster than opposite the Sun; it is slowest near 90 degrees.
- **#16** misleading: the fit puts the object about 6 au from the Sun now; 12 au is half the length of its stretched orbit. A second code gives S/N 6.7 against about 11.
- **#17** 1.5 arcseconds is the shift from the Earth's centre; between two places it can approach 2.9.

## 10:00 UTC
| # | Statement | Doubt |
|---|---|---|
| 22 | A few Centaurs orbit the Sun backwards (4 of 74 known bright ones at 7 to 22 au). The TESS search misses those nearer than about 13 au, because they move too fast for it. Farther ones it mostly follows. | our own toy model |

## What new tools the field needs (the owner asked about new sensors, hardware or software)
| # | Statement | Doubt |
|---|---|---|
| 23 | Collecting pictures of the sky is being taken care of: Rubin is working (one early search found 2,440 new distant objects) and the Argus Array (1,200 small telescopes, northern sky) plans first light in 2027. Another survey telescope is not the gap. | |
| 24 | Rubin's automatic catalogs missed a dwarf-planet candidate in 24 of the 38 visits whose images show it, mostly because of crowded star fields (Holman et al. 2026). The band near the Milky Way still needs a deep search. | whether someone has started it |
| 25 | Students at US institutions have Rubin data rights, and an early version of Data Preview 2 is available. | whether it holds images, and of which sky |
| 26 | Star occultations (a star blinks out as an unseen object passes in front) can show objects far too small to photograph, and give the size of known ones. | |
| 27 | OASES used two 28 cm telescopes with commercial cameras for 60 hours and has one possible event. An hour of its data took about 7.7 hours to process in 2024. | newer status |
| 28 | TAOS II (three 1.3 m telescopes, Mexico) started its survey in September 2025. No reported detections found. | newest talks and papers |
| 29 | Gomes and Bernstein costed 200 automatic stations at about $15 million, a crude estimate, and say cheaper stations help a lot. No such network was found built. | the most important one to test |

Corrected after a Fable review, before 10:15 UTC: "exact timing and a fast camera are what is missing" was wrong. IOTA sells ASTRID, a GPS-timed recorder, for $695 to $745. In the $15 million study the detectors are only 15 to 19% of a station; the telescope, enclosure and site are the rest. Blink-outs by Centaurs and more distant objects last seconds (100 km at 25 km/s: 4 s), so 200 frames per second matter only for km-sized asteroids. The study is mainly about main-belt asteroids.

| # | Statement | Doubt |
|---|---|---|
| 30 | For Centaurs, what limits blink-out observations is knowing where to stand (orbit accuracy) and too few observers along the path, more than the camera. Rubin will improve the orbits. | how much is still missing after Rubin |
| 31 | Gaia's on-board log may sharpen the orbits of faint known Centaurs that Gaia's official asteroid tables leave out. Untested idea; sent to Gaia session C. | whether any such objects exist |
| 32 | New recovery test, all planted objects counted: half are found at about magnitude 22.0 and 22.15 in two fields, about 95% at 21.5 to 21.75, and 21% and 51% at 22.0 to 22.25 (`results/gates/injection_s0019_1_2_fast.txt`, `injection_s0023_1_2_fast.txt` on `lead`). Forward orbits only. | the same fields were used to set the cuts; the local S/N rule came in after false peaks were seen in one of them; were both files made with the final rules? |

## Corrected to the owner, 10:15 UTC, after the checker's rounds 3 to 5
- **#16** the 12 au and the stretched shape are not measured at all; only "about 6 au now, if real" has support.
- **#22** "too fast" holds only for nearly fully backward orbits; backward orbits in general are not searched on purpose, and recovery is not measured.
- **#25** the full Data Preview 2 has been live since 15 December 2026, images included; it needs data rights and an account.
- **#29** the $15 million design times known asteroids to look for the pull of an unseen planet, not to find new objects; RECON, 64 volunteer stations, already exists.

## 10:30 UTC, at the go-ahead of the TESS survey
| # | Statement | Doubt |
|---|---|---|
| 33 | The TESS search passed its tests and the survey of new sky has started. In tests it found nine known distant objects without using their positions (Makemake, 2003 VS2, Chaos, two of MIT's objects, 2018 RW137, 2026 XE3, Bienor, 2006 UX184) and missed three faint ones. The plan has 128 fields on five machines. | how many fields will be finished by 19:45 UTC |
| 34 | There are now four unexplained signals, each in one month only. A second program supports number 2 and gives weak support to number 1; numbers 3 and 4 have not been through it. | |
| 35 | About #31: 50 of 56 numbered Centaurs are already in Gaia's official tables, so the occultation idea can help six at most among the numbered ones. | unnumbered ones |

## 10:55 UTC, signals 3 and 4 against MIT's finds
| # | Statement | Doubt |
|---|---|---|
| 36 | Neither signal matches any of MIT's eleven objects or eight candidates, or any of the 10,456 distant objects in JPL's list. | poorly known orbits; objects reported elsewhere without positions |
| 37 | MIT threw out three more objects and does not say where they were, so signal 3 could be one of them. | |
| 38 | Signal 3 now has a match in a second month (Sector 50), where the search was told in advance where to look. The match is weaker than predicted (6.7 against about 10). The run puts the chance of a coincidence at about 3% for this one test. It is a candidate, not a discovery. | whether 0.028 is worked out fairly (`search/chance.py`) |
| 39 | Signal 4 might be 2000 YQ142, seen for only two days in December 2000; a weak lead. | |

## 11:05 UTC, corrected after the checker's round 8
| # | Statement | Doubt |
|---|---|---|
| 40 | Corrects #38: signal 3 has a *possible match* in a second month, still being tested. The project's own rule for calling it a candidate is not met yet: no committed fit of one orbit to both months, and the 3% was worked out in another way than the rule says. | |
| 41 | Adds to #37: if signal 3 is one of MIT's three rejects, it is most likely a false signal, because ground images should have shown those and did not. | |
| 42 | Adds to #36: the check did not cover recent amateur lists (GCT, SkyDex). The cloud run is asked to check them. | |

## 11:55 UTC, signal 3 confirmed from the ground
| # | Statement | Doubt |
|---|---|---|
| 43 | Replaces #38 and #40: signal 3 is a real object. It is in 11 archive images from a large ground telescope (DECam) on 8 nights, 2017 to 2024, where its orbit said it would be. A second reviewer measured the images separately and predicted the 2024 one before looking. | |
| 44 | It is about 42 au from the Sun, beyond Neptune, so not a Centaur. It may be 200 to 250 km across, a guess from its brightness. | size; the draft paper gives a wider range, 150 to 360 km, for a surface that reflects 25% down to 4% of the light |
| 45 | It is in none of the lists checked (JPL, Minor Planet Center, the recent amateur lists, MIT's paper). That does not prove nobody has it. | |
| 46 | Signal 4 was found in a second month and shows weakly in a third. It has not been seen from the ground. | |
| 47 | A strong signal in Sector 2 (2018) matches no comet in JPL's list and looks like a comet with a tail in ZTF images, about 7.4 au from the Sun. One month only, and the shape was judged without a rule set first. | everything |

## 12:10 UTC, reporting signal 3
| # | Statement | Doubt |
|---|---|---|
| 48 | Since 11 December 2026 the Minor Planet Center takes archive-image positions only from people it has verified. The data go in first, then a message to its Helpdesk. It can decline or take months. Credit goes by the submission. | read on its own pages today |
| 49 | Corrects #46: signal 4 is confirmed by stacked ground images (ZTF, 2018 to 2024) that follow one orbit, with no outside review yet. It has no single-image positions, so it cannot be reported yet. | `results/followup/peak4.md` |
| 50 | Corrects #39: signal 4 is not 2000 YQ142; they were 13.7 degrees apart in December 2000. | |
| 51 | Corrects #47: the "tail" of the Sector 2 signal may be a timing mistake. The offset is 52 minutes of its motion, close to the 53 minutes light takes to reach us from there. It is a moving source, not known to be a comet. | |
| 52 | The 11 image times now agree with the observatory's archive to 0.15 s, and signal 3 is in none of SkyDex's public files as of 11:57 UTC. | |
| 53 | The assistant's own orbit code reproduces all 11 DECam places of signal 3 to within 0.15 arcsec. | `results/followup/code/exact_place.py` on `lead` |
| 54 | A public DECam image of 1 June 2025 should show signal 3, 16 arcsec from a chip edge. The prediction was pushed before anyone opened the image. Not tested yet. | `results/followup/peak3_prediction_2025.md` on `lead` |
| 55 | NOIRLab's archive lists no second DECam image of signal 3 on any of the five nights that have a single position. | same file |
| 56 | MPC format: note Z is reserved for other stations, plain g r i z are retired bands, observers are optional, comments hold 100 characters, "TNO" is an option on the web form. | MPC pages and submit.xsd, read 24 December 2026 |
| 57 | Replaces the end of #49: a separate AI reviewer with its own code confirms signal 4: S/N 33 in 704 ZTF images, 21 in 383 images the first work had not used, 11 in 104 images taken after 2024. Still no single-image positions, so it cannot be reported yet. No astronomer has checked it. | `results/followup/peak4_review.md` on `lead` |
| 58 | A signal from Sector 17 (about 23.5 au away, orbit that comes in to about 21 au) was found again in ZTF images from three later or earlier time windows that had not been used for its orbit. Not checked by a second reviewer, and the lists of recent reports are still open. | `results/followup/s0017_1_3_955_1606.md` on `survey-b` |
| 59 | A strong signal in Sector 11 (camera 1 CCD 4, z 27) matches no JPL comet and no JPL orbit that reaches 6 au. One sector only, so it is a peak, nothing more. | assistant's own check, 24 December 2026, 12:35 UTC |
| 60 | The chip of the June 2025 image is on `lead`. Right chip checked from its header: the predicted place is 16 arcsec inside the edge. Nobody has looked at the pixels. | `results/followup/peak3_2025/README.md` on `lead` |
| 61 | The final positions of signal 3 are in: two codes agree to 0.03 arcsec, one orbit fits all 11 within 0.17 arcsec, and the assistant's own fit gives the same orbit. | `results/followup/peak3_final.md`, `code/own_fit.py` on `lead` |
| 62 | Fitted without the 2024 image, the orbit predicts it to 0.09 arcsec. The reviewer's written prediction before that image was opened missed by 0.05 W and 0.08 N. | same, and `peak3_review.md` |
| 63 | SkyDex was updated at 12:38 UTC today. Its catalogue of archive objects now has 540 rows; none has the orbit of signal 3, signal 4 or the Sector 17 object. Another group finds such objects in the same archives and reports them, so the check must be repeated on the day of any report. | assistant's own check, 12:44 UTC |
| 64 | The July 2025 image named in `peak3_final.md` does not hold signal 3: it points 1.19 degrees away. | NOIRLab archive, 12:43 UTC |
| 65 | Signals 3 and 4 and the Sector 17 object were compared with all 10,457 objects of JPL's list beyond 5.5 au on the dates on which **those** objects were first and last seen, 5,330 of them seen for under 400 days. No match. For 523 objects JPL gives only the year of the first sighting; they were tried in the middle of every month of it. | assistant's own check, 24 December 2026, 13:22 UTC |
| 66 | 2005 EK298, the known-object desk's weak candidate for signal 3, is ruled out: signal 3 was 29 degrees away on the two days it was seen. 2019 BX15, 0.4 degrees from signal 4 in early 2019, is ruled out: it is 43 au away against 35, and the two were 3.3 degrees apart in January 2024. | same |
| 67 | The Sector 17 object is seen alone on five DECam images of five nights (2018, 2023, 2024). An orbit made from those five measured positions alone fits them to 0.11 arcsec, and each image left out is predicted by the others within 1.4 arcsec, inside its error. | `results/archive/RULES.txt` on `archive-hunt`; assistant's own fit, `results/followup/code/own_nbody.py` on `lead` |
| 68 | The orbit made from ZTF images of 2019 alone and the orbit made from the DECam images alone differ by 0.4 to 2.2 arcsec in 2019. The two sets share no image. | same |
| 69 | Open: an image of 2018-09-02 06:00, 19 minutes before the first detection, covers the place, and the first search found nothing in it. No independent review of the Sector 17 object yet. | `RULES.txt`, line 37 |
| 70 | Two Subaru sets cover signal 3: four usable images on 2018-01-11 (expected S/N about 25 each) and two on 2025-05-05 (about 15 each). They need a user account at the archive SMOKA. | session A, `WANTED.md` |
| 71 | The Sector 17 object is also in the SDSS catalogue on two nights of 2009. The assistant's own orbit from the five DECam images of 2018 to 2024 alone puts it within 0.9 arcsec of both SDSS places (its error there is 3.5); all seven positions fit one orbit to 0.14 arcsec. | `results/archive/RULES.txt` on `archive-hunt`; own check, 13:36 UTC |
| 72 | It is in the Pan-STARRS single-exposure catalogue in 12 exposures on 6 nights, 2010 to 2013; shifted test places give 0.01 on average. Five of those nights have two or three exposures. | `results/archive/s17_ps1.json` on `archive-hunt`; not checked by the assistant |
| 73 | Still open for the Sector 17 object: the image of 2018-09-02 06:00 without a result; the independent review; the search of the MPC's file of unlinked observations. | same |
| 74 | The open point of claim 69 is settled: in the DECam image of 2018-09-02 06:00 the place lies in the gap between two chips, 20 and 31 arcsec outside them. It is not a miss. Control: in the 06:20 image the place is over 130 arcsec inside a chip. | NOIRLab chip centres, assistant's own check, 13:38 UTC |
| 75 | The 12 Pan-STARRS exposures of claim 72 were checked against the assistant's own orbit from DECam and SDSS alone: all within 0.55 arcsec, rms 0.2 per axis. Three exposures deep enough had no counted detection: in two (2010-09-08 r) the place is in a detector gap, none of the 14 nearest stars is seen there either; in one (2011-09-08 i) there is a detection 0.3 arcsec away that the rule did not count. | assistant's own check, 13:37 UTC |
| 76 | Correction of a time: the check in claim 71 was made at about 13:32 UTC, not 13:36. | same |
| 77 | Camera check, DECam: at all 16 DECam sightings (11 of signal 3, 5 of the Sector 17 object) the observatory's own bad-pixel map has no flagged pixel within 2 px of the place. Two have flagged pixels about 4 px away: a bad column (2018-09-02, Sector 17 object; the star shape is normal and the z brightness equals that of 2018-10-15, 21.39 and 21.41) and a cosmic-ray mark (2021-02-20, signal 3; 0.01 arcsec from the orbit). | NOIRLab dqmask files, assistant's own check with a second position code, 13:46 UTC |
| 78 | The two signal 3 images of 2018-03-14 lie 63 and 72 px from a long chip edge, where the chip mounting is known to disturb positions (Bernstein et al. 2017, "tape bumps"). Between them the object moved 2.98 arcsec on the chip and 0.22 arcsec on the sky, so it is not a fixed fault of the chip. Same for the 2017-03-29 pair: 1.74 and 0.33 arcsec. | peak3_final.json, assistant's own check |
| 79 | Two of the five DECam sightings of the Sector 17 object (2018-10-15 and 2023-10-25) are on chip S30, which was dead from November 2013 to December 2016; since then its amplifiers are reported unstable at the 0.3 percent level. That is far below the brightness errors and does not move positions. The status page itself could not be opened; this comes from a search summary of it. | NOIRLab DECam status page through a web search |
| 80 | Camera check, Pan-STARRS: none of the 12 sightings carries a flag for defect, artifact, star spike, ghost, burntool trail or chip edge; at least 97 percent of the light falls on clean pixels. The weakest is 2013-10-24 i: S/N 5.4, the only sighting of its night, and narrower than a star (extNSigma -5). The case should not lean on it. 2013-09-23 (first exposure) is marked slightly wider than a star. | MAST detection table and STScI flag list, assistant's own check, 13:43 UTC |
| 81 | The Sector 13 object p2 (S13 1-3, 995, 1995) is TESS TNO-9 of Han et al. 2026: already published, not a find of ours. Same a, e, i and distances once both are put in the same frame and date (a 39.218 and 39.22, i 16.703 and 16.702). Astra noticed it; recomputed by the assistant with its own integrator. | arXiv 2611.18452 Table 1; 13:53 UTC |
| 82 | The other two Sector 13 objects are probably Candidate-1 (p1) and Candidate-3 (p3) of the same paper, which found them in TESS only. Tilt and distance agree (i 18.55 and 18.6; i 21.24 and 21.2, 26.59 and 26.6 au in July 2023). Not proven: the paper prints no positions; a test in the TESS sectors it names is requested. If it holds, the find is theirs and our DECam images are the ground sightings they lacked. | same, 13:57 UTC |
| 83 | Afterglow of bright stars does not explain the DECam sightings checked: for all 16, in the three exposures before each (47 of 48 maps answered, one timed out), no saturated or bleeding pixel lay within 5 px of the place. Closest: 9 px, 2017-05-22, 5.8 minutes earlier. | NOIRLab dqmask, assistant's own check |
| 84 | Without both S30 sightings the other five positions of the Sector 17 object give the same orbit (chi2 0.8 for 4) and predict the two within 0.15 arcsec. | assistant's own fit, 13:49 UTC |
| 85 | Correction to claim 75 and to what the owner was told: "no exposure that should show the object fails to" holds for the single exposures checked, but two of the later Pan-STARRS one-night results (2012-11-02 r, a single image, and 2013-09-09 g, four images) reach only S/N 4.3 and 4.1 where 5.9 and 5.5 were expected. Not alarming, but not a clean sheet. Also, the 12 catalogue positions scatter more than their listed errors (chi2 85 for 24). | Astra's review; s17_ps1_nights.json |
| 86 | Signal 3 (peak 3) is also in older public images on six nights: SDSS 2004-12-15 and Pan-STARRS 2010-02-21, 2011-03-25, 2012-03-14, 2012-04-01, 2014-05-05 (found by session A, rules written first). The assistant's own orbit from the 11 DECam positions alone puts it within 0.54 arcsec of all six (own error 0.1 to 0.5); all 17 fit one orbit (chi2 19.7 for 28, rms 0.06 arcsec); the six old nights alone predict DECam 2017 within 0.2 and 2024 within 0.3 arcsec. That makes 14 nights from 2004 to 2024. | archive-hunt bf331b3, `peak3/RESULTS.md`; own n-body fit, 14:20 UTC |
| 87 | JPL's database has no object with a tilt of 145 to 157 deg and a closest approach of 14 to 20 au other than 766174 (2014 GQ101), whose node (9.8 deg) and tilt (147.3 deg) do not match the lead's Sector 11 orbit (i 151, node 70, q 16.7 au). In the same database the named comet with the farthest closest approach is C/2025 D1 (Groeller), 14.1 au. So the Sector 11 orbit would be unusual and needs extra proof; it is not confirmed, and an e of 1.004 +- 0.004 says nothing about its origin. | JPL SBDB query, 14:14 UTC; orbit not checked by the assistant yet |
| 88 | The public page says of A13: 12 places in single images on nine nights; only four nights passed the wide, blind rule; a second session measured all 12 again. | IDENTITY-2.md (identity-2), FINDINGS.md |
| 89 | The public page says of A9: one session finds it in Sectors 100 and 101 added together, S/N 5.1; another gets 4.3 and calls it not found. | s11_third_sector.md (lead), REVIEW-S11-FABLE.md (fable-s11) |
| 90 | Orbit sizes depend on the frame: A13 has 68.8 au measured from the Sun and 69.4 au from the center of mass of the solar system; the first changes between 68.7 and 70.3 from 2016 to 2026. | assistant/uncertainty/trail.md; own arithmetic for 69.4 |
| 91 | Told to the owner: Sonnet opened about 45 sources, none is invented, five notes about papers were misread or had lost a condition; none of these changes a result for A1 to A13. | assistant/papers-check/citations.md |
| 92 | Standing request of the owner: the checks in `CHECKS.md` go on all the time. Checker, please take rows 1 and 2 in every round and read that file. | the owner, 24 December, 17:05 UTC |
