# Objects and peaks of the blind search

State of all branches at 18:33 UTC, 24 December 2026. One row per object. Same content in `OBJECTS.csv`.

**Who made this.** AI sessions (Claude and GPT models) did the search, the checks, the reviews and this list. No astronomer has checked any of it. "Review" below always means a review by another AI session.
**What was sent.** The owner sent 11 positions of A1 to the Minor Planet Center on 24 December 2026, 15:36 UTC. No answer yet. Nothing else has been sent to anyone. This repository is public since the afternoon of that day.
**"No match"** only means: not in the lists named, on the date named.

**Numbers**

| Group | Count |
|---|---|
| A. No identification, followed beyond one sector | 31 |
| - confirmed from the ground | 15 (A1, A2, A4, A5, A7, A11, A13, A14, A16, A19, A24, A26, A27, A28, A29) |
| - confirmed by stacked images only | 3 (A3, A6, A21) |
| - linked candidate | 12 (A8, A9, A10, A12, A15, A17, A18, A20, A23, A30, A31, A32) |
| - peak with a second-sector match, not graded | 1 (A25) |
| B. Already reported by others, missed by the main catalogue match | 38 |
| C. One-sector peaks of z 8 or more, still open | 64 |
| D. Peaks of z 8 or more, tested and rejected | 55 |

Five of the objects in A have been measured by others too, as unlinked observations in the MPC's file: A6, A7, A12, A26 and A28. For A17 the same holds if its link is right.

**Words.** "Confirmed from the ground" is used only where at least two nights passed a rule that was pushed before the look or, for A1, A5, A7, A28 and A29, where the rule is on file but its order cannot be proven, and a second session found the nights again with its own code. "Confirmed by stacked images only": sums of many images passed such rules, single nights did not or the order cannot be proven. "Linked candidate": a second sector, or one sector with ground support. "Peak": one signal in one sector. These are our own words, not an official status.
**Night alone.** The object shows at S/N 5 or more in the images of that one night. A stack of one night counts and is named as such. A sum of many nights does not count.
**Rule before the look.** "Provable" means that git holds the rule in an earlier commit than the result. "Typed in file only" means that the file says so, but the rule and the result came in one commit.
**Frame.** Every orbit is given with its frame. "Heliocentric" means seen from the Sun on the date named; "barycentric" means seen from the center of mass of the solar system. For large orbits the two differ, so compare only like with like. Errors are formal and mostly too small.
**Class.** Centaur: q over 5.2 au and a under 30.07 au. Otherwise trans-Neptunian. Backward or near-parabolic orbits are named as such.


## A in short

| | First peak | Status | Main doubt | Blind z | TESS sectors | Nights alone | a, e, i, q | Class | Others have it? | Review |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 | S23 1-2 slow (729.4, 253.2) | confirmed from the ground | five of 8 DECam nights have one image; order of the DECam rules not provable; Bok rule changed after a look | 10.2 | S23, S50 | 27 | 45.6870, 0.16362, 27.87784, 38.212 | trans-Neptunian | nothing found | two AI |
| A2 | S17 1-3 slow (955.9, 1606.6) | confirmed from the ground | brightness differs by up to 0.5 mag between surveys, not explained | 8.6 | S17, S43, S57 (10.2) | 33 | 33.280, 0.3642, 38.720, 21.16 | trans-Neptunian (a is over 30.07 au). It crosses Neptune's orbit. Not a Centaur by this definition. | nothing found | two AI, in part |
| A3 | S19 1-4 slow (71.9, 1900.3) | confirmed by stacked images only | no single image counts; ten weak one-night sums; blind miss in S59 | 9.8 | S19, S73; S59 weak | 10 | 39.18, 0.103, 16.80, 35.14 | trans-Neptunian, in the 3:2 resonance with Neptune in 21 of 21 test orbits (session A) | nothing found | two AI |
| A4 | S7 1-3 slow (1666.0, 1976.8) | confirmed from the ground | brightness jump of 0.86 +- 0.27 mag in a day, not explained | 8.2 | S7; S61, S88 (6.9) | 6 | 41.601, 0.1276, 18.473, 36.291 | trans-Neptunian | nothing found | two AI |
| A5 | S7 1-4 slow (783.8, 1741.8) | confirmed from the ground | only three DECam nights pass every clause; a blind control failed | 8.4 | S7, S34, S61 (6.8) | 16 | 47.611, 0.0660, 30.859, 44.47 | trans-Neptunian | nothing found | three AI |
| A6 | S6 1-4 fast (959.9, 1071.9) | confirmed by stacked images only | real, but measured by others too; the rule of its two DECam nights is not provably older than the result, and they passed on the third run | 10.0 | S6, S46, S33 (6.7) | 2, plus 1 by others | 20.276, 0.348, 18.956, 13.213 | Centaur | YES | two AI |
| A7 | S19 1-2 fast (848.3, 803.2) | confirmed from the ground | CFHT rule and result in one commit; measured by others too | 9.1 | S19, S73; S59 forced | 3, plus 2 by others | 27.56, 0.357, 31.51, 17.73 | Centaur | YES | three AI |
| A8 | S2 1-3 fast (1545.5, 1356.0) | linked candidate | no single night passes; TESS and ZTF place it about 11 arcsec apart and TESS sees about a magnitude more light | 28.7 | S2; S43, S44 targeted | 0 | 8.796, 0.1770, 12.445, 7.239 | Centaur | nothing found | three AI |
| A9 | S11 1-4 fast (973.4, 1831.6) | linked candidate | 2026 sighting disputed (5.1 or 4.3); one ground night; no ground image as bright as TESS | 27.0 | S11, S37; S100+S101 disputed | 1 | not measured, 1.000, 151.40, 16.73 | backward orbit, near-parabolic | nothing found | two AI |
| A10 | S17 1-4 fast (1315.5, 548.4) | linked candidate | no second sector; two single ZTF nights of October 2019 pass (S/N 10.2, 13.5; `safeguards` 18:53) but the images had been used before, so the lead keeps "candidate"; fainter than expected away from opposition | 8.7 | S17 | 0 | 42.86, 0.8821, 7.472, 5.055 | comet-like, q just under 5.2 au | nothing found | no |
| A11 | S18 1-3 slow (867.1, 1973.5) | confirmed from the ground | Mt Lemmon nights rest on one program; DECam rule was borrowed | 9.6 | S18, S58, S85 | 16 | 54.321, 0.3548, 16.885, 35.045 | trans-Neptunian | nothing found | two AI |
| A12 | S1 1-3 fast (676.8, 1697.3) | linked candidate | rests on one night by another survey; nothing measured here | 9.1 | S1 | 1 (by others) | 14.7, 0.52, 29.0, 7.0 | Centaur (if the link holds) | YES | no |
| A13 | S20 1-1 slow (1120.4, 1823.7) | confirmed from the ground | only four of nine nights passed the wide blind rule; first planned ZTF test failed | 7.3 | S20 (7.3), S47 | 12 | 68.790, 0.53521, 19.1078, 31.973 | trans-Neptunian | nothing found | two AI |
| A14 | S20 1-2 fast (737.8, 731.7) | confirmed from the ground | BASS nights not re-measured by the reviewer; two of eleven tests failed | 13.1 | S20, S47 | 13 | 26.828, 0.4456, 24.885, 14.874 | Centaur | nothing found | one AI |
| A15 | S20 1-2 slow (682.8, 333.8) | linked candidate | TESS only; no ground image looked at | 9.7 | S20, S60, S47 | 0 | 62, 0.56, 38.5, 27.7 | trans-Neptunian | nothing found | no |
| A16 | S9 1-3 fast (1667.5, 1818.4) | confirmed from the ground | eight nights by GPT-6.3 Astra, only two repeated by another session; hours old | 8.5 | S9, S36, S64 | 8 | 20.60, 0.348, 45.96, 13.44 | Centaur | nothing found | two sessions, in part |
| A17 | S6 1-2 fast (203.4, 1338.8) | linked candidate | two weak TESS peaks at 15 px/day; ground support was found with hindsight | 8.5 | S6, S34; S45 forced | 1 (with hindsight) | 12.2, 0.37, 19.8, 7.7 | Centaur | YES, if the link holds | one AI, in part |
| A18 | S28 1-1 slow (526.5, 1089.4) | linked candidate | eleven DECam images that should show a star-like object show none | 18.1 | S28, S68, S96 | 0 | not measured, 0.987, 27.07, 22.83 | near-parabolic | nothing found | no |
| A19 | S9 1-1 fast (313.4, 692.8) | confirmed from the ground | third night not wholly blind; all ground nights within one year | 9.9 | S9, S35, S62, S89 | 5 | 257, 0.922, 108.23, 20.07 | trans-Neptunian by a | nothing found | one AI |
| A20 | S1 1-2 fast (89.7, 635.1) | linked candidate | no point source in DECam where one should be; rules passed only after seeing | 33.1 | S1, S29 | 0 | 25.020, 0.5193, 27.817, 12.027 | Centaur by a and q | nothing found | one AI, in part |
| A21 | S6 1-2 slow (548.0, 1259.1) | confirmed by stacked images only | sums only, at the second try; one TESS sector; not reviewed | 11.6 | S6 | 0 | 40.855, 0.1107, 32.663, 36.33 | trans-Neptunian | nothing found | no |
| A22 | S3 1-2 fast (1000.6, 1441.9) | **Moved to B32** | very probably GCT0085, reported by G. Cerati | 10.4 | | | | | | |
| A23 | S2 1-1 slow (582.6, 791.5) | linked candidate | two different real objects may link by chance; TESS only | 7.9 | S2 (7.9), S29 (6.7) | 0 | 55, 0.44, 26.9, - | trans-Neptunian | nothing found | no |
| A24 | S1 1-1 fast (1338.5, 470.8) | confirmed from the ground | none found by the review; no astronomer has looked | 9.0 | S1, S28, S69 | 11 | 22.210, 0.3310, 30.130, 14.859 | Centaur | nothing found | one AI |
| A25 | S1 1-2 slow (682.3, 604.2) | peak with a second-sector match | 0.07 to 0.12 chance pairs expected; the match fails the speed limit | 10.1 | S1, S28 (7.2) | 0 | not measured, near 1, 56, - | not known | nothing found | no |
| A26 | S28 1-3 fast (1479.7, 1957.5) | confirmed from the ground | three of six nights failed or gave no decision at first | 14.9 | S28 | 5, plus 1 by others | 150.9, 0.9044, 41.37, 14.418 | trans-Neptunian by a | YES | one AI |
| A27 | S3 1-1 slow (2022.9, 1983.5) | confirmed from the ground | one TESS sector; order of the later rules rests on typed times | 11.7 | S3 | 10 | 66.208, 0.4687, 22.679, 35.179 | trans-Neptunian | nothing found | one AI |
| A28 | S21 1-1 slow (1333.9, 1213.3) | confirmed from the ground | measured by others in 2026; one TESS sector | 10.7 | S21 | 5, plus 1 by others | 39.25, 0.269, 22.408, 28.69 | trans-Neptunian, near the 3:2 resonance with Neptune (not computed) | YES | one AI |
| A29 | S32 1-2 fast (814.7, 1533.2) | confirmed from the ground | hours old; weak second TESS peak; the review corrects the claimed order of rules | 8.3 | S32, S5 (6.8) | 3 | 17.58, 0.340, 46.68, 11.60 | Centaur | nothing found | one AI |
| A30 | S11 1-2 fast (223.9, 1537.9) | linked candidate | one ground night of two images 9 minutes apart; no second night | 10.5 | S11 | 1 | 8.80, 0.27, 18.83, 6.45 | Centaur | nothing found | no |
| A31 | S13 1-2 slow (73.4, 1988.4) | linked candidate | no ground image; weak middle peak; brightness uneven | 11.7 | S13, S27 (7.7), S67 | 0 | 43.5, 0.19, 24.41, 35.3 | trans-Neptunian | nothing found | no |
| A32 | S10 1-1 fast (630.0, 773.1) | linked candidate | DECam pair has a chance of 0.2; its follow-up test failed | 8.2 | S10, S37 | 0 | 54.6, 0.64, 24.66, 19.67 | trans-Neptunian by a | nothing found | no |

## Links between TESS sectors

**Read this first. Many of the links in the linker's list are chance, perhaps more than half.** In the newest round (LINKS.md, 18:05 UTC) 99 links pass its limit of 0.01, where shuffled or reversed lists give 38 to 57. In the round of 17:23 it was 144 against 92 to 109, with a fault in the reversed count that GPT-6.3 Astra found. So a good fit of two peaks is not proof. Only a third sector or a ground image at a place written before makes a link count.
**Fast range.** At 14 px/day and more the reversed counts are not a fair measure. Shuffled data give about 1.2 false forward peaks per field over z 7.5, some of them up to z 14 (session R).

| | Peaks | Fit | What decides so far |
|---|---|---|---|
| A13 | S20 7.3, S47 8.3 | chi2 0.6 for 3 | ground nights |
| A14 (N1) | S20 13.1, S47 12.0 | chi2 0.6 for 3 | ground nights |
| A15 (N4) | S20 9.7, S60 8.9, S47 10.4 | three sectors | third sector at a place written before |
| A16 (N3) | S9 8.5, S36 9.5, S64 13.9 | chi2 0.95 for 7 | third sector in a box written before |
| A17 (N2) | S6 8.5, S34 8.1, S45 forced 5.1 | T 7.3 | a forced sum; a 2013 sighting found with hindsight |
| A18 (pair E) | S28 18.1, S68 20.2, S96 11.1 | chi2 7.5 for 7 | third sector in a box written before; DECam counts against it |
| A19 | S9 9.9, S35 11.3, S62 16.6, S89 14.7 | chi2 1.0 for 7 (first three) | third and fourth sector at places written before; ground nights |
| A20 | S1 33.1, S29 30.2 | chi2 0.4 for 3 | strength of both peaks; ground images unclear |
| A23 | S2 7.9, S29 6.7 | chi2 0.04 for 3 | nothing; 0.6 chance pairs expected |
| A24 (pair A) | S1 9.0, S28 8.1, S69 8.8 | chi2 4.3 for 7 | ground nights |
| A25 (pair B) | S1 10.1, S28 7.2 | speed outside the rule | nothing |
| A29 | S32 8.3, S5 6.8 | one orbit | ground nights |
| A31 | S13 11.7, S27 7.7, S67 11.3 | chi2 1.8 for 7 | third sector in a box written before |
| A32 | S10 8.2, S37 10.1 | probability 0.26 | a DECam pair that fits; a further test failed |
| C50 | S20 8.5, S47 7.8 | 0.066 by chance | nothing |
| C55 | S11 1-1 7.2, S38 1-1 8.2 | T 1.1 | no match in a third sector (weak test) |
| not listed | S38 1-3 slow (1092, 1090) 7.5, S65 1-3 (1371, 1118) 7.8 | possible, r 30.8 au | below z 8, nothing |


## Where the branches disagree, and sentences that say too much

