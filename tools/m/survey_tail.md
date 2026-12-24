## How it was done
- Pipeline commit `0af6b87`, as `READY.md` names it, in its own worktree. No threshold and nothing in `search/` was changed.
- Fields: the free ones of part B from the middle outwards. The order (`tools/m/order.json`) was written at 12:44 UTC, before any field was loaded. A free field of `FIELDS.csv` that the linking desk named in `NEXT-FIELDS.md` went first, also when it was in part C. Those fields were picked because a peak from another sector should show up there, so they are not a random sample. S28 1-1 was moved forward (15:30 UTC) and S28 1-2 was added from part C (15:53 UTC) for the same reason: peaks of my own S1 fields should show up there.
- Second-epoch fields (sectors after 55) were each run to test one box. They ran at commit `e71511d`. It differs from `0af6b87` only in the loader and in the list of known objects (compared with `git diff`). They are listed apart and are not in the survey counts.
- Joint orbits come from session P's code (branch `linker`). Formal errors only. A review on `main` (`assistant/uncertainty/trail.md`) found that errors of the TESS sky map are partly assumed, with misses up to about 13 arcsec in one place, so the true errors may be larger.
- Known answer first: Sector 19 camera 1 CCD 2 gave the lead's result to the last digit in both speed ranges (12:55 UTC).
- For every unmatched peak of z 7.5 or more: the picture was looked at, comets within 2 degrees and bodies beyond 3.5 au within 12 arcmin were listed, and for fast peaks the reviewer's test for crossing asteroids was run.

## Problems
- S28 1-4 failed once, when JPL Horizons dropped a connection while I had a second query open. The second try went on from the saved steps. After that I kept JPL queries away from the step of a field that asks JPL itself. My helpers and I did send some while images were loading.
- S27 1-4 fast (80, 1174): I first took the steady speed ratio to Saturn as proof of stray light. Control objects show the same steadiness, so it proves nothing. The note was corrected. What remains is a separate stack of the raw rows that shows a band along the columns. The cause is not known.
- The five `depth.sn` numbers in the result files are percentiles, not speed groups. My first status page had this wrong. The limits here use the medians by speed.
- S1 1-1 fast (1338, 471): I first pushed that no fast peak of S28 1-1 joins it, although that test had been cut off by its time limit. I then tested all 67 fast peaks one by one. None fits. The note was corrected at 16:14 UTC.
- Two pairs were first noted as unmatched. Both are published objects (TNO-4 and TNO-11 of Han et al. 2026). Corrected at 16:33 UTC.
- Found on proofreading and corrected at 18:35 UTC: S18 1-2 fast (170.5, 2029.1) is comet 167P/CINEOS, which session K had matched at 15:04 UTC and I had missed. TNO-9 and Candidate-1 were swapped in my notes for S27 1-4; the fits say which is which (chi-square 4.7 and 1.2 for 3, against 236 and 366 the other way). I had called TNO-4 "probably" GCT0112 of SkyDex; a review noted on the lead's list contradicts that. All peaks in the table were then compared with session K's `KNOWN.csv`.
- S28 1-1 slow (526, 1089): I first counted its absence in S1 1-1 against it. The joint orbit with S68 puts it off that CCD. Corrected at 16:47 UTC.
- Some marks were first stamped with an estimated time and were corrected from the machine's clock.
- Three questions to JPL's identification service got no answer in time: S1 1-2 (81, 1340) and (683, 605), S28 1-2 (2039, 1543). For S28 1-2 (127, 1046) only the comet half answered.
- At 14 px/day and more, crossing main-belt asteroids can lift forward peaks and not reversed ones (`ALERT-FABLE.md`). Reversed counts are then too kind. Peaks there with z below 8.5 are not called strong.
- The slow search of the frozen pipeline is known to lose weak sources: it follows up only grid peaks above 6.0. In a test on `methods`, 33 of 46 planted objects of true S/N 6.5 to 7.5 were found, and 42 with a lower floor. My fields have the old floor.
- The 50% limits assume one color (V - T = 0.65) for every object. That number was measured on one object. For A24, V from TESS was about 0.4 mag too bright against DECam.
- Several ground images of pair E were looked at twice, first with other regions, so the later looks are not fully blind. The helper's first test for spread-out light and its difference test were faulty; both are marked so in `m_pairE.md`.
- Between 17:15 and 17:23 UTC the machine ran out of memory and one process was killed. It belonged to the helper for pair E and had used 5.1 GB. The search went on and no result file is incomplete.

- S106 1-2, fast range: 18 forward and 4 reversed peaks of z 7.5 or more. Most lie near bright asteroids and move the way asteroids do. They were not looked at one by one. I first called the two links with S95 (pairs G and H) weak for this reason. Pictures, a measured chance rate and the test for crossing asteroids do not support that word for G, and it was withdrawn for G at 19:01 UTC.

## What was not checked
- Completeness was not measured in these fields. The limits are scaled from one full blind test in Sector 22 camera 1 CCD 4.
- The full known-object check, with objects announced since November 2026, is session K's work (`KNOWN.csv` on `known-desk`). I compared my peaks with its list of 18:35 UTC, and used the pipeline's list and the nearest comets and distant bodies myself. Weak matches there are named in the table or are not clear.
- Pairs G and H: no ground image, no test for camera copies or map errors. Session K has not seen them.
- Ground images were looked at only for A24, A20 and A18. Many listed exposures were not opened. The places of A24 and A20 were measured twice, by two helpers of this session. A18 has no place from the ground.
- I made no test for a copy made inside the camera. Session `safeguards` did (`SAFEGUARDS.md` on its branch): no copy found for A18 (S28, S68) and A20 (S1, S29; one brief flag in S29). It also finds that an e near 1, as for A18, is typical of chance links and rare among true ones. That was written before the third sector of A18 was known to it, as far as its text shows. A24 and S96 1-1 were not tested for copies.
- The errors of the TESS sky map are not in the joint orbits. For A18 they matter most. No TESS peak was stacked with separate code, except S27 1-4 fast (80, 1174).
- Known objects on the CCD for less than 18 days are not in the "Known" column. Missed known objects were named in `STATUS-M.md`, but the reason for each miss was not studied.
- Linking to other sectors is session P's work. I tested the strongest unmatched peaks only, not all of them.
- Peaks between z 6.5 and 7.5 were not looked at one by one.
- The rest of part B that is not in the table was not searched by me. `CLAIMS-*.csv` on the other branches say who did which field.
