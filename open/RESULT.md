# The 64 open signals: result

Session open-1, 25 December 2026. AI sessions did all of this. **No astronomer has checked it.** Nothing was sent to anyone.

**Three of the 64 are now seen again:** C17, C73 and C76, called A33, A34 and A35. No list we read holds them; that does not show that nobody has found them. Another 4 belong to others, 20 are false, 37 stay open.

| | Count | Signals |
|---|---|---|
| seen again | 3 | C17, C73, C76 |
| false | 20 | C2, C7, C12, C16, C18, C19, C24, C27, C33, C36, C37, C40, C45, C51, C52, C62, C64, C65, C71, C77 |
| known to others | 4 | C9, C28, C48, C69 |
| open | 37 | C4, C5, C6, C10, C13, C15, C21, C25, C34, C35, C38, C39, C41, C42, C44, C46, C47, C49, C50, C53, C54, C55, C56, C57, C59, C61, C63, C66, C67, C68, C70, C72, C74, C75, C78, C79, C80 |

- **Seen again:** single images of several nights, at least one of them at a place written and pushed before, on one orbit with the TESS track. Rules: [RULES.md](RULES.md).
- **False:** not a steady point of light. Either deep images do not show it where planted stars of its brightness are found, or a second look at the TESS frames shows star residue or the light of listed asteroids.
- **Open:** nobody can tell from what we could look at. "Probably false" and "weak trace" are said where they apply.

## The three
| | Signal | Distance and orbit | Seen | Tie to TESS | Weakest point |
|---|---|---|---|---|---|
| **A33** | C17 | 7.0 au from the Sun; orbit 15.2 au, tilted 20.3 degrees: a Centaur | 11 images, 7 nights, October 2018 to March 2019 | the orbit from the images alone passes 1.8 arcsec from the TESS track | five months, one camera, one TESS sector |
| **A34** | C73 | 5.1 au from the Sun; orbit about 15.7 au, tilted 19.0 degrees; comet-like orbit, no coma or tail seen (light within 3 arcsec: under half more than a star at 3 sigma) | 6 images, 3 nights, 30 January to 7 February 2021 | one night predicted to 1.6 arcsec, source 0.5 arcsec away | **the weakest of the three:** only 8 days, 57 days after the sector; a test at Mt Lemmon missed (S/N 2.3, rule 3) |
| **A35** | C76 | 27.6 au from the Sun; orbit 44.0 au, tilted 19.4 degrees | 11 images, 11 nights, June 2019 to September 2024; TESS S107 (S/N 6.3), and S1 with 5.94 just under our limit | the orbit from the images alone passes 3.7 arcsec from the TESS track | one ground camera |

A second program, written blind, found all three with the same orbits ([second/SECOND.md](second/SECOND.md)). A reviewer on the Fable model tried to break them; all three stand, with corrections that are now in the pages ([REVIEW.md](REVIEW.md)). Places: [positions.json](positions.json). Pages: [C17](C17.md), [C73](C73.md), [C76](C76.md).

**Chance.** The search near the sector alone would not be enough for C17 and C73: moved clouds often give a chain of three sources too (143 of 300 and 78 of 100). With the predicted images the chance is 0.004, 0.001 and under 0.003. These are products of steps, not one count of the whole search as the rule asked.

## The strongest of the rest
- **C56:** a double source, two equal stars of light 1.5 arcsec apart, on 7 and 11 September 2018 in four images, 2.8 arcsec from the TESS track. Found by worker C of the main run. If it is one object, it is a wide pair about 40 au away. It lacks a predicted night; no further image holds the place. TESS S30 gives S/N 5.0, not enough.
- **C39:** star-like, with weak light in two neighbouring sectors on one orbit, but nothing in CFHT images.
- **C70, C74:** hold on a separate cleaning, star-like, no asteroid light. No camera image exists for them.
- **C79:** two camera nights fit, but later tests at the predicted places failed.

## What went wrong on the way
- The first check against known objects called C28 unlisted. It was not: a program had dropped all orbits with e of 1 or more. We found the comet again in TESS, ZTF and DECam before we learned that Frank Liao had listed it.
- The orbit cloud left out part of the radial speeds until 00:57 UTC. The verdicts from before were checked again with the repaired cloud; none changed.
- Some predicted images do not count by their own rule. Each page lists them.
- The rule on light lent by asteroids was written after the numbers of the S46 1-4 signals were known.