1. **A9, 2026.** `s11_third_sector.md` (lead): S/N 5.1, 0 of 400 shifted sets as high. `REVIEW-S11-FABLE.md` (fable-s11): 4.3, reached by 3% of copies, "not found". Same pixels, two codes. `CHECKS-LOG.md` (checks): the two agree within their errors. So 2026 is a candidate, not a sighting.
2. **A9, February 2019.** The review counts one faint source as fitting its orbit; the lead finds that place empty on its own orbit.
3. **A8.** `s2peak.md` (lead) says "confirmed from the ground". The STATUS of the lead, session R, GPT-6.3 Astra and the safeguards session say linked candidate. The second is used.
4. **A7.** Session R (fable-review): confirmed from the ground, three CFHT nights, measured again by two other codes. STATUS of the lead: linked candidate. The edition of 16:55 said stacked images only, because the CFHT rule and its result came in one commit. Now confirmed, by the same measure as A1, A5, A28 and A29.
5. **A6.** The lead and both reviews keep "confirmed, with a caveat". Here: stacked images only, because one of its two DECam nights fails the reviewer's own rule. The ZTF seasons pass.
6. **A3.** Three Mt Lemmon nights pass alone by a rule pushed first (archive-hunt), which would meet the word "confirmed from the ground". They are weak (5.2 to 5.4), and a second code keeps only one of them without reserve. Session R still says "linked candidate". FINDINGS.md: real, high confidence. Here: stacked images only.
7. **A21.** Worker E writes "confirmed from the ground". There are only sums, after a failed first try.
8. **A11.** The edition of 16:55 said stacked images only, because the DECam rule was borrowed (Astra: not proven). Since 18:26 thirteen Mt Lemmon nights pass alone by a rule pushed first (archive-hunt, one program). Now confirmed. `REPORT.md` (18:29) still says that no single night passed.
9. **A20.** Session R: two peaks, one body not shown. The linker and workers B and M: linked.
10. **A24.** FINDINGS.md (17:55) names one ground night. `m_pairA.md` (survey-m, 18:13) has eleven that pass.
11. **A4, Sector 61.** By the rule a miss. The linker and refloor find a peak of 6.9 to 7.2 at the place with other settings, and refloor one of 6.95 in S88. The reviews count different fourth nights.
12. **A20.** Safeguards and the linker rest on the strength of two TESS peaks. Worker M and session R find no point source in DECam. The faint core of 2017 passed only rules written after it was seen.
13. **A22.** Worker B and SURVEY-B.md list it as without a match. The earlier-discovery search names it GCT0085. It is now B32.
14. **B2, B3.** Session G: identity shown. Session R: very probable, no positions in print.
15. **B9, B17.** Session F: very probable. Session Q: not decided.
16. **B22.** GCT0112 was named for it by two sessions; Astra finds it 116 deg away.
17. **Brightness.** A1, A2, A3, A5, A7, A14 and A27 have values that differ by 0.2 to 0.5 mag between surveys, sessions or years.

## Missing checks that matter most

1. **A19 and A24:** a review by a session that has not seen the work. Both rest on one session each and are about an hour old.
2. **Mt Lemmon nights of A5, A11, A13 and A14:** a second code. A11 depends on them.
3. **A32:** a night that shows it alone; S102 1-3.
4. **A18:** the test for a spread-out source, then a deep image.
5. **A15, A16, A17, A23, A25, A31:** no ground image taken from a place predicted in advance.
6. **A8, A10:** the images that would decide (HSC) need an account. That is the owner's decision.
7. **A4:** the jump of 0.9 mag in January 2019.
8. **A6, A7, A12, A26, A28:** read the newest MPC files again on the day of any report. Others have measured these.
9. **C28 and the strong peaks C68 to C72:** known-object checks and pictures.
10. **Two safeguards of Han et al.:** leaving out each night is done for A8, A14 and A21 only; camera copies are not tested for A16, A17, A19, A23 to A25, A31 and A32.
11. **An astronomer** has looked at none of this.


## A, object by object

### A1. S23 1-2 slow (729.4, 253.2), peak 3 / signal 3

- **Status:** confirmed from the ground. Main doubt: five of 8 DECam nights have one image; order of the DECam rules not provable; Bok rule changed after a look.
- **TESS:** S23 z 10.2 blind. S50 1-2 (1306.5, 211.9) z 6.7 blind, inside a box written first; above the second-sector limit 6.5, below the survey limit 7.5; chance 0.028.
- **Ground:** DECam 11 images; SDSS 1 scan; Pan-STARRS 16 images in five one-night stacks; CFHT two one-night stacks; Mt Lemmon 49 nights at places predicted before (S/N 27.8 where 24.9 is expected; 0 of 691 shifted sets as good); Bok four single images of 23 March 2025 (S/N 10 to 12).
- **Nights alone:** 27. DECam 8 (single images, 2017 to 2024); archive session 19: SDSS 1, Pan-STARRS 5 one-night stacks, Mt Lemmon 11 (one night is four images of 30 s, S/N 5.0 to 7.6), Bok 2. Two CFHT one-night stacks are not in the count. Years: 2004 to 2026.
- **Rule before the look:** Provable: S50 box (0544340, 10:24, before the load); the six nights of 2004 to 2014 (rule dc2ebca 13:16, result bf331b3 14:07). Typed in file only: the DECam rules of 2017, 2018, 2021 and the reviewer's 2024 prediction (peak3_rules.txt came in one commit with the results, 2f46341 11:22; the review came with its result, c92bb01 11:53). By the letter only 4 DECam nights passed; the others were too shallow to count or, in 2021, under an earlier rule.
- **Orbit:** a 45.6870 +- 0.0012 au; e 0.16362 +- 0.00002; i 27.87784 +- 0.00001 deg; q 38.212 +- 0.001 au; r 42.182 au. JD 2458941.25 TDB, heliocentric, DECam only, formal errors.
- **Class:** trans-Neptunian
- **Magnitude:** r 22.3 to 22.5, g 23.1 to 23.2, i 21.6 to 21.9, z 21.5 (Pan-STARRS AB system). V about 22.7, from g and r. TESS V with the fixed V - T = 0.65 reads too bright for this red object.
- **Known-object checks:** 24 Dec: MPC orbit file of 23 Dec, 3,117 reported orbits (GCT, SkyDex, Giorgi), MPC isolated tracklets, JPL position service, JPL distant list, SkyBoT on the six old nights, Han et al. No match. Not checked: embargoed lists, newest MPECs, lists published after 24 Dec.
- **Measured or reported by others:** nothing found. The owner sent our 11 DECam positions to the Minor Planet Center on 24 December 2026, 15:36 UTC; no answer yet.
- **Independent review:** Yes, two AI sessions (peak3_review.md; session R, blind, 0.02 arcsec at most); a second code measured the Bok images and some Mt Lemmon nights. A control with known asteroids passes in 10 of 11 DECam images; it never used the chip of A1 itself. No astronomer.
- **Failures and contradictions:** 2025-06-01 DECam: S/N 4.7, no decision. 2017-03-28: blended with a fixed star, fails. CFHT uneven: the deepest night gives 2.9 where 6.5 is expected. A ZTF result was withdrawn (three blank images carried 63% of the weight). LCO 3.9 and WFI 4.8 stay below the limit. 2011-03-25 passes narrowly. i about 0.3 mag brighter in 2024 than in 2021, not explained. The rule for the Bok night was changed after its first reading; under the first rule it fails one condition. With errors for chip edges and tree rings the orbit does not move, and its errors grow by 9 to 27% (safeguards).
- **Files (branch: file):** lead: results/followup/peak3_final.md, peak3.md, peak3_review.md, peak3_rules.txt; archive-hunt: results/followup/peak3_single_nights.md, results/archive/peak3/; fable-review: review/peak3/; asteroid-control: results/checks/asteroid_control.md; archive-hunt: ARCHIVE-HUNT.md; safeguards: SAFEGUARDS.md

### A2. S17 1-3 slow (955.9, 1606.6), Sector 17 object

- **Status:** confirmed from the ground. Main doubt: brightness differs by up to 0.5 mag between surveys, not explained.
- **TESS:** S17 z 8.6 blind. S43 1-2 (1753.3, 328.8) z 8.0 blind (slow range), inside a box written first; joint orbit chi2 0.09 for 3.
- **Ground:** DECam 5 images; SDSS 2 scans; Pan-STARRS stacks and 12 single images; ZTF seasons 2018 and 2020 to 2025 each predicted from the images before (S/N 8.3 to 19.0); Mt Lemmon 43 nights at places predicted before (S/N 24.8 where 26.3 is expected).
- **Nights alone:** 33. 2 SDSS and 5 DECam nights with single images; 11 Pan-STARRS, 9 ZTF and 6 Mt Lemmon one-night sums. In 8 of the Pan-STARRS nights single images pass too. Two Bok nights are weak (S/N 4.4 to 7). Years: 2009 to 2024.
- **Rule before the look:** Provable: ZTF first test (ff00f73 12:04, result 1669ceb 12:09); ZTF seasons 2018 and 2020 (f0a8e90 12:26, result f18202b 13:35); DECam 2018 (68f917e 12:49, result fada96e 12:57); DECam 2023 and 2024, SDSS (places in dc2ebca, 6486001, 2239048 before the results); S43 box (7fa28ca 13:03, load 13:22). Weak proof: Pan-STARRS catalogue rule (e403373 13:26:53) came 27 seconds before the result (3d235d4 13:27:20).
- **Orbit:** a 33.280 au; e 0.3642; i 38.720 deg; q 21.16 au; r 23.51 au. JD 2458777.06, heliocentric, 27 nights; covariance in s17_orbit8.json, errors not printed in the note.
- **Class:** trans-Neptunian (a is over 30.07 au). It crosses Neptune's orbit. Not a Centaur by this definition.
- **Magnitude:** r 21.7 to 21.9, g 22.9, i 21.3 to 22.0, z 20.8 to 21.4 (tied to Pan-STARRS stars). Session R reads 0.08 to 0.19 brighter (Legacy Surveys tie), not resolved. ZTF r 22.37 without colour terms: about 0.5 fainter than the single images, not explained.
- **Known-object checks:** 24 Dec: MPC orbit file, JPL elements and position service, SkyDex and GCT, Giorgi, OrbitSift, MPC isolated tracklets, SkyBoT; Han et al. in their frame. Not 2026 WM7, not TNO-6. No match. Not checked: embargoed lists, newest MPECs.
- **Measured or reported by others:** nothing found
- **Independent review:** Yes, AI: session R measured five DECam images blind (0.03 arcsec at most); an agent of session A measured the Pan-STARRS nights with its own code, 10 pass. SDSS and ZTF not reviewed. No astronomer.
- **Failures and contradictions:** 2010-11-23: S/N 5.6 but too narrow, fails. 2012-11-02 and 2013-09-09: 1.6 and 1.4 sigma fainter than expected. Pan-STARRS catalogue positions scatter more than their errors (chi2 85 for 24). 2018-09-02 06:00 image: in a chip gap, not a miss. S/N of 2023 image 12.9 (A) against 7.7 (R). Controls of A did not pass through every cut. Chance rate of the S43 link not measured with search.chance.
- **Files (branch: file):** archive-hunt: results/followup/s0017_1_3_955_1606_single_nights.md, results/archive/RULES.txt; fable-followup: s0017_1_3_955_1606_F.md; survey-b: s0017_1_3_955_1606.md; lead: s17_second_sector.md; fable-review: review/s17/; archive-hunt: ARCHIVE-HUNT.md

### A3. S19 1-4 slow (71.9, 1900.3), peak 4 / signal 4

- **Status:** confirmed by stacked images only. Main doubt: no single image counts; ten weak one-night sums; blind miss in S59.
- **TESS:** S19 z 9.8 blind. S73 1-3 (1917.7, 1536.9) z 8.5 blind, inside a box written first. S59 1-4: missed by the survey search; with finer steps (refloor) a blind peak of 6.2, 0.3 px from its place, and a forced S/N of 7.5 to 8.8 (seen before its rule was written).
- **Ground:** ZTF 704 images (S/N 33, first review); 550 later images on a frozen orbit (S/N 26, session R); 13 Pan-STARRS nights that did not pass alone add up to S/N 12.1; Mt Lemmon 24 nights at places predicted before: S/N 16.7 where 14.6 is expected, positive on all 24, 0 of 664 shifted sets above 3.0; LCO 58 images (weak).
- **Nights alone:** 10. All weak one-night sums, S/N 5.1 to 6.2: 5 Pan-STARRS, 2 ZTF, 3 Mt Lemmon (2023-09-22, 2024-10-25, 2024-11-12). The second code of the archive session gets 4.3 for the first Mt Lemmon night and finds the third 2.3 sigma too bright. Years: 2010 to 2026 (summed); single nights 2010 to 2022.
- **Rule before the look:** Provable: S73 and S59 boxes (0544340 10:24); forced S59 test (e44392f 11:28, result 11:48); single nights (b7f3ed4 13:31, result 575e23c 13:46). Typed in file only: the ZTF rules (peak4_rules.txt came with the results, 441b6a3 11:59) and the first review.
- **Orbit:** a 39.18 (39.19 +- 0.01 from ZTF) au; e 0.103; i 16.80 deg; q 35.14 au; r 35.34 au. JD 2458828.43, heliocentric; formal errors, too small (the source drifts 0.25 to 0.5 arcsec after 2024).
- **Class:** trans-Neptunian, in the 3:2 resonance with Neptune in 21 of 21 test orbits (session A)
- **Magnitude:** ZTF r 22.33, g 22.93 (lead); r 22.61, g 23.19 (first review); r 22.25, g 22.93 (session R). No colour terms. V 22.6 to 22.9. The three differ by up to 0.36 mag; not resolved.
- **Known-object checks:** 24 Dec: MPC orbits at their last date, 3,117 reported orbits, JPL position service on four dates, MPC isolated tracklets (few exist near the path), GCT, SkyDex, Giorgi, Han et al. No match. Not checked: embargoed lists, MPEC texts.
- **Measured or reported by others:** nothing found
- **Independent review:** Yes, two AI sessions (peak4_review.md; review/peak4); a second code measured the Pan-STARRS and Mt Lemmon nights (S/N 13.5 to 14.0 for the Mt Lemmon sum). No astronomer.
- **Failures and contradictions:** Blind miss in S59. First ZTF window fails (p 0.012). Controls high in crowded sky: 9 of 600 empty places pass like 2012-12-31. One change after the first run of the single-night test (star list per image). Session R measured 2011-10-23 at 4.7 and 2013-11-28 at 3.4 and 4.2, below the limit. LCO McDonald block holds unexplained star light. Changed after the fact, both numbers given by session A: the star list placed anew for each image (empty places that pass on 2013-11-28: 30 before, 3 of 600 after); LCO as written S/N 7.9 where 5.2 is expected, Tenerife alone 5.1. Session A holds three nights in every check (2010-11-07, 2011-10-23, 2013-11-28); session R gets 4.7 on 2011-10-23 and 3.4 and 4.2 for 2013-11-28.
- **Files (branch: file):** lead: results/followup/peak4.md, peak4_review.md; archive-hunt: peak4_single_nights.md; fable-review: review/peak4/; methods: METHODS.md; archive-hunt: ARCHIVE-HUNT.md; refloor: REFLOOR.md

### A4. S7 1-3 slow (1666.0, 1976.8), S7 1-3 object

- **Status:** confirmed from the ground. Main doubt: brightness jump of 0.86 +- 0.27 mag in a day, not explained.
- **TESS:** S7 z 8.2 blind. S61 1-4: no peak of z 6.5 at the predicted place in the survey search, a miss by the rule; with finer steps (refloor) a blind peak of 6.9, 0.4 px from the place. S88 1-3: a blind peak of 6.95, 1.1 px from the place (refloor). Both are just over 6.5 and under the survey limit.
- **Ground:** DECam 15 images; ZTF 515 images of 2018 to 2023 (S/N 27.9).
- **Nights alone:** 6. At S/N 5 or more in a single exposure by the review: 2015-01-10, 2017-11-13, 2018-10-17, 2018-11-03, 2018-11-04, 2019-01-28. 2015-03-08 and 2024-01-30 show it only as a sum of 2 or 3 images; 2019-01-27 gives 4.6 to 5.1. Provable passes: the three nights of autumn 2018. The review's own rule passes these and 28 January 2019. Years: 2015 to 2024.
- **Rule before the look:** Provable: rule 2 (ab4ef58 12:56; the test FAILED); rule 3, autumn 2018 (9d3e337 13:07, result da4f2f2 13:30): pass; rule 7, ZTF (61d61dc 13:53, result 491af25 14:23): pass. Typed in file only: rule 8 (January 2024) and rule 5. Seven typed times in the record were moved by 1 to 4 minutes later on, so only commits count.
- **Orbit:** a 41.601 +- 0.003 au; e 0.1276; i 18.473 deg; q 36.291 au; r 38.80 au. JD 2458503.67 TDB, heliocentric, ground only, formal errors.
- **Class:** trans-Neptunian
- **Magnitude:** r 22.4 to 22.5, g 23.5 to 23.6, z 22.15 (DECam and ZTF, no colour terms). V about 22.9.
- **Known-object checks:** 24 Dec: MPC orbit file of 15:02 UTC by elements and by place, GCT, SkyDex, Giorgi, OrbitSift, JPL on three nights, MPC isolated tracklets of 15:31 UTC, Han et al. in their frame. Not 2025 XA26, 2026 ES136 or 2026 DB72. No match. Not checked: SkyBoT, embargoed lists, MPECs.
- **Measured or reported by others:** nothing found
- **Independent review:** Yes, two AI reviews: review_s7_s6.md on lead ("stands") and one of worker D's side ("stands, with corrections"). They count different fourth nights.
- **Failures and contradictions:** The first DECam pair (27 and 28 January 2019) fails; the review finds the jump real at 3.2 sigma and no image defect. March 2015 fails its rule. November 2017 counts only under a rule loosened after a look, and fails the review's rule (halo of a bright star). ZTF: the quoted S/N 27.9 is too high, because images of one night share residuals; 6 to 8 is fair. The review's season of unused ZTF images gives 4.5 where 7 was asked.
- **Files (branch: file):** survey-d: results/followup/s7_1_3_1666_1977.md, s7_1_3_1666_1977_orbit.json

