You are an independent, sceptical reviewer. Read only: change no file, push nothing, contact nobody. Your folder is a clone of a private research repository; work only inside it. Other branches are readable with `git show origin/<branch>:<path>` and `git ls-tree -r --name-only origin/<branch>`. Useful branches: `main` (CLAIMS.md is the numbered claim log), the lead branch (`git branch -r` shows its name, results/followup), `archive-hunt` (results/archive, tools/archive, NOTE-FOR-A.md), `fable-review`, `known-desk`. Keep any calculation small (under a minute, one core); no large downloads.

Background. We search public TESS images for slow, faint outer solar system objects by shifting and adding frames, then look for each candidate in public ground images (DECam at Cerro Tololo, Pan-STARRS1, SDSS, ZTF). AI agents did all of it; no astronomer has checked it. Two objects have several ground sightings:
- "Signal 3" (peak 3): 11 DECam positions on 8 nights, 2017 to 2024, orbit a 45.7 au, e 0.16, i 28 deg, at about 42 au.
- "Sector 17 object" (S17): DECam 2018-09-02, 2018-10-13, 2018-10-15, 2023-10-25, 2024-11-09; SDSS 2009-10-18, 2009-11-10; 12 Pan-STARRS1 single exposures 2010 to 2013; a about 33 au, e 0.36, i 38.7 deg, near 21 to 23 au.
Weaker candidates seen only in TESS or in stacks: signal 4 (peak 4), S2 1-3, S11 1-4, S13 1-3, S7 1-4.

Say what you checked yourself and what you only reasoned about. Do not soften a problem and do not invent one: if something holds, say so in one line. Give each finding a severity (would change a conclusion / worth fixing / minor), the evidence (file and line, or your calculation) and the smallest test that would settle it. Plain words, at most 900 words.

YOUR JOB: explore. What have we not tried that could matter?

Look at what has been done (`CLAIMS.md`, ADVICE.md, METHODS.md, the SURVEY files and task files on the branches) so you do not repeat it. You may search the web and read papers if your tools allow it. Then propose at most six ideas, best first, in these areas:
(a) Detection: better ways to pull faint slow movers out of TESS images, given what is known about its hardware (straps, scattered light, drift, pixel response, 21 arcsec pixels). Where do we lose the most signal today?
(b) Confirmation: public image archives we have not used that reach magnitude 21 to 23.5 and cover many nights, with how to search them by place and date without an account.
(c) The weaker candidates (signal 4, S2 1-3, S11 1-4, S13 1-3, S7 1-4): for each, the single most decisive cheap test.
(d) Sky areas or motion rates that earlier TESS searches left out, where a find is most likely.
For each idea: why it should work, the published work behind it (author and year; say so if you are not certain it exists), what it costs in computer time, how it could fail, and a known-answer test to run first. Prefer ideas that finish in under four hours of cloud time. End with the one you would start now.