## Not done, or not reachable
- `astroarchive.noirlab.edu` resets every connection, so DECam images outside the Legacy Surveys were not seen. Data Lab's tables were overloaded for most of the night; the NOIRLab catalogue was checked for exposures up to Sector 19 only.
- ZTF covers only the northern signals and reaches V 21.5 to 22: most are fainter.
- For 27 signals no deep camera image near the sector exists in the lists we could search.
- Position services for images after September 2024, Mt Lemmon and Pan-STARRS single images of these dates were not searched.
- No observation was made for this work, and the second program was given the places.


## Seen again (3)

| | Signal | z | Reason |
|---|---|---|---|
| C17 | S8 1-1 fast (1863.2, 1172.3) | 8.1 | **A33.** See [C17.md](C17.md). |
| C73 | S32 1-1 fast (678.6, 1219.7) | 10.5 | **A34.** See [C73.md](C73.md). |
| C76 | S69 1-4 slow (588.3, 2001.5) | 8.4 | **A35.** See [C76.md](C76.md). |

## False (20)

| | Signal | z | Reason |
|---|---|---|---|
| C2 | S28 1-3 fast (194.3, 1343.6) | 12.2 | Not in four CFHT images of 20 July 2020, 23 days before mid-sector (F1): 98 to 99% of planted stars found, two known asteroids found blind in the same images. On the reload it is 1.7 stars wide. A clean peak in TESS all the same; the cause is not known. |
| C7 | S12 1-4 fast (529.3, 703.4) | 9.8 | Not in DECam images that would show it (F1): 6 June and 8 June 2019, 1.4 and 3.5 days after mid-sector. Difference images find 97 and 95% of planted stars 0.7 mag fainter than TESS asks. One leftover of S/N 6 on a star, on one night only. |
| C12 | S9 1-3 fast (1741.6, 287.3) | 8.5 | Not in DECam images that would show it (F1): nights 34 days before and 44 days after mid-sector; 4% missed, just under the limit. The one passing source is gone 37 minutes later: an asteroid. |
| C16 | S19 1-4 fast (1213.5, 945.0) | 8.3 | F4: nothing at the place on the reload (S/N 0; 95% of planted copies give over 7.2). ZTF, 78 images, also shows nothing. |
| C18 | S7 1-4 fast (301.0, 25.1) | 8.1 | Not in DECam images that would show it (F1): 3% missed, one image a night. One pair of sources did fit an orbit; its places of 13 December and 3 November 2018 are empty. |
| C19 | S8 1-4 fast (1531.8, 1059.8) | 8.1 | Not in ZTF (F1): 67 images of 10 nights, S/N 5.1 at most, as moved clouds give; 20 of 20 planted stars 0.7 mag fainter than TESS asks come back. More copies are being planted. Older note: stretched along the rows, no partner in S34 1-3. |
| C24 | S37 1-3 slow (1444.0, 1010.8) | 8.9 | Not in DECam images of three nights (F1, far under 1% missed). The reload of the sector gives S/N 2.5 where all copies give over 6.5 (F4). Probably residue of asteroid (407) Arachne. |
| C27 | S7 1-4 fast (1659.2, 1290.0) | 8.0 | F3: on the reload the picture is 4.1 by 2.3 star widths. S/N 5.2, and 4.9 without a bright neighbour. 17.2 pixels a day, where false peaks are common. |
| C33 | S48 1-2 fast (1976.8, 1036.2) | 10.2 | F3: on the reload the picture is 4.3 stars long; S/N 7.2 where copies give 14.6 or more. One half of the sector carries it. Probably residue of asteroid (292) Ludovica. |
| C36 | S35 1-1 slow (1075.3, 648.2) | 9.6 | Not in three deep DECam r images of one night, 50 days after mid-sector (F1). Difference images find 96, 93 and 92% of planted stars; the best one counts: 4% missed. What passes in one image is gone in the next. |
| C37 | S68 1-2 fast (415.7, 1116.0) | 9.4 | Not in the DECam g image of 19 July 2023, 24 days before mid-sector (F1): the difference image finds 98% of planted stars and holds only cosmic rays. |
| C40 | S46 1-4 fast (677.8, 1736.9) | 9.1 | F3: the summed picture is too long for a star. The light is that of listed asteroids: without the hours in which one is within 3 pixels S/N falls from 9.3 to 2.2 (a steady source would keep 7.6). |
| C45 | S46 1-4 fast (1286.7, 1464.7) | 8.7 | F3: the summed picture is too long for a star. The light is that of listed asteroids: without the hours in which one is within 3 pixels S/N falls from 6.8 to 2.0 (a steady source would keep 6.3). |
| C51 | S46 1-4 fast (235.9, 1673.4) | 8.3 | F5: light lent by listed asteroids. Without the hours in which one is within 3 pixels S/N falls from 7.0 to 2.4 (a steady source would keep 6.1). This rule was written after these numbers were known. |
| C52 | S46 1-4 fast (1087.8, 1753.1) | 8.3 | F3: the summed picture is too long for a star. The light is that of listed asteroids: without the hours in which one is within 3 pixels S/N falls from 5.2 to 1.7 (a steady source would keep 4.7). |
| C62 | S46 1-4 fast (659.1, 1734.0) | 8.1 | F3: the summed picture is too long for a star. The light is that of listed asteroids: without the hours in which one is within 3 pixels S/N falls from 7.2 to 1.3 (a steady source would keep 6.2). |
| C64 | S46 1-4 fast (899.0, 1875.2) | 8.0 | F3: the summed picture is too long for a star. The light is that of listed asteroids: without the hours in which one is within 3 pixels S/N falls from 7.5 to 2.4 (a steady source would keep 6.8). |
| C65 | S46 1-4 fast (380.9, 1682.8) | 8.0 | F5: light lent by listed asteroids. Without the hours in which one is within 3 pixels S/N falls from 6.4 to 1.8 (a steady source would keep 5.6). This rule was written after these numbers were known. |
| C71 | S27 1-1 slow (1582.4, 2040.4) | 11.0 | F3: on the reload S/N 9.0, but 1.7 stars wide across the path (95% of copies stay under 1.24). The path runs along the chip edge. |
| C77 | S32 1-2 slow (365.0, 1019.4) | 8.2 | Not in DECam images of six nights (F1), three of them two weeks before mid-sector. Difference images of those three find 99 to 100% of planted stars. |