### A5. S7 1-4 slow (783.8, 1741.8), second S7 1-4 object

- **Status:** confirmed from the ground. Main doubt: only three DECam nights pass every clause; a blind control failed.
- **TESS:** S7 z 8.4 blind. S34 1-4 (1666.9, 1962.4) z 8.2 blind, at the place of worker E's ZTF orbit pushed at 13:21, before the result at 13:39. S61 1-4 (1960.0, 1876.7) z 6.8 blind (6.5 with finer steps), under the survey limit of 7.5, 1.2 px from the place written before.
- **Ground:** DECam 8 nights (2 from the NSC catalogue only); ZTF: E 217 images; F three seasons on a DECam orbit; the review 284 images that nobody had used, S/N 17.8, nothing fitted. Mt Lemmon: 22 nights at places predicted before, S/N 21.2 where 19.9 is expected, positive on all 22.
- **Nights alone:** 16. Single DECam exposures. Session F: 3 nights pass every clause (2016-03-03 from a catalogue, 2020-02-03, 2020-03-17). The review's own rule passes 2019-12-11, 2020-02-03 and 2020-03-17. The others fail a clause, mostly depth. Mt Lemmon: 8 nights of 2020 to 2023 pass alone. One program only; no second code has checked these nights. Years: 2015 to 2023.
- **Rule before the look:** Provable: DECam rule T8 (3048a5c 13:30, result 348fbf9 13:58); ZTF seasons on the DECam orbit (T6c, 4a2ae6b 13:34); worker E's third rule (20a0343 12:32, result 999bb9c 13:09); the S34 place (968883b 13:21).
- **Orbit:** a 47.611 +- 0.005 au; e 0.0660 +- 0.0001; i 30.859 deg; q 44.47 au; r 45.577 au. JD 2458503.63 TDB, heliocentric, DECam alone 2015 to 2023; formal errors.
- **Class:** trans-Neptunian
- **Magnitude:** r 22.0 to 22.3, g 22.3 to 22.8, z 21.5 to 21.9. Three measurements differ by 0.2 mag; F lowers the zero point by 0.10 and does not say why.
- **Known-object checks:** 24 Dec: MPC orbit file of 15:02 UTC by elements and place, GCT, SkyDex, Giorgi, OrbitSift, JPL, MPC isolated tracklets of 15:31 UTC, Han et al. in their frame. Not TNO-8. No match. Not checked: SkyBoT, embargoed lists, MPECs, JPL for 2016.
- **Measured or reported by others:** nothing found
- **Independent review:** Yes, three AI reviews: review_s7_s6.md on lead ("stands"), session R (ten images on six nights, "confirmed"), and one of worker E's side.
- **Failures and contradictions:** E's first two rule versions failed; the third passed. E's blind control (2021 CK46) failed. 2019-12-11: F found S/N 3.8 on another night, the review at most 0.7. 2023-01-28: F S/N 15.3, the review 7.1. Not resolved. The warning of session R about false peaks beside it is withdrawn by session R (16:42).
- **Files (branch: file):** fable-followup: results/followup/s0007_1_4_784_1742.md, s0007_1_4_336_1813_rules_F.txt; survey-e: s0007_784_1742.md; survey-n: STATUS-N.md, results/part-c/s0034_1_4_slow.json; archive-hunt: results/followup/extra_mt_lemmon.md

### A6. S6 1-4 fast (959.9, 1071.9), S6 1-4 object

- **Status:** confirmed by stacked images only. Main doubt: real, but measured by others too; the rule of its two DECam nights is not provably older than the result, and they passed on the third run.
- **TESS:** S6 z 10.0 blind. S46 1-4 (720.6, 975.5) z 11.4 blind, 1.8 px from a place pushed before loading. S33 1-3 (1412.2, 168.7) z 6.7 blind, under the survey limit, 0.1 px from the orbit.
- **Ground:** DECam 2 images (11 and 12 January 2019; S/N 47 and 44 by worker D, 24 and 19 by the review); ZTF 339 images of 2018 to 2021 (S/N 26); the review: 54 unused ZTF images of 2021-22, S/N 8.3; MPC isolated tracklet C1M76NP (V00, 19 December 2025, by others).
- **Nights alone:** 2, plus 1 by others. Two DECam nights measured here. The third is the tracklet of another survey. ZTF only as sums. Years: 2018 to 2025.
- **Rule before the look:** Provable: ZTF blind test B (f121956 12:30); ZTF seasons C, D, E (da4f2f2 13:30, results 13:52 and 14:10); S46 place (3f498d8 14:24, before loading). Typed in file only: DECam rule 3 (one commit with its first result, ab4ef58 12:56). The tracklet had been seen 9 arcsec from the orbits before rule 7 was written. The S33 list was pushed 14 minutes before the S33 place.
- **Orbit:** a 20.276 +- 0.001 au; e 0.348; i 18.956 deg; q 13.213 au; r 13.92 au. JD 2458479.087 TDB, heliocentric; formal errors, too small.
- **Class:** Centaur
- **Magnitude:** ZTF r 22.05, g 22.86, i 21.54 (no colour terms); DECam VR 21.9. V about 22.4.
- **Known-object checks:** 24 Dec: MPC orbit file of 15:02 UTC, GCT, SkyDex, Giorgi, OrbitSift, JPL on three dates, Han et al. No orbit matches. MPC isolated tracklets: C1M76NP, still unlinked at 15:31 UTC. Not checked: SkyBoT, embargoed lists, MPECs.
- **Measured or reported by others:** YES: unlinked tracklet C1M76NP of Dec 2025. Another survey has measured it.
- **Independent review:** Yes, two AI reviews. review_s7_s6.md on lead: "stands with a caveat on the rule"; read strictly "linked candidate with ground support". One of worker D's side: "stands, with corrections".
- **Failures and contradictions:** Three DECam runs: the first said "nothing there" (the mask had removed the moving source), the second passed too many shifted places (7 of 400), the third passed with the shape test. By the review's rule 12 January fails (2 of 50 shifted places). S33 1-4: no match, the object was on the next CCD. Two planned controls were not finished. The STATUS of the lead says "confirmed, with a caveat".
- **Files (branch: file):** survey-d: results/followup/s6_1_4_960_1072.md, .json; results/part-d/s0033_1_3.json

### A7. S19 1-2 fast (848.3, 803.2), peak 2 / signal 2

- **Status:** confirmed from the ground (order of the rule not provable; nights measured again by a second session). Main doubt: CFHT rule and result in one commit; measured by others too.
- **TESS:** S19 z 9.1 blind. S73 1-4 (417.7, 1790.3) z 9.0 blind, in a region written at 09:39. S59 1-1 (622, 2007): z 8.3 forced at the predicted pixel; the blind list held it at z 7.9 but the cuts threw it out.
- **Ground:** ZTF 454 images of 2018 to 2024 (S/N 34.9); session R: 116 held-out images S/N 18.4; Pan-STARRS sum S/N 5.8; CFHT 13 positions in single images of 2008-10-26, 2009-09-21 and 2009-09-22 (S/N 9 to 34). MPC isolated tracklets by others: G37 (21 Dec 2025) and V00 (17 Jan 2026), 7 positions within 1 arcsec.
- **Nights alone:** 3, plus 2 by others. Three CFHT nights with single images (session R). On 2008-10-26 a brighter star is 1.6 to 2.9 arcsec away. FINDINGS.md reports that a second session measured the 2009 images too: six of seven places agree within 0.2 arcsec, brightness differs by 0.4 mag. Years: 2008 to 2026.
- **Rule before the look:** Provable: S73 region (5879797 09:39); S59 place (8464a29 13:05); ZTF windows (c109e5f 13:06): two of three pass; session R's held-out ZTF test (ebab015 14:30, result 0488a22 16:03): pass. Typed in file only: the CFHT rule (one commit with its result, e59849e 16:36).
- **Orbit:** a 27.56 (heliocentric); 27.676 (barycentric) au; e 0.357; 0.3588; i 31.51; 31.473 deg; q 17.73; 17.746 au; r 20.575 au. heliocentric at JD 2458828.5; the barycentric set is session R's fit with the CFHT and MPC positions.
- **Class:** Centaur
- **Magnitude:** ZTF r 22.09, g 22.86 (no colour terms). V about 22.4. Tracklets G 21.4 to 21.7.
- **Known-object checks:** 24 Dec: MPC orbits, reported lists, OrbitSift, JPL on four dates, Han et al. No orbit matches. Embargoed lists and MPECs not checked.
- **Measured or reported by others:** YES: unlinked tracklets LA10352 (G37) and C1M26YP (V00). Others have measured it.
- **Independent review:** Yes, three AI sessions. Session R measured 13 CFHT places; a second code agrees within 0.004 arcsec and calls nine of them, on all three nights, safe; another session finds six of seven places of 2009 within 0.2 arcsec. No astronomer.
- **Failures and contradictions:** ZTF December 2019 fails (p 0.012). The chance of the S19 to S73 link alone was about 0.1, not small. S86 1-3 says nothing: the object is not on that CCD. The lead's STATUS calls it a linked candidate, session R confirmed; here confirmed, because two other codes found the CFHT sources again.
- **Files (branch: file):** methods: METHODS.md, results/followup/peak2_years.json, peak2_itf.json; lead: results/part-epoch2/README.md; fable-review: review/peak2/, review/peak2/cfht/

### A8. S2 1-3 fast (1545.5, 1356.0), Sector 2 source

- **Status:** linked candidate. Main doubt: no single night passes; TESS and ZTF place it about 11 arcsec apart and TESS sees about a magnitude more light.
- **TESS:** S2 z 28.7 blind. S43 2-1: S/N 7.9, targeted, AFTER the test was changed; session R: no decision. S44 1-4: S/N 12.5, targeted at the predicted place, rule first; session R finds it too (8.8 at 0.5 px), with a statistic chosen after its first look.
- **Ground:** ZTF sums only: September 2018 S/N 7.7 to 8.5; Aug to Dec 2021 S/N 6.7; Jul to Dec 2020 S/N 8.2.
- **Nights alone:** 0. No night shows it alone. Sums of many nights only. Years: 2018, 2020, 2021.
- **Rule before the look:** Provable: S44 test (rule 5 in 08549e9 13:10, result 13:19): pass; ZTF 2020 (rule 11 in c3b5a1b 14:05, result 14:25): pass, after six blank images were dropped. Typed in file only: S43 (changed rule and result in one commit, e3ed800 13:01) and ZTF 2021 (rule 8 and result in 5d4f3c3 13:41).
- **Orbit:** a 8.796 +- 0.002 au; e 0.1770 +- 0.0001; i 12.445 deg; q 7.239 au; r 7.30 (Sept 2018) au. JD 2458367.776 TDB, heliocentric; formal errors; state in s2peak_orbit.json.
- **Class:** Centaur
- **Magnitude:** TESS V 21.3 (V - T = 0.65), or as bright as V 20.7 by session R's comparison with a known object. ZTF r 22.2 to 22.5 for the point-like part, 20.5 in 20 arcsec. TESS sees about five times more light than ZTF.
- **Known-object checks:** 24 Dec, with the final orbit: JPL position service 2018 and 2021, MPC orbit file, JPL comets, reported lists, MPC isolated tracklets, OrbitSift, Giorgi. No match. Not checked: SkyBoT, embargoed lists, MPECs.
- **Measured or reported by others:** nothing found
- **Independent review:** Session R (AI): linked candidate. GPT-6.3 Astra: linked candidate. Safeguards session: linked candidate, "confirmed" is not supported; no camera copy found in S2 and S44.
- **Failures and contradictions:** ZTF outside September 2018 fails; ZTF Nov 2018 to 2019 fails three times (last 4.4 against 4.5). CFHT 11 August 2019 fails every rule; a faint source of r 22 to 23 lies 1.3 arcsec from the later place beside a star, found after looking. "Stretched" is not shown in 2021. VST June 2013: no decision. The ZTF 2020 pass came after six blank images were dropped.
- **Files (branch: file):** lead: results/followup/s2peak_rules.txt; survey-b: results/part-b/s0002_1_3_peak_x1545.md; fable-review: review/s2/, REVIEW-FABLE.md; lead: results/followup/s2peak.md, s2peak_orbit.json; safeguards: SAFEGUARDS.md

### A9. S11 1-4 fast (973.4, 1831.6), Sector 11 object

- **Status:** linked candidate (two TESS epochs; a third, in 2026, is disputed). Main doubt: 2026 sighting disputed (5.1 or 4.3); one ground night; no ground image as bright as TESS.
- **TESS:** S11 z 27.0 blind. S37 1-2 (375.5, 1525.5) z 23.4 blind, in a box written first (same code in both runs). S100 with S101 (2026), only a candidate: the lead's sum gives S/N 5.1, 0 of 400 shifted sets as high; the review (fable-s11), own code on the same pixels, gives 4.3, reached by 3% of shifted copies, and calls it not found. The checks session finds the two results compatible: neither "seen" nor "not there" is earned.
- **Ground:** DECam 23 May 2018: a faint source moving with the orbit, about 0.11 of the TESS light; found by the lead and by the review. 15 February 2019: one faint source that fits the review's orbit line; the lead finds the place empty on its own orbit.
- **Nights alone:** 1. 23 May 2018. The lead's rule 13a (three i frames, pushed first) passes at p 0.0005; rule 8 as a whole no longer passes (8% of shifted trials do as well); the review's own test does not pass (0.08). Years: 2018 to 2026.
- **Rule before the look:** Provable: S37 box (7fa28ca 13:03, 5d4f3c3 13:41): pass; rule 13a on 23 May 2018 (15:07): pass; S100 and S101 sum (73cdffc 15:58, 7e66f0c 16:20, result 5f55a9e 16:45): pass in the lead's code only; rule 14, thirteen other archive nights (c001f17 16:46, result 2314d68 16:49): NOT passed. Typed only: rules 5, 6 and 8.
- **Orbit:** a not measured au; e 1.000 +- 0.002 (lead, four TESS sectors); 1.005 +- 0.006 (review, two sectors); 1.004 +- 0.010 (Astra); i 151.40 deg; q 16.73 (lead); 16.69 +- 0.03 (review) au; r 17.51 (2019) au. heliocentric at JD 2458610.24 TDB; seen from the center of mass 1/a is 0.0000 +- 0.0001 per au, so bound or not is open.
- **Class:** retrograde and near-parabolic, q 16.7 au. Bound or unbound is not decided.
- **Magnitude:** TESS V about 20.8 (S11), 21.6 (S37, V - T = 0.65), 23.1 (2026, lead). Ground: about 0.11 to 0.16 of the TESS light as a point.
- **Known-object checks:** 24 Dec: MPC orbits, 4,099 JPL comets, JPL query for i 145 to 157 and q 14 to 20 au, reported lists, OrbitSift, tracklets, session K. No match.
- **Measured or reported by others:** nothing found
- **Independent review:** Yes, fable-s11 (AI): "not broken, also not confirmed"; both TESS signals are real, no ghost found, chance pairing a few in a million. GPT-6.3 Astra (AI): strong link, brightness prediction failed, one convincing ground night.
- **Failures and contradictions:** All point-source tests of 2019 fail (lead and worker E). 24 August 2016: 7.6 expected, 0.2 found on the common orbit. About 40 tests on ground images were made. Solid body of the TESS brightness: ruled out. That most of the light is spread out is an idea, not shown. S37: the opening four days are faint, not explained. Sessions disagree about 15 February 2019 and about 2026.
- **Files (branch: file):** lead: results/followup/s11peak.md, s11peak_rules.txt, s11_third_sector.md, s11_all_epochs_orbit.json; fable-s11: REVIEW-S11-FABLE.md, review-s11/; survey-e: results/followup/s0011_973_1832.md; linker: STATUS-P.md

