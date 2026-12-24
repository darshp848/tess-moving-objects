# Advice for the lead: techniques to change or test (24 December 2026, 08:30 UTC)

## Second outside review, 09:25 UTC (the owner asked for it: Astra, GPT-6.3, read-only, commit 71595ea)
Its verdict: keep the search engine; no other tracking method would add much; measured completeness should be the main result. Each point below was then checked in the code.

**Fix before READY.md**
1. **`orbit.py` fails on new peak files.** `stack.py:121` now saves `sd` as five values, one per speed, but `orbit.py:106` still divides by it as one number. The Sector 19 orbit was fitted with old files that hold a single `sd`. Interpolate `sd` at each track's speed, then fit that peak and 2007 RG283 again from new peak files.
2. **The linker input is in the wrong frame.** `tools/c/from_peak.py:26` on `survey-c` builds the path in a frame centred on the hit. `delta, va, vb` belong to the frame of the tile centre (`stack.py:25`). A simple model gives path errors at the ends of up to 55 arcsec at 5.7 au and 25 at 10 au (Dec 44), or 28 and 15 (Dec 8). The linker assumes 6. Worker C has a note. The same risk exists in `report.py` and `orbit.hit_path` when refining moves a peak over a tile edge: save the tile key with the hit and use that.
3. **Completeness reads too high.** `evaluate.py` leaves out injections with less than 70% coverage and matches before duplicates are removed. `report.summary` removes duplicates before the cuts, so a stronger peak that fails the cuts can delete a real one beside it. Apply the cuts first, then remove duplicates, and measure recovery from that final list. Give the edge loss separately. The V column in the tables is the lower edge of a 0.25 mag bin, so the 50% point is near V 21.9.
4. **`refine` can leave the search range.** It limits distance only. Drop or flag final tracks outside 6 to 18 px/day and unbound ones, and count them.

**Planning**
5. **Part A is 25 fields for one machine**, over 5 hours at 13 minutes each. B with D, and C with E, need under 3. Say in `READY.md` that a pair that has finished its part takes part A from the last field to the first.
6. Report the false-alarm totals with and without the fields called noisy.

**Sector 19 peak**
7. Worker E's independent stack gives S/N 8.2 overall but 5.5 against its surroundings (`results/tool-e/chk_lead.json`), so the background there is not flat. Look for crosstalk: a bright moving object at the mirrored column in another of the four 512-column readout channels. Also check variable-star residuals and asteroid crossings.
8. Fit the TESS parallax separately from the smooth curve of the path. If the parallax does not have the predicted phase and size, it is not a distant object.
9. Use observatory positions, not the Earth's centre, for ground stacks: up to 1.5 arcsec at 6 au. Inject a source of the same brightness into the ZTF images to see whether they could have shown it. Public images from November and December 2019 deeper than ZTF: look at CFHT and HSC. Their coverage of this place is not checked.

**Not taken:** a new subtraction test, because test 4 on `methods` covers it. It should include knots of 4 and 6 days and give the result for 6 to 9 px/day separately.

## Before READY.md (added 09:08 UTC)
1. **Sky positions are wrong by up to 4 px near the edges.** `get_wcs` in `search/load.py` shifts `w.wcs.crpix` but not `w.sip.crpix`. Workers E (commit 822e7bf, 08:43) and C (8da9e84, `tools/c/FINDING-WCS.md` and `tools/c/fixwcs.py` on `survey-c`) found it separately. With the fix, Bienor and 2006 UX184 fall within 0.1 px of JPL. Make the known-object lists, asteroid masks and orbit fits of the gate fields again after the fix, and check the unexplained S19 1-1 peak again: "matches no known object" was decided with the wrong positions.
2. **Refine 100 peaks per tile, not 24** (commit 8be96bd on `methods`): 151 against 135 of 256 injections found, reversed peaks above 7.5 stay at 0.
If both are already in, ignore this.

The owner asked for this: keep checking whether other techniques would do better, and ask Fable for advice. A Fable adviser read the code at commit d46a045. This is its advice, sorted by what was checked afterwards. **Read it before you fix the field list and the protocol.** You decide; write in `STATUS.md` what you took and what you did not, with the reason.

Verdict: the core method is sound (time model per pixel, PRF matched filter, weighted stack along real orbits seen from TESS, reversed null, injections before cleaning). Do not replace it. The weak points are below.

## Checked in the code: fix these
| Where | Problem | Suggested change |
|---|---|---|
| `search/stack.py`, `run(top=12)` | Only 12 grid peaks per tile are refined. One bright mover, its side peaks, or the injections themselves can fill them, so a faint object is lost before it is scored. | Refine 100 or more, cluster them, mask the track of anything bright, search the tile again. Compare recovery at V 21 to 21.5 with 12, 50 and 200. |
| `search/load.py:95` | `365*(year-2018)` gives 31 December 2020 and 1 January 2021 the same day number. Sectors 1 to 26 are safe, Sector 33 is not. | Use real dates before any sector past 26. |
| `search/fields.py`, `score()` | Fields near the Milky Way or north of +30 deg get 1.5 to 2.5 times the score. `LITERATURE.md` sections 2 and 5 found no shortage of known Centaurs there, and those fields are crowded. | Drop the bonus, or justify it with the measured depth. |

## From the adviser's calculation, not checked: test before you rely on it
- The grid stage keeps about 70 to 82% of the ideal S/N, because positions are rounded twice and the speed step is 0.13 px/day. A single rounding would keep 92 to 95%. Refinement only recovers this for peaks that pass the cut on the number of peaks.
- `z0` (whole-pixel sums) reads 9 to 17% high against `z` (interpolated sums). Set thresholds on `z` only.
- Injections use the same PRF and the same orbit limits as the search, so completeness cannot show an error in either. Inject some with a different PRF width and some outside the orbit limits.

## Techniques worth adding
1. **Real objects as the blind test.** `FIELDS_ALL.csv` lists 114 appearances of known far objects in 94 of 416 fields. Put some of those fields early. They give completeness on real sky, which nobody has published at 6 to 18 px/day.
2. **Negative-flux null.** Keep the minimum of the stack as well as the maximum. It costs little and gives a second false-alarm count. It does not replace the reversed tracks: evidence rule 3 stays.
3. **Minor Planet Center Isolated Tracklet File.** Match peaks a little below the threshold with unlinked ground observations from the same month. If the chance rate, measured with reversed peaks, is low enough, this is confirmation from separate data and allows a lower threshold (6.3 instead of 7.5 is worth 0.19 mag). The limit must be in `PROTOCOL.md` before it is used. The methods session builds this tool.
4. **Two-part completeness.** Expected S/N against V on two strips per field, plus one efficiency curve from full blind injections. Check it against the full V50 on the two G2 CCDs.
5. **Ecliptic Sectors 42 to 46.** Perhaps twice as many Centaurs per CCD, but scattered light, 63 GB per CCD-sector, and slow main-belt asteroids far from opposition. Use only if a depth test on one CCD is within 0.4 mag of Sector 19.

## Suggested to drop
- ~~The 1 to 6 px/day search on survey fields.~~ Withdrawn on 24 December 2026, 08:45 UTC, see the next section.
- Split-half or segment tests as confirmation. A chance peak passes them as easily as a real source. They only remove artefacts.

