# Rules of session mpc-final-5 (A36)

Written 25 December 2026, about 06:58 UTC, before any fit or image in this session. Not blind: `p4-1` and `report-5` have published fits of these positions, and I have read them. Nothing is sent to anyone.

The rules are those of `tasks/mpc-final.md` and `tasks/mpc-final-2.md`, as in `mpc-final-4/RULES.md`, unchanged. (`tasks/mpc-final-2.md` is not on `main`; I read it in commit 26d595df, branch `report-2`.)
1. Both programs (`splits.py` and layup) fit all positions of the file: chance at least 0.001, no residual over 3.5 sigma in either axis.
2. The two programs agree within 0.1 arcsec at every reported time.
3. `splits.py` does not flag the object.
4. Every orbit within 3 sigma is farther than 5 au from the Sun at the times of the positions.
5. At least 5 positions on at least 4 nights in at least 2 years (or a year apart).
6. No known object and no isolated tracklet of others matched. A listed body within 3 arcmin is a match only if its motion or orbit also fits.
7. No error in the file check (time within 1 s of my own header reading, place to all written digits, larger of the two errors, band, station, nothing twice, no future date). For the Sloan frames the check is that the written time follows from the header by the stated way of reading; how certain that way is, is job 5.
8. Group rule: a group is a set of nights with no gap over 60 days. (a) `could_shift_3sigma` at most 10 arcsec for every group. (b) after a real shift of 10 arcsec and a refit, chi-square rises by more than 9, in 24 directions and both senses of the worst one. A refit that does not converge fails.

Tests without a pass mark (reported, not used for PASS or FAIL): the group rule without the Sloan frames, without the CFHT night, without 2024; the left-out positions; the old images; the Sloan times; the TESS track of Sector 83; comment lines.

Old images, fixed now. Region = 3-sigma ellipse of the prediction from all other nights of the file, combined with the measuring error. Moved regions of the same size are laid on the same image, at least 1,000 of them, away from the edges. A moved region "holds a source" if a peak in it passes the limits of the two programs of `p4-1`, both of them. I name the position a doubt if more than 1 in 100 hold one, or if a deep image of another night shows a source of similar or greater brightness within 1.5 arcsec of the place, or if the place fits a listed asteroid in position and motion.
TESS: the track of Sector 83 as `survey-p` wrote it, with its errors. If these errors are not written, I say which errors I took.

If a position fails, it is named. No rule is changed and no position is dropped.