## Known to others (4)

| | Signal | z | Reason |
|---|---|---|---|
| C9 | S12 1-4 slow (917.3, 1765.0) | 8.7 | GCT0301 (G. Cerati, OrbitSift, arXiv 2611.14330v6). Its orbit from 16 published places passes within 8 arcsec of the whole track. |
| C28 | S35 1-1 fast (1835.2, 672.8) | 35.0 | DSO0004 (Frank Liao, SkyDex, 17 December 2026, candidate comet; q 17.89 au, nearly parabolic, i 55.1). Before we knew this, our chain had found it again by itself: TESS S8 2-4 at S/N 48 in a box written before, ZTF at S/N 11 on places written before, and three DECam images. The older note "no match" was wrong: a list builder dropped orbits with e of 1 or more. |
| C48 | S29 1-1 slow (984.0, 527.7) | 8.6 | NSC0689 (F. Giorgi, Zenodo 25157200). 12 arcsec at mid-sector, and 4 arcsec from the S2 1-1 peak (883.6, 863.8). The list itself calls the object weak. |
| C69 | S44 1-3 slow (524.8, 1282.4) | 14.7 | GCT0044 = 2026 WM7 (J. Jongma and G. Cerati; MPC). Within 4 arcsec of the whole track. |

## Open (37)

