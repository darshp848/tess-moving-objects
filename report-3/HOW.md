# Which of the 21 added positions went into the files

25 December 2026. Made by AI programs; no astronomer has checked it. Nothing was sent.

The rule is in `tasks/mpc-final-3.md` on this branch. It was pushed at 01:37 UTC, before session `second-2` started. The places of `second-2` were locked at 02:02 UTC (branch `second-2`, commit c206c0b8) and compared after that. The list given to `second-2` held 33 places: 21 where `arcs-1` had accepted something, and 12 controls 15 to 45 arcsec beside such places. It was not told which were which.

**Controls:** 9 could be measured, and all 9 came out "not seen". One lay at a chip edge, two images could not be fetched.

**Of the 21:**

| Outcome | Number | Images |
|---|---|---|
| in the files | 10 | A19: 193623, 289797, 420184, 420185, 862902, 960161; A24: 1320908, 1320909; A32: 789146, 789147 |
| out: labelled "not usable", because the archive's own mask marks the pixels | 6 | A19: 289629, 289670, 289711, 289843, 289885 (mask value 128, "transient"), 1534609p (masked column) |
| out: places differ by more than 0.15 arcsec | 1 | A19: 1534610p (0.18 arcsec east, 0.6 sigma; trailed image) |
| out: a fixed source at the place | 1 | A19: 286349 (`second-2` finds S/N 5 there on another night and in a stack) |
| out: a doubt that `second-2` could not settle | 1 | A19: 414278 (S/N 7 in a stack that holds the same exposures) |
| out: image could not be fetched | 2 | A5: both images of 8 March 2015 |

In all five images with mask value 128 `second-2` does find a point source of S/N 10 to 17, close to the place of `arcs-1`. The pipeline sets this value for things that appear in one exposure and not in others, which a moving object does. They still stay out, because the rule was fixed before and is not changed after the numbers are known.

All 10 accepted places agree within 0.06 arcsec per axis. The place of `second-2` is written, with the larger of the two errors. **Both sessions are Claude models** (Opus and Fable); GPT did not measure these images. A5 gets no added position.

Files: `assistant/report/mpc-added/TMOA19.psv`, `TMOA24.psv`, `TMOA32.psv`. They hold only the added positions.

Questions for the last check beside the ones in the task: is A19 in 862902 bothered by the fixed star 3 arcsec away, and is 193623 (S/N 6 to 7) safe?

**How they will be sent (added 02:10 UTC).** Session `mpc-final-3` found this sentence in the instructions of the Minor Planet Center: "Observations of the same object on different nights must be given the same temporary designation only if they are reported in the same message". So these files are **not** submitted under the old names. If they pass the last check, the open request at the help desk (MPCHLP-7734) is used to ask how the Center wants them.
