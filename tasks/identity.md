# Are any of our objects already known? The strict check

Written 25 December 2026, 00:10 UTC. Work on branch `identity-3`, push there only. **You send nothing to anyone.**

## Why
An object seen by others for a few days or weeks has a poor orbit in the lists. Carried to our dates, that orbit points to the wrong place, so a comparison at OUR dates says "no match" although it is the same object. The way round is to carry our good orbits to THEIR dates. Session `identity-2` did that for A2 to A11 and A13 (`IDENTITY-2.md`, part 1) and found two objects of others that all earlier checks had missed. **We find no record of it for A19, A24, A27, A32 and A14.** Four of these are already reported and published.

## The work
1. Rules first: push `identity/RULES.md` (take `identity2/RULES-Q.md`, branch `identity-2`). Reuse that session's programs.
2. Objects, in this order: **A19, A24, A27, A32**, then A14, then once more A2, A5, A13, A11 and A1 with the newest orbits. Orbits: `mpc-final/orbits.json` (branch `mpc-final`) and the notes on `mpc-1` to `mpc-3`; for A1 `results/followup/peak3_final.md` (branch `lead`).
3. Lists, as fresh as you can get them, each with its date: the Minor Planet Center's orbit file with the observations of every distant object, comet and unusual object that has a short arc or a poor orbit (also those announced in December 2026); its isolated tracklets of all years; OrbitSift version 6 (arXiv 2611.14330v6, folder `anc/`); the positions of Giorgi (Zenodo 25157200); the public SkyDex lists of distant objects; the newest circulars that can be read without an account. Include comets: A19 moves backwards on a long orbit, as many comets do.
4. For each listed object or tracklet: our orbit with its error region at their first, middle and last date. Keep pairs that could agree, fit both sets of positions together, and decide by the rule: same, different, or not decided. A fit that does not converge is "not decided", never "no match". Count chance matches with shifted copies of our orbits.
5. Known answers first: the matches in `IDENTITY-2.md` must come out again.
6. A second subagent repeats every "same" and every "not decided" with its own program. A reviewer on the Fable model reads rules, code and numbers.

If one of A1, A2, A5, A13, A19, A24, A27 or A32 turns out to be a known object: write `ALERT.md` at the top of your branch at once, with the name, whose object it is and the numbers, and push it.

## Output on `identity-3`
`identity/RESULT.md`: verdict first, one line per object: known (as what, whose), not in the lists named, or not decided (against what). Then the table of lists with dates and sizes, and what could not be read. A19, A24, A27 and A32 by **01:45 UTC**, everything by **02:45 UTC on 25 December 2026**. If time runs short, say what is missing.

No astronomer has checked this work; say so. Plain words. "No match" means only: not in the lists named, on the date named. No personal data, no local paths. Contact nobody, publish nothing.
