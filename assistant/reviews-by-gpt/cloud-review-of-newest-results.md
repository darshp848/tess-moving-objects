# Review of the newest results by GPT-6.3 Astra (Codex cloud), 24 December 2026, 16:10 to 16:20 UTC

Task: `tasks/astra/review4.md`. The text below is Astra's, with the layout simplified. "F" stands for `results/followup`.

**Checked by the main session at 16:27 UTC, against the records:** the script error was real and had been corrected on `lead` at 16:20 (commit 7e66f0c), before this review was read. The points on A4 (Sector 61), A5 (third sector), A8 (no single night passed), the chance links and 2026 GW20 are right and are now in `FINDINGS.md`. Its own refits were not repeated.

---

I cloned all 27 branches and refitted saved measurements using Python, DE440s, light time and Horizons spacecraft positions, without restacking pixels. Git establishes commit order only, leaving push and first-look times unverified.

## A11: ZTF passes. Strict two-night confirmation remains unproved.
`survey-e:F/s0018_1_3_rules.txt` at 4128157 (13:00) precedes results 1e8dc1b, b66cdfa and abdf0b5. From `s0018_867_1974_ztf.json` I get four passes, S/N 9.83, 16.54, 17.78 and 13.57. The deciding two beat control maxima of 3.99 and 3.44. Each shift repeats the 400-orbit search, giving local rank 1/201. The best prior orbit alone scores 2.49 in the first deciding season. Fitted S/N is 34.04 across 486 images. Initial plus forward counts total 476 (48+64+155+129+80). Reconcile selections by exposure ID. WB509 passed an abbreviated control. US224 was skipped.

`s0007_1_4_rules.txt` (be659d0) names two S7 targets. Four exposures on three 2018 nights meet those borrowed cuts without documented advance adoption for A11. Already reviewed in `survey-e:F/review_e.md` section 5 (d89d2a3 to c8dcbee). Unused season G gives 15.87 against 3.55 (149 images). The reviewer substituted TESS for planned ZTF positions in the 2014 test.

I derive a = 54.3208 au, e = 0.35484. The saved orbit misses the 2014 position in `code_review_e/logs/s18_dec.log` by 4.23". Adding 2014 to my TESS and 2018 DECam fit (12" and 0.1" errors) raises chi-square from 4.07 to 4.67. Likely the same body, though the reviewer's along-track uncertainty is 744". Predict 2014 from ZTF and 2018 DECam with calibrated errors. A significant miss would reverse that attribution.

## A4: Confirmed on three autumn 2018 nights. Variability remains tentative.
`lead:F/review_s7_s6.md` section 1 and `survey-d:F/s7_1_3_1666_1977_review.md` count different fourth nights. Lead counts 28 January 2019 despite the failed pair. D counts the 30 January 2024 stack, which helped select March 2015 solution A. Rule 8 and result share 5289a0b. Autumn has clear commit order (9d3e337 to da4f2f2). November 2017 benefited from relaxed vetoes. D flags blending in October g. Lead accepts it. My fit excluding both January 2019 nights predicts them within 0.13". The same images give 0.86 +- 0.27 versus 0.82 +- 0.28 mag, straddling 3 sigma.

Lead's 2023-24 ZTF 4.5 misses 7. D changed cuts after seeing 1.3. Three seasons including 2023-24 scored 6.76 against 4. Within-night correlations invalidate 27.9 as significance. D gets 6.3 weighting nights separately. Test untouched 2020 VR frames. Deep misses would weaken the orbit.

## A5: Confirmed. Three TESS sectors support it.
`lead:F/review_s7_s6.md` section 2 and session F agree on two passes (3 February and 17 March 2020). `linker:LINKS.md` fits S7+S34 jointly. My fit to `fable-review:review/s7/my_positions.json` gives chi-square about 14.3/14 using averaged axis errors. TNO-8 lies 453 pixels away. Lead's later ZTF 17.8 overlaps `survey-e:F/review_e.md` section 4, whose deciding season rose from 1.5 to 7.4 after a depth cut. Test S88 blind. A sensitive miss would weaken the TESS link.

