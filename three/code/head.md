# A33, A34 and A35: known to others? More years?

**First version**, 25 December 2026, session three-1. AI programs (Claude) did all of this. **No astronomer has checked it.** Nothing was sent to anyone. The review is still running.

| Object | Known? | Arc now | State |
|---|---|---|---|
| **A33** | not in the lists named (first screen; the final one is running) | 20 February 2017 to 7 March 2019, 8 nights (before: October 2018 to March 2019) | **missing: a firmer night before October 2018.** The year 2017 hangs on one image |
| **A34** | not decided yet (check with the new orbit is running) | 5 September 2018 to 7 February 2021, 6 nights (before: 8 days) | meets the counting rules; waits for the check and the review |
| **A35** | not in the lists named (first screen; the final one is running) | 19 September 2013 to 4 September 2024, 14 nights (before: 2019 to 2024) | meets the counting rules; waits for the check and the review |

"Not in the lists named" means only: not found in the files named in `known/KNOWN.md`, on this date. Any of these objects may still be known to others.

## What is new
**A35: five more years.**
- 1 September 2016, Dark Energy Camera, raw VR frame: S/N 47 at 0.5 arcsec from the place written down before (1 sigma 0.36). On 2 and 5 September it is there too, but beside or on fixed sources, so these two do not count.
- 20 November 2018, VST (first other telescope): three images, S/N 5.7, 5.7 and 5.1, within 0.17 arcsec.
- 19 September 2013 (S/N 5.4) and 8 August 2014 (S/N 5.2 in one of eleven short frames; most of the others show light of S/N 3 to 5 at the same place).

**A34: 2.4 years instead of 8 days.**
- September 2018: S/N 6.7 (5 September), 7.4 (7 September), 7.5 and 8.0 (11 September). The first search for them **failed its own rule:** 16 of 120 moved regions also held a chain of three nights. A new test, written down and pushed first, passed: on 31 August 2018 there is S/N 3.1 at the predicted place, as high as in 0.25 percent of other places.
- The orbit through the images alone now also fits the TESS track of 2020 (0.8 in chi-square for 18 numbers). But TESS had helped to choose the chain, so this is not independent.

**A33: 20 months earlier, with one image.**
- 20 February 2017: S/N 10.3, 0.7 sigma from the predicted line. Alone it **did not pass**, because 4.5 percent of moved regions hold such a source. Together with a sum of three images of 1 August 2014 (S/N 6.6 at 0.6 arcsec from the place that the 2017 source predicts; 1 of 300 moved regions as high) it counts by the rule written before. That is at the limit.

## Doubts
- **A33:** the fit has a chance of 0.007, because of one weak old image (26 January 2019, 03:56 UTC, S/N 5.5, off by 3.2 sigma). It was not dropped.
- **A34:** without TESS, each of its two groups of nights could be moved by more than 15 arcsec and one orbit would still fit (`splits.py`). On 9 September 2018 a source fits too, but a faint fixed object is there, so it was taken out. A sum for 22 August 2017 has its highest value 0.6 arcsec from the place but only S/N 4.5; it failed its test.
- **A35:** the images of 2013 and 2014 are at their depth limit.
- Position errors of the new images come from planted copies.
- Clocks: known asteroids in the frames of 2013, 2014 and 2016 agree with the header times to about 10 seconds. Not checked: VST 2018 and February 2017.

## Coma
Extra light in a ring of 1.5 to 3 star widths, in parts of the object's own light. **A33: -0.02 +- 0.12** (4 images; 3-sigma limit 0.36). **A34: -0.12 +- 0.22** (2 images; 3-sigma limit 0.65). No coma seen. The limit for A34 is weak.

<!--TABLES-->

## Images that did not help
- **CFHT, 18 July 2014, A33:** stars trailed, too shallow (S/N 1 expected). **Subaru HSC, 18 July 2015, A33:** four images of 40 s that should show it well (HSCA035270XX, 035282XX, 035294XX, 035306XX). The pixels need an account. **These would help A33 most.**
- ZTF, SDSS and SkyMapper are too shallow for all three. ZTF's image service also refused us. Pan-STARRS single images are too shallow; no sum was made. NOIRLab's archive refuses this machine; its Data Lab gives raw frames, and its list seems to end in early 2020.
- All predictions, tests and failures: `pred/A33.md`, `pred/A34.md`, `pred/A35.md`. Second measurement: `second/SECOND.md`. Rules: `RULES.md`.
