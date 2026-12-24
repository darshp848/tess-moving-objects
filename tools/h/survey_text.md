# SURVEY-H: fields searched by worker H ({{TIME}} UTC, 24 December 2026)

**In short.** {{NA}} CCD-sectors were searched for slowly moving points of light, at 6 to 18 and at 1 to 6 pixels per day, {{AREA}} square degrees in all, no place twice. In two more CCD-sectors only the slow range was searched, to test links between years. All known objects between V 20 and V 22 that were on a CCD for more than 20 days were found (29 of 29, by catalogue brightness). Twenty forward peaks of z 7.5 or more match no known object in `search/known.py`: from the pictures I judge six to be residue, six doubtful and eight clean, three of these in the extra field S67 1-4. **Two of these peaks each fit one orbit with a peak that another worker found in another year. Both are now linked candidates. One, about 36 au from the Sun, was then seen in a third sector inside a box written down before the images were loaded. The other, about 21.5 au from the Sun, was reached independently by worker E, who also has two ground images that fit. Neither is confirmed from the ground.** Nothing was sent to anyone.

Words: a *CCD-sector* is one of the 16 detectors of TESS during one month. *z* is the signal-to-noise ratio of the summed track after all corrections. *Reversed* means the same search with all motions turned round: what it finds is false by construction and shows how many false peaks to expect. *V* is brightness in magnitudes; a larger number is fainter.

## Results
{{TAB}}

The table holds all 14 fields and the slow range of S67 1-4; S45 2-4 is left out (see below). "No match" uses `search/known.py` only. Session K's desk checked these peaks against longer lists; its verdicts are in `KNOWN.csv` on branch `known-desk`.

**Two pairs of peaks** (details, chance counts, boxes and rules: `results/part-a/LINKS-H.md`)
1. **Linked candidate, two TESS sectors and two ground images; worker E has it.** S10 1-1 fast (630, 773), z 8.2, with S37 1-1 fast (1216, 995), z 10.1 (searched by B and E), two years later. Worker E had, without knowing of my peak, found two DECam sources of March 2021 that fit S37, and written a narrow box for Sector 10. My peak, pushed three hours before, lies 1.6 px from its middle with the same velocity. One orbit fits all four (probability 0.76): 21.5 au from the Sun, a about 54 au, e 0.64, tilt 24.65 deg, closest approach about 19.7 au. E's last test, on one more ground image, did not pass; E had noted before that this image is shallow. Not confirmed from the ground. Worker E's separate code supports my S10 peak (S/N 8.5, opposite motion 3.0).
2. **Linked candidate, three TESS sectors:** S13 1-2 slow (73, 1988), z 11.7, found by worker M; S27 1-1 slow (120, 2026), z 7.7; S67 1-4 slow (529, 1565), z 11.3. The first two gave a box of 123 x 42 px in S67; it was pushed at 18:03:12 UTC, then the images were loaded, and the only forward peak in the widened box is this one, with the predicted speed and direction. One orbit fits all three (probability 0.97): 36.0 au from the Sun in 2019, a 43.5 au, e 0.19, tilt 24.4 deg. So it is a body beyond Neptune, not a Centaur. Tried freely against 315 peak lists, the S67 peak links to these two and to nothing else. No JPL object is within 4.4 deg on all three dates. Weak points: one clause of my rule had the wrong sign for this CCD (moving "to smaller x"; explained in the record); the S27 peak is 0.6 mag fainter than the others and has the weakest picture; chance links in the first step were 0.2 to 0.4 for all 12 peaks tried, so the weight rests on the S67 box. A review by a separate AI agent could not break it and found no match in the MPC, JPL, isolated-tracklet and SkyDex/GCT lists (`results/part-a/LINKS-H-REVIEW.md`).

   Second look with worker E's separate code: S13 supported (S/N 7.9), S27 **not** supported (5.4, limit 6), S67 not repeated.