## A6: Real and previously measured. Strict confirmation uncertain.
`survey-d:F/s6_1_4_960_1072.md` records rule and miss together (ab4ef58). After seeing flagged patches, D corrected the mask (7/400 controls passed), then implemented the existing shape cut (0/400). Lead section 3 rejects January 12 at 2/50 shifts and finds unused ZTF S/N 8.3. C1M76NP entered the fit after a search. D's companion review estimates all-years chance at 1e-4 versus 3e-7. S46 z = 11.4 supports it. Require another predicted DECam night to pass.

## A8: Linked candidate, as the reviewer says.
`lead:FOLLOWUP.md` requires two nights passing advance rules. `lead:F/s2peak.md` reports ZTF seasons, with no individual passing nights. S44 passed at 12.5. Rule 8 and 2021's 6.7 share 5d4f3c3. Rule 11 preceded 2020's 5.1, revised to 8.2 after dropping six blanks. CFHT was deblended retrospectively. `fable-review:REVIEW-FABLE.md` chose S44's 8.8 statistic after looking. Two predicted HSC nights passing separately would upgrade it.

## A9: Strong link. The brightness prediction failed. One convincing ground night.
`fable-s11:review-s11/step4_s*.json` gives S100/S101 z = 3.92/2.92, below 5. I recount 10/10 recoveries each at 0.30 e-/s, only 2/10 and 3/10 at 0.20. Step 4 says "claim broken" at 0.30. "Undecided" is fair for faster fading. `lead:F/s11peak.md` rule 8 gives 8% across tries. `fable-s11:REVIEW-S11-FABLE.md` reports 0.08 after correcting registration and uses the same frames. Lead's rule 13a passes (13.7) on fresh i frames at May 23's fitted position. My nine-frame eastward rate is -11.19 +- 0.97"/h, uncertainty 4.63 allowing separate band offsets. `survey-e:F/s0011_973_1832.md` rule 7 scores 11.1, but only February 2020 was blind within that analysis. Rule 8 failed. Require motion on a second blind night.

## A13: Strong stacked support. Original test failed.
`identity-2:identity2/RULES-A13.md` and `results/A13*.json` give 12.28 then 3.88 (57/2001 corrected rank). Both known controls fail season two. After lists but before recorded scores, 8f37022 added 3a/3b, scoring 10.31/18.49. An earlier partial 3a scored 5.38. `code/ztf.py` repeats 30,000 trials plus refinement or 400 frozen paths per shift, excluding cross-window selection. For 1, 3a and 3b, 0/2000 gives 1/2001 locally, about 0.0025 Bonferroni over five looks, before survey selection. Replay the entire sequence on shifted targets. Frequent joint passes would downgrade it.

## Fix now
1. Correct `lead:F/code/s11/third_predict.py:30`. DECam follows 15 TESS rows. `range(14)` excludes it. I reproduce chi-square = 17.36 and a 41.36" May miss. Regenerate before joint testing. Fable's separate misses stand.
2. Apply the advance-rule requirement in `main:FINDINGS.md` lines 10, 20, 22-23 and 26. A13 fits a = 68.94 au over 437 images, zero single nights. `linker:LINKS.md` now expects 10.8-27.3 chance TESS links. Verify HSC0857 directly. `identity-2:identity2/results/screen_A.txt` retained zero matches. Zenodo blocked my check (403).
3. Correct lines 17-19. `linker:STATUS-P.md` reports A4 raw 7.2 only 0.3 pixels away, below 6.5 after scaling. I verify A5's third sector at 6.79. Recount lines 29-33. C14 matches 2026 GW20 (`survey-d:STATUS-D.md`).
