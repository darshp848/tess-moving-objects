# Safeguards that the search had left out

Branch `safeguards`, 24 December 2026, 18:53 UTC. **Final version; all four parts are done.** Made by one Claude Opus session with Opus subagents; Fable subagents took a second look at parts 1 and 3 and at A8, A10, A14 and A22. No astronomer has checked it. Nothing was sent to anyone. Rules: `safeguards/RULES.md`, pushed before the counts and pixels, and the files `RULES-ADDED.md`. Later changes are dated and say what had been seen; some additions of part 2a reached the repository only after the runs they cover.

The closest published search (Han et al. 2026, arXiv 2611.18452) guards itself against false objects in three ways that this run had left out or done loosely. They were added here for the objects named in the task.

| Object | Test | Result | What it means for its status | Not tested |
|---|---|---|---|---|
| **A23** | two real objects by chance | 0.6 such pairs expected (0.2 with an ordinary orbit) | **Weaker.** The two TESS peaks do not show that there is one object | ground, copies |
| **A25** | two real objects by chance | 0.07 expected (0.12 at the wider limit) | **Thin.** The orbit is at the edge of being bound, which is typical of chance links | ground, copies |
| **A8** | one night out | three sums of S/N 7.5, 6.8, 8.2 fall to 6.6, 6.2, 7.7. None holds | **Linked candidate, not confirmed.** "Confirmed from the ground" in its record is not supported. An equally bright planted source also fails, so the sums are too shallow, not shown to be false | |
| A8 | copies in the camera, S2 and S44 | no copy found; a brief flag in S44 (974 Lioba, 12 h) | no change | S43; own flux in S44 |
| A20 | two real objects by chance | under 0.0001 expected | strength of both peaks is a fair argument on this point | |
| A20 | copies in the camera, S1 and S29 | no copy found; a brief flag in S29 (17 Thetis, 9 h), flux the same without it | the strength argument may be used with the flag named. Still a linked candidate | output-edge test (no edge crossed); ground |
| A18 | two real objects by chance | under 0.001 expected | as A20; but e 0.985 is typical of chance links, rare among true ones | |
| A18 | copies in the camera, S28 and S68 | no copy found, no flag | the strength argument may be used. Still a linked candidate | repeats at one row in S68 (one chip searched); ground |
| A14 | copies in the camera, S20 and S47 | no copy found; brief flags in S20 (two asteroids, 13 and 20 h), flux the same without them | no change | output-edge test |
| A15 | copies in the camera, S20, S60, S47 | no copy found; a brief flag in S47 (Moon, 1 h) | no change. Its own flux is the weakest here (S/N 6.4 to 8.0 with simpler cleaning) | repeats at one row in S60; ground |
| **A10** | one night out | days 13 to 25: 9.0 falls to 7.6 without 3 October 2019, which carries 36% of the weight. Days 25 to 45: 6.6. None holds | **The evidence is thinner than it looked.** None of its test sums meets Han's limit. The drop is what an honest source of this strength would show too. See the next line | second sector; camera copies |
| **A10** | single nights at places predicted without them (extra test, rule first, not blind) | 22 October 2019: S/N 10.2 (40 images). 23 October: 13.5 (50 images). Place predicted to 0.4 arcsec; 300 shifted sets reach 3.5 at most | **Stronger:** a real moving source on two nights, each alone; a second look could not break it. "Linked candidate" is kept here (one season, one TESS sector); the lead should judge it again | second sector; camera copies; known-object lists with the new orbit |
| A21 | one night out | three later sums: 9.6, 12.9, 18.6 fall to 8.6, 11.7, 18.1. All hold | keeps "confirmed by stacked images" | its known-object check is still open |
| A14 | one night out | five later sums hold (lowest 10.8 to 20.3); the first one (8.8) falls to 7.7 | keeps "confirmed by stacked images". The weak first sum gave the orbit for the next ones | |
| A3 | one night out | later images at the place of an orbit fitted before: 25.0, falls to 24.5. Holds. Four of five seasons hold alone; 2025-26 does not (7.2, 6.7) | keeps "confirmed by stacked images" | older ZTF, Pan-STARRS and LCO sums |
| A11 | one night out | four later sums: 10.7, 18.0, 19.2, 13.8 fall to 9.7, 17.1, 18.7, 12.9. All hold | no change | |
| A13 | one night out | two later sums: 10.1 and 19.0 fall to 9.2 and 18.3. Both hold | no change; its case rests on single images | the failed season of 2021-22 |
| A22 | one night out | days 16 to 32: 10.5, falls to 9.5, holds. Days 32 to 50: 8.8 where 7.9 was published, so by the rule "not reproduced"; falls to 7.94 | stays a linked candidate, with one sum that holds | second sector |
| A9, A14 to A17, A19, A24 | two real objects by chance | under 0.03 expected | no change. For the weak ones false peaks are the main worry, not this | |
| A1 | larger errors for tree rings and chip edges | orbit moves by less than 0.2 of its old error; errors grow by 9 to 27% | no change; quote the larger errors | true size of both effects on these chips |

