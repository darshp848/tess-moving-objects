# Review of a14-blind: are A14 of 2009 and of 2018 one object?

**Verdict: linked.** My own measurement and the author's agree. By an AI program (Claude), 25 December 2026. No astronomer has checked it. Nothing was sent to anyone.

## My own numbers (clean set: 77 exposures, 33 nights, without the five accepted images)
Own code in `review/code/`. Numbers: `review/own_sums.json`.
- Highest peak of the whole strip: **height 13.7 at s = -22.75, t = 0** (accepted link: s = -22.85).
- Brightness **0.91 +- 0.07** of the expected one.
- Decoys reaching it: sideways strips 0 of 112 (best 5.0); random sideways move per night 0 of 1,000 (best 5.3); true strip with each night slid along s 0 of 1,000 (best 5.9).
- 61 of 66 measured clean images are positive there.
- Each season alone, within 1 arcsec of the accepted s: 2010 6.2, 2011 6.7, 2012 6.9, 2013 8.1 (decoys 0 of 300 each); 2014 4.1 (1 of 300, brightness 0.68 +- 0.17, weak).
- Filters: g 6.9, r 5.7, i 7.9, z 6.7, y 4.6. Brightness 0.90, 1.23, 0.75, 1.30, 1.53.
- Halves (exposures, nights, random, early and late years): 8.2 to 11.0, all within 0.35 arcsec of the accepted s.
- Without the strongest night: 12.6. The five alone: 11.7.

## Orbit family checked
Own RK4 integration of one family orbit, own telescope place: equal to `family.py` to under 0.0001 arcsec at all 115 times. The s = 0 orbit fits the 2009 and 2018 positions (rms 0.03 and 0.06 arcsec).

## Attempts to break the author's method
No fault found that changes the result.
1. **Medium, wording.** The clean set was not unseen: RULES.md says S/N values at the accepted place were known for several of its images. Seasons 2010 and 2011 alone still give 6.2 and 6.7.
2. **Low.** "All 115 warps": 33 exposures have no pixels on the strip; 82 are usable.
3. **Low.** Clip rule: the clean peak is the same with a symmetric clip and with none. Without a clip, sideways decoys reach 20 (stars), so a clip is needed.
4. **Low.** The second peak at s = -20.75 (6.2) is the same source at t = -1.5: before 2013 one unit of s moves the place only 0.4 to 0.9 arcsec. Not a second object.
5. **Low.** Colours are assumed; i looks 0.3 mag fainter, z and y brighter than predicted.
6. **Low.** The committed `orbit.py` holds a scratch path; `search.py`, `plant.py`, `sums.json` were not yet committed. Rules were committed before the measurement files were made.

Stack subtraction with the object in the stack, double counting, time scale (header TAI), t scan, decoy geometry: read, no fault.

## What this proves, and what not
The strip exists only if 2009 and 2018 are one object. A point source of the predicted brightness follows it in four seasons separately, in images nobody picked. A fixed source or another asteroid cannot do that. So 2009, 2018 and the Pan-STARRS source are one object.
Not proven: that the object is unknown (no check against known objects here); anything about 2021, ZTF or TESS; the colours. Not done: own planted objects. Author and I share images, stacks and zero-point convention. `CORRECTIONS.md` (checker, 24 December) has no A14 entry.

## Comparison with the author
Author, clean: 13.95 at s = -22.75, brightness 0.87; decoys 0 of 222 and 0 of 1,000 (best 6.0); planted 220 of 220 found. `sums.json`, `planted_1.0.json`, `seasons.json` were opened only after `own_sums.json` was written; `meas_*`, `plant_*`, RESULT.md never.
