# scene.py: star scene as a cleaning step. Result: not passed (24 December 2026, 22:45 UTC)

An AI session did this; no astronomer has checked it. Limit fixed before the test: +5% in the crowded field. The best variant there reached +3.0%. So no blind search was made, and nothing should change in the survey because of this test.

**Test.** Planted objects of V 21.0 (seed 21), 6 to 18 px/day, three strips of 128 rows per set, fast range. The number is the change of the median S/N on the true track against the present cleaning, in percent, with 1 sigma. Noise unit: 300 moved copies of each track. "Known" is the median change for real catalogued objects with S/N over 5 (nearly all main-belt asteroids, V 17.5 to 20.5, 25 to 60 px/day).
Set A: rows 256, 1024, 1664 in both fields. Set B: rows 1152, 1280, 1856 (S19) and 640, 1408, 1856 (S23).
Names: number = components kept (now 32). g1: Gaia scene, x and y derivatives, plane. g2: also second derivatives. m2: like g2, but made from the median image, without Gaia. p: plane only. drop: without the 3% of bins with the brightest background (chip median); dropmax: brightest cell.

| Variant | S19 1-2 crowded, A | S19, B | S23 1-2 ordinary, A | S23, B | Known S19 A | Known S23 A |
|---|---|---|---|---|---|---|
| g1, 32 | +1.3 ± 0.6 | | +6.1 ± 1.0 | +4.3 ± 1.1 | +1.0 ± 0.5 | +5.7 ± 1.1 |
| g2, 32 | +0.5 ± 0.6 | -0.4 ± 0.7 | +6.7 ± 1.1 | +3.2 ± 1.0 | +1.1 ± 0.4 | +5.5 ± 1.1 |
| m2, 32 | +0.5 ± 0.6 | +1.4 ± 0.6 | +7.2 ± 1.1 | +4.4 ± 1.1 | +1.1 ± 0.4 | +7.9 ± 1.2 |
| p, 32 | +0.6 ± 0.5 | | -5.2 ± 1.1 | -1.9 ± 1.0 | +1.1 ± 0.4 | +0.6 ± 1.1 |
| drop, 32 | +1.5 ± 0.7 | +1.5 ± 0.7 | +3.5 ± 0.8 | +2.5 ± 0.8 | +1.9 ± 0.4 | +4.7 ± 0.9 |
| dropmax, 32 | +1.5 ± 0.7 | | +4.6 ± 1.1 | | +1.9 ± 0.4 | +6.0 ± 0.9 |
| g2 + drop, 32 | +0.3 ± 0.7 | | +7.8 ± 1.1 | | +1.6 ± 0.6 | +6.9 ± 1.1 |
| m2 + drop, 32 | +1.2 ± 0.5 | +0.8 ± 0.7 | +8.3 ± 1.1 | +8.4 ± 1.0 | +1.8 ± 0.5 | +8.1 ± 1.0 |
| none, 16 | +2.3 ± 0.6 | +2.6 ± 0.8 | -5.0 ± 0.8 | | -0.3 ± 0.5 | -2.8 ± 0.9 |
| g1, 16 | +2.4 ± 0.6 | | -1.9 ± 1.1 | | +0.8 ± 0.5 | +0.6 ± 1.3 |
| g2, 16 | +2.6 ± 0.6 | +1.5 ± 0.8 | -0.7 ± 1.1 | | +1.2 ± 0.5 | +2.9 ± 1.4 |
| m2, 16 | +3.0 ± 0.6 | | -0.7 ± 1.0 | | +0.9 ± 0.5 | +2.6 ± 1.2 |
| none, 8 | -1.9 ± 0.7 | | -15.7 ± 1.0 | | -4.7 ± 0.7 | -12.1 ± 1.2 |
| g2, 8 | -1.3 ± 0.7 | | -4.9 ± 1.1 | | -4.4 ± 0.7 | -6.9 ± 1.3 |
| none, 0 | -24.1 ± 0.7 | | -37.1 ± 0.8 | | -18.6 ± 1.2 | -27.7 ± 1.7 |
| g2, 0 | -22.3 ± 0.8 | | -36.3 ± 0.9 | | -17.0 ± 1.3 | -26.9 ± 1.9 |

**What it says.** The Gaia model fits the images (it explains 96 to 98% of the star pattern) but brings no more than the median image alone. In the ordinary field the star templates and the drop rule gain about 2.5 to 8% on different rows and on real asteroids. The limit asks for the crowded field, so this is a lead for a new test with its own rule, not a pass.
**Distant objects, S/N on the true track, before / g2 32 / m2 32 / drop.** Bienor 115.5 / 115.8 / 117.7 / 119.7. 2006 UX184 8.8 / 8.8 / 9.0 / 9.2. 2020 FE5 12.7 / 12.2 / 12.5 / 12.3. 2021 GY125 8.7 / 8.4 / 8.5 / 8.4. 2010 JN179 21.8 / 23.0 / 24.1 / 20.1. The three from Sector 23 (the last three) do not show the gain: 2020 FE5 and 2021 GY125 lose in every variant listed here, and with m2 + drop all three lose (11.2, 8.2, 21.4).
**Time.** One strip: 11 s now, 19 to 22 s with templates (one core), about 2 to 3 more CPU minutes per field. Drawing the Gaia scene and the Gaia download come on top.
**Changes made after a look.** The noise unit first used 40 moved copies and was too coarse; it was raised to 300 and all was run again. "p" was added after the first S23 numbers; "m2 + drop" was put together after the set A results of its parts.
**Limits named by a reviewer.** The errors leave out the scatter between rows (g2 gives +6.7 and +3.2 on two sets). The noise unit is the width of the core; in S23 set B the present cleaning has far more copies beyond 4 sigma than a bell curve, so these S/N are not false-alarm rates. drop and dropmax are identical in S19; not explained. The second route of the rule, two more known objects over 7.5, needs the blind search and was not judged.
**Not tested.** Blind search, reversed peaks and planted objects found (stopped by the rule); slow range; drop rule per block (the background per block is not stored); other sectors.