"Expected" is the number of chance pairs of two different real objects, at least as strong, if every unmatched TESS peak were real. "S/N" is signal over noise.

## Part 1. Two real objects that link by chance
- 554 peaks of 386 known or reported objects were paired with each other. Of 6,203 pairs of different objects that an orbit could join in principle, `tools/c/link.py` accepts 1; with the distance and brightness test of the linker in use, 0. Han et al. count 10 of 13,038. So our rate is not shown to be higher than theirs, as the reader of the papers had expected.
- 171 of 174 pairs of the same object are accepted, so the test has power.
- With the same motions put at random places: 1 in 2,900 for two slow peaks, 1 in 111,600 (one case) for two fast ones, none in 545,000 for a slow with a fast one.
- 53 of the 75 slow chance links have e over 0.9 or a tilt over 60 deg, against 5 of 171 true pairs. Links with such orbits deserve more doubt: A9, A18, A19, A25.
- **Corrected at 17:54 UTC:** the first version also called A17 weaker. One rate had been used for all kinds of pairs. The Fable subagent found it.
- Details: `safeguards/part1/NOTES.md`.

## Part 2. One night out
- Han et al. ask for S/N 8 and that this survives the removal of any one night. All images were measured again.
- Planted sources went through the same steps. A false source in one night only never held (0 of 99 trials for A11, A13, A21, A22; also caught for A8 and A14; not planted for A3 and A10). An even source at the object's own brightness should always hold, but only 22 of 33 did, all misses in sums near S/N 8 to 10.5. **So "weak" for a short sum is not evidence against the object; it only says the sum is not enough alone.**
- For A11, A13, A21 and A22 the published sets of orbits were not on file. They were rebuilt from the earlier images, but started near the final orbit, which knows all images. So this is a test of single nights, not a new blind test of the objects. A13 was measured twice, because the first image list was incomplete; so was A3 (first 22.5, "not reproduced", then 25.0 with the full list).
- The first sum of each object, from which its orbit came, was not judged here for A11, A13, A21 and A22. Removing two nights at once was not tried.
- **A10, the extra test.** The nightly values showed 22 and 23 October 2019 strong, but on an orbit fitted to them. So the orbit was fitted again without both nights (210 images, S/N 15.1), and both nights passed. The start values partly came from a sum with these nights; a run from the TESS place alone gives the same (10.1 and 13.6). It is not blind, because the two nights had been seen to be strong before the rule was written. A Fable subagent checked it: the nights are absent from the fit; the source moves 111 arcsec within each night, and the same images summed at a fixed place show nothing (2.6 at most); both halves of each night show it (6.5 to 9.8); no image carries over 6% of the signal. The orbit is held by neighbouring nights, among them 25 October.
- Details per sum: `safeguards/part2a/NOTES.md`, `safeguards/part2b/NOTES.md`.

## Part 3. Copies inside the camera
- No copy was found in any of eleven sectors. Copies keep the detector row and the readout index; this was checked on real copies of Neptune and Uranus. The strongest is 0.00014 of its source, so a copy needs a source about 7,000 times brighter than the peak. Along the mapped tracks nothing moves that is brighter than 9 times the peak.
- **By the letter of our rule only two pairs pass with no flag in both sectors: A18, and A15 in S20 and S60.** The rule flags any bright body that crosses the same row and index at any time. All flags last 1 to 20 hours in about 26 days. Such a crossing cannot make a track of weeks, but the rule was not changed.
- No known asteroid to V 22.5 is near any place with a like motion. A main-belt body at 2 au would keep at most 7% of its S/N on these paths.
- The distance from the curve inside each sector agrees with the joint orbit: within 4% for A20, 5% for A14, 2% for A15 (S20, S60), 15% and 3% for A18.
- Details: `safeguards/part3/NOTES.md` and `NOTES-G5-G6.md`.

## Part 4. A1 with larger errors
a 45.68704 +- 0.00123 au (before 45.68692 +- 0.00108), e 0.163620 +- 0.000027 (0.000023), i 27.877842 +- 0.0000057 deg (0.0000047), q 38.21173 +- 0.00106 au (0.00097). Heliocentric, JD 2458941.25. Chi-square 11.5 for 16. Four images lie near a chip edge, not three as the task said (also 1 April 2024), and the edge term acts in Dec, not in RA. Nothing was sent. Details: `safeguards/part4/NOTES.md`.

## What was not tested
- Copies from another camera of TESS, ghosts of bright stars, bleed columns of overexposed planets.
- Camera copies for A9 (done on branch `fable-s11`), A16, A17, A19 and A23 to A25. For these "not tested" is not "passed".
- Apart from ZTF, no ground image was opened. No object was compared with new lists of known objects.