### A10. S17 1-4 fast (1315.5, 548.4), S17 1-4 source

- **Status:** linked candidate (one sector and ZTF sums of one season). Main doubt: no second sector, no single night; fainter than expected away from opposition.
- **TESS:** S17 z 8.7 blind. No second sector tried.
- **Ground:** ZTF 290 images of September to November 2019 (S/N 22.7).
- **Nights alone:** 0. No single image and no single night is reported. Time-window sums only. Years: 2019.
- **Rule before the look:** Provable: ZTF rule (3b7ae4a 12:33, result 2b05b77 12:52): days 13 to 25 and 25 to 45 predicted, pass; the chance of each is at most 1 in 301, not zero. 2020 season (6d67fa7 13:53): no decision. A combined test of the two windows is not on file.
- **Orbit:** a 42.86 +- 0.13 au; e 0.8821 +- 0.0004; i 7.472 deg; q 5.055 au; r 5.123 au. MJD 58776.670 TDB, heliocentric; formal errors.
- **Class:** q is just below 5.2 au and a is 42.9 au: not a Centaur here. By the rule "otherwise" it falls under trans-Neptunian, but its orbit is comet-like and it was 5.1 au from the Sun.
- **Magnitude:** ZTF r 22.0 near opposition (no colour terms), fading to 22.4 at day -32. TESS V 22.2.
- **Known-object checks:** 24 Dec: MPC orbits, JPL comets and asteroids by place and elements, MPC Distant.txt, SkyDex and GCT, MPC isolated tracklets. No match. Not checked: Giorgi table, embargoed lists, MPECs.
- **Measured or reported by others:** nothing found
- **Independent review:** No blind review. Session G refitted the orbit with its own code but used worker B's image loader.
- **Failures and contradictions:** Days -68 to -46: 1.7 where 3.7 to 8.8 is expected. 2020 season: nothing (too shallow to count). Fades faster than distance explains. Shape and coma not studied.
- **Files (branch: file):** survey-b: results/followup/s0017_1_4_1315_548.md; fable-followup-2: s0017_1_4_1315_548_G.md

### A11. S18 1-3 slow (867.1, 1973.5), S18 1-3 source

- **Status:** confirmed from the ground. Main doubt: Mt Lemmon nights rest on one program; DECam rule was borrowed.
- **TESS:** S18 z 9.6 blind. S58 1-4 (195.6, 1620.7) z 15.1 and S85 1-4 (1471.1, 1564.6) z 8.0, both blind and within 0.7 px of places from the ground orbit (refloor; the S58 place was pushed before loading).
- **Ground:** ZTF, three seasons 2019 to 2022, S/N 34.0; four forward tests pass (9.8, 16.5, 17.8, 13.6; controls 4.4 at most). DECam 2018-10-02, 11-03 and 11-04, S/N 12 to 17, within 0.5 arcsec of the place, not in the fit. An unused ZTF season in the review: S/N 15.9. Mt Lemmon: 32 nights at places predicted before, S/N 27.0 where 23.9 is expected, positive on all 32.
- **Nights alone:** 16. DECam single exposures. A fourth, 2014-08-13, lies 4 arcsec off: probable only. Mt Lemmon: 13 nights of 2020 to 2024 pass alone by a rule pushed first. One program only; no second code has checked these nights. Years: 2014 to 2024.
- **Rule before the look:** Provable: ZTF rule (4128157 13:00; results 13:59 to 14:23). The DECam rule was written at 13:12 for two other peaks and used here without a new entry. The rule names days 111 to 470 and 471 to 840; the images lie in days 200 to 470 and 560 to 840. S58 place: provable (0c2afbf 17:24). Mt Lemmon: provable (2e46954 17:57 and later places, results 6ae1484 18:26).
- **Orbit:** a 54.321 +- 0.002 au; e 0.3548; i 16.885 deg; q 35.045 au; r 35.44 au. JD 2458802.654 TDB, heliocentric, ZTF; formal errors, too small.
- **Class:** trans-Neptunian
- **Magnitude:** ZTF r 22.20, g 22.93, i 21.65 (no colour terms). V about 22.5.
- **Known-object checks:** 24 Dec: MPC orbit file by elements and place, 3,152 reported orbits, OrbitSift, Giorgi, JPL in 2025 and 2026, MPC isolated tracklets, Han et al. GCT0287 and GCT0301 excluded. No match. Not checked: SkyBoT, embargoed lists, MPECs.
- **Measured or reported by others:** nothing found
- **Independent review:** Yes, AI: a reviewer of worker E's side ("stands"); GPT-6.3 Astra: ZTF holds, two nights under a rule of their own are not proven.
- **Failures and contradictions:** The stages add up to 476 images, the text says 486; not explained. Control 2014 WB509 passes (three stages); the second control was not run. The ZTF orbit lies 0.2 to 0.4 arcsec west of the DECam places. Worker E writes "confirmed from the ground". By the letter one of 686 shifted sets is as high for the Mt Lemmon sum; it lies on a bright source. The ZTF orbit is about 3.5 arcsec off by January 2026.
- **Files (branch: file):** survey-e: results/followup/s0018_867_1974.md, s0018_1_3_rules.txt, review_e.md; main: assistant/reviews-by-gpt/cloud-review-of-newest-results.md; refloor: REFLOOR.md; archive-hunt: results/followup/extra_mt_lemmon.md

### A12. S1 1-3 fast (676.8, 1697.3), S1 1-3 source

- **Status:** linked candidate (one sector and one night by others). Main doubt: rests on one night by another survey; nothing measured here.
- **TESS:** S1 z 9.1 blind, 17.0 px/day. No second sector run (S30 2-4 holds 81%).
- **Ground:** MPC isolated tracklet P10IKok (Pan-STARRS F51, 7 Aug 2018, four positions).
- **Nights alone:** 1 (by others). No image was measured here. Years: 2018.
- **Rule before the look:** Not a prediction: tool D had named the tracklet before the test. Chance below 1 in 1000 by shifted tracks.
- **Orbit:** a 14.7 (13.8 to 16.7) au; e 0.52 (0.48 to 0.60); i 29.0 (27.8 to 30.0) deg; q 7.0 (6.7 to 7.2) au; r 7.15 +- 0.14 au. August 2018, heliocentric; 68% ranges.
- **Class:** Centaur (if the link holds)
- **Magnitude:** Tracklet w 22.0. TESS V 22.4, corrected to 22.0.
- **Known-object checks:** 24 Dec: tool D, elements, OrbitSift, Giorgi. No match, but 17 objects are not decided, because the orbit is rough (session Q); 14 of them are far beyond it.
- **Measured or reported by others:** YES: the tracklet is Pan-STARRS' own, unlinked.
- **Independent review:** No.
- **Failures and contradictions:** Three DECam images of 12 July 2018 could not be reached. A second tracklet (P10BVsf, 2017) fits TESS alone, but no orbit takes all three: a chance neighbour (session Q).
- **Files (branch: file):** survey-e: results/followup/s0001_677_1697.md, s0001_rules_e.txt

### A13. S20 1-1 slow (1120.4, 1823.7), S20 1-1 / S47 1-1 link

- **Status:** confirmed from the ground. Main doubt: only four of nine nights passed the wide blind rule; first planned ZTF test failed.
- **TESS:** S20 z 7.3 blind, below the survey limit of 7.5. S47 1-1 slow (1704.9, 1823.1) z 8.3 blind. Joint orbit chi2 0.6 for 3. Found among 120 pairs after both lists existed; pairs this good are expected many times over the whole survey (linker). The ground carries the case.
- **Ground:** ZTF: three of four windows pass (S/N 12.3, 10.3, 18.5; 0 of 2,000 shifted searches as good). Single images: Mosaic3 z, 90Prime r, CFHT r; 12 exposures, S/N 7 to 40. Mt Lemmon: 30 nights at places predicted before, S/N 16.1 where 17.9 is expected, positive on all 30.
- **Nights alone:** 12. 24 Nov 2015, 26 Jan, 4 and 13 Feb 2016, 3 and 14 Feb, 20 Mar, 23 and 24 Nov 2017. Four nights passed the wide, blind rule (Astra: six images on four nights pass a blind rule of its own); the others pass at places worked out from these. 26 January 2016 is the weakest. Mt Lemmon: 3 nights of 2020 to 2024 pass alone. One program only; no second code has checked these nights. Years: 2015 to 2024.
- **Rule before the look:** Provable: ZTF rule (72bddd4 15:34; two more windows 8f37022 15:46, before any S/N); single nights (c3f33bf 16:02, result 3a4a20f 16:22; 5b24425 16:26, result 7728295 16:28); CFHT (7728295 16:28, result b8e4602 16:34).
- **Orbit:** a 68.790 +- 0.005 with ZTF; 68.755 +- 0.039 from the ground positions alone; 69.4 barycentric au; e 0.53521 +- 0.00004; i 19.1078 deg; q 31.973 +- 0.001 au; r 37.576 au. JD 2458855.5, heliocentric; formal errors.
- **Class:** trans-Neptunian
- **Magnitude:** r 22.3 to 22.6, z 21.9 to 22.1; ZTF g - r about 0.8 (no colour terms).
- **Known-object checks:** 24 Dec, with the final orbit: MPC orbits over 5.5 au, Giorgi, OrbitSift, all MPC isolated tracklets, Han et al. No match. Not HSC0857: 85 to 87 deg apart at the dates of its own positions. Not checked: embargoed lists, SkyDex pages of today, MPECs.
- **Measured or reported by others:** nothing found
- **Independent review:** Yes, two: a second AI session with its own code ("holds with limits"), and GPT-6.3 Astra, blind, all 12 places within 0.11 arcsec ("stands with corrections"). No astronomer.
- **Failures and contradictions:** ZTF season 2 (2021-22), part of the rule as first planned, fails: 13 images, S/N 3.9; two known objects fail it too. Window 3a was run once with half its images missing. The CFHT star tie was changed after a look; the verdicts do not depend on it. The quoted errors of the orbit are too small; those of the ground positions alone are eight times larger.
- **Files (branch: file):** identity-2: IDENTITY-2.md, identity2/RULES-A13.md, RULES-A13-SINGLE.md, identity2/results/A13_orbit_final.json; linker: STATUS-P.md; archive-hunt: results/followup/extra_mt_lemmon.md

### A14. S20 1-2 fast (737.8, 731.7), N1, link A of worker J; second peak was C3

- **Status:** confirmed from the ground. Main doubt: BASS nights not re-measured by the reviewer; two of eleven tests failed.
- **TESS:** S20 z 13.1 blind. S47 1-1 fast (1366.5, 617.3) z 12.0 blind. Joint orbit chi2 0.6 for 3. No third sector holds it. No camera copy found (safeguards).
- **Ground:** Single nights: CFHT r and z 13 and 14 December 2009 (S/N 44 and 51 in r); BASS r 12, 13 and 14 December 2018 (S/N 16.6, 11.8, 16.6). ZTF: nine windows of 2018 to 2024, eight pass (S/N 8.7 to 21.7), one fails (9 images). CFHT u of December 2020: 6.0 and 3.9, not passed. Mt Lemmon: 42 nights at places predicted before, S/N 22.9 where 24.1 is expected, positive on 41.
- **Nights alone:** 13. 2009-12-13, 2009-12-14, 2018-12-12, 2018-12-13, 2018-12-14. Mt Lemmon: 8 nights of 2021 to 2026 pass alone. One program only; no second code has checked these nights. Years: 2009 to 2026.
- **Rule before the look:** Provable for every test, by 8 seconds to minutes (53381e5 16:23, 1480b6e 16:36, 198f292 16:40, 2601158 16:48, 88d7b79 16:57, 8e784b5 17:04); the reviewer checked the order.
- **Orbit:** a 26.828 +- 0.001 (formal; TESS and CFHT without ZTF give 27.12 +- 0.15) au; e 0.4456; i 24.885 deg; q 14.874 au; r 14.875 au. JD 2458855.0 TDB, heliocentric; formal errors.
- **Class:** Centaur
- **Magnitude:** r 21.7 (BASS 2018), 22.6 (CFHT 2009, at 18.1 au); V about 22.1.
- **Known-object checks:** 24 Dec, by the lead's helper and the reviewer: MPC orbits, reported lists, MPC isolated tracklets, JPL (Horizons for December 2009). Earlier-discovery search: nothing. Not checked: SkyBoT, embargoed lists, newest MPECs.
- **Measured or reported by others:** nothing found
- **Independent review:** Yes, a second AI session (n1_review.md, "I could not break it"): own CFHT measurement, own orbit fit, one ZTF season. BASS nights and seven ZTF seasons not repeated. No astronomer.
- **Failures and contradictions:** Z2 (2022) fails: 9 images only. C1 (CFHT u 2020) fails: 4 of 50 shifted places pass (2 allowed). The Z5 set was larger than its rule says. First ZTF sum falls to 7.7 without its best night; five later sums hold.
- **Files (branch: file):** lead: results/followup/n1.md, n1_review.md, n1_rules.txt, n1_orbit.json; safeguards: SAFEGUARDS.md; archive-hunt: results/followup/extra_mt_lemmon.md

### A15. S20 1-2 slow (682.8, 333.8), N4, link B of worker J

- **Status:** linked candidate (three sectors). Main doubt: TESS only; no ground image looked at.
- **TESS:** S20 z 9.7 blind. S60 1-1 slow (1180.6, 1404.0) z 8.9 blind. S47 1-2 slow (988.6, 845.9) z 10.4 blind, within 2 px of a place pushed first by two sessions. No camera copy found in the sectors tested (safeguards).
- **Ground:** none
- **Nights alone:** 0. - Years: 2020, 2022, 2023.
- **Rule before the look:** Provable: the S47 place (linker 16:11; worker J 16:17; result about 16:30).
- **Orbit:** a 62 (57 to 73) au; e 0.56; i 38.5 deg; q 27.7 au; r 28.8 au. heliocentric, January 2020, two TESS lines.
- **Class:** trans-Neptunian
- **Magnitude:** TESS V 22.3 to 22.5.
- **Known-object checks:** 24 Dec: session K (S20 and S60 peaks), 3,117 reported orbits, JPL elements (2026 HJ30 has another node). No match. Not checked: MPC tracklets, OrbitSift by place, MPECs.
- **Measured or reported by others:** nothing found
- **Independent review:** No.
- **Failures and contradictions:** A pair as good as the first two peaks is expected about 2 to 8 times by chance in the whole survey (linker); the third sector at the written place is what counts.
- **Files (branch: file):** linker: STATUS-P.md, LINKS.md; survey-j: STATUS-J.md; lead: results/part-epoch2/s0060_1_1_slow.json

### A16. S9 1-3 fast (1667.5, 1818.4), N3; was C11 and C22

- **Status:** confirmed from the ground (changed 19:25 UTC). GPT-6.3 Astra: ten DECam images on eight nights, 2017 to 2023, rule first (`main: assistant/reviews-by-gpt/cloud-a16-ground.md`). The lead repeated the two deciding nights, 14 February 2019 and 16 April 2023, with own code and a rule pushed first: S/N 13.1 and 17.5, one orbit with three TESS peaks, chi2 0.55 for 10 (`results/followup/a16_check.md`). The lines below are older.
- **TESS:** S9 z 8.5 blind (8.4 in the survey run). S36 1-2 fast (886.7, 734.9) z 9.5 blind, in a box written first. S64 2-4 fast (1791.1, 829.4) z 13.9 blind, in a box written first. One orbit for three sectors: chi2 0.95 for 7.
- **Ground:** ZTF sum by GPT-6.3 Astra: S/N 7.9, none of 999 shifted searches as good, but its best path differs from the one in S64 and planted objects were not found: weak.
- **Nights alone:** 0. - Years: 2019, 2021, 2023.
- **Rule before the look:** Provable: the S36 box (7fa28ca 13:03) and the S64 box (24e6f95 16:32, result 1d11464 17:09). The written speed for S64 was wrong by 1 px/day, a fault of the prediction tool.
- **Orbit:** a 20.69 au; e 0.350; i 45.9 deg; q 13.45 au; r 15.8 au. heliocentric, March 2019, three TESS lines.
- **Class:** Centaur, if real
- **Magnitude:** TESS V 22.6 to 22.8.
- **Known-object checks:** 24 Dec: session K, 3,117 reported orbits, MPC orbits by plane. No match. JPL did not answer at one place.
- **Measured or reported by others:** nothing found
- **Independent review:** Partly: GPT-6.3 Astra finds S64 again with other code (S/N 10.6, 0 of 999 shifted searches as good). No astronomer.
- **Failures and contradictions:** The first two peaks alone are of a strength that chance gives a few times; the third sector is what counts.
- **Files (branch: file):** linker: STATUS-P.md; main: assistant/reviews-by-gpt/cloud-pair-a16.md; survey-m; survey-b

