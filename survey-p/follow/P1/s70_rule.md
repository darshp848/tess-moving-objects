# P1 in Sector 70, camera 1 CCD 3: second program. Rule

Written 25 December 2026, 05:33 UTC, before this code read any Sector 70 pixel. AI checker session. Nothing was sent to anyone.
Known beforehand: the first program's peak (z 11.5, x 706.32, y 1273.32, 0.555 and -10.535 px/day, no known asteroid marked) and its link with Sector 83. The path is therefore given, not found blind.

1. **Data.** Public MAST cube, rows 1110 to 1454, columns 650 to 769 (trimmed, from 0), all 200 s frames, trimmed means in 1 h bins. Star subtraction as for Sector 83: pixel median, 5 low-rank parts, background median 17 x 17 px, clipping. Fixed at 5 parts; 2 and 10 are shown for information only.
2. **Main number.** S/N at the exact path, over the scatter of at least 300 paths shifted by more than 5 px, without masks. **Confirmed by the second code: S/N 7 or more and above every shifted path.**
3. Also: halves, odd and even hours, eight parts, known asteroids masked, the same path run backwards.
4. **Own places** in three parts of the sector, errors from the S/N curve widened by the measured noise, and 0.1 px added.
5. **Two-sector orbit** from my own places only (three in Sector 83 from `tess_check.md`, three here), Sun and four giant planets, light time, TESS positions from JPL. It fits if the chi-square has a chance over 0.01 for its free numbers and the orbit is bound.
6. Count of catalogued asteroids within 2 px of the path; bright objects at mirrored or shifted columns.