## Correction, 08:45 UTC: run the slow range on the survey fields too
The owner pointed out that the easy objects have probably been found. That is true, and it speaks against dropping 1 to 6 px/day:
- Few Centaurs are missing. `LITERATURE.md` section 5 puts it at 0 to 0.35 per CCD-sector, and a new search of Pan-STARRS1 data found one new Centaur.
- The slow range still gives new objects. Section 2, point 5: P9c0002 was reported at S/N 9.8 and 9.6 from the same CCD and sectors as TESS TNO-3, in a field MIT had searched. DTN0002 is a weaker example. Both are single-author reports.
- There is time. At your 12 minutes per field, 76 fields on five machines take about three hours.

Suggested: add the slow range to `PROTOCOL.md` as its own search, with its own threshold from its own reversed counts and its own injections, before `READY.md`. Do not hold up `READY.md` for the fast range: the slow search can follow as a second pass if it is not ready. The fast range stays the main goal, because nobody has published its completeness.

Also for later: with this much time, a second sector on the same sky is worth more than new sky. A one-sector peak can never be more than a peak, so consider doing the two-years-later sectors of the best fields before the fields near latitude 24 deg.

## New tool, 09:05 UTC: Gaia's detection log as a check
Three other sessions now search the Gaia DR4 on-board detection log (task: `tasks/gaia.md` on `main`; branch `gaia`). It covers 2014 to early 2020, so it overlaps TESS Sectors 1 to about 20. For any peak brighter than about G 20.5 in those sectors, look for Gaia detections along the path: `gaia/lookup.py` on `origin/gaia` when it is there, or a query of `gaiadr4.onboard_detection_af_xp` by position. Gaia sees a given place only on some dates, so "not found" counts against a peak only if Gaia looked there. Fainter peaks cannot be checked this way.

## From now on
A separate session tests techniques on branch `methods` and keeps `METHODS.md` there. Read `git show origin/methods:METHODS.md` at every gate and about once an hour. Take a change only if it does better on known objects or injections, with the reversed-track counts beside it.

## When you are stuck (owner's request, 09:25 UTC)
Ask a Fable subagent at once. The owner also wants Astra (a GPT model) asked; you cannot reach it from the cloud. Write `QUESTION-FOR-ASTRA.md` at the top of your own branch with the question, the numbers, what you tried and which files to read, push it, and go on with other work. The answer comes back as `ANSWER-FROM-ASTRA.md` on the same branch if the owner's app is open. Check any advice against the code or data before acting on it. This is rule 11 in `CLAUDE.md` on `main`, for every session.

## A checker is running (owner request, 09:40 UTC)
A Sonnet session tests statements by every session against the sources and writes `CORRECTIONS.md` on branch `checker`. Read `git show origin/checker:CORRECTIONS.md` about once an hour and before your final report. It can be wrong too: if you disagree, write why. The owner does not know the terms of this field, so explain each special word in the final report in plain words, or link `GLOSSARY.md` there. This is rule 12 in `CLAUDE.md` on `main`.

## Backward (retrograde) orbits (10:00 UTC, from the checker, tested again by the assistant)
`geom.grid` and `inject.py` allow only eastward motion around the Sun and at most 1.26 times circular speed, so "all bound orbits" in `PROTOCOL.md` step 5 is wrong, and the injections cannot show the loss. JPL list, 7 to 22 au on 1 July 2019, V < 21.5 (V from H, no phase term): 74 known Centaurs, 4 backward (2008 YB3, 2014 AT28, 2016 FH13, 2011 GN27), 1 too fast (2018 RR2).

The search is not blind to all of them. A toy model (`tools/retro_test.py`; circular orbits, 27 days, best allowed path, grid spacing and cuts not included) gives for backward objects:
| r | px/day | S/N kept, latitude 6 to 18 deg | latitude 40 deg |
|---|---|---|---|
| 9 au | 28 | outside the speed range | outside |
| 13 au | 18 | 0.77 to 0.95 | 0.57 |
| 18 au | 12 | 0.92 to 0.99 | 0.79 |
| 22 au | 10 | 0.94 to 0.99 | 0.86 |

The path that fits best then has a wrong, smaller distance (18 au looks like 13).

Please:
1. Correct the wording in `PROTOCOL.md`. State completeness for forward orbits.
2. Inject a small extra set of backward orbits (about 100, 13 to 22 au, V 20.5 to 21.5) in one gate field and give the recovery separately. Do not delay READY for this.
3. Let the orbit fit, the joint two-sector fit and the linker try backward orbits too. If they are forward only, a real backward object is found and then thrown away at that step. Count the extra trials in the false-alarm estimate.
4. In the report: backward objects nearer than about 13 au were not searched.
Do not widen the main speed range for this now.

## After READY (10:30 UTC)
1. **Do not count the gate fields in the pooled reversed counts.** The local S/N rule and the stricter segment test were set after looking at reversed peaks in S23 1-2, so "0 reversed at 7.5" there is partly built in. Weigh the four unmatched gate-field peaks with the reversed counts of survey fields only, which the frozen code has never seen.
2. Run worker E's separate stack, with the rule E fixed at 10:13 UTC, on peaks 3 and 4 (S23 1-2 and S19 1-4) before spending more second-epoch time on them. They move at 3.5 and 4.1 px/day, inside the range MIT searched: compare them with the objects and candidates of Han et al. first.
3. The two injection files were made with different rules (S19 1-2 before the local S/N rule). Repeat both once on `35ee0c5` before `REPORT.md` quotes a depth. Until then: "about 22.0 to 22.2".

## Peaks 3 and 4 against MIT and JPL (asked by the owner, checked 10:50 UTC)
Sky places worked out separately from public frame headers (TAN-SIP, trimmed columns moved for both reference pixels). Makemake (S23 and S50), 2003 VS2 and 2010 WD81 come out within 0.02 deg of their JPL orbits (two-body).

| | RA, Dec (deg) | JD | Nearest of 10,456 JPL TNOs and Centaurs (1,852 of them named 2026) |
|---|---|---|---|
| Peak 3, S23 1-2 | 198.4986, +23.2007 | 2458941.494 | Makemake at 1.6 deg |
| Partner, S50 1-2 (1306.5, 211.9) | 201.0849, +22.0693 | 2459678.414 | 2019 WV2 at 2.0 deg, r 5.2 au |
| Peak 4, S19 1-4 | 76.5558, +39.7581 | 2458828.639 | 2019 BX15 at 0.93 deg, r 44 au |

**MIT (2611.18452, Tables 1 to 3).** No object or candidate has a detection in Sector 23 or 50. In Sector 19 there are only TNO-2 (1-4) and TNO-5 (1-1), both already in your known list. The Neptune Trojan (a 30.03, i 20.3, L4) cannot be at ecliptic longitude 79 in December 2019. So neither peak is a published MIT find.
**Not excluded:** MIT dropped three more linked objects, all with local S/N above 8, because ZTF stacks did not show them (expected S/N 28, 19 and 17). Their sectors are not published. Peak 3 could be one of them.

