# Rules for testing borrowed tools (branch `tools-1`)

Written 24 December 2026, before any test was run. Session `tools-1` (an AI session; no astronomer has checked this).
Source of the ideas: public repository `macrogrants/skydex`, code under the MIT License (`tools/THIRD-PARTY.md`). Read: nine programs and the text of three entries. A later change of a rule is a new dated line at the end, with the reason.

## 1. What is new to us, what we have, what does not fit
`G/` = `findings/code/gaia-dr4-5098635773927579904-dark-companion/`, `D/` = `findings/followups/tic-209451163-duotransit/code/full-frame-dips-and-periods/`, `H/` = `findings/followups/tic-375035131/code/harmonic-refit-and-holdout/`.

| Idea | Where | State here | Test it? |
|---|---|---|---|
| Fit again without each year, on odd and on even visits, without the visits that pull hardest | `G/analyze.py` (`main`); the last one only in the entry's text | **Partly.** We leave out each night (`mpc/` files on `mpc-1` to `-3`; night sums in `safeguards/part2a`, `part2b`). Not the rest, and not with one rule for all objects | yes, `splits.py` |
| Smallest value that ANY allowed orbit gives, not the value of the best orbit | `G/analyze.py` (`floor`) | **New.** We quote best orbit and formal error | yes, `splits.py` |
| A rival explanation gets extra free numbers and must still lose by BIC | `G/scan_test.py`, `orbit.vet` | **New** for orbits | yes, `splits.py` |
| Raise the errors until they match the observed scatter | `G/orbit.py` (k), `H/controls.py`, `H/hold.py` | **Partly**: noise is scaled locally in `search/clean.py`; not for orbits. Danger: it can hide a wrong link. So it is used for ranges only, never to pass a fit | yes, `splits.py` |
| Fit early data, predict later data | `H/hold.py` | **Have it**: `search/followup.py` (`ztf_years_test`), `methods/peak2*.py` | through the odd/even and year splits only |
| Model of every Gaia star with fitted star shape and pointing shifts | `D/tesspix.py` (`scene`, `extract`) | **New.** We use a slow curve per pixel and 32 learned patterns (`search/clean.py`, variants in `methods/clean2.py`) | yes, `scene.py` |
| Drop the times with strong scattered light (brightest 3% of the background) | `D/tesspix.py` (`detrend`) | **Partly**: noisy bins get low weight in `search/clean.py`; no fixed rule | yes, `scene.py` |
| Thousands of random wrong answers near the signal as the measure of noise | `H/controls.py` | **Partly**: 2,000 random places in `methods/forced.py`; shuffled time halves and reversed time (`METHODS.md`). Not random wrong orbits near a claimed signal | yes, `nulls.py` |
| Same search on upside-down data | text of the duotransit entry | **Tried and dropped**: negative peaks (`METHODS.md`, summary point 5) | no |
| Zero points of old catalogues from field stars of like brightness | `G/old_motion_field.py` | **Have the useful part**: each image is tied to Gaia stars. Proper motions of old catalogues do not exist for an object that moves arcseconds an hour | no; to the checklist: offset measured on stars of similar brightness |
| Terms in the scan angle of Gaia | `G/scan_test.py` | Does not fit: no scan angle in our data. The counterpart, an offset per telescope, is in `splits.py` | as a rival |
| Period search, odd against even transits, stellar masses, light of a companion | several | Does not fit: nothing repeats and no star is involved | no |
| Position of the signal on the pixels | `D/audit.py` | **Have it**: maps in `methods/forced.py`, `search/vet.py` | no |

## 2. Tests and pass limits
**`splits.py`.** Decision rule, fixed now. An object is *flagged* if any of these holds:
 (a) all positions, one orbit, errors as claimed: chance of so bad a fit under 0.001;
 (b) a night predicted from all other nights misses with chance under 0.001 divided by the number of nights (errors of prediction and measurement both counted);
 (c) the rival "this night is another source" beats the single orbit by more than 10 in BIC;
 (d) no bound orbit fits.
Offset per telescope, time error, odd/even, years and influential positions are reported, not used for the flag; a preference over 10 in BIC is a *named doubt*.
- *Known answers.* The first eight objects of this list that have positions on 12 nights or more since 2010 from the stations W84, T14, F51, F52, 568, G96, V00, 695, T09, T12 or 304: 2008 KV42, 2014 UZ224, 2015 RR245, 2013 FT28, 2012 VP113, (54598) Bienor, (120347) Salacia, 2011 KT19, 2013 RF98, 2014 SR349, 2010 WG9, 2002 MS4. From each, 40 random sparse arcs: 6 to 12 nights over 3 years or more, 1 or 2 positions a night. Errors: those sent with the positions, or the scatter of the station.
- *Wrong links.* In each arc one night is replaced: by a source with the motion of another object of the list, 0.5 to 30 arcsec from the true place (even in the logarithm). A source far away is too easy and is only checked once per object.
- *Before* = the total chi-square alone, rule (a). *Pass:* true arcs flagged in at most 5%; wrong links 3 arcsec or more off flagged in at least 90%; the wrong night named in at least 80% of the flagged. And the range over all orbits must contain JPL's values (distance, size, eccentricity, tilt) in at least 95% of true arcs. If the flag catches no more than (a), this is said, and only the parts that add something are kept.
- The orbit program must agree with JPL Horizons within 0.05 arcsec over 10 years.

