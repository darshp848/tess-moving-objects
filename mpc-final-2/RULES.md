# Rules of session mpc-final-2

Written 2026-12-25 00:25 UTC by the machine clock, before any fit in this session. Known before: the result of link-1 for the same positions (A11: largest shift 0.61 arcsec; A14: 64 to 81 arcsec without TESS). So the rule is not blind to those numbers. Nothing is sent to anyone.

1. All pass rules of `tasks/mpc-final.md` hold unchanged.
2. **Added rule, from `tasks/mpc-final-2.md`: with the positions of the file alone, no group of nights may be movable by more than 10 arcsec in any direction with one orbit still fitting within 3 sigma.**

How rule 2 is measured, fixed now:
- A group is a set of nights with no gap over 60 days, as in `tools/splits.py`. An object with only one group fails.
- (a) `could_shift_3sigma` of `splits.py` (linear, worst direction, errors raised to the scatter if that is larger than claimed) must be at most 10 arcsec for every group.
- (b) The same with real refits: every position of the group is shifted together by exactly 10 arcsec, in 24 directions 15 degrees apart and in both senses of the worst direction of (a). After each shift the orbit is fitted again. The smallest chi-square must be more than 9 above that of the unshifted fit.
- PASS needs (a) and (b) for every group. If a refit fails to run and cannot be repaired, the object FAILS.
- Positions are the lines of the file, with the errors of the file. No TESS, no sums of images.

Known objects: a listed object or isolated tracklet within 3 arcmin of a position of the file is a match if its own motion or orbit also fits; one that only lies near is named and followed up. If a list cannot be reached, that is stated and is not counted as "no match".
Any later change is a dated line below this one.