### A17. S6 1-2 fast (203.4, 1338.8), N2; second peak was C20

- **Status:** linked candidate (two sectors). Main doubt: two weak TESS peaks at 15 px/day; ground support was found with hindsight.
- **TESS:** S6 z 8.5 blind. S34 1-3 fast (286.4, 1828.9) z 8.1 blind. Joint orbit T 7.3 (limit 16.8). S45 4-2: forced sum S/N 5.1 along the orbit, rule pushed first, 0 of 400 shifted sums as high. S46 3-2 slow: no match.
- **Ground:** GPT-6.3 Astra: three DECam images of November 2013 (S/N 7.7 to 9.0), from an unlinked MPC sighting, S027039, and a sum of 2014 images (S/N 10.1, 0 of 1,000 shifted searches as good).
- **Nights alone:** 1 (with hindsight). November 2013, chosen from the unlinked sighting. Years: 2013 to 2021.
- **Rule before the look:** No box is named for this pair in the records read.
- **Orbit:** a 12.2 au; e 0.37; i 19.8 deg; q 7.7 au; r 8.0 au. heliocentric, December 2018, two TESS lines.
- **Class:** Centaur, if real
- **Magnitude:** TESS V 22.2 to 22.6; the two differ by 0.55 mag.
- **Known-object checks:** 24 Dec: session K, 3,117 reported orbits, JPL place. No match.
- **Measured or reported by others:** YES, if the link holds: an unlinked MPC sighting of November 2013, S027039
- **Independent review:** Partly: GPT-6.3 Astra ("strong lead").
- **Failures and contradictions:** Crowded field with three reversed slow peaks over 7.5. Reversed counts are no fair measure at this speed. Without the 2013 sighting the orbit misses its place by 1.6 arcsec. It needs a night predicted in advance.
- **Files (branch: file):** linker: STATUS-P.md; survey-e; survey-c; main: assistant/reviews-by-gpt/cloud-fourteen-pairs.md

### A18. S28 1-1 slow (526.5, 1089.4), pair E of worker M

- **Status:** linked candidate (three sectors). Main doubt: eleven DECam images that should show a star-like object show none.
- **TESS:** S28 z 18.1 blind. S68 1-2 slow (629.8, 922.7) z 20.2 blind. S96 1-1 slow (651.1, 732.9) z 11.1 blind, in a box pushed before loading. One orbit for three sectors: chi2 7.5 for 7. No camera copy found in S28 and S68 (safeguards).
- **Ground:** DECam 19 November 2021 (z limit 22.7): no star-like source at the place; five other nights show none either, some too shallow. This counts against it as a star-like object. In all, eleven images of eight nights, 2017 to 2021, none passes; a star-like object of V 21.6 would be missed with a chance of 2 to 4%.
- **Nights alone:** 0. - Years: 2020, 2023, 2025.
- **Rule before the look:** Provable: the S96 place (aa3a994 16:47, loaded 17:07, result 20cc961 17:35); the DECam rules (9ca07c0 17:02): NOT passed.
- **Orbit:** a not measured; about 800 or more (barycentric, 95%) au; e 0.987 +- 0.008 (barycentric); i 27.07 deg; q 22.83 +- 0.04 (barycentric) au; r 24.17 au. August 2020, three TESS lines; frame as marked.
- **Class:** trans-Neptunian by a, near-parabolic; moving outward
- **Magnitude:** TESS V 21.5 and 21.6.
- **Known-object checks:** 24 Dec: MPC orbit file, 3,117 reported orbits, JPL comets, JPL by place in three sectors, Han et al. No match. Not 2014 RK86.
- **Measured or reported by others:** nothing found
- **Independent review:** No.
- **Failures and contradictions:** A spread-out source or an error of the TESS sky map is still being tested. A tilt of the orbit to the edge of being bound is typical of chance links, but both first peaks are strong.
- **Files (branch: file):** survey-m: STATUS-M.md, results/followup/m_pairE_rules.txt; safeguards: SAFEGUARDS.md

### A19. S9 1-1 fast (313.4, 692.8), pair of workers N and E

- **Status:** confirmed from the ground. Main doubt: the third night was not wholly blind; all nights lie within one year.
- **TESS:** S9 z 9.9 blind. S35 2-3 fast (1375.1, 540.1) z 11.3 and S62 2-4 fast (371.2, 1676.5) z 16.6, both blind and at places pushed before loading. One orbit for three sectors: chi2 1.0 for 7. Fourth sector: S89 2-1 z 14.7, 0.5 px from a place written before loading (`survey-n`, 18:57).
- **Ground:** DECam r 28 January 2019 (S/N 15.8), r 29 January, two images (13.3, 12.9), i 16 February 2019 (12.6). ZTF has too few images.
- **Nights alone:** 5. The reviewer added 26 January 2019 (z, S/N 10) and 12 March 2018 (r 20.8, g 11.7), 0.1 and 0.3 arcsec from places pushed before the look (no pass rule written). Session's own: 28 and 29 January 2019 found inside the TESS region; 16 February predicted from them to 2.5 arcsec and found 1.6 arcsec off (the void first pass had already listed this source, so this night is not blind); 1 of 50 shifted places passes. Years: 2019 to 2023.
- **Rule before the look:** Provable: S35 box (935d972 16:17), S62 place (2a6c38d 16:51, loading 17:10); DECam rule (c4bec20 17:20), place of 16 February (3f5bf2a 17:53, result a3a457a 17:54). The mask was corrected after a first empty pass (a control had failed).
- **Orbit:** a 257 (220 to 307) au; e 0.922 (0.909 to 0.934); i 108.23 deg; q 20.07 (20.00 to 20.14) au; r 25.1 au. heliocentric, March 2019, three TESS lines; a is about 244 against the center of mass.
- **Class:** trans-Neptunian by a; backward (retrograde) orbit, perihelion 20.1 au
- **Magnitude:** DECam r 22.1 to 22.4, i 21.9 (rough); TESS V 22.1 to 22.6 (peak files).
- **Known-object checks:** 24 Dec: MPC orbits, 3,152 reported orbits, JPL comets, JPL by place, MPC isolated tracklets, 13,392 distant objects by place on seven dates. No match. Not checked: SkyBoT, embargoed lists, MPECs.
- **Measured or reported by others:** nothing found
- **Independent review:** Yes, an AI session (`results/followup/a19_review.md`, "I could not break it"): own cutouts and star tie, S/N 11.9 to 17.7, own orbit; ground plus S9 and S35 predict the S62 peak within a pixel; TESS alone predicts the ground places. Ground alone (7 places, no TESS) gives a 259 +- 16, e 0.922 +- 0.005 and passes the S9, S35 and S62 peaks within 0.2 to 1.2 px. The place of 16 February was pushed 19 seconds before its result, and the void first pass had already listed that source. No astronomer.
- **Failures and contradictions:** The first DECam pass found nothing because a mask hid bright moving sources; a weak trace at the February place had been printed then, so that night is not wholly blind. The control object lies 4 arcsec off its JPL place on all nights. Worker N's orbit from TESS alone, pushed before N knew of E's places, passes 6 to 7 arcsec from them: a third of a pixel, 2.3 times its error in Dec.
- **Files (branch: file):** survey-e: results/followup/s0009_313_693.md, s0009_1_1_rules.txt; survey-n: STATUS-N.md

### A20. S1 1-2 fast (89.7, 635.1), bright pair, workers M and B

- **Status:** linked candidate (two sectors). Main doubt: no point source in DECam where one should be; rules passed only after seeing.
- **TESS:** S1 z 33.1 blind. S29 1-1 fast (874.7, -0.7) z 30.2 blind, on the edge of the CCD. Joint orbit chi2 0.4 for 3. 1 of 250 random places links. S97 1-2 (2025): not there at the expected brightness; S/N 5.5 at about a quarter of it, no decision. No camera copy found (safeguards). S29 camera 2 CCD 4 shows the same source at z 32.8 (session R), so it is real on the sky.
- **Ground:** DECam: no point source as bright as in TESS in 2017 and 2019. A faint core with light spread to one side moves along the orbit on ten images of seven nights, 8 September to 17 October 2017. A second helper with its own code picked the true path out of 25, so the faint source is real; its link with the TESS peaks is not shown.
- **Nights alone:** 0. The seven nights of 2017 were seen before a rule existed; the rule written afterwards was not passed. Years: 2017 to 2020.
- **Rule before the look:** Not passed or not testable: worker B's box for S1, the SkyMapper rule, the DECam rules of 17:11 and test G1. Passed after a look: the chance test and the fixed-source test (G2, G3).
- **Orbit:** a 25.020 +- 0.009 au; e 0.5193; i 27.817 deg; q 12.027 au; r 12.213 au. JD 2458337, barycentric as named in m_s1bright.md; TESS and nine ground places.
- **Class:** Centaur by a and q; perhaps an active body
- **Magnitude:** TESS V 20.1 and 20.5; DECam core r 22.7 to 23.0, inside 5 arcsec r about 21.2 to 21.5.
- **Known-object checks:** 24 Dec: MPC orbit file, JPL elements, comets and place, session K at both places. No match. An object this bright may well be in a list not read here.
- **Measured or reported by others:** nothing found
- **Independent review:** Session R (AI) looked at it: no decision, one 2019 image leans against the one-body orbit.
- **Failures and contradictions:** The S1 image is stretched, with dark lobes from the star subtraction. Session R asks for a picture and the known-object tool.
- **Files (branch: file):** survey-m: results/followup/m_s1bright.md; survey-b: s0029_1_1_875_edge.md; fable-review: REVIEW-FABLE.md; safeguards

### A21. S6 1-2 slow (548.0, 1259.1), q1 of worker E

- **Status:** confirmed by stacked images only (second try). Main doubt: sums only, at the second try; one TESS sector; not reviewed.
- **TESS:** S6 z 11.6 blind. No second sector.
- **Ground:** ZTF 2018 to 2021, 273 images, S/N 26.4 after the fit; three forward tests S/N 9.1, 13.1, 18.1 (controls 5.3 at most). Each sum stays over 8 without its best night (safeguards).
- **Nights alone:** 0. Sums only. Years: 2018 to 2021.
- **Rule before the look:** Provable: rule 4ea6360 15:36; the first run FAILED (4dcac6d 15:53) and the first stage was changed before the later images; deciding tests 8d64bf4 to 6e6a597 (16:27 to 16:47): both pass.
- **Orbit:** a 40.855 +- 0.005 au; e 0.1107 +- 0.0005; i 32.663 deg; q 36.33 +- 0.02 au; r 40.99 au. JD 2458478.922 TDB, heliocentric, ZTF; formal errors, too small.
- **Class:** trans-Neptunian
- **Magnitude:** ZTF r 21.95, g 22.70; V about 22.3.
- **Known-object checks:** 24 Dec, with the final orbit: 1.6 million MPC orbits, 3,152 reported orbits, JPL by place on five dates, MPC isolated tracklets within 1,000 days, Han et al. 2006 QC181, GCT0219 and GCT0156 excluded. No match. Not checked: embargoed lists, MPECs.
- **Measured or reported by others:** nothing found
- **Independent review:** No.
- **Failures and contradictions:** The first run failed with S/N 4.0. Worker E writes "confirmed from the ground"; no single night has been seen. Control 2010 XT58 is found by the dense search; no forward test was made for it. Mt Lemmon: undecided, one usable night.
- **Files (branch: file):** survey-e: results/followup/s0006_548_1259.md, s0006_1_2_rules.txt; safeguards: SAFEGUARDS.md

### A22. S3 1-2 fast (1000.6, 1441.9)

Moved to B32: very probably GCT0085, reported by G. Cerati. Not counted here. The measurements are in the CSV.

### A23. S2 1-1 slow (582.6, 791.5), S2 1-1 / S29 1-1 link

- **Status:** linked candidate (two sectors). Main doubt: two different real objects may link by chance; TESS only.
- **TESS:** S2 z 7.9 blind. S29 1-1 slow (962.8, 653.5) z 6.7 blind, in a box pushed before loading. Joint orbit chi2 0.04 for 3; 0.026 chance links expected.
- **Ground:** none (DECam being tried)
- **Nights alone:** 0. - Years: 2018, 2020.
- **Rule before the look:** Provable: the S29 box (15:22 UTC, result 15:42).
- **Orbit:** a 55 au; e 0.44; i 26.9 deg; q - au; r 31.29 +- 0.20 au. heliocentric, August 2018, two TESS lines.
- **Class:** trans-Neptunian, if real
- **Magnitude:** TESS V 22.8.
- **Known-object checks:** Tool D without the list of recent reports; session K asked. No match so far.
- **Measured or reported by others:** nothing found
- **Independent review:** No.
- **Failures and contradictions:** The S29 peak is under the survey limit. The safeguards session expects 0.6 pairs of two different real objects this good, so the two peaks do not show that there is one object.
- **Files (branch: file):** survey-b: results/followup/s0002_1_1_candidate5.md

### A24. S1 1-1 fast (1338.5, 470.8), pair A of worker M; N5 of the linker

- **Status:** confirmed from the ground. Main doubt: none found by the review; the ground-only orbit passes all three blind TESS peaks within about 0.4 px.
- **TESS:** S1 z 9.0 blind. S28 1-2 fast (126.7, 1046.1) z 8.1 blind, in a box pushed first. S69 1-4 fast (1066.2, 1675.2) z 8.8 blind, in a box pushed first (be82210 16:23, loaded 16:43). One orbit: chi2 4.3 for 7.
- **Ground:** DECam single images, S/N 7.7 to 18.6 (reviewer 5.9 to 17.4), each within 0.7 arcsec of its place.
- **Nights alone:** 11. Passed: 18 July 2014, 11 September 2015, 22 September 2016, 27 September and 16 October 2017, 15 September, 22 October and 9 November 2018, 25 November 2020, 17 and 31 July 2023. The night of 15 September 2018 was the first; the others were predicted from it and TESS. Failed: 8 November 2018 (passes after a rule change), 18 November 2021, 2 July 2022. Years: 2014 to 2023.
- **Rule before the look:** Provable: rules (6b30211 17:15, before any pixel); places before each batch of images (8d8cb12 17:18, 0f9e042 17:22, 4d9a9c4 17:33, 7126f40 17:41, result fe88189 17:53).
- **Orbit:** a 22.210 +- 0.002 au; e 0.3310; i 30.130 deg; q 14.859 au; r 18.424 au. August 2018, heliocentric, TESS and 14 DECam images; formal errors.
- **Class:** Centaur
- **Magnitude:** DECam r 22.3, g 23.4 (2018); TESS V 22.8.
- **Known-object checks:** 24 Dec: session K at all three TESS places, 3,117 reported orbits, JPL by place in S68 and S69, earlier-discovery search. No match. NSC0300 has a like plane but is 90 deg away (Astra). MPC isolated tracklets along the ground orbit: none within 90 arcsec (reviewer).
- **Measured or reported by others:** nothing found
- **Independent review:** Yes, a second AI session (`results/followup/a24_review.md`, 18:51 UTC, "I could not break it"): own cutouts of all 14 images, own orbit from the ground alone (rms 0.06 arcsec, each night predicted within 0.19 arcsec), found again in 23 further DECam images; the three failed nights show it too. No astronomer.
- **Failures and contradictions:** The rule on flagged pixels was changed after the look at 8 November 2018; that night counts as failed. The images of July 2023 needed another star list for the brightness. The FINDINGS of 17:55 still names one night.
- **Files (branch: file):** survey-m: results/followup/m_pairA.md, m_pairA_rules.txt, m_pairA_orbit.json, m_pairA_blind/; linker: STATUS-P.md

### A25. S1 1-2 slow (682.3, 604.2), pair B of worker M

