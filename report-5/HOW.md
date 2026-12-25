# A36 (P4 of `survey-p`): which positions are in the file

25 December 2026. **Nothing about A36 has been sent to anyone.** AI programs did all of this; no astronomer has checked it. File: `assistant/report/mpc-a36/TMOA36.psv`, 11 positions on 8 nights, September 2000 to August 2024, three stations (645, T14, W84). Built by `report-5/build_a36_final.py` from branch `p4-1`.

**Changed on 25 December 2026 after the last check** (branch `mpc-final-5`, PASS for the version 96aaf3cd0389d1f7), because it asked for it: the four magnitudes and their errors are now the ones that it measured against 80 to 100 Pan-STARRS stars each (two of the old ones rested on a standard zero point), and the comment gives the time error of the Sloan frames as 5 seconds instead of 1 minute. All positions, times and errors of the 11 lines are the same. New version: 3ef14e0e1c5b4c20.

**The rule** is the one that was used for A19, A24, A32 and A35 (`report-4/HOW.md` on branch `report-4`): both programs see the source at S/N 5 or more; each passes its own rules; the places differ by at most 0.15 arcsec per axis and 3 combined errors; the times agree within 1 s; no session names a doubt that says the source may be something else. The place of the second program is written, with the larger of the two errors.

**What the reader should know**
- Two of the 13 positions of `p4-1` are out because its reviewer doubts them: 29 October 2015 and the Sloan i frame of 19 September 2001. Both lie on the orbit. The rule is older than these numbers, but the lead assistant applied it after it had read all results.
- `survey-p` had counted only four agreed positions. `p4-1` measured everything again with other programs, as its task said beforehand, and there was no third try.
- The second program was run without knowing which regions held the object. Both programs are the work of Claude models and use the same pixels and stars. A model of another family (GPT-6.3 Astra) is to measure the images before anything is sent.
- **Others searched these images.** Six of the 11 positions come from the DECaLS survey, whose archive images another team searched for distant objects; three groups searched a public catalogue made from such images (`p4/known/KNOWN.md`). The file says so.
- Magnitudes stand only at the r and i images of the Dark Energy Camera.
- The time of the Sloan frames is good to about 5 s (45 known asteroids in the same runs; `mpc-final-5/old-images.md`), which is 0.004 arcsec for this object.

First number: first program, second number: second program. Difference: second minus first, east and north, in arcsec.

| Image | Middle, UTC | Station | Band | S/N | Difference | In the file? |
|---|---|---|---|---|---|---|
| sdss-1659-2-158-r | 2000-09-03 05:49:39 | 645 | r | 7.6, 7.6 | -0.012, -0.001 | in |
| sdss-1659-2-158-g | 2000-09-03 05:54:26 | 645 | g | 6.7, 7.4 | +0.017, -0.011 | in |
| cfht-602494 | 2001-09-11 09:33:26 | T14 | R | 28.3, 27.2 | +0.007, -0.005 | in |
| sdss-2576-5-52-r | 2001-09-19 06:01:31 | 645 | r | 7.3, 7.7 | -0.005, -0.033 | in |
| sdss-2576-5-52-i | 2001-09-19 06:02:43 | 645 | i | 5.3, 5.2 | +0.000, -0.008 | **out:** reviewer: own detection finds nothing there, S/N 4.3 to 5.0 |
| decam-488158-N1 | 2015-10-29 00:53:18 | W84 | z | 6.8, 7.2 | +0.003, +0.003 | **out:** reviewer: long shape, S/N 6 to 7, a Pan-STARRS detection within 0.1 arcsec; the shape limit was read again after the number was seen |
| decam-562820-N10 | 2016-08-11 05:43:50 | W84 | g | 17.0, 17.9 | +0.001, -0.004 | in |
| decam-660462-N26 | 2017-07-21 05:42:20 | W84 | r | 15.8, 15.9 | -0.003, +0.008 | in |
| decam-660463-N26 | 2017-07-21 05:44:38 | W84 | g | 19.0, 19.7 | -0.005, -0.002 | in |
| decam-661964-N27 | 2017-07-25 06:49:34 | W84 | r | 14.6, 14.3 | -0.005, +0.005 | in |
| decam-661967-N27 | 2017-07-25 06:58:48 | W84 | g | 17.8, 16.9 | -0.000, +0.001 | in |
| decam-669945-S28 | 2017-08-21 04:20:01 | W84 | r | 11.5, 10.4 | +0.001, +0.010 | in |
| decam-1321786-S11 | 2024-08-26 06:28:56 | W84 | i | 10.1, 10.0 | -0.007, -0.001 | in |
