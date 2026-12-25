# A33, A34 and A35: known to others? More years?

25 December 2026, session three-1. AI programs (Claude) did all of this. **No astronomer has checked it.** Nothing was sent to anyone.

| Object | Known? | Arc now | State |
|---|---|---|---|
| **A35** | not in the lists named (strong, 1950 to 2026) | 19 September 2013 to 4 September 2024, 14 nights that two programs share. Before: 2019 to 2024 | **ready for a last check** |
| **A34** | not in the lists named (strong for 2000 to 2026 only if the 2018 images belong to it; weak otherwise) | 5 September 2018 to 7 February 2021, 6 nights, **if the link holds**. Safe: 30 January to 7 February 2021 | **not ready.** Likely linked, but the link failed the tests written for it. Missing: one clear image on another date |
| **A33** | not in the lists named (strong, 1965 to 2026) | Safe: 16 October 2018 to 7 March 2019, 7 nights, as before. One likely image of 20 February 2017 | **not ready.** Missing: a second clear night before October 2018 or after March 2019 |

"Not in the lists named" means only: not found in the files named in `known/KNOWN.md`, on this date. Any of these objects may still be known to others. None matched, so there is no `ALERT.md`.

## Job 1: known objects
Same programs, limits and lists as `identity-3`, read again on 25 December. Positions were compared at the dates of the others.
- **A33 and A35:** no tracklet kept in any list. One listed orbit was kept at one date for A33; it is another object.
- **A34:** 7 tracklets kept, about as many as by chance (5.6). Six are different. By the letter one stays "not decided": 1967 EB1, 5 positions in 4 days, which moved 23 arcsec an hour where A34 moved 9. With the first, loose orbit nothing fitted either.
- **Comets for A34:** only P/2011 JB15 has a similar plane and closest distance, and it is another object. The older leads (C/2017 U5, P10BNBg, C1E1T35, P10Cxvv) are ruled out if the 2018 images belong to A34.
- **Error of our place** (1 sigma): A33 1.2 arcsec in 2014, 2.3 in 2026. A34 4.6 in 2017 and 21 in 2026, with 2018 included; without it 1,800 in 2026. A35 under 0.2 since 2010.
- Weak points: A34 before 2000, and no test around 1959. Positions of numbered objects were not read; they were compared by orbit. Nobody has reviewed this part.

## Job 2: what is new
**A35, every new night predicted and pushed first.**
- 1 September 2016 (Dark Energy Camera, raw VR frame): S/N 47, 0.5 arcsec from the place (1 sigma 0.36). It is there on 2 and 5 September too, beside or on fixed sources; these two do not count, but lie on the orbit when the neighbours are taken out.
- 20 November 2018 (VST, a second telescope): S/N 5.7, 5.7 and 5.1, within 0.17 arcsec.
- 8 August 2014: S/N 5.2 in the one short frame that passes all rules. The reviewer finds a peak in 8 of 11 frames, on average within 0.05 arcsec of the orbit. The frame that counts is the one farthest off (0.26 arcsec).
- 19 September 2013: S/N 5.4 in one frame, at its depth limit.
- **Without 2013 and 2014** it still has 14 positions on 12 nights, 2016 to 2024, and the fit is better (chance 0.73).

**A34, September 2018.** Sources of S/N 6.7 (5 September), 7.4 (7 September), 7.5 and 8.0 (11 September) lie on one orbit with 2021, and nothing is there on other nights.
- The search failed its own rule: 16 of 120 moved regions also gave a chain (limit 1 in 100).
- I then wrote a new test. On 31 August 2018 there is S/N 3.1 at the place, as high as in 0.25 percent of other places. The reviewer's own version gives 2.3 percent. A sum for 22 August 2017 failed its limit (S/N 4.5; 5 was needed), though it peaks 0.6 arcsec from the place.
- A second count, from the pair of 11 September, also failed as written (20 of 400).
- **Both counts had a flaw:** the real chain, moved with everything else, counted itself. With its sources taken out, 0 of 120 moved regions give a three-night chain. That is after the fact, so it does not change the verdict.
- The good fit is no proof. Shifting all 2018 times by a minute changes nothing in it.

**A33, 20 February 2017.** One source, S/N 10.3, 0.7 sigma from the predicted place along the line. It is not a fixed star: an image of December 2017 that goes 2.5 magnitudes deeper shows nothing there.
- It failed its test: 4.5 percent of moved regions hold such a source (limit 1 percent).
- With it a sum of three images of 1 August 2014 gives S/N 6.6 at 0.6 arcsec from the predicted place; 1 of 300 moved regions is as high. That met its written limit, just. The reviewer does not accept a sum in place of a second night, and I follow that.
- The fit has a chance of 0.007 with it and 0.0097 without. `arcs/RULES.md` asks for 0.01. The cause is a weak old image (26 January 2019, 03:56 UTC, off by 3.2 sigma). Without that image the chance is 0.16. It was not dropped.

## Job 3: what could be reported?
- **A35: 16 positions on 14 nights** pass all rules of `tasks/mpc-final.md`. One more (7 November 2020) misses the limit between the programs by 0.005 arcsec and is left out. Before any report: decide on the frame of 8 August 2014.
- **A34 and A33** meet the numbers in the table of rules below only with 2018 and 2017 counted. As these links are not established, neither should be reported.
- **Coma:** none seen. Extra light in a ring of 1.5 to 3 star widths, in parts of the object's own light: A33 +0.06 +- 0.11 (5 images, 3-sigma limit 0.40), A34 -0.12 +- 0.22 (2 images, limit 0.65), A35 -0.09 +- 0.14 (5 images, limit 0.41). The limit for A34 is weak.
- **Clocks:** known asteroids in the frames of 2013, 2014 and 2016 agree with the header times to about 10 seconds. In four VST frames of 20 November 2018 three asteroids agree to 7 seconds (`results/clock_vst.json`; checked after the review). A35 moves under 0.02 arcsec in that time. Not checked: February 2017 (A33).

## Review
A reviewer on the Fable model measured 37 images before it saw any result, then tried to break the work (`REVIEW.md`). Shared positions agree, and its own orbit program gives the same orbits. It holds A35, and does not hold A34 and A33 as I had them in the first version; the states above follow it. It also says that the error of A34 on 5 September 2018 is too small (0.10 arcsec; about 0.2 fits better).
**One slip in timing:** a chip of 9 September 2018 was saved 29 seconds before my change to test 2 for A34 was pushed.

<!--TABLES-->

## What would help most
- **A33:** Subaru HSC, 18 July 2015, four images of 40 s (HSCA035270XX, 035282XX, 035294XX, 035306XX), r about 23.0. The pixels need an account.
- **A34:** any image to r 23 or deeper from autumn 2019 or 2020. The Dark Energy Camera image of 23 October 2020 has the place in a gap, 5 arcsec from the chip.

## Not done, and images that did not help
- ZTF: its image service refused us, so no sum was made. Single images are too shallow, as are SDSS and SkyMapper. Pan-STARRS single images are too shallow for A33 and A35; no sum was made.
- CFHT, 18 July 2014 (A33): the stars are trailed, S/N 1 expected.
- NOIRLab's archive resets our connections. Its Data Lab gives raw frames, but its list has gaps before mid-2017 and ends early in 2020. Later images outside the Legacy Surveys were not seen.
- All predictions and failures: `pred/`. Second measurement: `second/SECOND.md`. Rules: `RULES.md`.