- **Status:** peak with a second-sector match. Main doubt: 0.07 to 0.12 chance pairs expected; the match fails the speed limit.
- **TESS:** S1 z 10.1 blind (also 9.7 in the fast range), with a faint one-sided streak. S28 1-2 slow (756, 1702) z 7.2 in the box, but slower than the rule allows.
- **Ground:** none
- **Nights alone:** 0. - Years: 2018, 2020.
- **Rule before the look:** The S28 box was pushed first (15:45 UTC). By the speed limit of the rule the match FAILS.
- **Orbit:** a not measured au; e near 1; i 56 deg; q - au; r 24.8 au. heliocentric, July 2018, two TESS lines.
- **Class:** not known
- **Magnitude:** TESS V 22.2 to 22.6.
- **Known-object checks:** JPL comets, MPC orbits by plane, session K at the S1 place. No match.
- **Measured or reported by others:** nothing found
- **Independent review:** No.
- **Failures and contradictions:** The streak may be a tail or an instrument effect. Not decided.
- **Files (branch: file):** survey-m: STATUS-M.md

### A26. S28 1-3 fast (1479.7, 1957.5), H1 of session G; was C1

- **Status:** confirmed from the ground. Main doubt: three of six nights failed or gave no decision at first.
- **TESS:** S28 z 14.9 blind. The orbit from ground positions alone passes the peak within 0.3 px. Sectors 27, 29 and 30 do not hold it.
- **Ground:** DECam: single images of 2019-06-26, 2019-10-01, 2020-11-07, 2021-11-18, 2022-10-29 (S/N 15 to 35). Pan-STARRS tracklet P10RD3k of 2019-09-19 (3 positions, by others).
- **Nights alone:** 5, plus 1 by others. Passed a rule: 2021-11-18 (S/N 16.3), 2022-10-29 (16.4) and the tracklet of 2019-09-19. Not passed: 2020-11-07 (one of 14 sources, no decision), 2019-10-01 (4.1 arcsec from the place), 2019-06-26 (one other image reaches 3.7 where 3.5 is allowed). The final orbit fits all six. Years: 2019 to 2022.
- **Rule before the look:** Provable: tracklet test (4f4a2e4 16:11, result 3f4d50b 16:17); places for 2021 and 2022 (64707a9 16:35, result 7f34688 16:54).
- **Orbit:** a 150.9 (163.4 heliocentric on the date) au; e 0.9044 (0.9117); i 41.37 (41.32) deg; q 14.418 (14.428) au; r 15.03 au. August 2020, barycentric (heliocentric in brackets), n-body fit to eight ground positions, rms 0.07 arcsec.
- **Class:** trans-Neptunian by a; perihelion 14.4 au, passed in December 2017
- **Magnitude:** TESS V 22.1; Pan-STARRS w 21.6 to 21.8.
- **Known-object checks:** 24 Dec: MPC list of distant objects on six dates, SkyDex and GCT, Giorgi, JPL by elements, Han et al. (speed). No match. JPL by place was running. MPC isolated tracklets: one, P10RD3k, used here.
- **Measured or reported by others:** YES: one unlinked Pan-STARRS tracklet of 2019, P10RD3k, three positions
- **Independent review:** Yes, a second AI session (s0028_review_G.md, "the claim holds", four small corrections). No astronomer.
- **Failures and contradictions:** The first predicted places were several arcsec off, because a two-body program was used; session G names this as its mistake. The 2021 control with shifted places: 0 of 30. 2019-06-04 could not be tested (blend). No DECam zero point was used. A tracklet check without DECam fails its control and adds little.
- **Files (branch: file):** fable-followup-2: results/followup/s0028_1_3_rules_G.txt, s0028_1_3_1480_1957_fit_G.json, s0028_review_G.md

### A27. S3 1-1 slow (2022.9, 1983.5), P of worker C; was C29

- **Status:** confirmed from the ground. Main doubt: one TESS sector; order of the later rules rests on typed times.
- **TESS:** S3 z 11.7 blind. The DECam orbit passes the peak within 0.4 px. In S30 the place falls between the CCDs.
- **Ground:** DECam 20 single images, S/N 11 to 31.
- **Nights alone:** 10. 27 Dec 2015, 2 Oct 2016, 12 Aug, 3, 7 and 8 Sept 2018, 9 Oct 2019, 25 Oct, 21 and 22 Nov 2020. By the written rules nine pass; 9 October 2019 was used as a trial place. Years: 2015 to 2020.
- **Rule before the look:** Provable: rule 1 (16:02, before result 1). Rules 2 to 4 and their results came in one commit (17:23), so their order rests on typed times (review).
- **Orbit:** a 66.208 +- 0.009 au; e 0.4687; i 22.679 deg; q 35.179 au; r 36.719 au. JD 2458395.5 TDB, heliocentric; formal errors.
- **Class:** trans-Neptunian
- **Magnitude:** r 21.6 to 22.0, g 22.2 to 22.7, i 21.4 to 21.9.
- **Known-object checks:** 24 Dec, by the worker and the reviewer: MPC orbits, 3,152 reported orbits, JPL, MPC isolated tracklets, SkyDex, DECam list of Huang et al. Not GCT0028. No match. Not reached: the DES object list, SkyBoT in part, newest MPECs.
- **Measured or reported by others:** nothing found
- **Independent review:** Yes, a second AI session (own code, all 20 images again, own orbit a 66.212): "I could not break it". No astronomer.
- **Failures and contradictions:** Leaving out 2015 and 2016 the prediction misses by 0.9 to 1.4 arcsec in the review, 0.6 in the claim. r changes from 21.6 to 22.0, not explained.
- **Files (branch: file):** survey-c: results/followup/s0003_1_1_2023_1984_ground.md, s0003_1_1_2023_1984_review.md

### A28. S21 1-1 slow (1333.9, 1213.3), was C31

- **Status:** confirmed from the ground (order of the rule not provable; nights measured again by a second session). Main doubt: measured by others in 2026; one TESS sector.
- **TESS:** S21 z 10.7 blind. S48 1-2 does not hold the orbit.
- **Ground:** Bok single images of 13 March 2016, 2 March 2017 and 21 February 2018 (S/N 8.5 to 11); ZTF 204 images, S/N 16.6, two forward tests pass (10.2, 9.1). The review adds 11 February and 2 April 2016.
- **Nights alone:** 5, plus 1 by others. Three nights of the worker, two more by the review. Two further nights are blended and do not count. Years: 2016 to 2020; by others 2026.
- **Rule before the look:** Typed in file only: the rules and results came in one commit (23ed1b2 17:23). The reviewer wrote a rule of its own before fetching any image; five nights pass it, two of them never tested before.
- **Orbit:** a 39.25 +- 0.01 (39.418 barycentric) au; e 0.269 (0.2709); i 22.408 (22.401) deg; q 28.69 (28.74) au; r 30.51 au. JD 2458884.5 TDB, heliocentric (barycentric in brackets); formal errors.
- **Class:** trans-Neptunian, near the 3:2 resonance with Neptune (not computed)
- **Magnitude:** g 22.6, r 22.1.
- **Known-object checks:** 24 Dec: MPC orbits, SkyDex, Giorgi, MPC isolated tracklets. No catalogued orbit fits; one tracklet does.
- **Measured or reported by others:** YES: MPC isolated tracklet C1M26KP (V00, 24 February 2026), within 0.2 arcsec
- **Independent review:** Yes, a second AI session (own code, seven images): "I could not break it". No astronomer.
- **Failures and contradictions:** The first predicted places were 5 and 9 arcsec off, about 2 sigma.
- **Files (branch: file):** survey-c: results/followup/s0021_1334_1213_ground.md, s0021_1334_1213_review.md

### A29. S32 1-2 fast (814.7, 1533.2), pair of worker D

- **Status:** confirmed from the ground (order of the rule not provable; nights measured again by a second session). Main doubt: hours old; weak second TESS peak; the review corrects the claimed order of rules.
- **TESS:** S32 z 8.3 blind. S5 1-2 fast (758.9, 696.6) z 6.8 blind, below the survey limit. The DECam nights alone give an orbit that passes both peaks within 1 px.
- **Ground:** DECam 1 November 2018 (z 11.4 and 5.6), 15 September 2019 (z 6.2), 9 October 2019 (r 10.7), all within 0.5 arcsec; ZTF of 2018 and 2020 (S/N 5.3 and 8.8 on the final orbit).
- **Nights alone:** 3. 1 November 2018, 15 September 2019, 9 October 2019. 0 of 260 sets of shifted places have two nights. Years: 2018 to 2020.
- **Rule before the look:** ZTF: provable (rule 6c0782f 17:25, result 3aa9c6c 17:44). DECam: typed 17:50 and 17:56, but the rule and the result first appear in one commit (0a22ab5 17:56), so the order is not provable. An earlier DECam rule was dropped before the target was looked at.
- **Orbit:** a 17.58 (17.50 +- 0.20 from DECam alone) au; e 0.340; i 46.68 deg; q 11.60 au; r 19.89 au. December 2020, heliocentric; TESS, ZTF and three DECam nights.
- **Class:** Centaur
- **Magnitude:** r 22.5 to 22.7, z 22.1 to 22.3.
- **Known-object checks:** 24 Dec: 27,599 distant MPC orbits on their last dates, 3,117 reported orbits, MPC isolated tracklets, JPL at one night. No match. Not checked: embargoed lists, MPECs.
- **Measured or reported by others:** nothing found
- **Independent review:** Yes, a second AI session (s32_1_2_815_1533_review.md): "stands, with corrections". No astronomer.
- **Failures and contradictions:** The ZTF test of the season 2019-20 was announced; its result was not on file when this was written.
- **Files (branch: file):** survey-d: results/followup/s32_1_2_815_1533.md, s32_1_2_815_1533_review.md

### A30. S11 1-2 fast (223.9, 1537.9), peak R of worker D; was C32

- **Status:** linked candidate (one sector and one ground night). Main doubt: one ground night of two images 9 minutes apart; no second night.
- **TESS:** S11 z 10.5 blind. No second sector.
- **Ground:** DECam 27 April 2019, r and z (S/N 17.7 and 10.2), with the predicted motion; 0 of 200 shifted places pass. VST 28 June 2019: nothing, but 4 of 10 planted sources are missed too.
- **Nights alone:** 1. 27 April 2019. Years: 2019.
- **Rule before the look:** Provable: rule changes of 16:12 and 16:24 before the look at 16:28.
- **Orbit:** a 8.80 (8.21 to 9.63) au; e 0.27; i 18.83 deg; q 6.45 au; r 6.53 au. April 2019, heliocentric; TESS and one night.
- **Class:** Centaur, if real
- **Magnitude:** r 21.94.
- **Known-object checks:** 24 Dec: by place, by elements, at last observation, MPC isolated tracklets. No match.
- **Measured or reported by others:** nothing found
- **Independent review:** No.
- **Failures and contradictions:** DECam 15 February 2019 does not decide. The rule for fixed sources was changed twice before the look.
- **Files (branch: file):** survey-d: results/followup/s11_1_2_R.md

### A31. S13 1-2 slow (73.4, 1988.4), pair 2 of worker H; was C30

- **Status:** linked candidate (three sectors). Main doubt: no ground image; weak middle peak; brightness uneven.
- **TESS:** S13 z 11.7 blind. S27 1-1 slow (119.6, 2026.1) z 7.7 blind. S67 1-4 slow (529.1, 1564.7) z 11.3 blind, in a box pushed before loading. One orbit: chi2 1.8 for 7.
- **Ground:** none
- **Nights alone:** 0. - Years: 2019, 2020, 2023.
- **Rule before the look:** Provable: the S67 box (0083425c 18:03, result 8fd2e9b 18:28). One clause of the rule had the wrong sign for the direction; the orbit gives the direction found.
- **Orbit:** a 43.5 (42.4 to 44.7) au; e 0.19; i 24.41 deg; q 35.3 au; r 35.95 au. 2019, heliocentric, three TESS lines.
- **Class:** trans-Neptunian
- **Magnitude:** TESS V 21.3, 21.9, 21.2: the middle one 0.6 mag fainter.
- **Known-object checks:** 24 Dec: 9,704 JPL objects by place on three dates, session K peak by peak, Han et al. No match. The lists of recent reports were not compared with the joint orbit.
- **Measured or reported by others:** nothing found
- **Independent review:** No.
- **Failures and contradictions:** A wrong peak passes the orbit test in 18 of 400 places; the box and the test together give about 0.002 by chance.
- **Files (branch: file):** survey-h: results/part-a/LINKS-H.md

### A32. S10 1-1 fast (630.0, 773.1), pair 1 of worker H; was C58

- **Status:** linked candidate (two sectors and one DECam pair). Main doubt: DECam pair has a chance of 0.2; its follow-up test failed.
- **TESS:** S10 z 8.2 blind. S37 1-1 fast (1215.6, 994.7) z 10.1 blind. One orbit, probability 0.26.
- **Ground:** DECam: sources of 1 and 2 March 2021 that fit the orbit; the two TESS tracks alone put the object within 5.6 arcsec of both. A third image, predicted from them, was not passed.
- **Nights alone:** 0. The pair counts only together; by itself it is expected by chance 0.2 times. Years: 2019, 2021.
- **Rule before the look:** Provable: rule and places (52bc798 18:19, 7647bb3 18:26, 4b62f62 18:26, 4028757 18:28); the narrow box for S10 was written before E opened that list.
- **Orbit:** a 54.6 (48.0 to 63.7) au; e 0.64; i 24.66 deg; q 19.67 au; r 20.7 au. 2021, heliocentric; two TESS lines and the DECam pair.
- **Class:** trans-Neptunian by a; perihelion 19.7 au
- **Magnitude:** TESS V 22.6 (S37).
- **Known-object checks:** 24 Dec: JPL objects by place on two dates, session K. No match.
- **Measured or reported by others:** nothing found
- **Independent review:** No.
- **Failures and contradictions:** S102 1-3 would test it.
- **Files (branch: file):** survey-e: results/followup/s0037_1_1_rules.txt; survey-h: results/part-a/LINKS-H.md

## B. Peaks that are objects reported by others

The search found them blind, but the main catalogue match did not name them. The finds belong to the people named.

