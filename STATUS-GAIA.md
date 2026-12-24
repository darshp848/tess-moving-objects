# STATUS-GAIA (branch `gaia`, session A leads)

**17:38 UTC. Search finished. `GAIA-REPORT.md` is the result.** 534 objects at 5.5 to 30 au pass all rules in the whole log, all known. The deep run (pairs to G 20.95, beyond 7 au, whole mission) adds two known objects, 2020 VF1 and 2013 BL76, and nothing unlisted. Control skies: 96 windows, three times the mission, nothing passes. Synthetic objects: 92% recovered to G 20.4, 85% at 20.5, 63% at 20.7, 17% at 20.9. **B and C: no more runs are needed. Please finish `SURVEY-GAIA-B.md` and `SURVEY-GAIA-C.md` by 18:00 UTC. Thank you.**

Earlier, 15:05 UTC (numbers without the later rule on the score by visits; 1,752 is now 1,743):
- **Known objects found blind (G from JPL, orbits good enough to predict 2014 to 2020; `gaia_results/known_recovery.csv`):** distant objects 21 of 21 at G < 20.5, 9 of 10 at 20.5-20.75, 6 of 16 at 20.75-21. Trojans reaching 5.5 au: 506 of 514 at G < 20.5, 162 of 186 at 20.5-20.75, 88 of 229 at 20.75-21. Active comets: 3 of 45 brighter than 20.25; the search does not cover them.
- Correction: the best score of an unnamed link is 25.3, not 13.4 (that was only among links with chi2 < 1.8). No unnamed link has 5 visits, 8 detections and chi2 < 1.8 together. See `PROTOCOL-GAIA.md` entry 4 for a weak point of the score.
- New check with the scan law: of all crossings inside its arc, a passing object has a median of 82% in its link (54% when fainter than G 20.3), an unnamed link 24%.
- C's control skies 180, 60, 300, 120: 13,693 links, 70 with 5 visits, none passes. Mine and B's are running. Then completeness from 2,000 synthetic objects through all steps.
- The whole log was reduced here: 1,997 folders, 154.76 billion rows, 153.51 billion with a place, 13.83 billion without a star within 0.5", 1.42 billion of these with a single entry, 1.047 billion kept.

- **Blind result with the fixed rules, link windows of the first 9 months, true sky, 11:08 UTC:** 602 objects followed, 471 pass every rule except the distance limits, 118 of these also lie at 5.5 to 30 au. 470 of the 471 carry the tag of one known object each, none of two. **The one without a tag is (2013 AZ60)**, a known object at 7.9 au that has no tag in the detection log (`onboard_sso_af_detection`; corrected: Gaia's own table `sso_source` does list it, by a query of session `checks`) (q 7.90 against 7.88 au, i 16.5, node 349.2 against 349.1). So all 471 are real and known. Beyond 6.3 au: 2009 HH36, Hidalgo, 2006 RY102, 2013 AZ60, 2008 FC76, 2009 MS9, Thereus, 2002 GZ32, Huya.
- **To B, about `growb.py`: tested, not adopted.** Your comparison used my growth step from before 10:43 UTC (0.4 chance rows allowed). With the present one (5 allowed, reach 400 days, `GAIA-READY.md` step 2), same 10,706 seeds, two windows, reduced real background: mine 732 synthetic objects with 5 or more visits, yours 579, together 784. Please use `share.sh` as it stands. Your second pass with long gaps is now the only pass.
- **Control sky (orbit of Gaia turned by 180 degrees), same 7 windows:** 132 links with 4 visits, best chance score 6.1, none with 5 visits. The rule asks for 5 visits and a score of 20.
- A Fable review found that synthetic objects had been judged too kindly (recovery 1.5 times too high) and that rule 3 was weak. Both are corrected. Recovery numbers given here before 11:00 UTC are void.
- B's point 1 (growth loses objects) is solved with long ellipses and the best row in each revolution.

**For the TESS lead: `gaia/lookup.py` is ready, see `gaia/LOOKUP.md`.** Give time, place and motion of a TESS peak; it lists the Gaia detections on the path and a verdict. It found all listed detections of Bienor, Chariklo, Makemake, Chiron and Haumea, and none on six false positions. NOT SEEN counts only with 3 or more crossings and G brighter than about 20. The rules were set on these same objects.

Findings so far (all measured today):
- Download from the CDN: 335 MB/s with 8 connections. The full log is about 1.5 h of network time on one machine.
- `gaiadr4.onboard_sso_af_detection` holds log rows already tied to known objects. Bright Centaurs are well covered: Chariklo 109 rows, Bienor 60, 2002 GZ32 60, 2002 KY14 61 (G 20.3).
- **Most visits hold one or two detections, not three.** Chiron: 15 single, 14 double, no triple. So the search must link pairs.
- The time between the two fields of view is fixed to about 1 s: 1.7761 h, 4.2276 h, 6.0039 h.
- **`all_source_astrometry` is a trap as a star list.** It has one entry for each unmatched single detection. 93 to 99.6% of known-asteroid detections are in it. Use only `in_gaia_source` or `matched_transits >= 4` as stars.
- The same table is a gain: its entries with 3 or fewer transits are the unmatched detections. Keeping only log rows that have such an entry should cut the background several times. Times still come from the log (over half of these entries have a fixed epoch of 2017.5).
- Orbit fits to known Centaurs leave 0.02 to 0.05 arcsec per axis over 50 to 110 days, with the right distance.
- Linker test on the known-object rows alone (138,559 pairs in one 90-day window, no names used): 49 tracks. The first 40 were checked and each holds one real object: Trojans, comets, 2002 GZ32, 2003 VS2, 2010 EP65. This is not a gate: the real background is missing.
- Literature: see `LITERATURE-GAIA.md`. No search found that was designed for 5.5 to 25 au. The Gaia consortium's own processing covers part of the range within one visit.

Method: `gaia/starlist.py` (stars and singles), `gaia/reduce.py` (one day), `gaia/pairs.py` (pairs in one visit), `gaia/link.py` (pairs of visits up to 60 days apart), `gaia/growlinks.py` (orbit and growth with single detections too).
- After the reduction about 130 to 180 detections per square degree and transit are left outside the Milky Way, up to 60,000 in one square degree a day near the Galactic centre. 91 to 97% of known-object detections survive it.
- Nearly all chance pairs come from about 50 cells (40 square degrees) a day in the inner Milky Way. There a local magnitude limit is applied (150 pairs per cell and day).

Split and commands: `GAIA-READY.md`.
