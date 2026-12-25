# Last check of the report files of A11 and A14 with their new positions

Written 25 December 2026. Work on branch `mpc-final-2`, push there only. **You send nothing to anyone.**

Seven objects went to the Minor Planet Center on 24 December after the check in `tasks/mpc-final.md`. A11 and A14 were held back, because their early and late positions were hardly tied together. Two searches (branch `link-1`, and one of GPT-6.3 Astra, whose report is held back until `second-1` is done) have since found them in other years. A second, blind measurement (branch `second-1`) is still running; do not wait for it, it is compared separately. The new files are on branch `report-2` in `assistant/report/mpc-final/`: `TMOA11.psv` now, `TMOA14.psv` as soon as the file `READY-A14` stands beside it. The version of these two files on `main` is old. How the new positions were accepted: `report-2/HOW.md` on the same branch.

## The work
Do for these two files what `tasks/mpc-final.md` asks, with the programs and the fixed pass rules of branch `mpc-final`. In short:
1. The rules of `mpc-final` stay as they are. Add one, written down before you fit: **with the positions of the file alone, no group of nights may be movable by more than 10 arcsec in any direction with one orbit still fitting within 3 sigma.**
2. Fit each file with both orbit programs (`splits.py` and layup, `bench/orbits/outside_check.py` on branch `bench-1`), then with each night left out.
3. Check the file: format, times (Pan-STARRS warp times must be in UTC, not TAI), station codes, errors, no position twice.
4. Known objects: the lists of `mpc-final`, plus: at the dates and places of the two CFHT images of 2012 (program 11BF25, a survey for distant objects), is there a listed object or isolated tracklet within 3 arcmin?
5. A reviewer on the Fable model sees files and code, not your numbers.

## Output on `mpc-final-2`
- `mpc-final-2/RESULT.md`: first line per object **PASS** or **FAIL**, then the main doubt in one sentence, then the table.
- `mpc-final-2/orbits.json`: the same layout as `mpc-final/orbits.json`, complete elements, for both objects.
Push A11 within 20 minutes of your start. Then look for `READY-A14` on `report-2` every 3 minutes until 02:00 UTC on 25 December 2026, and do A14 when it is there. If it does not come, say so and end. No astronomer has checked this work; say so. Plain words, no personal data, no local paths. Contact nobody, publish nothing.