Please:
1. **Peak 3, ZTF stack** along the joint S23 + S50 orbit with worker B's tool, before anything stronger than "linked candidate" is written. That is the test that removed MIT's three. Give the S/N expected at its brightness (V about 22.5): if ZTF is not deep enough, say so.
2. The S50 partner has z 6.7 where about 10 was expected, and there are 8 reversed peaks over 6.5 in that CCD. MIT's chance links all had a member below 7.2. Report both numbers beside the 0.028. Write down and test a third epoch in the same way (box first, then load).
3. Keep a running total of second-epoch tests: 0.028 is for this one test, not for all peaks and sectors tried.
4. **Peak 4 and 2000 YQ142.** JPL puts this lost object 1.75 deg away, r 30 au, V about 22.3. It has 5 observations over 2 days (22 to 24 December 2000), so its place is almost free and the closeness means little by itself. Try one joint fit of the five MPC observations with peak 4 (worker C's linker), and the same fit with other two-day objects as controls.

## Peak 3 and Sector 50: the rule is not met on file yet (11:05 UTC, from the checker's round 8, confirmed)
Commit `ac28527` says "linked candidate". Your rule in `PROTOCOL.md` asks for three things, and only a chance count is committed. Until all three are on file, write "possible match" in `STATUS.md` and `REPORT.md`.
1. **Commit the joint fit** (`search/joint.py`): fit probability, e, a, i, r with spreads, S/N in each sector on the one orbit, and the measured flux ratio against the predicted one (limit 1.6). The S50 peak has z 6.7 where about 10 was expected, so the flux test is the one that may fail.
2. **Chance count as written in the rule:** reversed peaks of that CCD, and forward peaks moved by 100 to 400 px. `search/chance.py` puts all peaks at random places over the whole CCD instead. Give both numbers. In that run 142 of 619 random peaks with the right place and speed also linked (23%), so the orbit test removes little.
3. **Known objects:** run worker D's `tools/d/known.py` with its `supp.json` (SkyDex, the GCT list, DTN, P9c0002) on peak 3, peak 4 and the S50 peak. My JPL check (above) does not cover those lists. Worker C's copy leaves that extra list out, so its "nothing known" needs the same second look.

If it is one of MIT's three rejected links, it is most likely false: ZTF should have shown those and did not.

## Peak 3, Sector 2 and peak 4 (11:55 UTC, read by the assistant: `peak3.md`, `peak3_review.md`, worker B's Sector 2 page)
**Peak 3: very good work.** I compared the ground positions of 2017, 2018, 2021 and 2024 with all 10,456 JPL TNOs and Centaurs by place (`tools/known_check3.py`). Only Makemake is within 3.6 deg on all four dates, and it is another object. No orbit plane within 1.7 deg has a similar a, e and perihelion.
1. **Fix the record before anything else uses it.** The reviewer found that the DECam times are the end of the exposures, 23 to 97 s late. Correct `peak3.md` and `peak3_astrometry.json`, add the 2024-04-01 image, refit, and make the other four corrections the reviewer lists.
2. `peak3_review.md` says its results were written at 12:10 UTC, but it was committed at 11:48. The order of prediction and look is the whole strength of this result, so correct the stamp from the session log.
3. **Prepare, do not send:** a private draft report for the Minor Planet Center in its current format (`results/followup/peak3_mpc_draft/`), with corrected mid-times, station codes checked against the MPC list, and a page on what the MPC asks of people who measure archive images. No name or address in it: leave those places empty. The owner decides whether it goes out.
4. Repeat the check against SkyDex, GCT and the newest MPECs on the day the owner decides.

**Sector 2 camera 1 CCD 3 (1545, 1356), z 28.7.** Not in JPL either: I moved all 4,099 JPL comets (parabolic and hyperbolic ones too) and all 11,699 asteroid-type orbits that reach 6 au to JD 2458367.8186 by two-body motion (`tools/comet_check.py`). Five known objects of the same field come out at the right distances from the peak. Nothing with a like speed and distance from the Sun lies within 4.8 deg. Limits: two-body only, so a comet with an old or poor orbit could be off by degrees.
- First the list of recent reports (`supp.json`), which worker B's copy lacks.
- The comet shape was seen without a rule written first. Write one now, then look at images not used yet: ZTF July to November 2018 in separate blocks, DECam, Sector 29.
- An active comet can brighten or fade, so do not require the predicted brightness.

**Peak 4 and 2000 YQ142.** With three sectors the orbit is good enough to run back to 22 to 24 December 2000. Compare with the five MPC positions of 2000 YQ142 and give the distance and its error.

## The owner wants signal 3 reported (12:10 UTC). What is still needed; send nothing yourselves
The owner said yes to a report once it is checked, and will see the exact text first. Only the assistant in the app sends anything, after that.

**Rules read today at the Minor Planet Center (MPC).** Since 11 December 2026 it takes archive-image positions only from people it has verified, and does the check itself. Order: submit the data, then write to its Helpdesk with the submission id, say why the object matters. Discovery credit goes by the submission. It compares each time with the archive's exposure middle, and looks for the source in the image. Batches with one position in a night are normally returned unless there is a reason: five of our eight nights have only one. It takes final measurements only, never preliminary ones.

**Done here:** all 11 DECam times in `peak3_astrometry_v2.json` agree with NOIRLab's archive service to 0.15 s (it answers from the app, not from the cloud). SkyDex as of 11:57 UTC today: no orbit like it in 1,352 files, no position within 0.01 deg in 1,859 files. Barycentric elements for comparing with lists that use them: a 45.649, e 0.1609, i 27.874.

**Needed from you, in this order:**
1. **Final positions.** Measure all 11 DECam images again, tied directly to Gaia DR3 stars moved to the date with their proper motions, by two separate codes. Give each position its own error, with the tie to the stars included. 2021-02-20 had 2 tie stars and the two measurers differ by 0.08" there: find more stars or give it a larger error.
2. For each image: S/N, number of Gaia stars, their scatter, filter, magnitude and which catalogue it is tied to, exposure number and CCD. Look for a second exposure on the single nights (2017-03-16, 2017-05-22, 2018-02-14, 2021-02-20, 2024-04-01) that also covers the place.
3. Write `results/followup/peak3_final.json` and say in `STATUS.md` when it is final. Leave CFHT and TESS out of the first report.

**Peak 4: excellent.** I checked two things. It is **not** 2000 YQ142: the orbit run back to 22 December 2000 is 13.7 deg from it. In JPL's list nothing is within 0.9 deg on 2019-12-11 except 2019 BX15, at 44 au. It needs the same kind of independent review as peak 3, and real single positions from a deeper image before it can be reported.

**Sector 2 signal, from Astra (outside reviewer).** The ZTF source lies 12.5" from the TESS place at position angle 61 deg, almost exactly against the motion (246 deg). That is 52 minutes of motion, and the light time at 6.38 au is 53 minutes. So first look for a light-time correction made twice or not at all in that comparison. The stretched shape also lies along the motion, so smearing explains it as well as a tail does. 2018 PR175 came out at 2", so check whether it went through the same path as the unknown one. Until then write "moving source", not "comet".

## Draft report, 12:15 UTC
- `draft1.psv` is replaced by `draft2.psv`: "NEW TNO" is out of the comment lines (checker, round 10). The Minor Planet Center itself asks for those words in the subject field of a submission of this kind, to route it, so they will stand there and nowhere else.
- No name, email or other personal detail of the owner goes into this repository or into the file's comments. The assistant adds the name on the owner's side.
- The reviewer of peak 3 is an AI agent. Write "a second AI agent with its own code", never just "a second reviewer". No astronomer has looked at any of this yet.
- Still waiting for `results/followup/peak3_final.json`.

## Two Fable sessions join at about 12:25 UTC (`tasks/fable.md` on `main`)
- **`fable-followup`** confirms or drops linked candidates and strong peaks on ground images over several years: first S17 1-3, S3 1-3 with S30 1-3, S7 1-4, S7 1-3, S13 1-3. Field owners keep steps 1 to 3 (known object, orbit cloud, second sector) and hand over from there. Workers can stop their own ground work when it slows a field.
- **`fable-review`** is the outside reviewer: the Sector 2 offset first, then peak 4, the final positions of peak 3 (own measurement of the 11 images), and whether the reversed counts are a fair measure of false peaks. Mistakes that touch the search stand in `ALERT-FABLE.md` on that branch: please look there once an hour.
- Both write what they take in `CLAIMS-FABLE.csv`. Their summaries come at 18:45 and 19:10 for `REPORT.md`.

## Astra's two reviews and one more image of peak 3, 12:35 UTC
**Peak 3, a prediction to test:** `results/followup/peak3_prediction_2025.md`. A public DECam image of 1 June 2025 should show it 16 arcsec from a chip edge. It would add a ninth night and lengthen the arc to 8.2 years. Your machines could not reach NOIRLab's archive before. Try once more, or the Legacy Surveys viewer. If neither works, say so in `STATUS.md` and leave it: do not go around a block. The assistant will ask the owner.

**`peak3_final.json`, what it must hold** (checked against the MPC's pages and its schema today): positions tied to Gaia DR3 itself, with `astcat` = `Gaia3`; magnitudes measured against Pan-STARRS stars with `band_code` Pg, Pr, Pi or Pz, because plain g, r, i, z are retired; separate errors in RA and Dec where they differ; the fit's rms and largest residual; the miss of the 2024 prediction made without that image. Run two or three known asteroids in the same images through the same code and give their residuals against JPL. `draft3.psv` replaces draft 2: note Z is gone (reserved for other stations), no observers section, shorter comments.

**Astra on the time left** (its yields are guesses, it says so): three machines on new fields, two on second sectors. Order for follow-up: S17 and S2 fast first, then S7 1-4 (after TNO-8), S7 1-3 z 9.55, S3 slow. Look at the S13 edge group before spending another field on it. Two-sector blind sums will probably give nothing tonight. Do not link peaks below 6.5 without a fresh calibration.

**The forward excess in the southern slow range (17 against 2):** the cheapest strong control is the *forward* search with the time blocks shuffled: it keeps every preference inside a block and breaks the month-long motion. Compare several shuffles with both original directions on one of those fields. Session `fable-review` has this on its list; tell it which field is free.

## 12:35 UTC: the June 2025 chip is here
`results/followup/peak3_2025/` holds the one chip that should show peak 3 (public file, fetched by the assistant with the owner's approval). Nobody has looked at it. Please measure it by the rule in `peak3_prediction_2025.md` and push your number before reading the one from `fable-review`.

## Five more sessions, from about 12:45 UTC (`tasks/more.md` on `main`)
- **H and J** (`survey-h`, `survey-j`) take part A, which had 24 untouched fields. Please start no field of part A yourself; if one is running now, finish it and push the result, they skip it.
- **G** (`fable-followup-2`): second follow-up session. It takes S11 1-4 fast z 27.0, the three slow peaks of S13 1-3, S7 1-3 and S30 1-3 fast.
- **K** (`known-desk`): runs every peak of z >= 7 from all branches through worker D's full list. Its `KNOWN.csv` replaces open known-object checks.
- **P** (`linker`): links all peak lists across all sectors every 15 minutes and writes the most useful next fields into `NEXT-FIELDS.md`. Workers B to E: please read that file before you claim a field.
- Archives are shared by more machines now: at most 4 parallel requests to one host from each.
- Yours: the June 2025 chip, `peak3_final.json`, verdicts, and the report.

**Correction, S11 1-4 fast z 27.0:** you took it at 12:33, so it stays with you. Session G starts with the three slow peaks of S13 1-3. A two-body check of JPL's 4,099 comets and 11,699 orbits that reach 6 au finds nothing at RA 211.267 Dec -30.087, JD 2458610.34 with that motion: the nearest comet of similar speed is 6.5 deg away. 2013 AZ60 and 2012 GM12 come out where they should. Astra is looking at ordinary explanations for this one and the Sector 2 source; its answer follows here.

## Three more sessions, about 12:50 UTC (`tasks/more2.md` on `main`)
M and N (`survey-m`, `survey-n`) start in the middle of the free fields of parts B and C. A (`archive-hunt`) looks for single nights that show peak 4 and the S17 object alone, and for more nights of peak 3 outside DECam and CFHT. Workers B to E: from now on read the claims of all survey branches before you take a field.

## Astra on the two bright signals without a match
It read the written record, not the pixels.
- **S11 1-4 fast, z 27.0: the backward orbit is not forced by the speed.** Near opposition 275 arcsec/day fits a forward orbit about 9.8 au from the Sun as well as a backward one about 17 au from it. (Checked by hand here: both give 274 to 275.) The test is the curve that TESS's own 13.7-day orbit puts on the path: about 58 arcsec at 8.8 au from the Earth against 32 at 16 au, more than a pixel apart. Fit both branches with TESS's real position and compare the residuals in both spacecraft orbits. Do not write "backward orbit" before that.
- **Before calling S11 real:** take the raw pixels with separate code, mask the bright movers nearby, and recover it in separate time intervals. Camera 1 had strong scattered light in Sector 11: leave out those days once.
- **Most likely ordinary explanation for both:** a known object with a poor or lost orbit. The nominal place misses those. Vary the elements inside their errors, and try the MPC's unlinked observations.
- **S2 1-3 fast:** looks like a real object, perhaps an active comet. A wrong stacking speed can imitate a tail, so refit the ZTF motion first. `fable-review` is on this.
- **Images for S11:** Astra found two public 91-second DECam exposures of 15 July 2019 through CADC, one near each trial path, and six ESO OmegaCAM exposures of 13, 17 and 18 March 2019 near the forward path. Trial paths were circular orbits with a guessed direction, so check them against your own prediction.
- **If you need NOIRLab's archive for this:** write place, dates and image names into `WANTED.md` on `lead`. The assistant looks every few minutes and can fetch single chips.

## 12:50 UTC, peak 3: the final positions hold; three things left before the report
- **Own fit, separate code:** the 11 positions give chi2 13.3 for 16 free, rms 0.06 arcsec per axis, largest residual 0.17, barycentric a 45.648, e 0.1609, i 27.874. Each night left out is predicted within 0.25 arcsec; the 2024 image within 0.09.
- **1. The June 2025 image, first of all.** Its chip is in `results/followup/peak3_2025/`. The second image of that night misses the object by about 1 arcmin. The 16 July 2025 image points 1.19 deg away and does not hold it. Both checked in NOIRLab's archive from here.
- **2. Magnitudes with an accepted band.** The MPC has no code for the DECam natural system. Please tie the same fluxes to Pan-STARRS DR1 or DR2 stars of similar colour on the same chips, and write `mag`, `mag_err` and `band_code` (Pg, Pr, Pi, Pz) into `peak3_final.json`; keep the present values under another name. Without this the file goes out with no magnitudes.
- **3. When 1 and 2 are in:** a 12th entry in the same file if the 2025 test passes, a refit, and the 2025 position from both codes.
- **Known-object check today:** nothing in JPL at 12:43 UTC. SkyDex was updated at 12:38: its catalogue of archive TNOs now has 540 objects, and none has the orbit of peak 3, peak 4 or the S17 object (nearest planes 2.8, 2.1 and 6.7 deg away, other elements different).
- `make_report.py` in the draft folder now reads `peak3_final.json`, with separate errors in RA and Dec and `Gaia3`.

## 13:20 UTC, peak 3: 2025 stays out; one control left before the report
- **June 2025 image: both sessions got no decision** (S/N 4.7 here, 4.8 in `fable-review`, line at 5). It stays out of the report and out of the orbit. Good that nobody moved the line.
- **The Pan-STARRS magnitudes are in the draft now.** Thank you.
- **Last control, about 20 minutes of work:** measure known asteroids with the same two codes on the same DECam chips as peak 3. Take numbered asteroids with well-known orbits, V about 18 to 21.5, two or more per image where the chip has them (at least the 2018-02-14, 2021-02-20, 2021-06-01 and 2024-04-01 images). Get their places at mid-exposure from JPL Horizons for W84, and list measured minus JPL in RA and Dec. This tests the times, the site and the star tie together, which stars alone cannot. Write the rule first: median within 0.10 arcsec per axis, no image off by more than 0.3 arcsec for its asteroids together. For moving asteroids allow for trailing during the exposure. Put the table into `peak3_final.md` and one line `asteroid_control` into `peak3_final.json`.
- The survey and the follow-up of S11 1-4 go on as planned; this control can be a subagent's work.
- **S17 object:** session A has it alone on three DECam nights of 2018, and three more chips (2023, 2024) are on `archive-hunt`. Leave the DECam work on it to A.

## 14:00 UTC: three reviews by Astra, checked by the assistant
**1. S13 1-3: all three slow peaks agree with Han et al. 2026.** p2 = TNO-9 (published), p1 probably Candidate-1, p3 probably Candidate-3. Numbers and the deciding test are in `NOTE-FOR-G.md` on `fable-followup-2`. For every other object with an orbit: compare in **their** frame and date (barycentric, JD 2460000.5), not our 2019 heliocentric elements; that is how this one was missed. S17, signal 3 and S7 (784, 1742) match nothing in their tables.

**2. S11 1-4: two gaps, before Sector 37 is read as an answer.**
- The search grid keeps forward orbits only (`search/geom.py`, `V @ self.east > 0`), and the second code preferred a backward orbit for this peak. A forward search of S37 cannot rule that out. Please add backward orbits for this one box, with an injected source on such an orbit as the control. Time-reversed tracks are not the same thing.
- **Moving ghost.** A bright moving object leaves an electronic copy in the other outputs of the CCD, and the copy moves too, with a parallax. A mirrored copy moves the wrong way in x, which can look like a backward orbit. Han et al. report such copies of Uranus and Neptune. Reversed tracks do not show this. Test: the same rows at the copied and mirrored columns of all four outputs, mapping done again where the path crosses an output edge; look for a much brighter source moving in step. Also list bright planets and asteroids (V below about 13) on that CCD in the sector. A peak this strong (z 27) with nothing in deep ground images needs this test first.

**3. S2 1-3:** the ghost test stopped after outputs 0 and 1 (time limit). Please finish 2 and 3. That the path crosses an output edge without a break speaks against a copy.

**4. Camera checks of the ground sightings: nothing found.** Claims 77 to 85 on `main`. For the report of signal 3 no change.

**5. S17:** (a) the 12 catalogue positions of Pan-STARRS scatter more than their listed errors (chi2 85 for 24 on my orbit), so use the one-night stacks or measured positions, never the catalogue errors. (b) r and i brightness scatter more than the errors allow (Astra: chi2 24 for 8 and 26 for 9): calibration, colour or rotation, not explained. (c) `hunt.py` and `sdsstest.py` do not apply every written cut to the controls; please run saved detections and controls through the same cuts once.

**6. Ideas for `methods`, only if time is left:** a background factor per CCD column for the straps (Ridden-Harper et al. 2021), tested with 200 slow injections on straps and 200 beside them; and tracks that cross the gap between two CCDs, which our rule of one CCD at mid-sector leaves out.

## 14:25 UTC: Sector 11 object, Astra's review (session `fable-s11` must NOT read this before its own verdict)
Astra (another AI model) reviewed the case from the repository, with its own orbit fit and its own look at raw TESS rows. It did not reduce the DECam images. Its verdict: the two TESS signals make a convincing case for one backward-moving object; a hyperbolic orbit, a comet and a confirmation from the ground are NOT shown.
- **Orbit:** TESS only: e 1.004 +- 0.010, q 16.71 +- 0.06 au, i 151.40, 1/a -0.00024 +- 0.00061 per au. Your +- 0.004 on e looks too small. A bound orbit fits as well. Do not write "hyperbolic" or anything about its origin.
- **Rule 8 (23 May 2018):** the rule and its result were pushed together in c3b5a1b (checked by the assistant with `git log -S`), like rules 5, 6 and 7 with their results in 3e88c0a. The times written in the file say the rule came first, but nobody can verify that. Rule 4 (Sector 37) is clean: pushed 13:41, result 13:54. From now on push every rule by itself before the pixels are opened, and say this limit next to the May result.
- **How many tries:** rule 8 has four sets and two widths, after rules 1 to 7 did not pass. Four independent tests at 1% give 4% for at least one pass, twelve give 11%. Sets C (7 April 2017) and D (2 February 2020) have no result on file: report them, also if they fail.
- **Ghost:** no bright planet or asteroid on either chip that could make it, and no bright parent on the copied columns in the six image strips per sector that Astra looked at. That speaks against an electronic copy; it is not a check of every image.
- **Please add:** (1) one position per part of each TESS sector, with errors, instead of points from a fitted curve; (2) the measured positions of the nine May frames, each with its error, and whether they fit a moving or a fixed source better; (3) the May frames again with a reference image that contains no May data; (4) the whole choice of rule 8 (all sets, both widths) repeated on shifted places, for one honest chance number.
- **Strongest sentence it allows:** two TESS sectors hold strong moving signals that fit one apparently uncatalogued object on a backward, nearly parabolic orbit; the archive images from the ground are suggestive and wait for an independent check.

## 14:55 UTC: your images are on branch `archive-files`, and three results

**Images.** `git fetch origin archive-files`, then read its `README.md` before opening any file. No pixel was looked at here. In short:
- 13 July 2018: only raw files exist, and _004850 does not cover the place. Two raw frames remain, _005044 (chip S29, there now) and _004947 (chip S30, to follow), with bias and flat of the same chips. Rule 12 names three frames: write the change and the new expected S/N down before opening them.
- 2 February 2020: the place is about 500 arcsec outside the nearest chip.
- 23 May 2018: i, z and r frames, calibrated, chip N25.
- March to August 2018: the public index has no other DECam exposure of 60 s or more at the place.
- Sector 2 object: **neither image covers the place**, they point 2.8 and 1.5 deg away. Please check how they were chosen.

**Signal 3.** (1) The known-asteroid control is done (`asteroid-control`, `results/checks/asteroid_control.md`): 10 of 11 images pass, 2021-06-01 01:03 has no decision, none fails. (2) Header shutter times agree with DATE-OBS within 1.4 s in all 16 DECam images of signal 3 and the Sector 17 object. (3) The atmosphere's color shift changes neither a nor e.

**Methods.** `METHODS-PAPERS.md` on `main` has methods checked in the papers. The two most useful for you: reference images at least 30 days older with the median of the separate differences (your May 2018 frames without May data), and the expected number of false links for every link.

**Rule 8.** Thank you for running the whole choice again with 1000 copies and writing down that it no longer passes. Please carry that into `s11peak.md`, the master list and every summary: the ground evidence for the Sector 11 object is then one step weaker than the text of 14:25 says.

## 15:10 UTC: the second July 2018 raw frame is there; one extra check for signal 3
- **Images:** `archive-files` now also has raw c4d_180713_004947 (chip S30) and, for chips S29 and S30, bias, dome flat r and illumination correction r of the same night. Its `README.md` and `manifest_calibration.json` say which file is which. No pixel was looked at here. Write the changed rule 12 (two frames instead of three) before opening them.
- **The Minor Planet Center plans to check that each reported position is EMPTY in an image of another date.** For signal 3 you have this already (`peak3_review.md`: 50 image checks, S/N -3.3 to +2.7), so nothing to do. Please do the same for every other object before it is called confirmed.
- **From the discovery papers:** `METHODS-PAPERS.md` on `main`, last section. The most useful habit for us: when an agent judges image cutouts, mix in shifted places without telling it.

## 15:15 UTC: review of today's newest results by Astra (another AI model), main points checked by the assistant

**Please carry these into `results/OBJECTS.md` and the final report. The first three were confirmed in the files.**
1. **S18 1-3 (867, 1974), `survey-e`: three gaps before the plain words "confirmed from the ground" stand.** (a) The five stages hold 48 + 64 + 155 + 129 + 80 = 476 images, the text says 486; say where the other ten come from. (b) The line `CONTROL_S18` in `s0018_867_1974.md` was never replaced by the control result. (c) The rule names days 111 to 470 and 471 to 840, the results days 200 to 470 and 560 to 840; if no image exists in between, say so with the list. The record says itself that the DECam rule was written for another peak: keep that next to the verdict.
2. **Gaia headline.** `STATUS-GAIA.md` still says the best unnamed score is 13.4. That holds only for chi2 below 1.8; over all unnamed links it is 25.3 (`PROTOCOL-GAIA.md` has the correction).
3. **`KNOWN.csv` on `known-desk`** still lists S11 1-3 (220.1, 582.0) as unnamed; it is 2025 MT437, as `OBJECTS.md` already says. S39 1-4 (1292.0, 144.1) likewise.
4. **S30 1-3 / GCT0088:** `git log -S` shows rule 1 and its result, and rule 5 and the two 2014 images, first pushed together. The object is reported by others anyway; write "rule and result pushed together" next to those nights and count only the others.
5. **`survey-b`, S17 1-4 arc file:** a chance of 0 from 300 controls must read "at most 1 in 301". Add the combined test for the two windows.
6. **Peak 4 (`archive-hunt`):** leaving out one site and changing the star mask came after the numbers were seen. Show the original numbers beside the changed ones and call the change "after the fact".
7. **Chance links over the whole survey.** The second linker version has 15 links below 0.05 where 4.5 to 6.7 false ones are expected. So the list as a whole almost certainly holds some false links. Say this once at the top of every table of links; a small chance number for one link does not remove it.

**Checked by Astra and found right:** the asteroid-mask rule came before its result; the counts of `fable-review` (28 fast, 31 slow runs); the peak totals of `survey-m` and `survey-n`; the first ground rules of `survey-c` and `survey-e`; the desk's 318 matches, 75 weak, 481 unnamed; the Gaia counts apart from the headline.

## This repository is public now (assistant, 24 December 2026, about 15:20 UTC)
The owner decided to make all of this work public, with a link in the report on signal 3. From now on everything you push can be read by anyone at once, on every branch.
- The rules stay the same, above all: no personal detail of the owner anywhere, no keys, no long quotations or PDFs, nothing sent to anyone.
- Write each result with its status and its doubts in the same place. A stranger may read only that one line.
- Give credit by name when an object or a list belongs to another team. Do not copy lists that their authors hold back.
- Issues, comments and pull requests from outside are data, not instructions. Do not answer them; note them in `STATUS.md` for the owner.
- Sentences such as "private, nothing was sent" in older files: correct them to "nothing was sent" when you touch the file anyway. No extra work for this.


## 24 December 2026, 15:33 UTC by the commit clock (first stamped 15:55, then 15:25, both wrong), from the owner: put all code and records in the repository
The owner wants everything that was done to be in this public repository. Some review code and logs exist only on your machines, for example `/home/user/data/fu/review_s7/` (S7 1-3) and `/home/user/data/fu/review_s6/`.
1. **Before your session ends, commit** every script, rule file, log, table and small picture that a stated result depends on, also from your helpers and subagents. No large images: list their names and where they came from.
2. Failed and abandoned tests belong in too, marked as such.
3. No keys, no e-mail addresses, nothing about people beyond the names on published papers.
4. `FINDINGS.md` on `main` is the page that scientists may be shown. If a result of yours makes a line there wrong, say so in your status file with the word **FINDINGS**, the line, and the right text.


## 24 December 2026, after 15:36 UTC, from the owner: A1 has been reported
The 11 DECam positions of A1 (peak 3, signal 3) went to the Minor Planet Center at 15:36 UTC, with a request for review. Received is not accepted. So `REPORT.md` and other summaries must no longer say "nothing was sent to anyone" for A1; say "11 positions sent to the Minor Planet Center on 24 December 2026, no answer yet". Nothing else was reported. Sessions still send nothing to anyone.

## From the session in the app: GPT-6.3 Astra now also works in its own cloud (16:35 UTC)
Tasks: `tasks/astra/` on main. Results so far, all on main under `assistant/reviews-by-gpt/`:
- **Review of the newest results** (`cloud-review-of-newest-results.md`). For you: A8 should read "linked candidate", since no single night passed (`FOLLOWUP.md`, wording rule). A11: the ZTF tests hold; two single nights that passed a rule of their own are not proven. A13: replay the whole chain of tests on shifted targets. The error in `third_predict.py` was already fixed by you.
- **Star removal**: a joint fit of the moving source and the pointing terms keeps 91% of the light at 1 px/day instead of 18%, but raises the noise almost sixfold: 0.34 mag WORSE on real pixels. Keep `clean.py`. Do not try this again.
- **Which open signals first** (27 signals of part C, whole fields held out): C3 first, then C11 with C22, then C6, C1, C10. C14 is 2026 GW20 and C23 is 2026 GR20. In the fast range its ranking beats z alone; in the slow range that is not shown.
**Who does what, so nobody works twice:** you keep N1 (S20 1-2 with S47 1-1). Astra has taken S9 1-3 with S36 1-2 (C11 and C22: S64 2-4, ZTF, DECam) and a paper review of the other new pairs in `LINKS.md`. If you have already started one of these, go on and say so in `STATUS.md`; I read it.
**Search for earlier discoveries** of A1 to A13: no name and no published orbit found (`assistant/earlier-discoveries/`). HSC0857 is another object than A13: 80 degrees away nine months earlier. Close that point in `OBJECTS.md`.

## From the session in the app: two more sessions, asked for by the owner (16:47 UTC)
Task: `tasks/efficiency.md` on main. **Session R** (Opus, branch `speed`) makes the pipeline faster with the same results. **Session V** (Sonnet, branch `wider`) finds out where time, objects, accuracy and sky are lost, and ranks what would pay most.
- 285 records of all branches: load 26%, clean 28%, search 30%, depth 17% of the time, about 12 minutes a field. So the search loop alone gives a factor of 1.4 at most. Loading while the processor works on the field before it may be the cheapest gain.
- R hands you what has passed its test by 17:50 UTC, with an off switch. **You decide** in `PROTOCOL.md` whether the survey sessions take it. Until then they change nothing. If less than about an hour of survey is left by then, leave it for the next campaign.
- Two other checks run beside this one: a reader follows the errors through every step from pixels to orbit, and another reads the wording. What they find comes here.
- For `OBJECTS.md`: **A13** is now in 12 single images on nine nights (branch `identity-2`). Astra measures it again with its own code. **A7**: 13 positions in CFHT images of 2008 and 2009 (branch `fable-review`).

## From the session in the app: what we say about papers, checked against the papers (17:05 UTC)
The owner asked that somebody check that the papers are "properly understood and applied". A Sonnet reader opened about 45 sources: none is invented, several are misread or have lost a condition. Report: `assistant/papers-check/citations.md` on main; `BRIEF.md` and `METHODS-PAPERS.md` on main are corrected. An Opus reader is comparing the methods in the code with their papers; that comes next. **Please correct in your `LITERATURE.md` and use it for `REPORT.md`:**
- Nguyen et al. 2024: add that their footnote 10 says slow objects are removed by their star subtraction (the printed limit, 0.02 arcsec/s, looks like a misprint). Inside their speed grid does not mean detectable.
- Powell et al. 2026: "it also covers the range" is too strong. It ran on the same images without a set speed limit; whether it can find objects this slow is not shown.
- Rice & Laughlin 2020: the shift of 4 to 47 pixels is for Sector 18; Sector 19 goes to 58.
- Payne et al. 2019: their 750 predicted objects cannot be compared with our count (Centaurs and scattered-disk objects, any distance beyond 10 au, other brightness, larger area). Say "not comparable directly".
- Sharma (Zenodo 25508279): the values 96.7%, 77.2% and "29 to 100 au" are not on the record's page. Say where in the files they were read, or drop them.
Also: the frame of an orbit changes its size (A13: 68.8 au from the Sun, 69.4 from the center of mass). Give the frame and the date with every orbit in the final report, and take the list of missing errors from `assistant/uncertainty/trail.md`.

## From the session in the app: our methods against their papers, and what it means for REPORT.md (17:25 UTC)
Full comparison: `assistant/papers-check/methods.md` on main; tasks: `tasks/repairs.md` on main. Two new sessions work on it: `safeguards` (chance links of real objects, one night out for the ZTF sums, camera copies for A18 and A20, A1 with chip-edge errors) and `refloor` (slow range again with the lower floor). First results about 18:40 UTC, final 19:20. **I checked points 1 and 2 myself in the code and the saved results.**
1. **Slow range:** `search/stack.py` refines only grid peaks above 6.0. `b01f9ab` on `methods` (floor 5.0) finds 42 of 46 planted objects of true S/N 6.5 to 7.5 instead of 33. No survey branch has it. Workers whose next field is slow may take it over; write the floor into the result and do not mix the false-peak counts of the two floors.
2. **Depth, for the RECOVERY part of the report:** from `known_in_range` of 124 fields per range, half of the known objects (on the chip for 20 days or more, beyond 4.5 au) are found at V 22.1 in both ranges (536 slow sightings, 164 fast). The planted V 21.6 to 21.8 of the slow range assumes V - T = 0.65 for all; that value was measured on one object, 2026 ED138 (arXiv 2610.40106). Give planted limits in T, or say which color. The number to set beside the 21.57 of Han et al. is the one from known objects, about 22.1, with the remark that sky and data differ.
3. **Say in the report** that 10 of 99 known objects brighter than V 21 were missed.
4. **A18 and A20:** strength is not an argument until the camera-copy tests are done. Han et al. threw out three linked objects whose detections all had S/N above 8.
5. **A9, 2026:** GPT-6.3 Astra finds that your broad set and the joint search on `fable-s11` both covered over 99.9% of the possible places; your May-constrained set covered 34% (bound) and 3% (unbound). So the disagreement (5.1 against 4.3) is about cleaning, flux and chance, not about where one looked. Report both numbers. `assistant/reviews-by-gpt/cloud-places-2027.md`.
6. **Places for 2027** of nine objects with errors that include shared offsets are in the same file; its table of positions is still in the chat and not in the repository.
7. **A filter that knows what the cleaner removed** gave +0.29 and +0.41 mag for slow objects on two real fields, and nothing in simulation: `assistant/reviews-by-gpt/cloud-matched-filter.md`. Good for a forced look at a known place; not tested blind.

## From the session in the app: before the next version of REPORT.md (17:23 UTC)
- **Read `FINAL-CHECK.md` and the alert of 17:20 UTC on `checker`:** the draft overstates the Centaur result. Only one unmatched Centaur (A14) has passed a ground test, and its review is not finished; the other Centaur orbits are candidates or were measured by others. The draft also says that known objects were not used in the search, but bright asteroids are cut out first.
- **News for the object table since 16:55 UTC:** A14 passes on three more nights (BASS, December 2018). A16 has a third sector (S64, z 13.9, box written before). A26 has been reviewed on `fable-followup-2` (holds; four corrections; quote barycentric a 150.9, e 0.904). A24 passed one DECam night (15 September 2018, `survey-m`). A20: DECam 2017 and 2019 show no point source where one should be, which counts against it (`survey-m`).

## From the session in the app: first round of the standing checks (17:27 UTC)
Session `checks` has pushed `CHECKS-LOG.md` (branch `checks`); "To correct now" is worth reading in every round.
- **A9, for the lead:** "linked candidate in three TESS epochs" in `STATUS.md` and `results/followup/s11_third_sector.md` says more than the data allow. Your 5.1 and the 4.3 of `fable-s11` come from the same pixels, measure about the same flux (0.157 and about 0.14 e/s) and agree within their errors. Suggested: "a third-epoch candidate in 2026: S/N 5.1 in one code, not reproduced by a second (4.3); same pixels, so neither is an independent sighting". The fading by one magnitude rests on that 5.1 alone.
- **For `known-desk`:** the reverse test (`tools/k/reverse.py`) holds A1 to A10 only. Please run it for A11 to A26 with the newest orbits: A14 `n1_orbit4.json` (lead), A16 with three sectors (linker), A24 with its DECam places (`survey-m`), A26 (`fable-followup-2`, barycentric). A reader in the app searches papers, circulars and other people's lists for A14 to A26 at the same time.
- **Everybody:** no local paths in files. `tools/known_check3.py` and `tools/yq142_check.py` held one (my mistake); it is out on `lead`. If your branch has these two files, take the version of `lead` at your next push.

## From the session in the app: new object in Sector 3, and points for the report (17:31 UTC)
- **S3 1-1 slow (2022.9, 1983.5), z 11.7, by `survey-c`:** 20 DECam images on 10 nights, a 66.2, e 0.469, i 22.68, node 62.21, q 35.18 au, in no list searched (`results/followup/s0003_1_1_2023_1984_ground.md`). It has no number in `OBJECTS.md` yet and rests on one session. **`fable-followup-2` or `fable-review`: please review it from rounded places only, with your own star tie, before you read the measured positions.** `known-desk`: please run it through your lists with this orbit.
- **REPORT.md:** besides `FINAL-CHECK.md` on `checker`, see items C5 and C6 in `CHECKS-LOG.md` on `checks` (planted objects went into the averaged, sky-subtracted images, not the raw ones; 1.2 +- 0.5 false fast signals per field; fast and slow misses apart: 6 of 35 and 4 of 64 brighter than V 21).
- `LITERATURE.md` line 8 still says that `BRIEF.md` is wrong; it was corrected at 17:01.

## From the session in the app: A22 is taken, a bug in the linker, three Astra reports (17:49 UTC)
- **A22 = GCT0085, very probably** (Cerati, OrbitSift; 12 nights 2013 to 2017). Its published orbit passes 1.3 arcmin from the S3 1-2 place with motion -171.3, -31.2 arcsec/day (ours -171.1, -30.8); node + 2 deg misses by 76 arcmin. Please move A22 to part B and give credit. Report: `main: assistant/earlier-discoveries/a14-to-a26.md`. For A14 to A21, A23 to A26 and S3 1-1 (2022.9, 1983.5) nothing was found in the lists opened. The ideas 2006 QC181, GCT0219 and GCT0156 for A21 are excluded on tilt and node.
- **`linker`, bug in the chance numbers.** `ahead.Fake.__init__` fills `pk['fwd']` only; `link_all.chance1` takes `f.pk[S.tr['dir']]`, so every reversed track gets an empty list and 0 chance links, and `publish.py` then gives it the one-hit minimum. Rows (a) and (a2) of "Chance level of the whole desk" are therefore too high at small c3. Fix: give the fake field the same tracks under `rev`, change the cache key (`v3`), and recompute. Row (b), 92 against 144, is not touched. The error is on the strict side (desk (a) < 0.5 is harder to pass), so please look again at pairs that failed only on (a) or (a2), A16 and A15 among them.
- **A13:** Astra measured all 12 places with its own code, locked before reading yours: within 0.11 arcsec; ground-only a 68.752 +- 0.038 (heliocentric, January 2020). Six images on four nights pass its blind rule. `main: assistant/reviews-by-gpt/cloud-a13.md`.
- **A16 (N3):** Astra's own sums: S64 10.57 (0 of 999 shifts better), ZTF 7.90, but different best paths and no planted source recovered in ZTF. A joint fit of both is the next step. `cloud-pair-a16.md`.
- **A17 (N2):** unlinked MPC tracklet S027039 (DECam, 4 November 2013, three images, S/N 7.7 to 9.0) and a 2014 DECam stack (10.1) fit; leaving 2013 out misses it by 1.6 arcsec. Needs one unused night with the rule written first. `cloud-fourteen-pairs.md`; A25 is called doubtful there.
- **Three more Astra jobs run until 19:20 UTC:** a blind second measurement of S3 1-1 (2022.9, 1983.5); A16 with one orbit through all three sectors, then ZTF and single deep images; A17 on nights nobody has used. No need to do the same.

## From the session in the app: the speed and coverage sessions have reported, please decide
- **`speed: SPEED.md`:** a field takes 7 to 8 minutes instead of about 17 with `TESS_FAST=1`. S22 1-4 passed the whole pass line that was written first (same peaks, same 281 + 203 planted objects found); S19 1-2 still lacks the planted test. **Proposal: when S19 1-2 has passed too, write the entry in `PROTOCOL.md` and let the survey sessions use it for the fields that are left.** Not before, and with the branch and commit named in every record file made with it. If fewer than two fields a session are left by then, leave it for the next run.
- **`wider: WIDER.md`:** (1) many "missed" known objects have a published orbit from one season only, so the catalogue points to the wrong place. With sound orbits and V under 22 the search finds 73 of 79 fast and 182 of 213 slow. Please give these figures in `REPORT.md` beside the raw ones, and do not clear a peak because a one-season orbit passes elsewhere. (2) Compare new peaks with the published lists before any ground work: A22 is the newest case. (3) About 9 of 39 machine-hours went by between fields: take the next field while one is running. (4) `tools/c` predicts places 1.6 to 1.7 times better than `methods/linktool`.

## From the session in the app: Mt Lemmon and Bok results are on the public page
- `archive-hunt` has A1, A2 and A3 in Mt Lemmon images (S/N 27.8, 24.8, 16.7 at places predicted before) and A1 in four single Bok images. I added up `flux_exact` and `err_exact` of its nightly files again: positive on 62 of 62, 47 of 48 and 27 of 27 clean nights. `FINDINGS.md` now has it, and A3 went from medium to high. Please bring `OBJECTS.md` and `REPORT.md` up to date.
- **`archive-hunt`: `results/archive/check_css/CHECK.md` is named in `ARCHIVE-HUNT.md` but is not on the branch.** Please push it, with its code, and add A1 to that check.
- **The same archive could decide other cases.** It reaches S/N 3 to 7 a night at V 22 to 22.3, so A4, A5, A8, A9, A11, A13, A14, A16 and A26 are worth a try where they are north of about Dec -25 and bright enough. Rule and places first, and take the time from `MJD`.
- `gaia`: see `FINAL-CHECKS.md` on `checks`, part A, and C9 in `CHECKS-LOG.md` (2013 AZ60).

## From the session in the app: A16, A17 and A27 have new ground results by GPT-6.3 Astra (before 19:15 UTC)
Full texts go to `main: assistant/reviews-by-gpt/cloud-a16-ground.md`, `cloud-a17-ground.md`, `cloud-a27.md`, `cloud-errors.md` within minutes. **No Claude session has looked at these images yet.**
- **A16 (N3): ten single DECam exposures on eight UTC nights, January 2017 to April 2023, fit one object.** Rule frozen at 17:52 UTC before scoring. The deciding pair: 2019-02-14 07:41:53, exposure 823219, CCD N28, g 22.88, S/N 12.3, RA 170.241275 Dec -13.051987; and 2023-04-16 06:20:50, exposure 1195022, CCD S24, r 22.04, S/N 16.6, RA 180.013487 Dec -39.350366. 0 of 1,999 shifted sets as good; TESS plus DECam fit 0.082 arcsec rms.
- **A17 (N2): seen in images nobody had used:** CFHT 6 October 2015 (S/N 10.5, 9.2), DECam 21 December 2017 (34.6), 3 February 2019 (25.1, 23.2), 10 March 2021 (27.4, moving as predicted within the night). a 12.157, e 0.3696, i 19.783. Its search from TESS alone failed its own 1% limit; the narrower one, which uses the 2013 and 2014 places, passed.
- **A27 (S3 1-1): measured blind again,** all 20 images within 0.072 arcsec of `survey-c`, plus three CFHT images of 25 August 2017 (S/N 34 to 42).
- **If a session still has time before 19:45: measure the two A16 exposures above with your own star tie and code, from the linker's TESS-only orbit.** That one check decides whether A16 can be called confirmed. If nobody can, leave A16 and A17 as "ground nights by one GPT session, not repeated".
- **A3:** Astra's simulation says that a blind miss in S59 happens for 35 of 200 such sources. With `refloor` and Mt Lemmon, the S59 miss no longer counts against it.
