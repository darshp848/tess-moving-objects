# Last check of the added positions of A19, A32, A5 and A24

Written 25 December 2026. Work on branch `mpc-final-3`, push there only. **You send nothing to anyone.**

These four objects were reported to the Minor Planet Center on 24 December (`assistant/report/mpc-final/` on `main`). Session `arcs-1` has since found 21 more positions (`arcs/RESULT.md`, `arcs/positions.json`). A blind measurement of the same places is running (branch `second-2`). **Do not push anything about places, detections or non-detections before `second-2/positions.json` is on that branch;** the other session must stay blind. Keep such notes on your machine until then. The owner has allowed the lead assistant to send the positions that pass.

## Which positions go into the files (fixed now, before any result of second-2)
The same rule as for A11 (`report-2/HOW.md` on branch `report-2`): a position counts only if
- `arcs-1` accepted it, and `second-2` labels it "seen" (S/N 5 or more, all its rules hold);
- the two places differ by at most 0.15 arcsec per axis and at most 3 times the combined error, and the times agree within 1 s;
- no session names a doubt that says the source may be something else.
The place of `second-2` is written, with the larger of the two errors. The lead assistant builds the files. They hold **only the added positions**, never one that was sent before.

## Part 1, start at once
1. **Times.** For each of the 21 images read the header yourself: middle of the exposure in UTC, telescope, station code, filter, program. Where asteroids are in the image and bright enough, test the time with them.
2. **Whose images?** For each observing program: what was it for, and did its team search for distant objects? Look closely at the CFHT program 05AL02 of April 2005 (the Legacy Survey, used by the Canada-France Ecliptic Plane Survey), 12AH07, DECam 2014A-0608 (the HiTS survey; Pena et al. published moving objects from it), 2015A-0371 and 2014A-0620. If such a team published a list, compare it with our object at that date.
3. **Already known?** At the date and place of each added position: listed objects (JPL, all classes, with a test object to show that the query works), and isolated tracklets within 3 arcmin and a week. For A19 and A32 also with the improved orbit over all years, with the programs of branch `identity-3`.
4. Does the Minor Planet Center want added positions of an object that it has not named yet in a new file with the same temporary name? Read its public pages and quote the sentence. Do not contact it, not even its test page.

## Part 2, when the files are there
The files come to branch `report-3`, folder `assistant/report/mpc-added/`, with a file `READY`. Look every 3 minutes until 04:00 UTC on 25 December 2026. Then, for each object, with the positions sent before **and** the added ones:
- the fit with `splits.py` and with layup, each night left out, the pass rules of `tasks/mpc-final.md`, and the group rule of `tasks/mpc-final-2.md` (no group of nights movable by more than 10 arcsec);
- the added positions against the orbit from the old ones alone: each within 3.5 times the combined error;
- the file check, line by line. No position twice, none that was sent before.
A position that fails is named; do not change a rule and do not drop it silently. The lead assistant then takes it out, and you check the new file.

## Output
`mpc-final-3/RESULT.md`: per object **PASS** or **FAIL** in the first line with the first 16 characters of the file's sha256, the main doubt in one sentence, then the tables. `mpc-final-3/orbits.json` in the layout of `mpc-final/orbits.json`. If an object turns out to be known, or a position that was already sent is wrong, push `ALERT.md` at once. A reviewer on the Fable model sees files and code, not your numbers.
No astronomer has checked this work; say so. Plain words, no personal data, no local paths. Contact nobody, publish nothing.
