# Rules of session mpc-final-4 (A35)

Written 25 December 2026, about 04:28 UTC, before any fit in this session. Not blind: `three-1` and `open-1` have published fits that hold these positions and more. Nothing is sent to anyone.

The rules are those of `tasks/mpc-final.md` and `tasks/mpc-final-2.md` (as measured in `mpc-final-2/RULES.md`), unchanged:
1. Both programs (`splits.py` and layup) fit all positions of the file: chance at least 0.001, no residual over 3.5 sigma in either axis.
2. The two programs agree within 0.1 arcsec at every reported time.
3. `splits.py` does not flag the object.
4. Every orbit within 3 sigma is farther than 5 au from the Sun at the times of the positions.
5. At least 5 positions on at least 4 nights in at least 2 years (or a year apart).
6. No known object and no isolated tracklet of others matched. A listed body within 3 arcmin is a match only if its motion or orbit also fits.
7. No error in the file check (time within 1 s of my own header reading, place to all written digits, larger of the two errors, band, station, nothing twice, no future date).
8. Group rule: a group is a set of nights with no gap over 60 days. (a) `could_shift_3sigma` at most 10 arcsec for every group. (b) after a real shift of 10 arcsec and a refit, chi-square rises by more than 9, in 24 directions and both senses of the worst one. A refit that does not converge fails.

Tests without a pass mark (reported, not used for PASS or FAIL): the group rule without 2016, without the VST night, and without 2024; the left-out positions; the two doubtful positions; the TESS track.

For the doubtful position of 1 October 2019, fixed now: region = 3-sigma ellipse of the prediction from all other nights of the file, combined with the measuring error. Moved regions of the same size are laid on the same chip, at least 100 of them, away from the edges. A moved region "holds a source" if a peak passes the same S/N limit as `open-1` used (its own program). I name the position a doubt if more than 1 in 100 hold one.

If a position fails, it is named. No rule is changed and no position is dropped.
