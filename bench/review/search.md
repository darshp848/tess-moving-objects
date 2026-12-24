# Review of the search comparison (KBMOD and a TESS program)

24 December 2026, 23:14 to 23:31 UTC. By an AI session that did not build the comparison. No astronomer has checked it. Nothing was sent.
Read: `bench/search/`, `/opt/b/search` (not changed), KBMOD's own documents and source. My tests: `/opt/b/review/s/k1.py`, `k2.py`, `k3.py`.
The README had no results text yet. Still running then, so not reviewed: KBMOD on simple difference images, on straight lines, and with a finer speed step.
"n" is the number of reversed signals allowed over the limit; the rules file uses n = 2. "Found" means planted objects of V 21 to 22.5, 180 per field.

## Findings, most serious first

**1. Our lead comes from the scale on which signals are ranked, not from a better search. Changes the conclusion.**
Our list divides each S/N by a noise factor measured on random tracks, for each tile of the chip and each speed. KBMOD's list is ranked by its raw likelihood. If KBMOD's list is divided by the same factor, the lead is gone:

| found at n = 2 | ours | KBMOD, default | KBMOD, no sigma-G | KBMOD, no sigma-G, our noise factor | ours, without the factor |
|---|---|---|---|---|---|
| s0010_1_4 | 88 | 69 | 77 | **88** | 84 |
| s0013_1_3 | 37 | 5 | 11 | **40** | 29 |

- With a bootstrap over squares of 256 px that also redraws the reversed signals, ours minus the fourth column is +0.5 points (-4.7 to +5.7) in s0010_1_4 and -1.6 (-4.8 to +2.3) in s0013_1_3. At n = 5 it is -1.2 and -3.0, both with zero inside.
- KBMOD trusts the variance images it is given. The ones handed over ("clean" input) carry our weights, whose errors are off by a factor of 0.6 to 2.3 from place to place. Our own list corrects for this afterwards; KBMOD's cannot.
- One factor per 256 px tile, without the speed, does not close the gap in s0010_1_4 (71 found). So the part that depends on speed matters. KBMOD has no such step that I know of.
- Fair wording: "Our list finds more because it measures the noise along random tracks. KBMOD's grid search with that step finds as many." That step is worth keeping, and worth telling others about. It is no evidence that KBMOD's search is weaker.

**2. In the ordinary field the rule for "better" is met only against KBMOD's default, not against its better setting. Changes a verdict.**
- The rule wants 10 points at V 22, or over V 21 to 22.5, with the range above zero.
- Default (with sigma-G): +10.6 (5.6 to 16.1) over V 21 to 22.5, and +18.3 at V 22. Met.
- Without sigma-G, which is one documented switch: +6.1 (1.1 to 11.1), and +10.0 (0.0 to 21.7) at V 22. **Not met: "no difference shown".**
- Sigma-G costs KBMOD 8 objects here and 6 in the crowded field. It is made for images with rare large outliers; ours were clipped at 5 sigma before. The fair KBMOD run is the one without it. Report both.

**3. In the crowded field KBMOD's limit is set by one corner. Changes the size of the lead, not its sign.**
- 18 of KBMOD's 20 strongest reversed signals (without sigma-G) lie in one square of 256 px, at x 0 to 256, y 0 to 256 of the region. A user would mask such a place.
- With that square left out for all, at n = 2: ours 35, KBMOD without sigma-G 25, with our noise factor 39, of 164. At n = 5: 35, 32 and 42.
- So +14.4 points becomes about +6 (n = 2) or +2 (n = 5).

**4. The paired ranges leave out the uncertainty of the limits. Widens the ranges.**
- The limit is the third strongest of a few reversed signals. The bootstrap in `compare.py` keeps it fixed.
- Redrawn together, ours minus KBMOD without sigma-G is +6.1 (1.1 to 12.0) in s0010_1_4 and +12.2 (1.2 to 21.0) in s0013_1_3 at n = 2. At n = 5 the crowded field gives +10.1 (-0.5 to 18.9).

**5. "Equal reversed counts" at n = 10 and 20 is not equal.**
- Our list holds only 11 and 13 reversed signals in all, because it stops at a floor. KBMOD's holds hundreds or thousands. For n = 20 in both fields the limit of ours is just its weakest entry. For n = 10 in s0010_1_4 it already sits at the end of the list.
- Show only n = 0 to 5.

**6. "Usual limits" are not comparable.** Ours is 7.5 in calibrated units, KBMOD's 10 in raw likelihood. In s0013_1_3 KBMOD has 6 to 12 reversed signals over 10, and ours has none over 7.5. In s0010_1_4 KBMOD's 10 is far stricter than needed. Keep these rows out of any headline.

**7. The TESS shift-and-stack program: "0 found" is a result of its design and of a weak set-up check.**
- It works on cut-outs of 19 px. Its speed range covers only 10 to 15 of the 60 objects per brightness in s0010_1_4. Objects that move several px a day leave such a cut-out within days.
- The check with bright sources on straight lines gave the right speed for 10 of 20 at V 17 and 4 of 20 at V 18.5. So even far brighter objects are often missed in this set-up. Say "not suited to this test", not "finds nothing".

## What holds up
- **Matching.** With 6 px and 0.7 px a day in place of 3 px and 0.35, KBMOD without sigma-G gains 3 objects or none and ours 2 or none. No unfair loss.
- **Images left out.** KBMOD drops images with more than half of the pixels masked (its code default is 0.5; its manual says 1.0). They hold at most 1.5% of the information; S/N loses at most about 0.5%.
- **Correction for the Earth's motion** follows the idea in KBMOD's documents, with guessed distances spaced so that the path bends by at most half a pixel too much or too little.
- **Speeds.** The same range and the same step of 0.1 px a day as ours. KBMOD keeps 90 to 97% of the S/N on the true path at V 20 and 21, ours all of it (it refines between grid points and pixels). This is a true difference, but small.
- **Settings** `results_per_pixel`, `near_dup_thresh`, `cluster_eps`, `sigmaG_lims` are the defaults. The low `lh_level` of 4.5 helps KBMOD. Asking for half of the images is stricter than the default of 10; objects that cross the region need it to suppress false signals.
- **Reversed search** on images without fakes, done in the same way for both.

## Not checked
The finished runs of the finer step and of straight lines. The replacement of KBMOD's inner loop (`kbcore.c`) on real images: the authors' check on made-up images looks sound, the one on a real tile was still in the queue. KBMOD on a graphics card. Images made finer than one TESS pixel before the search, which would cut KBMOD's rounding loss. Whether a noise factor from random tracks could be built into KBMOD's variance.