**Single peaks worth a look** (one sector each, "peak" and no more)
- S27 1-1 slow (1582, 2040), z 11.0, V about 22.4: clean, eight of eight segments positive, but 2 to 10 px from the CCD edge. No link in 299 lists. Worker E's separate code supports it (S/N 7.3, opposite motion 3.0). Session K names one weak entry, GCT0112, whose place along the orbit is not published; 91 of 1,883 shifted tracks get such an entry by chance.
- S17 1-1 fast (1157, 1520), z 9.6, V about 22.3: clean core with a dark spot beside it. No link.
- S31 1-1 fast (1645, 1565), z 8.8, V about 22.6, 18.2 px/day: clean. No link.
- S5 1-3 slow (1781, 1838), z 7.7: clean. No link.
- S67 1-4 slow (626, 1802), z 10.7, and (390, 1461), z 9.0: clean, no match in `search/known.py`, no link in 315 lists. Positions in `STATUS-H.md`. Session K has not seen them yet.

**S45 2-4** was searched in the slow range for a third sighting of S6 1-4 (960, 1072) with S33 1-3 (1412, 169). Nothing in the box passes the cuts; the field is too noisy for that to mean much. It does hold a peak 2.7 px from the place that worker D had predicted for DP2-U001, very probably Candidate-6 of Han et al. 2026. `results/part-epoch2/s0045_2_4_note.md`.

**A warning for the whole survey.** Some peaks pass all cuts on a few percent of the usual amount of data, in both directions. Over 268 result files, 4 of 6 reversed peaks of z 9 or more are of this kind, and none of 436 peaks of known objects is. `results/part-a/LOW-WEIGHT.md`. This was seen after the fact and is not a tested cut.

## Fields
All fields of part A were claimed by H, J or the lead; H did the ones below, then free fields of parts B and C (S30 1-2, S31 1-1, S27 1-1), all stored under `results/part-a/`. No listed field was free any more at 17:45 UTC.

{{FIELDS}}

## Known objects as a test
{{KO}}

This is a test on real objects, but the brightness is the catalogue value (error 0.3 mag or more) and most are slow: only 13 are in the fast range (12 of them found; the miss is comet C/2022 R3, V 22.45). No full injection test was run in these fields; the "Depth" columns are the protocol's short test (S/N of V 20.5 sources put into the images, measured along the true track, not found blind).

## Forward peaks, z >= 7.5, no match in `search/known.py`
{{UN}}

## Reversed peaks, z >= 7.5
{{REV}}

## Forward peaks that match a known object
{{KN}}

## How it was done
- Check before the first field: S19 1-2 gave the lead's file again, all counts, depths and peaks of z 7 or more to the printed digits.
- Pipeline commit `0af6b87`, own worktree, nothing changed, no threshold or cut changed. Exception: S67 1-4 needs the newer loader and known-object code (`lead` at `dd42d583`), because `0af6b87` knows sectors up to 55 only. The search code is the same.
- Driver, tables and link scripts: `tools/h/`. The link scripts call session P's code unchanged.

## Problems
- This machine needed 14 to 26 minutes for a field.
- JPL's Horizons service cut connections several times. The driver then started the same command again; finished steps are kept.
- S67 1-4: slow range only, for lack of time.
- S45 2-4 (second epoch, near the ecliptic): the fast range was stopped by me after 28 minutes, half done, because the machine ran out of memory for it. There is no fast result for that field. Its slow result file was not finished either; the note uses the peak lists.

## Not checked
- No ground images for any peak of mine, the linked candidate included. S102 1-3, a further test of pair 1, was not run. Worker E's code was run on S13 1-2, S27 1-1 and S10 1-1 only.
- All peaks were judged from one picture each, by me alone. Clean pictures prove little near z 7.5: a reversed peak in S31 1-1 looks almost as good.
- Known-object checks of the joint orbits do not cover reports without published orbits, embargoed lists, or tracklets before June 2018.
- Objects on a CCD for less than about half of the month, objects that leave it before mid-sector, and backward orbits nearer than about 13 au are not covered by the method.