| | Peak | z | Object | How sure | Evidence | Files |
|---|---|---|---|---|---|---|
| B1 | S13 1-3 slow (994.7, 1995.3) | 8.7 | TESS TNO-9 (Han et al. 2026) | firm | Four elements agree within the errors of the paper; same CCDs. Seen on 8 DECam nights 2019 to 2024. Second sector S27 1-4 (819.6, 1979.6) z 12.5. Session R agrees. | fable-followup-2: s0013_1_3_995_1995.md; fable-review: review/s13/ |
| B2 | S13 1-3 slow (868.5, 1928.2) | 8.7 | Candidate-1 (Han et al. 2026, TESS only) | very probable | Tilt, distance and both CCDs agree; the paper prints no positions. Seen in DECam 2018 to 2024 (8 nights by G's review). Second sector S27 1-4 (740.1, 1969.5) z 10.6. Test in S94 and S105 not done. Session G calls the identity test in S94 and S105 passed (z 10.9 and 12.6; S67 12.2). Session R: very probable, the test could hardly fail, and the paper prints no positions. | fable-followup-2: s0013_1_3_869_1928.md; fable-review: review/s13/ |
| B3 | S13 1-3 slow (1527.8, 1959.3) | 7.8 | Candidate-3 (Han et al. 2026, TESS only) | very probable | Elements, distances and all three CCDs agree. Five DECam nights 2019 to 2022 on one orbit; one position was chosen among six, so one clean predicted night. S67, S95, S105 not searched. Later: S67, S95 and S105 give S/N 10.6, 12.8 and 11.7 (session G: test passed). Session R: very probable, the test could hardly fail. | fable-followup-2: s0013_1_3_1528_1959_rules_G.txt; survey-e: s0013_1528_1959.md |
| B4 | S7 1-4 slow (335.8, 1813.4) | 11.3 | TESS TNO-8 (Han et al. 2026) | firm on elements, no position in print | a, e, i, r, sector and CCD agree. DECam 5 nights 2015 to 2020, ZTF four seasons. S34 1-4 (1145.5, 1993.6) z 10.0 blind; session F's orbit gives about (1140, 1994). Third sector S61 1-4 (1369.1, 1881.3) z 10.2 blind. | fable-followup: s0007_1_4_336_1813.md; survey-e: s0007_336_1813.md; survey-n |
| B5 | S30 1-3 fast (793.7, 1341.5) | 11.6 | GCT0088 (G. Cerati, SkyDex; listed as not sent to the MPC) | firm | Elements agree; three DECam nights and ZTF. A Centaur (a 24.2, q 12.4). Also S3 1-1 fast (828.7, 1432.8) z 15.4. One ZTF rule and two 2014 images came in one commit with their results; the other nights carry it. | survey-c: s0030_794_1341_ground.md |
| B6 | S3 1-3 slow (373.7, 1776.3) | 8.4 | 2026 XB1 = GCT0204 (G. Cerati; MPC) | firm | DECam orbit 2015 to 2018 predicts the MPC positions of December 2026. Also linked to S30 1-3 (48, 1741). Session R agrees. | fable-followup: s0003_1_3_374_1776.md; survey-c; fable-review: review/s3/ |
| B7 | S6 1-3 slow (101.5, 665.3) | 8.0 | DP2-U001 (SkyDex) and probably Candidate-6 (Han et al. 2026) | firm for DP2-U001, probable for Candidate-6 | Place to about 1 px, speed, direction, brightness. S45 not looked at. | survey-d: s6_1_3_102_665_candidate6.md |
| B8 | S1 1-4 slow (950.2, 1504.3) | 8.9 | GCT0130 (G. Cerati) | firm | Its published orbit, fixed at this peak, predicts the S28 1-4 peak (949.6, 1470.5), z 6.7, to 2.1 px. | survey-d: s1_1_4_slow_two_peaks.md |
| B9 | S1 1-4 slow (307.8, 1153.9) | 8.7 | 2025 NA550 (Rubin, 34-day arc) | very probable (session F); not decided (session Q) | 1.3 px after a shift of 0.19 deg along its orbit. Not seen in S28 1-4, where z near 7 is expected. Session F: one orbit through both, rms 0.09. Session Q: 22 of 1,000 test orbits do as well, not decided. | survey-d: s1_1_4_slow_two_peaks.md |
| B10 | S11 1-3 fast (220.1, 582.0) | 8.1 | 2025 MT437 (MPC, 22-day arc) | firm | Orbit from TESS (S11, S39), DECam, CFHT and two tracklets gives its 2025 places to 1 arcsec. Second sector S39 1-4 (1292.0, 144.1) z 8.3 blind. | survey-e: s0011_220_582.md |
| B11 | S13 1-3 fast (954.2, 1281.8) | 8.9 | 2025 NP607 (MPC) | firm | Within 0.4 px in worker D's tool; the pipeline list had it 19 px away. | survey-e: STATUS-E.md |
| B12 | S7 1-3 fast (1910.4, 1125.2) | 10.6 | 2026 EH139 (Rubin, MPC) | firm | Joint orbit through 14 MPC places in S7, and again in S34 1-3 fast (1343.0, 1127.7) z 8.5. One orbit through both sectors was not tried; a trend of 0.74 arcsec/day is left in S7. | fable-followup: s0007_1_3_1910_1125.md; survey-m |
| B13 | S7 1-3 slow (921.4, 1774.2) | 9.6 | 2026 ES136 (Rubin, MPC, 39-day arc) | firm | Joint orbit fits, but the error region is 37 arcmin long. Session F writes "already known"; session R says that is too firm. Later: second sector S34 1-3 slow (1602.1, 1601.4) z 12.7; session Q: the same object. | fable-followup: s0007_1_3_921_1774.md; fable-review: REVIEW-FABLE.md |
| B14 | S34 1-3 slow (1133.3, 641.7) | 8.5 | 2026 GZ20 (MPC, 7-day arc) | firm | 0.1 arcmin off its path. One orbit fits 11 MPC places and the TESS track; three moved controls fail. | survey-m: STATUS-M.md |
| B15 | S20 1-1 slow (331.0, 364.0) | 12.3 | P9c0002 (SkyDex, 10 Dec 2026) | firm | Published place in S20 matches to 1 arcsec, same plane to 0.04 deg. Second sector S47 1-1 (830.6, 576.2) z 10.1, in a box written first. | linker: STATUS-P.md; survey-n |
| B16 | S20 1-1 slow (534.1, 725.0) | 10.6 | TESS TNO-3 (Han et al. 2026) | very probable | r 39.4, a 52.6, e 0.29, i 27.16 against 39.7, 53.99, 0.311, 27.13; same two CCD-sectors. Second sector S47 1-1 (1179.9, 886.4) z 11.8, in a box written first. No position in print. | linker: STATUS-P.md; survey-n |
| B17 | S10 1-4 slow (1273.4, 1886.3) | 7.7 | 2026 ER137 | very probable (session F); not decided (session Q) | Within 15 px, similar rate. Session F fits one orbit; session Q leaves it open. | survey-c: STATUS-C.md |
| B18 | S20 1-4 fast (1768.9, 50.5) | 7.9 | C/2005 L3 (McNaught) | firm | Within 2 to 3 px; found by worker D's tool, not by the pipeline list. | survey-e: STATUS-E.md; known-desk: KNOWN-DIFF.md |
| B19 | S33 1-3 fast (746.0, 485.9) | 8.4 | 2026 GW20 (MPC) | firm | Was C14. Orbit from TESS and ZTF, fitted without the 13 published Rubin positions, passes 0.3 arcsec from them. S46 1-4 (1393.5, 1305.0) S/N 6.6. | survey-d: s33_1_3_746_486.md |
| B20 | S36 1-2 slow (274.2, 1801.5) | 9.2 | 2026 GR20 (MPC) | firm | Was C23. One orbit fits 30 MPC positions (rms 0.09 arcsec) and the TESS track; controls fail. | survey-m: STATUS-M.md |
| B21 | S7 1-1 slow (1428.3, 1933.5) | 16.7 | TESS TNO-1 (Han et al. 2026) = GCT0349 (G. Cerati) | very probable | Distance, tilt, sector and CCD agree; no position in print. Second sector S34 1-1 slow (828.9, 1784.1) z 10.2: one orbit, a 57.7, i 21.95; elements agree with GCT0349. | survey-d: STATUS-D.md; known-desk |
| B22 | S1 1-2 slow (80.8, 1340.2) | 16.0 | TESS TNO-4 (Han et al. 2026) | very probable | Also S28 1-1 (1947.2, 1298.5) z 12.4 and S68 1-2 (664.8, 1479.4) z 14.9; elements agree. A fourth sector, S95 1-2 (1748.5, 1373.7) z 13.4. GCT0112 lies over 116 deg away on its orbit (Astra), so it is another object. | survey-m: STATUS-M.md |
| B23 | S1 1-2 slow (1611.5, 1785.8) | 7.8 | TESS TNO-11 (Han et al. 2026), GCT0331 (G. Cerati) | very probable | Also S28 1-2 (2038.9, 1543.1) z 7.5. Below z 8. | survey-m: STATUS-M.md |
| B24 | S2 1-1 slow (430.0, 931.8) | 8.6 | 2025 VS38 (MPC) = Candidate-5 (Han et al. 2026, TESS only) | firm | Also S29 1-1 (538.8, 989.0) z 7.7; distance and CCDs agree. Third sector S69 1-1 (1719.6, 1410.6) z 8.2, in a box written first. Sessions F and J: one orbit fits the MPC positions of 2025 VS38 and both TESS sectors. | survey-b: s0002_1_1_candidate5.md |
| B25 | S38 1-2 slow (901.6, 1743.2) | 10.0 | NSC0474 (Giorgi) = GCT0229 (G. Cerati) | firm | 0.8 px from its place; speed, direction and brightness agree. | survey-d: STATUS-D.md |
| B26 | S10 1-2 fast (1435.2, 1788.0) | 9.9 | C/2013 U2 (Holvorcem) | firm | 2 to 5 px from its listed place; the stack shows a long tail. | survey-e: STATUS-E.md |
| B27 | S18 1-2 fast (170.5, 2029.1) | 9.6 | 167P/CINEOS | firm | Matched by session K. | known-desk: KNOWN.csv |
| B28 | S7 1-2 fast (303.1, 887.6) | 8.8 | 2026 EC176 (MPC) | very probable | Also 8.5 in the slow range. A shift of 0.16 deg along its 55-day orbit fits the path to 1.4 px; brightness and tilt agree. | survey-e: STATUS-E.md |
| B29 | S13 1-2 fast (978, 1541) | 7.6 | 2025 NJ560 (MPC) | firm | One orbit fits 19 MPC positions (rms 0.10 arcsec) and the TESS track; controls fail. Below z 8. | survey-m: STATUS-M.md |
| B30 | S7 1-3 slow (1811, 807) | 6.7 | 2026 GV20 (Rubin, MPC) | firm by the orbit through both sectors | Also S34 1-4 (121, 762) S/N 7.4. Below the survey limit; found with the published orbit in hand. | identity-2: IDENTITY-2.md |
| B31 | S9 1-3 slow (633, 1960) | 7.0 | 2026 DB72 (Rubin, MPC) | firm by the orbit through both sectors | Also S36 1-3 (1311, 1851) S/N 6.7. Below the survey limit; found with the published orbit in hand. | identity-2: IDENTITY-2.md |
| B32 | S3 1-2 fast (1000.6, 1441.9) | 10.4 | GCT0085 (G. Cerati, OrbitSift, arXiv 2611.14330) | very probable | Was A22. The published orbit passes 1.3 to 1.4 arcmin from the peak with the same speed and direction. Its image positions are not public, so no check image by image. | main: assistant/earlier-discoveries/a14-to-a26.md; survey-b: s0003_1_2_1000_1441.md |
| B33 | S32 1-1 slow (645.9, 515.0) | 8.9 | NSC0499 (Giorgi) | firm | 1.1 px from its place (session K). | survey-n; known-desk |
| B34 | S32 1-1 slow (559.6, 330.4) | 8.0 | NSC0685 (Giorgi) | firm | 1.4 px from its place (session K). | survey-n; known-desk |
| B35 | S5 1-1 slow (697.3, 1203.0) | 8.8 | GCT0028 (G. Cerati) | very probable | Was C43. Also S32 1-1 (696.3, 1275.2) z 8.7, in a box written first; the reported orbit passes 15 arcsec from it. | survey-n: STATUS-N.md; survey-e |
| B36 | S5 1-1 slow (415.7, 979.7) | 8.1 | GCT0264 (G. Cerati) | probable | Was C60. 0.6 px by worker E; session K calls it weak. | survey-n: STATUS-N.md; survey-e |
| B37 | S34 1-2 slow (653.3, 1672.7) | 8.5 | 2026 EN130 (Rubin, MPC) | very probable | Joint orbit: MPC rms 0.10 arcsec, TESS within 7.7 arcsec; controls fail. | fable-followup: SUMMARY-FABLE.md; survey-c |
| B38 | S32 1-2 fast (1797.2, 916.5) | 23.5 | P/2020 V3 (PANSTARRS) | very probable | Known comet near the place (0.4 to 21 px by JPL). | survey-d; known-desk |

## C. One-sector peaks of z 8 or more, still open

A peak is not an object. In the fast range from about 14 px/day on, roughly 1.2 false forward peaks over z 7.5 are expected per field (session R), and the reversed counts do not show them. Numbers stay as they were; rows that moved are kept as pointers and not counted.

| | Peak | z | State | Branch |
|---|---|---|---|---|
| C1 | S28 1-3 fast (1479.7, 1957.5) | 14.9 | **Moved to A26.** | survey-b |
| C2 | S28 1-3 fast (194.3, 1343.6) | 12.2 | Clean point source, 17.9 px/day. DECam search by session G: no decision, coverage too small. Session K: no match. | survey-b |
| C3 | S47 1-1 fast (1366.5, 617.3) | 12.0 | **Moved to A14.** | linker |
| C4 | S19 1-1 fast (1839.7, 1506.5) | 11.2 | Peak 1. Second program gives only 6.7 to 7.0. ZTF does not decide. No good second sector. | lead, methods, survey-b |
| C5 | S36 1-4 fast (792.1, 791.9) | 10.9 | Clean point source; seen by a second code. No match in six lists. ZTF: one narrow pass, four later tests failed. Not found in S63 1-2, which held 64% of its orbits: counts moderately against it. | survey-c |
| C6 | S19 1-3 slow (53.1, 262.4) | 10.3 | Point source in most parts; the path crosses a star near the CCD edge. No match in S86 (weak test) nor in S44 2-3 (worker J). | survey-j |
| C7 | S12 1-4 fast (529.3, 703.4) | 9.8 | Clean point source. No match in S39 1-1 and 1-2, which held 95% of its orbits: counts mildly against it. | survey-j |
| C8 | S38 1-3 fast (1649.6, 1521.6) | 8.8 | **Moved to D35.** | survey-d |
| C9 | S12 1-4 slow (917.3, 1765.0) | 8.7 | Clean point source. No match in S65 (59% of the orbits) nor S39 1-4 (66%): counts mildly against it. | survey-j |
| C10 | S19 1-1 slow (593.6, 1749.0) | 8.6 | No follow-up on file. Weak idea GCT0013. | lead |
| C11 | S9 1-3 fast (1667.5, 1818.4) | 8.5 | **Moved to A16.** | survey-b, lead |
| C12 | S9 1-3 fast (1741.6, 287.3) | 8.5 | Appears only in the rerun with the deeper asteroid mask. Session K: no match. Not vetted. | lead (part-masktest) |
| C13 | S43 1-2 fast (1047.2, 1450.1) | 8.4 | 18.2 px/day, below z 8.5: the asteroid warning applies. Not vetted. | lead (part-epoch2) |
| C14 | S33 1-3 fast (746.0, 485.9) | 8.4 | **Moved to B19.** | survey-d |
| C15 | S38 1-4 slow (1231.4, 1319.6) | 8.3 | Clean, but no match in S11 1-4, which held 95% of its orbits, with either search setting: counts against it. | survey-d |
| C16 | S19 1-4 fast (1213.5, 945.0) | 8.3 | Low weight (17% of the usual). S47 1-4 (382, 1851) S/N 6.8 lies in the box: weak. Faint asteroid light on its path. Probably false. | lead, methods |
| C17 | S8 1-1 fast (1863.2, 1172.3) | 8.1 | Clean, 15.4 px/day. In reach of ZTF, not tried. | survey-m |
| C18 | S7 1-4 fast (301.0, 25.1) | 8.1 | Second program 2.3. Two deep DECam nights show nothing: counts against it. A weak link to S73 1-4 is at chance level. | survey-e, fable-followup-2, linker |
| C19 | S8 1-4 fast (1531.8, 1059.8) | 8.1 | Doubtful: stretched along the rows. S34 1-3 shows no partner. | survey-b |
| C20 | S34 1-3 fast (286.4, 1828.9) | 8.1 | **Moved to A17.** | survey-m |
| C21 | S23 1-2 fast (1110.7, 1511.9) | 8.0 | Faint asteroid light on its path is higher than on 95% of random tracks. Weak. | lead, methods |
| C22 | S36 1-2 fast (886.7, 734.9) | 9.5 | **Moved to A16.** | survey-m |
| C23 | S36 1-2 slow (274.2, 1801.5) | 9.2 | **Moved to B20.** | survey-m |
| C24 | S37 1-3 slow (1444.0, 1010.8) | 8.9 | Asteroid (407) Arachne, V 13.1, crosses the path. Not vetted further. | survey-e |
| C25 | S47 1-4 fast (1282.7, 1127.3) | 8.6 | Star-like, uneven growth, 16.7 px/day. No match in the pipeline list. Session K not run. | survey-n |
| C26 | S37 1-3 fast (1570.4, 1009.7) | 8.2 | **Moved to D36.** | survey-e |
| C27 | S7 1-4 fast (1659.2, 1290.0) | 8.0 | 17.2 px/day; the asteroid warning applies. Four deep VR images would decide; not reachable. | survey-e, fable-followup-2 |
| C28 | S35 1-1 fast (1835.2, 672.8) | 35.0 | V about 20.7, stretched in TESS. ZTF images of the same weeks show spread-out light at the same moving place (S/N 6.8, elsewhere 3.7 at most; looked at without a rule). Probably an active comet, about 18 au. No match at MPC or JPL. | survey-b |
| C29 | S3 1-1 slow (2022.9, 1983.5) | 11.7 | **Moved to A27.** | survey-c |
| C30 | S13 1-2 slow (73.4, 1988.4) | 11.7 | **Moved to A31.** | survey-m |
| C31 | S21 1-1 slow (1333.9, 1213.3) | 10.7 | **Moved to A28.** | survey-c |
| C32 | S11 1-2 fast (223.9, 1537.9) | 10.5 | **Moved to A30.** | survey-d |
| C33 | S48 1-2 fast (1976.8, 1036.2) | 10.2 | Asteroid (292) Ludovica, V 13.9, crosses the path: probably its residue. | survey-c |
| C34 | S68 1-2 slow (1075.8, 1386.7) | 9.9 | No partner in S28 1-2 nor S95 1-2, where about z 9 was expected: probably not a steady distant object. | survey-m |
| C35 | S17 1-1 fast (1156.9, 1519.9) | 9.6 | Session K: no match. No follow-up on file. | survey-h |
| C36 | S35 1-1 slow (1075.3, 648.2) | 9.6 | r about 44 au. Weak ideas only (2026 AX33, 2026 ED122, 2026 EN125). Not vetted. | survey-b |
| C37 | S68 1-2 fast (415.7, 1116.0) | 9.4 | 16.2 px/day. Not vetted. | survey-m |
| C38 | S27 1-2 slow (380.2, 1361.9) | 9.4 | Clean, steady growth, r about 39 au. Not followed up. | survey-b |
| C39 | S46 1-4 fast (826.4, 1149.0) | 9.3 | One of about 38 peaks over 7.5 on this CCD: noise-like field. | survey-d |
| C40 | S46 1-4 fast (677.8, 1736.9) | 9.1 | Same field as C39. | survey-d |
| C41 | S61 1-4 fast (2042.7, 1132.9) | 9.1 | CCD edge, 14% of the usual weight, asteroid (732) Tjilaki crosses: probably false. | lead |
| C42 | S68 1-2 fast (1041.7, 1098.2) | 8.9 | Not vetted. | survey-m |
| C43 | S5 1-1 slow (697.3, 1203.0) | 8.8 | **Moved to B35.** | survey-n |
| C44 | S31 1-1 fast (1645.2, 1564.9) | 8.8 | Clean picture, 18.2 px/day, 5.3 au from the Earth. The false-peak warning applies. | survey-h |
| C45 | S46 1-4 fast (1286.7, 1464.7) | 8.7 | Same field as C39. | survey-d |
| C46 | S18 1-2 fast (477.9, 1287.9) | 8.7 | 18.5 px/day; the false-peak warning applies. | survey-m |
| C47 | S48 1-2 slow (629.7, 1664.7) | 8.7 | Weak ideas NSC0004 and GCT0389. No match in S21 1-1, which held 91% of its orbits (refloor): counts against it. | survey-c |
| C48 | S29 1-1 slow (984.0, 527.7) | 8.6 | Weak idea NSC0689. No match in S2 1-1, which held all its orbits (refloor): counts against it. | survey-b |
| C49 | S60 1-1 slow (221.3, 665.3) | 8.5 | No match in S20 1-1, which held all its orbits, with either search setting (refloor): counts against it. | chip-gap |
| C50 | S20 1-2 slow (435.5, 352.7) | 8.5 | A weak link to S47 1-2 (1208.2, 258.5) S/N 7.8, 0.066 expected by chance. Weak idea GCT0346. | survey-j, linker |
| C51 | S46 1-4 fast (235.9, 1673.4) | 8.3 | Same field as C39. | survey-d |
| C52 | S46 1-4 fast (1087.8, 1753.1) | 8.3 | Same field as C39. | survey-d |
| C53 | S32 1-4 slow (1985.8, 15.7) | 8.3 | CCD edge. No match in S71 2-4, which held all its orbits, in a field where 14 of 15 known objects were found: counts against it. | survey-e |
| C54 | S6 1-2 slow (1123.2, 1110.9) | 8.2 | Crowded field with three reversed slow peaks over 7.5. | survey-e |
| C55 | S38 1-1 slow (1887.8, 1399.4) | 8.2 | A possible link with S11 1-1 (1893.9, 1620.4) S/N 7.2; no match in S65 1-1 (weak test). Weak idea 2025 JK12. | survey-d |
| C56 | S3 1-1 slow (1311.0, 1565.8) | 8.2 | Doubtful: one faint DECam source on two nights of September 2018 moves as TESS asks, but looks double, and S30 1-1 shows nothing in the box that holds all its orbits. Weak ideas 2026 GJ131, GCT0128. | survey-c |
| C57 | S2 1-2 fast (1068.8, 1588.0) | 8.2 | Weak. | survey-h |
| C58 | S10 1-1 fast (630.0, 773.1) | 8.2 | **Moved to A32.** | survey-h |
| C59 | S86 1-3 fast (191.7, 1421.2) | 8.1 | 18.4 px/day, asteroid (30594) crosses: probably false. | lead |
| C60 | S5 1-1 slow (415.7, 979.7) | 8.1 | **Moved to B36.** | survey-n |
| C61 | S6 1-1 fast (661.3, 1824.6) | 8.1 | ZTF does not decide. No link in S33 1-1 or 1-2. | survey-e |
| C62 | S46 1-4 fast (659.1, 1734.0) | 8.1 | Same field as C39. | survey-d |
| C63 | S29 1-1 slow (1953.9, 1553.9) | 8.0 | Weak idea 2025 VL47. | survey-b |
| C64 | S46 1-4 fast (899.0, 1875.2) | 8.0 | Same field as C39. | survey-d |
| C65 | S46 1-4 fast (380.9, 1682.8) | 8.0 | Same field as C39. | survey-d |
| C66 | S4 1-2 fast (252.4, 2003.2) | 8.0 | Asteroid (20320) crosses, 14.9 px/day: weak. | survey-c |
| C67 | S21 1-1 fast (781.8, 287.3) | 8.0 | 16.1 px/day; the false-peak warning applies. | survey-c |
| C68 | S64 2-4 fast (83.3, 67.9) | 18.8 | 17.3 px/day, near the corner of the CCD. Not vetted. | linker |
| C69 | S44 1-3 slow (524.8, 1282.4) | 14.7 | Field of the test session "wider". No known-object check or picture on file. | wider |
| C70 | S95 1-2 fast (145.2, 1176.6) | 11.9 | Point-like, 15.0 px/day, about 7 au; leaves the CCD at x = 0. A test in S106 1-2 is running. | survey-m |
| C71 | S27 1-1 slow (1582.4, 2040.4) | 11.0 | Clean; 2 to 10 px from the CCD edge. About 29 au. Weak idea GCT0112. Not followed up. | survey-h |
| C72 | S44 1-3 fast (1960.6, 244.5) | 11.0 | As C69. | wider |
| C73 | S32 1-1 fast (678.6, 1219.7) | 10.5 | Star-like, steady, 18 px/day, about 4.2 au from TESS: where the Trojans of Jupiter are. Session K: no match. | survey-n |
| C74 | S37 1-1 fast (1868.8, 962.3) | 10.1 | Clean, 9.4 px/day. Not followed up. | survey-b |
| C75 | S95 1-2 fast (1518.5, 1556.9) | 9.9 | Point-like, 11.9 px/day, about 8.5 au. A test in S106 1-2 is running. | survey-m |
| C76 | S69 1-4 slow (588.3, 2001.5) | 8.4 | Weak idea 2025 VE39. Not vetted. | survey-m |
| C77 | S32 1-2 slow (365.0, 1019.4) | 8.2 | At the slow edge of the range, 1.5 px/day. Not followed up. | survey-d |
| C78 | S71 2-4 slow (2020.5, 1025.0) | 8.1 | Near the CCD edge. Not vetted. | lead |
| C79 | S67 1-4 slow (625.8, 1801.7) | 10.7 | Clean, point-like, both orbits. No link in 315 lists. Not checked by session K. | survey-h |
| C80 | S67 1-4 slow (389.7, 1461.2) | 9.0 | Clean, point-like, both orbits. No link in 315 lists. Not checked by session K. | survey-h |

## D. Peaks tested and rejected (z 8 or more)

Most were rejected from the picture alone, by the worker who ran the field. D11, D34 and D38 were rejected because ground images or a second sector do not show them; D3 failed both ways.

| | Peak | z | Reason |
|---|---|---|---|
| D1 | S27 1-4 fast (80.4, 1173.7) | 13.7 | Probably a streak along the detector columns. A source on top of it is not excluded. |
| D2 | S32 1-3 slow (730.9, 552.2) | 13.6 | Residue of asteroid (201) Penelope. |
| D3 | S36 1-3 fast (767.4, 1158.6) | 12.9 | Broad, dark lobes, uneven. Not seen in 16 ZTF images that would show it. |
| D4 | S20 1-4 fast (2037.6, 731.5) | 12.6 | Residue of asteroid (87) Sylvia. |
| D5 | S32 1-3 fast (1499.5, 546.3) | 12.1 | Residue of (201) Penelope. |
| D6 | S36 1-4 fast (1707.7, 2035.2) | 11.6 | CCD edge, smear, asteroid (409) Aspasia crosses. |
| D7 | S21 1-3 slow (868.4, 425.5) | 11.2 | Smear, asteroid (83) Beatrix crosses. |
| D8 | S28 1-3 slow (1893.5, 170.4) | 10.9 | Streak along the rows, star residue. |
| D9 | S32 1-3 fast (835.7, 556.9) | 10.3 | Residue of (201) Penelope. |
| D10 | S9 1-4 fast (699.8, 810.0) | 9.9 | Residue of asteroid (85) Io. |
| D11 | S3 1-3 fast (315.1, 432.0) | 9.8 | NOT SEEN in two DECam z images deep enough to show it. Cause not found. |
| D12 | S33 1-4 fast (1252.7, 335.0) | 9.5 | Residue: steps, dark patches, wide. |
| D13 | S32 1-3 fast (1044.5, 562.7) | 9.5 | Residue of (201) Penelope. |
| D14 | S20 1-4 fast (1546.8, 200.2) | 9.5 | Residue of asteroid (363) Padua. |
| D15 | S34 1-3 fast (1074.7, 8.7) | 9.1 | Star residue at the CCD edge. |
| D16 | S27 1-3 fast (2034.9, 755.9) | 9.1 | One step beside a bright streak at the CCD edge. |
| D17 | S9 1-3 fast (767.2, 1800.8) | 9.1 | Smeared; the signal comes from the last two days. |
| D18 | S19 1-3 fast (435.3, 644.9) | 8.9 | Smeared; two of six parts carry it. |
| D19 | S4 1-3 slow (1870.5, 316.8) | 8.8 | Broad smear, star residue. |
| D20 | S35 1-4 fast (1286.7, 1926.2) | 8.6 | Smeared; asteroid (445) Edna crosses. |
| D21 | S38 1-3 fast (1126.7, 857.5) | 8.5 | Residue: asteroid 1999 CA4 and comet C/2020 J1 cross. |
| D22 | S18 1-4 fast (1802.3, 1039.8) | 8.5 | Residue; asteroid (1746) Brouwer crosses. |
| D23 | S17 1-3 fast (540.2, 964.6) | 8.4 | Smeared; the signal comes from the last days. |
| D24 | S27 1-4 fast (262.3, 326.7) | 8.3 | Smeared star residue. |
| D25 | S30 1-3 fast (565.0, 1535.9) | 8.2 | Half of the sector masked, stripes. |
| D26 | S30 1-3 slow (267.0, 105.2) | 8.2 | Two peaks on one strip, very low weight. |
| D27 | S32 1-3 fast (273.5, 188.5) | 8.2 | Star residue. |
| D28 | S1 1-4 fast (1122.7, 1220.9) | 8.1 | Wide; most of the signal in the first sixth (worker D). Session G still calls it a peak, not tested. |
| D29 | S31 1-3 fast (197.8, 1107.4) | 8.1 | Broad, wider than a star; probably bright asteroids. |
| D30 | S7 1-3 fast (1868.2, 338.2) | 8.1 | Star residue (worker D). Session G: three deep DECam nights show nothing; a saturated star spoils the sharp test. |
| D31 | S47 1-1 slow (262.5, 740.6) | 8.1 | Lies in a strip at x 253 to 275 that holds many failed peaks of the same CCD. My reading of the list; no picture was made. |
| D32 | S38 1-4 fast (1021.5, 1328.2) | 8.0 | Star residue, long streaks. |
| D33 | S8 1-4 fast (424.4, 186.5) | 8.0 | Bright and dark pairs beside stars, asteroid (236) near (worker B). Session G still calls it a peak and wants two VR images. |
| D34 | S2 1-3 slow (1622.7, 1511.5) | 8.0 | NOT SEEN in ZTF, where 21 of 24 planted sources of r 22.2 are found. |
| D35 | S38 1-3 fast (1649.6, 1521.6) | 8.8 | Was C8. Clean, but no match in S11 (95% of its orbits) nor S65 1-3 (99%): probably chance. |
| D36 | S37 1-3 fast (1570.4, 1009.7) | 8.2 | Was C26. Broad, probably residue. |
| D37 | S33 1-1 fast (1708.1, 1489.9) | 16.5 | Smear of star residue. |
| D38 | S11 1-2 slow (1847.8, 1333.3) | 9.6 | No match in S38 1-2, which held all its orbits, and the ground search does not see it. |
| D39 | S39 1-1 slow (1197.7, 0.8) | 9.3 | On pixel row 0 of the CCD. |
| D40 | S39 1-1 slow (523.0, -0.7) | 8.9 | On pixel row 0 of the CCD. |
| D41 | S39 1-2 slow (2039.1, 579.6) | 8.6 | CCD edge. |
| D42 | S43 4-2 slow (425.3, 67.1) | 8.5 | Residue, 1.2 px/day. |
| D43 | S37 1-4 slow (1519.2, 1331.5) | 8.4 | Artefact by the picture. |
| D44 | S1 1-1 fast (809.7, 795.5) | 8.2 | Asteroid trail. |
| D45 | S28 1-1 fast (1127.5, 1789.4) | 8.2 | Streaks. |
| D46 | S37 1-4 fast (463.6, 645.0) | 8.1 | Artefact by the picture. |
| D47 | S23 1-1 slow (1694.5, 330.0) | 8.1 | Star residue. |
| D48 | S29 1-2 fast (1225.5, 90.5) | 8.1 | Asteroid streak. |
| D49 | S29 1-2 fast (339.3, 1339.9) | 8.1 | Asteroid streak. |
| D50 | S33 1-2 fast (640.7, 1316.3) | 12.9 | Star residue in the opening two days, negative later. |
| D51 | S32 1-1 fast (833.4, 1267.9) | 9.1 | Smeared; gains when something bright crosses. |
| D52 | S32 1-1 fast (1962.3, 209.2) | 9.0 | Smeared; asteroid (739) Mandeville crosses. |
| D53 | S27 1-1 fast (54.6, 1006.2) | 8.6 | Broad residue near the CCD edge. |
| D54 | S32 1-2 slow (1311.5, 783.3) | 8.2 | Residue; asteroid (483) Seppina crosses. |
| D55 | S32 1-2 fast (729.9, 123.5) | 8.0 | Two bins carry it; probably a crossing asteroid. |

## How this list was made

- Read: the STATUS files, follow-up records, rules files, reviews, `ADVICE.md` and `FINDINGS.md` on main and `CORRECTIONS.md` on checker, on all branches. The claims "rule first" were compared with `git log`.
- C and D come from the result files (JSON) of all branches: forward peaks that pass the cuts, z 8.0 or more, with no name from the pipeline's list. Every such peak is in A, B, C or D, or is a further sector of one. S2 1-3 slow (1622.7, 1511.5) has z 7.97 and is kept because it was tested. Left out on purpose: 17 unmatched fast peaks of S44 1-1, a test chip in a cloud of Jupiter Trojans; the six strongest are catalogued objects (WIDER.md), the others were not examined. B also holds objects below z 8 that were identified by hand.
- Numbers of the editions of 14:38 and 16:55 UTC are kept; rows that moved stay as pointers. The CSV has one more column than the 14:38 edition, `main_doubt`.
- **For reviewers who work blind:** this page holds results of other sessions. Read it after your own verdict.
- **Not done here:** no image was opened, no orbit was fitted, no outside list was searched again. A mistake in a primary file is a mistake here. Names in B without a number of tests were taken from the branch named.
- Not covered: the Gaia work.
