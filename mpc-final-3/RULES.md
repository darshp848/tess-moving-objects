# Rules for part 2

Written 25 December 2026, about 02:06 UTC, before the files to be checked were there. Not blind: `arcs-1` has already published fits with all 21 positions, and I repeated those fits as a trial of the programs. Nothing is sent to anyone.

For each object, with the positions sent before and the added ones together:
1. All pass rules of `tasks/mpc-final.md`, unchanged (both programs, chance at least 0.001, no residual over 3.5 sigma, programs within 0.1 arcsec, no flag of `splits.py`, farther than 5 au, at least 5 positions on 4 nights, no known object matched, no file error).
2. The group rule as in `mpc-final-2/RULES.md` on branch `mpc-final-2`: largest shift at most 10 arcsec by the linear test, and a real shift of 10 arcsec raises chi-square by more than 9 in every one of the refits.
3. Each added position against the orbit from the old ones alone: at most 3.5 times the combined error (its own and that of the prediction), east and north.
4. File: every added line is one that counts in `compare.json`; place of `second-2` to all written digits, larger of the two errors, time within 1 s of my own header reading, station right, no position twice, none that was sent before (same station within 60 s, or same place, or same image). All that count are there; a missing one is named but is no error.

Order of blame: a position that fails is named, and no rule is changed.
