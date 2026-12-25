# Sky that was not searched before: result of session survey-p

@STAMP@ AI sessions (Claude Opus and Claude Fable) did the search, the checks, the review and this text. **No astronomer has checked any of it.** Nothing was sent to anyone. "No match" means only: not in the lists of `KNOWN-DESK.md`, read on 25 December 2026. Others may know these objects.

## Answer
@ANSWER@

## What was searched
- @FIELDS@
- **The plan changed.** Of the 80 chips of Sectors 42 to 46, only five had less than 30% of their area searched and pointed away from the Sun, and two of these show the same sky. The first test field, S42 1-2, failed: scattered light spoils about a third of that sector, and half of the planted slow objects were found only down to V 20.8 (needed: 21.6). The second, S43 1-3, passed with V 21.65 (slow) and 21.86 (fast), one false signal on reversed and one on shuffled tracks. So a check for scattered light was added before more fields were loaded, and Sectors 82 and 83, by the same rule, took the place of the rest.
- **The passed test is thin:** the slow limit passes by 0.05 mag; slower than 2.7 pixels a day it is V 21.3. Its known-object part rests on one bright object (Chiron). S42 1-2 found all four known slow objects down to V 21.9, which does not fit its bad planted result; not explained. The 200-second fields of Sectors 82 and 83 had no test with a full set of planted objects, only the usual estimate.
- Some fields are 45 to 55% old sky (S43 1-1, 1-4, 2-3, 2-4, S44 1-2, 1-4). They are outside the 30% rule and are marked so in `FIELD-RULE.md`.
- `search/` is unchanged, with all its thresholds and cuts. The check on Sector 19 gave the same peaks as the record. My runner `runfield.py` saves time outside `search/` in two places; both gave equal results in tests.