**`scene.py`.** Fields: Sector 19 camera 1 chip 2 (crowded) and Sector 23 camera 1 chip 2 (ordinary), both used by `methods/`. Same planted objects (`methods/bench.py`, `clean2.py`), same known objects, same search. *Pass:* in the crowded field median S/N of the planted objects up by 5% or more (the limit used in `METHODS.md`), or two more known objects over 7.5; in no field a loss of more than 2%, or more than two additional reversed peaks over 7.5. If the first look on strips fails, stop there.

**`nulls.py`.** At least 2,000 random wrong orbits near the place, same images, true track kept out. *Pass:* (1) at 200 empty places the chance it gives is honest: under 0.01 in at most 3% of them; (2) at least five known objects with z over 7.5 get the lowest possible chance; (3) it says something that the reversed search does not: a local noise that differs by over 15%, or a claimed signal whose chance exceeds 0.001. Then: A1, and A23 and A25 (the two candidates with the weakest links in `SAFEGUARDS.md`). Only a sector whose S/N alone is over 7.5 is claimed as a signal; the partner sectors are reported as they are.

**Reviewer.** One subagent sees code and results, not the conclusions, and tries to break them.

## 3. Later changes
- 24 December 2026, 21:45 UTC. 2013 RF98 has 12 nights since 2010, but they span only 2.4 years, so no arc of 3 years can be drawn from it. Replaced by the next object of the list that has both, 2010 WG9. Noticed because the test program did not end; no result of the test had been seen.
- 24 December 2026, 21:56 UTC, after the first test of `splits.py`. **The flag failed its limit:** 92 of 320 true arcs were flagged (28.7%, allowed 5%). All 180 wrong links 3 arcsec or more off were caught and the right night named, but plain chi-square caught the same 180. Cause, looked up in four objects: real positions of one telescope share offsets of 0.05 to 0.2 arcsec, and the scatter is up to 2.6 times what we had assumed; with artificial noise of the assumed size the program is right. So rule (a) tests the claimed errors, not the link.
  **New flag, version 2:** (b2) a night misses the place predicted from the others by more than the *others' own scatter* allows: chance under 0.001 divided by the number of nights, the larger of the chi-square chance and the F-test chance (F: errors raised to the scatter of the other nights, so a wrong night cannot hide itself); or (d) no bound orbit. Rules (a) and (c) are reported as a doubt about the errors. New number per night: the smallest miss that would have been flagged.
  **Test of version 2 on other objects,** not looked at so far: the first five with 12 nights and 3 years from the list 2013 FY27, 2014 EZ51, 471143, 225088, 2015 KH162, 2010 JO179, 2014 WK509, 10199, 2007 JJ43, 2005 UQ513, 2003 QX113, 2010 RE64. Same limits as before, 40 arcs each, new random numbers. Added: the same arcs with artificial noise of exactly the assumed size. Both versions are reported for both sets.
- The range over all orbits missed its limit too (all four JPL values inside in 278 of 320, 86.9%): distance, size and eccentricity 99%, tilt 88%, with misses of the tilt near 0.0001 deg. The limit stays; the tilt range is to be called too narrow.
- 24 December 2026, 21:59 UTC. Program error found and corrected, no rule changed: the search for a starting orbit failed on A14 (nights in 2009 and 2018 only) and gave a false flag with chi-square 1.7 million. The start is now matched to one group of dates and the others are brought in step by step; A14 then gives 20.5, the value session `mpc-1` had found with its own program (20.6). The second test had been started with the old start and was stopped before any count was seen. A test for this case is added: known objects with nights in two groups, 8 years or more apart.
- 24 December 2026, 22:10 UTC. Added to `splits.py` after a look at A11 and A14: for each group of nights, how far the whole group could lie elsewhere with one orbit still fitting. It is a description, not a flag, and has no pass limit.
- The same day, after the second test: at the same number of false flags, plain chi-square with a moved limit catches as many wrong nights as the new flag or more (`tools/results/splits_compare.txt`). By the rule of section 2 this is said, and only the parts that add something are kept.
