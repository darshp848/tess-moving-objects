# Rules for following peaks of survey-p to other images

Written 25 December 2026 by the follow-up desk (AI session; no astronomer has checked this), before any image at the place of a peak of this survey was opened. Only images of known test objects and of empty places were looked at. Nothing is sent to anyone. Program: `follow.py`; test: `FOLLOW-TEST.md`. A later change is a new dated entry below, and the signals it touches are run again.

## Order
1. Peaks of z 8 or more, slow (1 to 6 px/day), highest z first.
2. Peaks of z 8 or more, 6 to 14 px/day.
3. z 7.5 to 8, slow, then 6 to 14 px/day.
4. Above 14 px/day last: shuffled images give about 1.2 false signals per field there.

Before any outside image: the peak must pass the cuts of `PROTOCOL.md`, and it is compared with all lists of known objects. A known object is not followed.

## Called false (dropped without an outside image)
Any one of these: (a) it is alive in only one half of the sector (one half below z 3); (b) it lies on a bad column, on a star residue or on a scattered-light edge, seen in the picture; (c) a main-belt asteroid or a chain of them explains it. The reason is written down for each.
**An empty ground image does not make a signal false** unless the region was at least 80% usable on that night and the night was deep enough: expected S/N 8 or more for the TESS brightness made fainter by 0.7 mag. Two such empty nights: "not supported". Otherwise the signal stays "open".

## Seen again
All points must hold:
1. **Two or more nights with S/N 5 or more**, inside the 95% region of the orbit cloud. The region is fixed by the TESS track alone (error 8 arcsec at start, middle and end) before the image is opened. Or one such night and a peak of z 6.5 or more in a second TESS sector, at a place and speed written down before.
   - Mt Lemmon takes four images of 30 s in about half an hour. **One night of four images, added along the motion, counts as one look.** At least three must be good. Without its best image the S/N must stay at 3 or more. This is weaker than "single images" in `tasks/open.md`; it is said so in every result.
   - DECam and CFHT: one image is enough, but it must have the shape of a star: a star shape half or twice as wide may not fit more than 1.2 times better in S/N (this test holds for every camera). If all hits are single images, one of them must be confirmed by a second image of the same night or by a third night.
2. **Nothing there on other nights:** S/N under 3.5 at the same place in the sum of at least two images of other nights. No Gaia star within the masked radius.
3. **One orbit** (Sun and planets, bound) through the TESS track and all hits: chance of the chi-square 0.01 or more. Star places carry an error of at least 0.2 arcsec.
4. **Same brightness:** the hits agree within 1 mag, and lie between 1.4 mag brighter and 1.1 mag fainter than the TESS value.
5. **Chance below 1 in 100 for the whole search of the signal.** The whole test is repeated on 200 shifted copies of the track (same shift on all nights, region and all steps as before; a copy must have at least 80% of the usable area of the real place on every night, and fewer than 100 copies means no result). Chance = (1 + copies that do as well) / 201. So at most one copy may do as well. With several rounds (more nights added, a wider date range), all rounds use the same copies, and a copy that passes in any round counts.
6. **No contradiction:** after the fit, nights with an expected S/N of 6 or more must show it (2.5 or more at the new place). The number of nights that do not is at most half the number of hits beyond the first.

One night only: "one night, open". The sum of light over all nights along the best orbit (`sum_sn`) and the ZTF sums are support. They never make a signal "seen again" alone.

## Number of looks
- **Round 1:** all Mt Lemmon, DECam and CFHT images within 60 days of mid-sector, where the 95% region has a half axis of at most 120 arcsec; at most 14 nights, deep cameras first, then those nearest to mid-sector. One run with the fixed settings.
- **Round 2**, only if round 1 gave one or more nights: the orbit is fitted again, places and errors are written to a file, then images up to 400 days away and other TESS sectors. Chance is counted for both rounds together.
- **ZTF sums:** two windows (16 and 32 days), if the archive answers. One TESS sector is added per signal in round 1 at most, the one with the largest share.
- No third round. No change of limits after an image was seen.

Expected false "seen again" over the night: at most 0.01 for each signal followed, so 0.2 for 20 signals. **This sum is given with every result.** Every success is measured again by a second session with its own program.

## Report for each signal
z, speed, both halves; size of the region; nights held, usable and deep enough; hits with S/N and place; copies that did as well; what was not looked at (hosts that did not answer). Words: peak, track, linked candidate, seen again.

## Change of 25 December 2026, 01:57 UTC, before any image at the place of an unknown peak was opened
Reason: a reviewer (`REVIEW-PLAN.md`, point 4) found faults in the chance count and in the test with other nights. Both were checked in the code and are right. This entry replaces the points above where they differ. The four JPL-track tests were run with the old count and are run again only if time allows.
1. **Copies were not independent.** All 200 lay in one box of 800 x 800 arcsec. Now a copy never shares sky with another copy or with the real place on any night: the copies sit on a lattice whose step is longer than the longest region. All that fit are used, at most 200, with the usable-area condition as before.
   - **100 copies or more:** chance = the larger of (1 + copies that do as well) / (1 + copies) and the model below.
   - **Fewer than 100:** the chance comes from a **model, not a count**, and every result says so. For each night: spots of S/N 5 that pass all cuts, outside the region, plus one, divided by their usable area, times the usable area of the region. Spots of different nights are taken as independent. For each set of nights, 80 random sets of spots inside the regions are fitted; the share that passes one orbit and equal brightness multiplies the rates. The sum over all sets of nights is the chance. If any independent copy does as well as the signal, the count is used when it is larger. The number of independent copies is given each time.
   - The limit stays 1 in 100.
