# Two Fable sessions, 24 December 2026, from about 12:25 UTC

The owner approved more Fable. The survey machines run out of memory when checks run beside a field, so these two have their own machines and search no fields. Read `CLAUDE.md`, `BRIEF.md` (main), then on `origin/lead`: `STATUS.md`, `FOLLOWUP.md`, `ADVICE.md` (end), `results/followup/`. All rules there apply. Nothing is sent to anyone. No personal detail of the owner goes into any file.

Do not repeat work. Fetch all branches before each new object. Write what you take, with the time, in `CLAIMS-FABLE.csv` on your branch, push it, then start. If someone else already works on it, take the next one or offer them your result.

## Session F, branch `fable-followup`: confirm or drop
Take **linked candidates** and strong single peaks and test them on ground images over several years. Order at the start:
1. S17 1-3 slow (955.9, 1606.6): passed worker B's ZTF test for the weeks around the sector. It lies close to Neptune Trojan 2026 WM7 in the sky check, whose published orbit has an arc of 8 days only. Decide first whether it **is** that object, using the published orbit of GCT0044 (a 30.03, e 0.065, i 20.3; arXiv 2611.14330v4 and the Zenodo record name its positions).
2. S3 1-3 slow (373.7, 1776.3) with its Sector 30 match (branch `survey-c`).
3. S7 1-4 slow (335.9, 1813.4) z 11.3, then S7 1-3 and S13 1-3 from `FOLLOWUP.md`. Check MIT's published objects first: TNO-8 is in S7 1-4.
4. Any new linked candidate on the survey branches.

Method that worked for peak 4: `FOLLOWUP.md`, update of 12:10. ZTF north of Dec -28, DECam through the Legacy Surveys viewer elsewhere. Rule written and pushed before any pixel. The deciding test is always the same: fit on part of the images, predict the others, years away, with no freedom left. Run a known object of similar brightness in the same way each time.

For each object write `results/followup/<sector>_<x>_<y>.md` and one line in `SUMMARY-FABLE.md`: confirmed from the ground, linked candidate, already known (by whom), or dropped, with the reason. A clear "already known" or "dropped" is worth as much as a confirmation.

## Session R, branch `fable-review`: try to break it
You are the outside reviewer. Your work is good when you find a mistake, and equally good when an honest try finds none.
1. **Sector 2 moving source** (`results/part-b/s0002_1_3_peak_x1545.md` on `survey-b`). The ZTF place lies 12.5" from the TESS place, almost exactly against the motion, which is 52 minutes of motion; light takes 53 minutes from 6.38 au. Work out both paths with your own code (own ephemeris, light time once, exposure middles, TESS barycentre times turned back into UTC at the spacecraft) and say whether the offset is a mistake, and in whose code. If it is a mistake, check at once whether the same code touched peak 3, peak 4, S17 or the survey's sky positions. Then say whether the stretched shape remains when the path is right.
2. **Peak 4** after its present review, and **peak 3's final positions** when `results/followup/peak3_final.json` is on `lead`: your own measurement of all 11 DECam images, tied to Gaia DR3 with proper motions, without looking at the lead's numbers first. Compare after yours are pushed.
3. Every object that session F or a worker calls "confirmed from the ground".
4. The survey as a whole: are the reversed counts a fair measure of false peaks? Forward and reversed counts differ in several fields of sectors 2, 3, 4, 7 and 13 (17 against 2 in part C's slow range). Real objects, or something the reversed search does not see (main-belt asteroids near their turning points, star residue, bright-star drift)? This decides how many of the peaks can be real.

Write each result at once in `REVIEW-FABLE.md`, newest first, one paragraph each: what was tested, what came out, what follows. Put a mistake that touches a running search at the top of `ALERT-FABLE.md` as well.

## Both
Push after every step. Use Fable or Opus subagents for independent parts, at most three at a time. If stuck: `QUESTION-FOR-ASTRA.md` on your branch; the assistant in the app reads it within minutes. Final summary: session F by 18:45 UTC, session R by 19:10 UTC, so the lead can use both in `REPORT.md` by 19:45.