| | Signal | z | Reason |
|---|---|---|---|
| C4 | S19 1-1 fast (1839.7, 1506.5) | 11.2 | No deep camera image within 120 days in the lists we could search. ZTF, 65 images: nothing, but only 11 of 20 stars of its brightness are found. |
| C5 | S36 1-4 fast (792.1, 791.9) | 10.9 | Holds on the reload: S/N 10.3, star-like, both halves, no asteroid light. ZTF is too shallow. Older note against it: not found in S63 1-2, which held 64% of its orbits. |
| C6 | S19 1-3 slow (53.1, 262.4) | 10.3 | No deep camera image within 120 days in the lists we could search. ZTF, 79 images: not there at the brightness of TESS (19 of 20 planted stars found); 0.7 mag fainter is not excluded. Older note: no match in S86 (weak test). |
| C10 | S19 1-1 slow (593.6, 1749.0) | 8.6 | No deep camera image within 120 days in the lists we could search. No partner sector close by. |
| C13 | S43 1-2 fast (1047.2, 1450.1) | 8.4 | **Probably false.** Nothing in the box in S42 3-1: S/N 0.8, and all 48 planted copies gave more, but none reached the 5 that our rule needs. No camera image near the sector. |
| C15 | S38 1-4 slow (1231.4, 1319.6) | 8.3 | S/N 6.9 on the reload, star-like; no rule met. One DECam i image 46 days before is too shallow. Older note: not in S11 1-4, which held 95% of its orbits: counts against it. |
| C21 | S23 1-2 fast (1110.7, 1511.9) | 8.0 | The only DECam image (46 days before) is too shallow. Older note: faint asteroid light on its path. |
| C25 | S47 1-4 fast (1282.7, 1127.3) | 8.6 | **Found again on the ground, checks still running.** S46 1-2 at S/N 8.2 in a box pushed before, then S/N 16.5 in 48 images of the Mt Lemmon 1.0 m telescope of 5 January 2022, 3.2 arcsec from a place pushed before. One orbit: 6.3 au from the Sun. The second program and the reviewer have not finished. See [pred/C25.md](pred/C25.md). |
| C34 | S68 1-2 slow (1075.8, 1386.7) | 9.9 | **Probably false.** Not in DECam images; 19% missed. No partner in S28 or S95 (older note). |
| C35 | S17 1-1 fast (1156.9, 1519.9) | 9.6 | Holds on the reload: S/N 8.0, star-like. No deep camera image within 120 days in the lists we could search. |
| C38 | S27 1-2 slow (380.2, 1361.9) | 9.4 | Holds on the reload: S/N 6.9. About 45 au from the Sun; no later sector tested. No deep camera image within 120 days in the lists we could search. |
| C39 | S46 1-4 fast (826.4, 1149.0) | 9.3 | The best of the S46 1-4 group: star-like on the reload (S/N 8.8; 8.4 without the asteroid hours). S44 gives S/N 5.8 (0 of 300 moved clouds as high) and S45 3.8 in the predicted boxes, on one orbit (r 12 au), under the limit of 6. Against it: nothing in the sum of four CFHT images at the place of that orbit, where 97% of stars of its S46 brightness are found, but only 19 to 79% of fainter ones. See [pred/C39.md](pred/C39.md). |
| C41 | S61 1-4 fast (2042.7, 1132.9) | 9.1 | S/N 1.8 on the reload; under 5% of copies are so low, but only 64% reach 6.5, so F4 is not met. All light came from one half of the sector, and the path leaves the chip. |
| C42 | S68 1-2 fast (1041.7, 1098.2) | 8.9 | One shallow DECam image 21 days before: 88% of a fainter source would be missed. |
| C44 | S31 1-1 fast (1645.2, 1564.9) | 8.8 | No deep camera image within 120 days in the lists we could search. 18.2 pixels a day, two reversed peaks in the same field. |
| C46 | S18 1-2 fast (477.9, 1287.9) | 8.7 | S/N 5.8 on the reload; no rule met. 18.5 pixels a day, where false peaks are common. No deep camera image within 120 days in the lists we could search. |
| C47 | S48 1-2 slow (629.7, 1664.7) | 8.7 | No deep camera image within 120 days in the lists we could search. Older note: not in S21 1-1, which held 91% of its orbits: counts against it. |
| C49 | S60 1-1 slow (221.3, 665.3) | 8.5 | No deep camera image within 120 days in the lists we could search. Older note: not in S20 1-1, which held all its orbits: counts against it. |
| C50 | S20 1-2 slow (435.5, 352.7) | 8.5 | No deep camera image within 120 days in the lists we could search. An old weak link to S47 1-2 (S/N 7.8) is at the level of chance. |
| C53 | S32 1-4 slow (1985.8, 15.7) | 8.3 | One DECam z image 55 days after: half of a source would be missed. Older note: not in S71 2-4, which held all its orbits: counts against it. At the chip edge. |
| C54 | S6 1-2 slow (1123.2, 1110.9) | 8.2 | No deep camera image within 120 days in the lists we could search. Crowded field with three reversed peaks of the same strength. |
| C55 | S38 1-1 slow (1887.8, 1399.4) | 8.2 | Two DECam images 22 days before mid-sector are too shallow for a source 0.7 mag fainter than TESS asks; one of its full brightness would be missed in 12%. Nothing fits. |
| C56 | S3 1-1 slow (1311.0, 1565.8) | 8.2 | Weak trace, and a strong one: a double source on 7 and 11 September 2018 in four DECam images at the place, on one orbit with TESS; the images alone pass 2.8 arcsec from the TESS track. Found by worker C of the main run. No image of another night yet; S30 1-1 gives S/N 5.0, 7% of moved orbits do as well. See [pred/C56.md](pred/C56.md). |
| C57 | S2 1-2 fast (1068.8, 1588.0) | 8.2 | No deep camera image within 120 days in the lists we could search. Weak; two reversed peaks in the same field, one of z 13. |
| C59 | S86 1-3 fast (191.7, 1421.2) | 8.1 | **Probably false.** S/N 4.6 on the reload, and 2.5 without the 24 hours in which a listed asteroid is close (4.4 expected). ZTF, 32 images: too shallow. |
| C61 | S6 1-1 fast (661.3, 1824.6) | 8.1 | No deep camera image within 120 days in the lists we could search. ZTF did not decide in an older test. No link in S33. |
| C63 | S29 1-1 slow (1953.9, 1553.9) | 8.0 | One DECam z image 54 days after: too shallow. Three weak sources lie in the region, as many as chance gives. |
| C66 | S4 1-2 fast (252.4, 2003.2) | 8.0 | **Probably false.** Not in three DECam images of 7 November 2018, 6 days after mid-sector, but all are of one night and 8% would be missed there. |
| C67 | S21 1-1 fast (781.8, 287.3) | 8.0 | No deep camera image within 120 days in the lists we could search. 16.1 pixels a day, where false peaks are common. |
| C68 | S64 2-4 fast (83.3, 67.9) | 18.8 | Holds on the reload: S/N 14.6, star-like, both halves, no asteroid light, V 21.5. Near the corner of the chip, 17.3 pixels a day; two reversed peaks of z 8 in the same field. No camera image; the parts of S23 that hold 57% of its region have no peak. |
| C70 | S95 1-2 fast (145.2, 1176.6) | 11.9 | Holds on the reload: S/N 6.8, star-like, both halves. The CFHT images named for it do not hold the place. S95 is from 2025; the DECam table ends in 2024. |
| C72 | S44 1-3 fast (1960.6, 244.5) | 11.0 | S43 2-2 counts against it: S/N 4.1 in the box, where all 24 copies of its brightness give more. Copies 0.5 mag fainter come back in 9 of 24 only, so it is not settled. |
| C74 | S37 1-1 fast (1868.8, 962.3) | 10.1 | Holds on the reload: S/N 8.7, star-like, both halves, no asteroid light. No camera image. S10 1-1 held 90% of its cloud and was searched blind: no peak, at V 22.6 a weak test. |
| C75 | S95 1-2 fast (1518.5, 1556.9) | 9.9 | Holds on the reload: S/N 6.8. No deep camera image: the image tables end in 2024, S95 is from 2025. S106 1-2 is being tested. |
| C78 | S71 2-4 slow (2020.5, 1025.0) | 8.1 | A pair of DECam sources (13 November and 3 December 2023) fits, but S70 4-2 shows nothing on that orbit (S/N 0.3; none of 60 copies is as low). So the pair or the signal is false. |
| C79 | S67 1-4 slow (625.8, 1801.7) | 10.7 | Weak trace: one DECam source on 17 June and one on 15 July 2023 (S/N 16 and 26), on one orbit with TESS; 0 of 150 moved clouds give such a pair. Against it: nothing on the predicted places of 2022 (planted 78 and 77%), and S/N 3.2 in S94 1-3, where 27 of 30 copies give more. |
| C80 | S67 1-4 slow (389.7, 1461.2) | 9.0 | DECam: one source moves right over 2 hours on 17 June 2023, but does not pass on 23 June, where a star is close. No other image. |