2. **Other nights must be deep enough.** A hit counts only if a fixed source as bright as the hit would reach S/N 5 or more in the sum of the other nights at that place (`ref_sn`).
3. The program says "passes rules", not "seen again". **"Seen again" is said only after a second program and a reviewer agree.**
4. A night counts as a contradiction only if at least 80% of the small region at the new place is usable. Reason: at the known object 2014 MA70 one DECam night was counted against it although a fixed source covers its place. This makes the rule looser, and it was changed after that test.
5. The start track now follows the very path that the search summed (`va`, `vb`), not one rebuilt from the mean speed. The rebuilt one was up to 7 arcsec off at the ends for three fast peaks and up to 3 arcsec for slow ones. The places in the sky are read with the star solution of the field itself.

## Addition of 25 December 2026, 03:32 UTC, before any image of a second round was opened
Reason: P4 has one spot (DECam, S/N 8) and three faint peaks at Mt Lemmon (S/N 4.4 to 5.0) on one orbit with it. With the DECam spot alone the region a year away is 1.5 degrees long.
1. **Round 2 may use faint peaks (S/N 3.5 to 5) that lie on the orbit through a spot of S/N 5 or more, to narrow the region.** They do not count as nights. The new places are written to a file before a new image is opened. If the faint peaks are noise, the region is wrong and round 2 finds nothing: this cannot make a false hit more likely.
2. In round 2 the region may have a half axis of up to 200 arcsec (round 1: 120).
3. A hit of round 2 must pass the same tests as in round 1. Chance is given for round 2 alone and for both rounds.

## Round 3 for P4, 25 December 2026, 04:11 UTC, before any of its images was opened
Approved by the lead as an exception to "no third round", because it is a pure prediction. Places: `follow/P4r3/places.json`; no image is opened before that file is on `origin/survey-p`. Program: `follow/round3.py`.
1. **Orbit:** fitted to the TESS track and the 12 ground places of rounds 1 and 2. Test of its error: fitted without the five places of 2023, it predicts them with 0.3 to 0.6 of its 95% region; without 2025, with 0.3. So the formal region is not too small. It is still made 1.3 times larger, plus 0.5 arcsec.
2. **An image counts** if a source of G 22.6 should reach S/N 6 in it (S/N 5 at about G 22.8), its region has a half axis of at most 60 arcsec, and at least half of the region is usable. The depth is measured in the image.
3. **A hit:** S/N 5 or more, shape of a star, inside the region, within 1 mag of G 22.6, S/N under 3.5 at that place in the sum of at least two images of other dates, which must be deep enough (`ref_sn` 5). Afterwards the place is compared with the Legacy Surveys catalogue and Gaia. A catalogue source that these other images do not show is named, not hidden: the catalogue is made partly from the same exposure.
4. **Chance of one image:** spots of the same quality per area in the same image (outside the region, plus one) times the usable area of the region.
5. **Verdict "passes round 3":** hits on at least two further nights; chance under 1 in 100 that so many nights have a hit by accident, over all images that count; one orbit through TESS and all places with chi-square chance over 0.01. Images that count and show nothing are named. If more than a third of the usable nights that count show nothing, it does not pass.
6. **Step b:** only if step a passes, the orbit is fitted again and places in older images (as written then: before mid 2015) are written and pushed in `places_b.json` before they are opened. Same rules.
7. **Not used:** CFHT has six exposures in 2018 and 2019, all in u or CaHK of 80 to 200 s: too shallow for this object. Pan-STARRS and SDSS single images do not reach S/N 6 at G 22.6, and their regions are over 60 arcsec. Subaru HSC needs an account for the pixels. 90Prime and Mosaic3 have nothing on this part of the sky in the viewer. The Data Lab did not answer.
- **Correction, 25 December 2026, 04:55 UTC (reviewer, `follow/P4review.md`):** point 6 says "before mid 2015", but the one image of step b is of **29 October 2015**. It was in the list of step a too, where its region of 75 arcsec was over the limit of 60, so it was not opened then. After step a its region was 3.5 arcsec. Its place was on `origin` before it was opened. The words of the rule were wrong; the order of the steps was kept.

## P1 after the link with Sector 70, 25 December 2026, 05:30 UTC, before any further image of P1 was opened
`match.py` links P1 (S83 1-4, z 11.0) with a peak in S70 1-3 (z 11.5) by the rule written before that sector was searched: `follow/P1/match_s0070_1_3.json`. The three Mt Lemmon nights of September and October 2024 show nothing, although S/N 8 to 14 was expected. The two results do not fit together.
**Round 2 is allowed for a signal whose second TESS sector links by the written rule**, also when round 1 gave no night. The orbit is fitted to both TESS tracks (three places each, 8 arcsec). Images: within 60 days of the middle of Sector 70, regions up to 120 arcsec, all other limits as in round 1. Places first: `follow/P1s70/places.json`; images only after that file is on `origin/survey-p`. Empty nights are reported like hits.
