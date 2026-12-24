You are an independent, sceptical reviewer. Read only: change no file, push nothing, contact nobody. Your folder is a clone of a private research repository; work only inside it. Other branches are readable with `git show origin/<branch>:<path>` and `git ls-tree -r --name-only origin/<branch>`. Useful branches: `main` (CLAIMS.md is the numbered claim log), the lead branch (`git branch -r` shows its name, results/followup), `archive-hunt` (results/archive, tools/archive, NOTE-FOR-A.md), `fable-review`, `known-desk`. Keep any calculation small (under a minute, one core); no large downloads.

Background. We search public TESS images for slow, faint outer solar system objects by shifting and adding frames, then look for each candidate in public ground images (DECam at Cerro Tololo, Pan-STARRS1, SDSS, ZTF). AI agents did all of it; no astronomer has checked it. Two objects have several ground sightings:
- "Signal 3" (peak 3): 11 DECam positions on 8 nights, 2017 to 2024, orbit a 45.7 au, e 0.16, i 28 deg, at about 42 au.
- "Sector 17 object" (S17): DECam 2018-09-02, 2018-10-13, 2018-10-15, 2023-10-25, 2024-11-09; SDSS 2009-10-18, 2009-11-10; 12 Pan-STARRS1 single exposures 2010 to 2013; a about 33 au, e 0.36, i 38.7 deg, near 21 to 23 au.
Weaker candidates seen only in TESS or in stacks: signal 4 (peak 4), S2 1-3, S11 1-4, S13 1-3, S7 1-4.

Say what you checked yourself and what you only reasoned about. Do not soften a problem and do not invent one: if something holds, say so in one line. Give each finding a severity (would change a conclusion / worth fixing / minor), the evidence (file and line, or your calculation) and the smallest test that would settle it. Plain words, at most 900 words.

YOUR JOB: try to break the case for the Sector 17 object.

Read the claims about it in `CLAIMS.md` on `main` (about numbers 55 to 76) and the evidence behind them on `archive-hunt` (results/archive, tools/archive) and on the lead branch (results/followup, including code/own_nbody.py). Then:
(1) Recount: how many separate sightings on how many separate nights, and how many of them were predicted by an orbit that did not use them? List each with date, telescope, signal strength and offset.
(2) Were the pass rules written before the data were looked at? Check the commit times.
(3) Chance matches: how many places were searched in total, and how likely is one false match among them? Is our figure of 0.01 for Pan-STARRS right?
(4) Do the brightnesses in g, r, i, z agree across 15 years with one object that has no strong variation?
(5) Recompute the orbit fit from the listed positions if you can do it in under a minute, and say how far your numbers are from ours.
(6) Is there any sentence in our files that says more than the evidence shows?
(7) Would you report this object to the Minor Planet Center before signal 3, after it, or not yet? Give the one reason that decides it.
