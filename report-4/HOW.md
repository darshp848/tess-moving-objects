# A35: which positions are in the file

25 December 2026. **Nothing about A35 has been sent to anyone.** AI programs did all of this; no astronomer has checked it. File: `assistant/report/mpc-a35/TMOA35.psv`, 11 positions on 10 nights, September 2016 to September 2024, two telescopes (W84, X11). Built by `report-4/build_a35_final.py`.

**Comment lines changed on 25 December 2026 after the last check** (branch `mpc-final-4`, PASS for the version 7c60f8dc13c95d8b), because its reviewer asked for it: "found" instead of "first seen", and two lines that say that the image of 1 September 2016 belongs to a search for distant objects whose team may already have this object. All 11 data lines are the same. New version: 91205087d606851a.

**The rule** is the one that was used for A19, A24 and A32 (`tasks/mpc-final-3.md` on branch `report-3`): both programs see the source at S/N 5 or more; each passes its own rules; the places differ by at most 0.15 arcsec per axis and 3 combined errors; the times agree within 1 s; no session names a doubt that says the source may be something else. The place of the second program is written, with the larger of the two errors.

**What the reader should know**
- The rule is older than these numbers, but the lead assistant sorted the positions after it had read all results, the review included. Six positions are out, and all six lie on the orbit. Leaving them out makes the arc shorter (2016 instead of 2013), not longer.
- The axis-ratio limit that takes out 3 June 2019 and 3 July 2023 was in the first program but not in the written rules of `open-1`.
- The second program was written separately. In `open-1` it was given the places; in `three-1` its author measured before seeing any result. Both programs are the work of Claude models. A model of another family (GPT-6.3 Astra) is to measure the images before anything is sent.
- The image of 1 September 2016 has a wide filter (VR), so no magnitude is given.

First number: first program, second number: second program. Difference: second minus first, east and north, in arcsec.

| Image | Middle, UTC | Station | Band | S/N | Difference | In the file? |
|---|---|---|---|---|---|---|
| dec107296 | 2013-09-19 02:23:35 | W84 | r | 5.4, 6.7 | +0.012, -0.013 | **out:** reviewer: weak single raw frame of 30 s, 0.4 to 0.6 mag brighter than expected |
| c4d_140808_053146 | 2014-08-08 05:30:43 | W84 | r | 5.2, 5.2 | -0.004, +0.019 | **out:** reviewer: badly chosen frame, 0.26 arcsec off the orbit, frames of that night must not be used alone |
| c4d_160901_020914 | 2016-09-01 02:05:05 | W84 | VR | 46.8, 43.6 | +0.003, +0.003 | in |
| OMEGA.2018-11-20T01:54:31.243 | 2018-11-20 01:56:31 | X11 | i | 5.7, 6.4 | +0.020, -0.044 | in |
| OMEGA.2018-11-20T01:59:15.684 | 2018-11-20 02:01:15 | X11 | i | 5.7, 5.9 | -0.012, +0.092 | in |
| OMEGA.2018-11-20T02:03:59.945 | 2018-11-20 02:05:59 | X11 | i | 5.1, 4.9 | -0.016, +0.008 | **out:** S/N under 5 in one program (4.9) |
| c4d_190603_100206 | 2019-06-03 10:02:51 | W84 | g | 8.5, 8.7 | -0.020, -0.023 | **out:** fails the axis-ratio limit of the first program |
| c4d_191001_021333 | 2019-10-01 02:14:18 | W84 | i | 9.6, 9.8 | +0.014, -0.045 | in |
| c4d_201107_031321 | 2020-11-07 03:14:06 | W84 | g | 7.5, 6.3 | -0.155, +0.020 | **out:** the two places differ by more than 0.15 arcsec |
| c4d_201119_012607 | 2020-11-19 01:26:52 | W84 | g | 9.9, 8.7 | -0.071, -0.006 | in |
| c4d_230703_095542 | 2023-07-03 09:56:57 | W84 | z | 5.4, 5.0 | -0.080, +0.006 | **out:** fails the axis-ratio limit of the first program, S/N near 5 in both |
| c4d_230713_102047 | 2023-07-13 10:21:32 | W84 | r | 10.7, 9.7 | +0.007, -0.011 | in |
| c4d_230717_093619 | 2023-07-17 09:37:04 | W84 | r | 13.2, 15.0 | -0.006, -0.006 | in |
| c4d_230730_073116 | 2023-07-30 07:31:56 | W84 | z | 9.2, 9.2 | -0.001, +0.011 | in |
| c4d_230731_064046 | 2023-07-31 06:41:26 | W84 | z | 8.8, 7.9 | -0.005, +0.002 | in |
| c4d_240824_092036 | 2024-08-24 09:21:21 | W84 | i | 7.0, 7.2 | +0.053, -0.022 | in |
| c4d_240904_025650 | 2024-09-04 02:57:35 | W84 | r | 9.7, 10.8 | +0.031, +0.028 | in |
