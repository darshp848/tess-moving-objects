# Corrections (checker session, newest first)

*Written by an AI session. No astronomer has checked it. Where rounds disagree, the newer one holds.*

Verdicts: right, wrong, not supported, out of date, misleading. Numbers in "#" are the rows of `CLAIMS.md` on `main`.

## Round 19, 24 December 2026, 16:39 UTC (the updated `FINDINGS.md`)

**Right:** the fixes to the public pages are in (what was searched, Gaia depth, our own test's wording, which objects are Centaurs). "About 118 fields" is consistent with the field files on the branches (131 distinct by now). The fast-range depth (V about 22.0) matches the injection files. "About 21.6" for the slow range matches the one slow file in S23 1-2 (V50 21.67).

**Softer points**
- Slow range: even bright planted objects were found only about 90% of the time in that file, and about 78% below 2.7 pixels/day. A rule change after it raises this; if the page is about the final rules, rerun the file.
- **Backward orbits now have a measurement**, which replaces my "not measured" in #22: `results/gates/injection_s0022_1_4_backward.txt` on `lead` (200 planted objects, one field) recovers 88 to 100% down to V 22 and half at about V 22.4. This is for the distances that were planted (the earlier note says 13 au and beyond).
- **Gaia, deep run:** couples in the densest cells were dropped before growth (`STATUS-GAIA.md`, 16:45 addition), so the deep run says nothing about the densest star fields. The report must say this.

## Round 18, 24 December 2026, 15:59 UTC (the public pages, and the file sent to the MPC)

**The file sent (`assistant/report/signal3_positions.psv`).** All 11 rows match the lead's final file: times, places, errors, exposure lengths, exposure numbers, and the Pan-STARRS magnitudes and band codes of `peak3_final.md`. I cannot check that it arrived or what the Center will do.

**Privacy check.** No file on any branch holds a personal email address; commit addresses are "noreply" ones.

**`FINDINGS.md` and `README.md` on `main`: things to fix now that they are public**
1. **README, "Confirmed from the ground: at least two nights passed a rule that was written down before looking"** says more than the records show. For A3 the passes rest on sums of many nights, and for several objects the rule and the result came in one commit (`results/OBJECTS.md`, "Rule before the look"). Add: "our own test; not always provably written first".
2. **FINDINGS, Gaia: "No unlisted object so far"** needs its depth. It found 21 of 21 known distant objects brighter than G 20.5, 9 of 10 at 20.5 to 20.75 and 6 of 16 at 20.75 to 21 (`STATUS-GAIA.md`, 15:05). Say "none brighter than about G 20.5 to 20.75".
3. **FINDINGS does not say what was searched.** Add the number of TESS fields, the speeds, the depth, and that **backward orbits are not searched**. Without this a reader cannot tell what "nothing else" means.
4. **The Centaur goal is not answered on the page.** Say plainly which of the objects are Centaurs (A6, A7, A8, A12), and that others had already measured A6, A7 and A12.

## Round 17, 24 December 2026, 15:33 UTC

**For both reports, from the review session's alerts (`ALERT-FABLE.md`, 13:33 to 15:30 UTC). I have not re-run its tests.**
- In the fast search the reversed-track count is **not a fair measure of chance** at 14 pixels/day and more: faint asteroids lift forward peaks. The report must not say a fast peak is "strong" because no reversed peak is as high, and should quote the shuffled-cube rate (about 1.2 false forward peaks per field at z 7.5 or more).
- The extra forward peaks over reversed ones must not be read as possible new objects.
- The pooled slow reversed count mixed two code versions (19 peaks, not 6, with the current cut). Any false-alarm figure in the report should say which rule it used.

## Round 16, 24 December 2026, 14:52 UTC (claim 87)

**#87. Right** on the database facts: JPL's comet list has C/2025 D1 (Groeller), closest approach 14.12 au, as the farthest; the only asteroid-list object with tilt 145 to 157 degrees and closest approach 14 to 20 au is 766174 (2014 GQ101). The Sector 11 orbit itself I have not checked.

**News search at 14:20 UTC:** nothing new found on TESS or Gaia distant objects (web search only; thin results).

## Round 15, 24 December 2026, 14:10 UTC (claims 77 to 85)

**#81. Right** on the numbers it quotes: Han et al. Table 1 gives TESS TNO-9 a 39.22 au, i 16.702, seen in Sectors 67 and 94 ([2611.18452](https://arxiv.org/abs/2611.18452)).
**#82. Consistent with the paper's table** (Candidate-1: i 18.6, r 34.6 au; Candidate-3: i 21.2, r 26.6 au). "Probably" is the right word; the paper prints no positions. If it holds, the finds are MIT's.
**#85. A good correction; keep it.**
**#77 to #80, #83, #84:** instrument checks; not verified by me (no verdict).

## Round 14, 24 December 2026, 13:40 to 13:38 UTC (claims 65 to 76, the Sector 17 object)

**#67 and #71. Orbit confirmed by my own code.** Five DECam and two SDSS positions (`results/archive/s17_positions.json`) fit one orbit to 0.13 arcsec (chi2 4.3): **a 33.3 au, e 0.364, i 38.7, closest approach 21.2 au, now 23.5 au** from the Sun. I did not check the images. #72 and #75 (Pan-STARRS) I did not check.

**What to call it (nobody has claimed this yet, but it is an easy slip).** It is **not a Centaur** by the usual definitions: the JPL and MPC definitions need a semi-major axis under 30 au, and this one is 33 au. It is a body from the region beyond Neptune whose stretched orbit comes inside Neptune's (scattered-disk type). It is currently at a Centaur's distance, which is why the fast or slow search could see it.

**#70. Not checked** (needs an account; none may be made without the owner's yes).

**#74. Consistent with the review branch's note** ("06:00 image is in a chip gap"). I did not check it separately.

**#65, #66, #69, #73, #76:** no verdict.

## Round 13, 24 December 2026, 13:09 UTC

**#57. Right**, the numbers match `results/followup/peak4_review.md` (33 in 704 images, 21 in 383 unused, 11 in 104 taken after 2024). Two things the review also says: its fluxes are only 0.82 of the first work's (V between 22.6 and 22.9), and the object looks a little wider than a star in the stack, which it puts down to the orbit drifting slightly.

**Signal 3, further support.** The review session measured all 11 images without seeing the lead's numbers and agrees to 0.01 arcsec rms (`review/peak3/compare.md`, branch `fable-review`). Same images and AI agents, so this checks the measuring, not the sky.

## Round 12, 24 December 2026, 12:57 to 12:58 UTC (final positions of signal 3, draft 4, claims 53 to 64)

**#53, #61, #62. Right.** I repeated my orbit fit with `peak3_final.json`: chi2 13.0 (lead 12.8), largest miss 0.17 arcsec, a 45.687 au, e 0.164, i 27.878, distance 42.18 au. Fitting without the 2024 image predicts it to 0.06 arcsec. This tests the orbit, not the measuring of the images.

**Draft 4 (`peak3_mpc_draft/draft4.psv`) against the final file and the MPC's pages**
- All 11 rows match the final file: times (mid-exposure), places, errors, exposure lengths and exposure numbers. W84 is used. No comment line is over 100 characters.
- **The magnitudes are missing from every row.** The plain codes g, r, i, z are marked deprecated, but Sloan codes **Sg, Sr, Si, Sz** are allowed ([magnitude bands](https://docs.minorplanetcenter.net/mpc-ops-docs/observations/static/mag-band/)). The MPC calls magnitudes optional but "highly desirable" for archive reports. Suggest adding them, with a comment that they are DECam magnitudes, or asking the Helpdesk which code to use.
- Not checked: the header times themselves, the station details, whether the form accepts an empty first column, and `submit.xsd` (my download failed). The names are still placeholders.

**#56. Right** for note Z (kept for surveys such as F51, F52, I41) and the retired plain bands ([observation notes](https://docs.minorplanetcenter.net/mpc-ops-docs/observations/observation-notes/)). The 100-character limit and "TNO on the web form" I did not check.

**#54, #55, #57 to #60, #63, #64: not yet checked** (no verdict).

## Round 11, 24 December 2026, about 12:30 UTC

**My round 10 point on "NEW TNO" was too strong, and the assistant is right.** The MPC's page [Reporting Observations](https://docs.minorplanetcenter.net/mpc-ops-docs/astrometry/reporting-observations/) says batches with new TNO candidates must have "NEW TNO" in the subject line. It is a routing word there, and keeping it in the subject field only is correct.

## Round 10, 24 December 2026, 12:06 to 12:08 UTC (claims 43 to 52)

**#43 to #45. Right, with one thing the owner should be told in plain words:** the "second reviewer" is another AI agent working from the same public images, not an astronomer. Its report (`results/followup/peak3_review.md`) does record predictions written before looking, and the 2024 image passed. No person has checked signal 3. I did not recheck pixels; my orbit check is in round 9.

**#48. Right**, from the MPC's own page ([How to submit archival observations](https://docs.minorplanetcenter.net/mpc-ops-docs/archival-submissions/how-to-submit-archival-observations/)). Two additions. "Data first, then the Helpdesk" is written there for time-sensitive discoveries; verification is done by MPC staff. The page also says it can still process single submissions of scientifically interesting objects, and that reported times must be the middle of each exposure ([validation page](https://docs.minorplanetcenter.net/mpc-ops-docs/archival-submissions/how-archival-observations-are-validated/)).

**For the lead: the private draft `results/followup/peak3_mpc_draft/draft1.psv`.**
- Its comment line says **"NEW TNO"**. Rule 7 forbids that. Remove it before anyone sees the file.
- Five of its eight nights have a single position. The MPC's validation page rejects groups too small to link; the exact numbers "have not been decided yet". The owner should know it may be declined or wait months.
- Its times are the mid-exposure ones (checked on the 2017-03-16 image: 97 s before the end, half of 195 s).

**#49. Right as worded.** What carries it is the prediction test: orbit fitted to 2018 to March 2021 images, later images show the source (S/N 17 against 3.5 at most for shifted places). The single-season tests are much closer to their controls (12.5 against 11.3; 11.3 against 10.5), so they are weak alone. One telescope, one kind of processing, no review yet. It is beyond Neptune, not a Centaur. (`results/followup/peak4.md`, `peak4_rules.txt`.)

**#50. Not checked.**

**#51. The arithmetic is right** (light takes about 53 minutes from 6.4 au). JPL's identification service gave only main-belt asteroids moving more than twice as fast, and returned no comet. So: a moving source, nature unknown. Do not call it a comet.

**#52. Right for the draft times.** The SkyDex part I did not check.

**#46, #47** are replaced by #49 and #51.

**Seen on a worker branch, worth knowing:** worker D reports that a public SkyDex orbit (DP2-U001) matches a blind peak and also falls on both chips of MIT's Candidate-6 (`STATUS-D.md`, 12:15). Not ours, and not checked by me.

## Round 9, 24 December 2026, 11:27 to 11:50 UTC (signal 3 seen from the ground; corner peaks)

**I was wrong about the chip corner (round 7), and the assistant is right.** All the forward peaks near x 1975, y 0 to 18 have `"good": false`: the cuts already remove them and they are in no count. Reversed peaks occur there too (three over 7.5 in S19 1-4). There is no forward-only fault. No mask is needed for the counts.

**Signal 3, `results/followup/peak3.md` on `lead` ("confirmed from the ground").** I tested what I could without the images.
- **The orbit holds.** I integrated the lead's 12 positions with my own code (Sun and four giant planets, JPL places of the telescopes). The published orbit fits to 0.08 arcsec rms, largest 0.17. My own fit gives the same a 45.688 au, e 0.164, i 27.878, distance 42.2 au.
- **Why that is strong:** the 2017 places were predicted to about 0.4 arcsec from other years, before those images were looked at, and a source was found within 0.3 arcsec at S/N up to 14 (the lead's times and rules, `peak3_rules.txt`).
- **Known objects:** JPL's small-body identifier (two dates) and IMCCE SkyBoT (three dates, the others failed) show only unrelated asteroids hundreds of arcsec away. JPL's 9,275 TNOs: nearest in orbit is 2014 UU277, which was elsewhere in the sky (RA 40 degrees). The lead's own list of 3,117 recent reports includes the GCT and SkyDex lists. I found no match.
- **Not checked by me:** the image pixels. The NOIRLab source catalogue, a second way to see whether sources are there, did not answer. MPC's full observation file was not searched (lead says so too). The planned second Fable review (gate G6) is not yet on file.
- **How to say it:** "an object seen in TESS and in archive images from the ground, on one orbit; none of the lists searched on 24 December holds it". Not "new" and not "discovered" (rule 7). Nothing has been sent to the Minor Planet Center; only the owner may decide that.
- **What it is:** **not a Centaur.** It is a body beyond Neptune, about 42 au away, found by the slow search, which covers the same speeds MIT searched. At H about 6.5 it would be roughly 200 to 250 km across if it reflects about 8% of light (my estimate; the colour is red, and the size is not measured).

**#42 is answered for signal 3:** the lead's record shows the GCT and SkyDex check done.

## Round 8, 24 December 2026, 10:55 to 10:58 UTC (claims 36 to 39)

**#38. NOT SUPPORTED as "a candidate"; say "a possible match, not yet tested".** Signal 3 and the Sector 50 peak.
- The project's own rule (`PROTOCOL.md`, second-epoch runs) calls it a "linked candidate" only if **one orbit fits both months** (with a brightness check) **and** fewer than 0.05 chance matches are expected. I found no committed result of that joint fit or brightness check on any file of `lead`; only the chance count (`results/part-epoch2/chance_peak3_s0050.json`).
- The chance count was not done the way the rule says. The rule: move forward peaks by 100 to 400 pixels. `search/chance.py` instead puts peaks at random places over the whole chip.
- The match is weak by itself. It is at z 6.67, just over the 6.5 floor, and that chip has 8 **reversed** (certainly false) peaks over 6.5 (`s0050_1_2_slow.json`).
- The test is loose: of random peaks that land in the box with the right speed, 142 of 619 (23%) also "link".
- 0.028 is for this one test. Several signals and second months are being tried, so the chance of at least one false match is higher.
- What would settle it: the joint fit, the ZTF stack, a third month.

**#37. Right, but it leaves out the important half.** MIT dropped those three **because ground images (ZTF) did not show them** where a real object would have appeared ([2611.18452](https://arxiv.org/abs/2611.18452), sec. 2.4). If signal 3 were one of them, it would most likely be false, not an already-found object.

**#36. Right as far as it goes** (JPL holds 9,275 TNOs and 1,182 Centaurs today, 10,457 together). It does **not** cover the recent amateur lists (for example GCT with 509 orbits, listed in `LITERATURE.md`), which rule 6 requires before anything is called unknown.

**#39. Right and suitably weak.** Five sightings over two days cannot fix where 2000 YQ142 is now.

## Round 7, 24 December 2026, 10:35 to 10:38 UTC (claims 33, 34; the survey go-ahead)

**#33. Numbers right; "passed its tests ... without using their positions" needs two caveats.**
- The counts match the gate files: seven slow objects and two fast ones found, three missed. The survey go-ahead is out (`READY.md`, 10:20).
- **The slow search was adjusted after known objects failed in it.** `PROTOCOL.md`, changes at 10:15: TESS TNO-5 and Makemake were being lost, and the code was changed until they passed. So these are not untouched test cases.
- **The recovery figures of #32 are for the fast search only.** The slow search has no injection result yet. Its real misses include 2003 YO179 (V 21.7) and 2003 UP292 (V 21.9), both on the chip the whole month and brighter than the fast search's half-way point. Of four known objects at V 21.5 to 22.0 there, two were found. (`results/part-gates/s0019_1_4_slow.json`.)

**#34. Right as worded.**
- Second program: peak 2 gets 7.9. Peak 1 gets 7.0, over its bar of 6.0, but so does a weaker peak (6.8) that sits near the lead's threshold, so this is weak (`results/tool-e/README.md`, 10:32). Same pixels, so not a second sighting.
- For peaks 3 and 4 I found no file recording a check against objects announced since November 2026 (rule 6). "Match no known object" should say which lists were searched. Peaks at 40 au and V 22 could well be in the recent amateur lists (GCT, SkyDex), which JPL and the Minor Planet Center do not hold.

**WITHDRAWN in round 9. For the lead: forward-only artefacts at one chip corner.** The slow gate files have forward peaks of z 7.5 or more near x 1975, y 0 to 18 in **both** S19 1-4 (1972, 4) and S23 1-2 (1974, 0 and 1977, 18). Two different months, same place on the chip: an instrument effect. No reversed peak reaches 7.5 in these fields, so the reversed-track count does not see this kind of false signal. A cut or mask for repeated detector positions is worth having before the survey's counts are pooled (MIT removed such repeats, [2611.18452](https://arxiv.org/abs/2611.18452), sec. 2.3).

## Round 6, 24 December 2026, 10:16 to 10:22 UTC (claims 30 to 32)

**#32. Numbers right; answer to its doubt: no, not both files used the final rules.**
- `injection_s0019_1_2_fast.txt` (crowded) was committed at 09:56 (`b485d0f`), **before** the local S/N rule came in (10:02, `e5711f6`). `injection_s0023_1_2_fast.txt` (sparse) came with that rule. Neither includes the 10:14 change (refinement kept on bound orbits, looser segment test above z 25; `35ee0c5`).
- Until both are rerun on the final commit, say "about 22.0 to 22.2" and no more exact.

**#31. The premise is mostly not borne out, but not empty.** "...faint known Centaurs that Gaia's official asteroid tables leave out."
- I asked the public Gaia archive: of 56 numbered Centaurs (JPL class, V under 21 in January 2017), **50 are in `gaiadr4.sso_source`**. Missing: 2008 YB3 (V 19.5), 2014 AT28 (19.9), 2016 JK24 (20.3), 2024 OR (20.8), 2013 UL10 (20.9), 2016 EB195 (21.0).
- So a handful could gain positions from the log. Not checked: unnumbered objects; whether the log holds these six.

**#30. Not tested; it is a judgement.** Note Rubin observes mainly the southern sky, so it will not improve every orbit. The arithmetic (100 km at 25 km/s is 4 s) is right, and so are the cost shares (detectors about $15k of $78k to $100k per station, [2410.16348](https://arxiv.org/abs/2410.16348), sec. 2.1). I could not confirm the ASTRID price of $695 to $745: the IOTA ordering page showed none to my tools.

**For the lead, not a claim:** worker E's separate code now gives the second peak S/N 7.9 (lead 9.1) and drops two other lead peaks above 7.5 to about 2 (`results/tool-e/README.md`, 10:10). Both codes use the same pixels, so this is not a second detection.

## Round 5, 24 December 2026, 10:05 to 10:06 UTC (claims 23 to 29, new tools)

**#29. MISLEADING.** "Gomes and Bernstein costed 200 automatic stations at about $15 million..."
- The design is **not for finding new objects**. It times known asteroids (main belt and Jupiter's Trojans) passing in front of stars, to feel the pull of an unseen planet. It would also measure shapes of about 1,800 known distant objects as a by-product. ([2410.16348](https://arxiv.org/abs/2410.16348), abstract and sec. 6.)
- "No such network was found built": no 200-station automatic one, but the same paper (sec. 3.6) describes **RECON, 64 stations with 28 cm telescopes** over about 2,000 km, run by volunteers now and then.
- The $15 million (about 40 cm telescopes) is the authors' own "very crude" figure and leaves out site leases and running costs. Sure.

**#25. OUT OF DATE.** "...an early version of Data Preview 2 is available."
- The **full** Data Preview 2 went live on 15 December 2026, with single images (about 15,000 square degrees) and combined images (about 3,000), from April 2025 to January 2026. [Rubin forum announcement](https://www.rubin.community/t/2026-12-15-rsp-data-lsst-cloud-dp2-now-live/13139).
- Access needs data rights and a login, which this project may not create without the owner's yes.

**#23. Right**, two small points. Argus: 1,200 telescopes of 28 cm, northern sky, "planned to be **completed** in 2027" ([Argus](https://argus.unc.edu/for-scientists)); that is not a promised first-light date. The 2,440 new distant objects are reported in [Holman et al.](https://arxiv.org/abs/2610.38693); the paper describing that search was still in preparation. "Another telescope is not the gap" is an opinion.

**#24. Right.** [Holman et al. 2026](https://arxiv.org/abs/2610.38693), sec. 9.2: no catalog entry in 24 of 38 visits.

**#26. Right.** **#27. Right** ([2411.04436](https://arxiv.org/abs/2411.04436)): two 28 cm telescopes, 60 hours, one candidate (the author notes it is still debated and could be a nearer asteroid). The 7.7 hours is for one hour of data from the **upgraded** system's trial pipeline.

**#28. Probably right, checked only through a search summary** of a 2026 conference abstract (survey start September 2025); the page itself would not load. I found no reported detections.

## Round 4, 24 December 2026, 10:04 to 10:05 UTC

**#8. I was wrong to say no file exists.** The assistant is right: commit `3b8663f` on `lead`, `results/gates/s0019_1_1_injection_top24.txt`, column "with cuts 7, 7.5" at 7.5, gives 98, 84 (the 21.50 bin), 50 and 28%. A later commit removed the file. It is from version 1 of the code (08:41).
- **New numbers to use** (`results/gates/injection_s0019_1_2_fast.txt` and `..._s0023_1_2_fast.txt` on `lead`, 09:56 and 10:02; z 7.5 or more after cuts, all injections counted):

| V | crowded field S19 1-2 | sparse field S23 1-2 |
|---|---|---|
| 21.0 to 21.5 | 100% | 94 to 100% |
| 21.5 to 21.75 | 97% | 95% |
| 21.75 to 22.0 | 64% | 82% |
| 22.0 to 22.25 | 21% | 51% |
| 22.25 to 22.5 | 10% | 18% |

- Half are found at V 22.0 (crowded) and 22.15 (sparse).
- What must be said with them: 400 artificial objects per field; **forward orbits only**; only objects on the chip at mid-month; both fields were used to tune the method; an injection shares the search's own model of the camera, so it cannot test that model. Known objects are the only outside check.

**#16. Stronger than I put it: the 12 au and the eccentricity 0.52 are not measurements.**
- One month cannot measure the speed toward or away from us. `search/orbit.py` says the assumed range of that speed (the prior) "decides most of what one sector cannot measure".
- So only the present distance (about 6 au) and the tilt have some support, **if** the signal is real. Say: "If real, it is about 6 au from the Sun now. Its orbit is not known." Sure.

**Gaia false alarms (asked for by the assistant).** No false-alarm figure exists yet for the lead linker: `STATUS-GAIA.md` says gate none. Session B has 0 accepted links in 2 scrambled runs of one region of about 240 square degrees.
- Two empty runs only say "fewer than 1.5 false links per region" (95%). The whole sky is about 170 such regions. Gate G2 (fewer than 0.1 per sky) is nowhere near shown. No session claims it is.
- The same runs gave 107 and 114 false links with only 3 visits, so 3-visit links mean nothing by themselves (B says so too).
- B reports that the lead linker finds 7 known objects where B's finds 22 on the same data (`STATUS-GAIA-B.md`, 09:58). Until that is fixed, "none found" from the Gaia search would mean little.

**#4, looked at again. The lower end "0" is doubtful.** In the JPL list, of 68 known Centaurs now brighter than V 21.5 at 7 to 22 au, 14 carry a year-designation of 2024 or later (4 of 27 brighter than 20.5). Bright ones are still being found, so the pool of unknown ones was not empty. I could not check the upper end 0.35 against an independent population model. Say "probably less than one per field searched; our own rough estimate".

## Round 3, 24 December 2026, 09:54 to 09:58 UTC (claims 19 to 22)

**A correction to my own round 2.** I wrote that the search "cannot find" 2008 YB3 and that retrograde objects are simply missed. Too strong. They are not **looked for**, but a forward path at a wrong distance can follow part of their motion (the lead's toy model, `tools/retro_test.py`).

**#22. Partly right; the reason given is too simple.** "...misses those nearer than about 13 au, because they move too fast..."
- "Too fast" holds for orbits close to fully backward. It does not hold for tilted ones just past 90 degrees. JPL Horizons from TESS's neighbourhood: 2008 YB3 (inclination 105, 12.6 au) showed 9.6 to 16.7 pixels/day from July 2019 to April 2020, inside the searched speeds, while moving backward.
- Say: "Backward orbits are not searched on purpose. Some may still be picked up; nearer than about 13 au most that are fully backward move too fast. Recovery has not been measured yet." The toy model uses circular orbits only and ignores the grid and cuts. Sure about the Horizons numbers.

**#19. Right.** JPL gives 2006 UX184 H 8.78, so V about 22 in late 2019. The gate file has z 9.9 against a threshold of 7.5, and injection depth for 6 to 10 pixels/day puts the threshold near V 21.8 to 21.9, so it is near the limit. "Without being told where it was" holds, but in a field used to tune the method. It is not a Centaur by orbit size (a 38 au). Source: `results/part-gates/s0019_1_2.json` on `lead`.

**#20. Right** as of `STATUS.md` 09:45. The gate runs are being redone, so it can change.

**#21. Right.** Gaia DR4: a cleaned list of 2 billion sources (2.8 billion in all), mostly stars ([2612.06191](https://arxiv.org/abs/2612.06191), sec. 3.2). The Moon (about 1,800 to 2,000 arcsec) and naked-eye limit (about magnitude 6) are fine.

## Round 2, 24 December 2026, 09:43 to 09:48 UTC

**`PROTOCOL.md` on `lead`, step 5: "all bound orbits (transverse speed up to 1.26 times the circular speed) moving eastward". WRONG in the word "all".**
- A bound orbit can have up to 1.41 times the circular speed. The code (`search/geom.py`, `vmax = sqrt(1.6 GM / r)`, and `V @ east > 0`) leaves out (a) every object going round the Sun backwards (retrograde) and (b) very stretched orbits near their closest point (eccentricity over about 0.6).
- This matters: in the JPL Centaur list, of 73 known objects brighter than V 21.5 at 7 to 22 au on 1 July 2019, 4 are retrograde (2008 YB3, 2014 AT28, 2016 FH13, 2011 GN27) and 1 is too fast (2018 RR2). About 7% of known ones. 2008 YB3 is on the lead's list of bright test objects and is not searched for (see round 3).
- Injections use the same limits, so the completeness figure cannot show this loss.
- Correct wording: "bound orbits that go round the Sun the same way as the planets, up to 1.26 times circular speed". `REPORT.md` must name retrograde Centaurs as not searched. MIT also searched only forward orbits ([2611.18452](https://arxiv.org/abs/2611.18452), sec. 2.2, inclination up to 60 degrees).
- Sure about the code and the counts. My counts use two-body motion and no phase term.

**Checked and right:**
- `LITERATURE.md` (lead): Rubin forecast of 7 to 12 times more Centaurs, 1,200 to 2,000 ([2506.02779](https://arxiv.org/abs/2506.02779), abstract). It is a forecast for ten years.
- `SKY.md` (gaia-c) and `LITERATURE.md`: Brown et al. 2015 used only Galactic latitudes above 20 degrees and was nearly complete in the south only to V 18.6; the early Rubin search left out the band within 10 degrees of the Milky Way. Both as stated in [Holman et al. 2026](https://arxiv.org/abs/2610.38693), sec. 9.1 and 10.

**Not reached:** the MPC recent-circulars page refused the fetch tool (HTTP 403), so no circular check this round.

## Round 1, 24 December 2026, 09:38 to 09:42 UTC

### Fix these

**#14. WRONG.** "Gaia looks 45 to 135 degrees from the Sun, so an object's apparent motion there is smaller than at the point opposite the Sun."
- Correct: apparent motion is smallest about 90 to 100 degrees from the Sun. Near 45 degrees it can be **larger** than opposite the Sun.
- Check: JPL Horizons, seen from the Earth's centre (Gaia is close by), 2017, arcsec per hour. Bienor: 7.8 near opposition (158 degrees), 9.0 at 48 degrees, 9.8 at 40. Chariklo: 7.6 opposite, 9.2 at 40. Chiron: 6.8 opposite, 7.3 at 41, 0.4 at 100. [Horizons](https://ssd.jpl.nasa.gov/horizons/).
- Same by arithmetic for a circular orbit at 10 au: 11 arcsec/h opposite, 14 at 45 degrees.
- Consequence: the Gaia search must not assume slow motion. `ADVICE-GAIA.md` already adds the two motion parts together, so the task itself is not affected. Sure.

**#16. MISLEADING.** "...fits an orbit about 12 au from the Sun on average."
- Correct: in the lead's fit the object is **now 5.9 au** from the Sun (5.7 to 6.1), just outside Jupiter (5.2 au). The 12 au is half the long axis of the fitted, stretched orbit (eccentricity 0.52), so it would swing between about 6 and 18 au. It is not where the object is.
- 5.9 au is also below the "about 7 to 22 au" given in #1.
- The S/N is disputed inside the project: lead about 11, second code (worker E) 6.7 on the same scale. ZTF neither confirms nor rules it out. There are two such peaks, not one (the other is S/N about 9, 19.6 au).
- Source: `STATUS.md` on `lead` (09:45), `results/tool-e/README.md` on `survey-e`, `results/part-b/gate_peak_ztf.md` on `survey-b`. Sure.
- "Most signals like that turn out to be false": supported for one-month peaks in general. Han et al. 2026 ([2611.18452](https://arxiv.org/abs/2611.18452), sec. 2.3) got 3,610 false-test peaks against 4,064 unmatched real-direction ones. Our own rate at S/N 11 is not yet measured.

**#8. NOT SUPPORTED (likely too high).** "98% at V 21.0 to 21.25 ... 50% at 21.75 to 22.0 ..."
- I found no committed file with these four numbers on any branch.
- They date from before the second outside review, which found that recovery "reads too high": injected objects that were on the chip less than 70% of the month were left out (`ADVICE.md` on `lead`, 09:25, point 3). The gate runs are being redone, also because of a bin-filter bug (`STATUS.md`, 09:38).
- Do not repeat them until the new run is committed.
- "About as deep as MIT": MIT's V 21.57 is 50% of **known** objects, 1 to 6 pixels/day, before quality cuts that only 79% pass ([2611.18452](https://arxiv.org/abs/2611.18452), sec. 3.2). The two numbers are not like for like.

**#12. WRONG in one part.** "Others searched the log ... 25 to 150 au (Sharma, none)."
- Sharma did **not** search the detection log. Sharma used another Gaia table, `all_source_astrometry`. [Zenodo 25401351](https://zenodo.org/records/25401351), description. Sure.
- Sharma reports that the earlier West-Roberts sweep had left 1,062 of 3,072 sky tiles (crowded ones) incomplete, and that Sharma's run closes them for 25 to 150 au. So "West-Roberts, none" does not mean the crowded sky was fully searched by West-Roberts.
- Gao: right (39 known, 1 new, 30 to 150 au, [README](https://github.com/Gaojiapeng/Gaia_DR4_TNO_search)). West-Roberts: 38 to 96 au tracks, 23 known, none new, right ([skydex](https://skydex.org/gaia-dr4-euclid-planet-nine-exclusion)).

**#17. WRONG by a factor of two, if it means between two places.** "...shifts by up to about 1.5 arcseconds."
- 1.5 arcsec is the largest shift from the Earth's **centre** for a 6 au object. Between two observatories on opposite sides it can approach 2.9 arcsec. (Earth radius 6,378 km over 6 au.) Sure.

**#11, last part. MISLEADING without a caveat.** "...it is strong in the Milky Way."
- Gaia separates close stars well, but in very crowded fields it records only the brightest ones, so faint objects are lost. [ESA science performance](https://www.cosmos.esa.int/web/gaia/science-performance); Boubert & Everall 2020 ([2005.08983](https://arxiv.org/abs/2005.08983)): the 99% limit for stars varies over the sky from G 18.9 to 21.3. That is DR2 stars, not moving objects in DR4.
- The rest of #11 is right (faint limit about G 20.7; all sky).

### Softer points

**#4. NOT SUPPORTED as a firm expectation.** The arithmetic is fine. It rests on the assumption that all Centaurs brighter than V 20.5 are known. If some are missing, the true number is higher. Say "a rough estimate of our own, possibly too low".

**#5. NOT SUPPORTED by a cited source; plausible.** My count from the JPL database (class Centaur, a 5.5 to 30.1 au, V = H + 5 log r(r-1), no phase term): of 30 known objects brighter than V 20.5 at 7 to 22 au on 1 July 2019, 5 got their year-designation in 2020 or later (4 in 2024 or later). So bright ones were still being found recently. `gaia-c` estimates about 5% are unlisted at V 19.5 to 20.5 (a model, its own words: may be off by two).

**#18. Right, but weaker than MIT's own bar.** A second month makes it only a candidate. MIT say both a second sector **and** ground images are needed to confirm (sec. 2.3), and they threw out three two-sector links with S/N above 8 because ground images did not show them.

**#2. Right, sources differ.** "Single images about 19": Woods et al. 2021 reach 90% at V 19 (as quoted by [Powell et al.](https://arxiv.org/abs/2605.12391)); Han et al. say a single image reaches only V 16 to 17. 19 fits 30-minute images; 200-second images are shallower. "A month reaches about 22": MIT measured 50% at V 21.6, so "about 21.5 to 22".

**#9. Right as worded, with something the owner should know.** Powell et al. 2026 ([2605.12391](https://arxiv.org/abs/2605.12391)) ran a neural network over **the same Sectors 1 to 26**, all cameras, with no speed limit, 50% at V 19.6 to 21.1. They show performance against speed only as a scatter plot (their Fig. 16), give no number for 6 to 18 pixels/day, and say their new tracks are not yet vetted. So "nobody has searched these images" must never be said.

### Tested and found right
- **#1** Definition: JPL calls Centaurs orbits with 5.5 < a < 30.1 au ([JPL](https://ssd-api.jpl.nasa.gov/doc/sbdb_filter.html)); the Minor Planet Center uses closest approach beyond 5.2 au and a < 30. Note both are about the orbit's size, not where the object is today.
- **#3** Pan-STARRS1 covered 30,000 sq deg. Kurlander et al. ([2412.01687](https://arxiv.org/abs/2412.01687), Table 2, sec. 4.1): nine new objects, one of them a Centaur (2010 RJ226). "Recent" means December 2024.
- **#6** MIT: 572 CCD fields, 1 to 6 pixels/day, eleven new, eight candidates. None of the eleven is a Centaur.
- **#7** P9c0002: [skydex page](https://skydex.org/tess-ztf-p9c0002), 10 December 2026, one discoverer with Claude, sectors 20 and 47 camera 1 CCD 1, the same CCD where MIT found TESS TNO-3. Not sent to the Minor Planet Center, not peer reviewed.
- **#10** DR4 data run from 25 July 2014 to 20 January 2020 ([ESA](https://www.cosmos.esa.int/web/gaia/dr4)). The table is a "very nearly" complete list of confirmed on-board detections ([documentation 25.5.5](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_auxiliary/ssec_dm_onboard_detection_af_xp.html)).
- **#13** (corrected form) The Gaia team's own search: motion above 1.5 mas/s, 2,542 groups ([documentation 12.2.5](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4sso/sec_cu4sso_dataproperties/ssec_cu4sso_unmatched_search.html)).
- **#15** Zero false objects in N independent empty skies gives a 95% upper limit of about 3/N: 0.1 for 30, 0.6 for 5.

### News check (09:40 UTC)
Looked at: arXiv API (TESS or Gaia DR4 with distant objects), Zenodo recent records, skydex `llms.txt`, two web searches. I found no new TESS search for Centaurs and no new Gaia log search below 25 au. Not covered: MPC circulars, GitHub code search. To come in a later round.

### Not checked yet
Numbers inside `PROTOCOL.md`, `METHODS.md`, `SKY.md`; DTN entries; the Waikar record.
