# Pairs G and H: two fast peaks of S95 1-2, each with a partner in S106 1-2
Written 19:01 UTC, 24 December 2026, by worker M (an AI session). No astronomer has checked it.

**Status: G is a linked candidate in two TESS sectors (2025 and 2026). H met the same rule, but its second peak is partly asteroid light: a weak link. Neither is confirmed from the ground.** At 18:43 UTC I had called both links "weak" because S106 1-2 is full of asteroid streaks. I then looked at the pictures and measured the chance rate, and withdrew that word. The rule had been met all along.

| | G | H |
|---|---|---|
| S95 1-2 fast | (145.2, 1176.6), z 11.9, 15.0 px/day, V 22.2 | (1518.5, 1556.9), z 9.9, 11.9 px/day, V 22.5 |
| S106 1-2 fast | (905.7, 146.4), z 8.7, 12.7 px/day, V 22.6 | (1963.4, 364.0), z 7.4, 9.7 px/day |
| Box pushed at 18:04 UTC, before the search | x -68 to 1092, y -77 to 1107, 12.8 px/day (54% of the orbits) | x 1116 to 2138, y 159 to 1151, 9.6 px/day (61%) |
| Joint orbit, chi-square for 3 | 0.5 (probability 0.92) | 0.0 (1.0) |
| From the Sun, JD 2460894.5 | r 7.82, a 10.72 +- 0.09, e 0.280 +- 0.010, i 27.48, node 86.4, q 7.71 au | r 9.81, a 16.7 +- 0.3, e 0.42 +- 0.01, i 21.62, node 77.6, q 9.79 au |
| Session P's test (limit 16.8) | 0.6, passes | 0.3, passes |
| Peaks tried in the box's speed range: z 6.5 and up / 7.4 and up | 31 / 2 | 19 / 2 |

Errors are formal.

## How likely by chance
- I moved all S106 peaks of the right speed together by random steps on the CCD and fitted them again with the same S95 track: 13 steps for G, 22 for H (stopped by a time limit), 821 fits. **2 gave a link, both with peaks of z 6.7.** So about 0.002 per peak tried.
- Expected chance links at the strength found: about 0.002 for G (one peak of z 8.7 or more), 0.005 for H (two peaks of z 7.4 or more). At the rule's own limit of z 6.5: 0.08 and 0.05. Two links in 821 is a small number, so these rates are good to a factor of about 3.
- The two S95 peaks were tested because they were the two unmatched fast peaks of that field. No others were tested.

## Pictures
- G: clean point source in both sectors, growing steadily in all parts (`results/part-epoch2/s0095_1_2_fast_fwd1.png`, `s0106_1_2_fast_fwd5.png`). In S106 even and odd bins differ (7.2 and 4.4).
- H: point source in S95 growing steadily (`s0095_1_2_fast_fwd2.png`). In S106 at the threshold, with three of eight parts near zero (it enters the CCD late). This is the weaker of the two.
- S106 1-2 has 18 forward and 4 reversed fast peaks of z 7.5 or more. Others there are asteroid streaks, such as (1299, 1947).

## Crossing asteroids (reviewer's test from `fable-review`, run 19:02 UTC)
| Peak | z | z that crossing known asteroids may have added |
|---|---|---|
| G, S95 | 11.9 | about 0.4 |
| G, S106 | 8.7 | 0.0 |
| H, S95 | 9.9 | about 0.7 |
| H, S106 | 7.4 | **about 1.3** |

**G holds. H does not hold on this point:** without the asteroid light its S106 peak would be near 6.1, below the rule's 6.5. The box was met as written, but H should be read as a weak link until S107 1-4 is searched. Most of the other strong fast peaks of S106 1-2 gain 2.5 to 10 from asteroids.

## Known objects, 24 December 2026
- JPL's service at both places in both sectors: nothing slow enough. JPL's database by tilt, node, size and closest distance: nothing. The nearest for H is (120061) 2003 CO1, with a tilt 1.9 deg off: another object.
- 3,117 reported orbits and 2,201 of the FMG catalogue: the orbits in a similar plane are all at a of 38 au and more.
- MPC file of isolated tracklets (8.9 million lines), rule pushed before the look (`m_pairG_rules.txt`): no hit for G or H, none in 20 control steps each. 40 of 40 planted tracklets were found. This says little: the file holds only what others saw and could not link.
- Session K has not seen these pairs.

## What would decide it
- **H: S107 1-4, x 1269 (1267 to 1272), y 493 (493 to 494), 12.2 px/day.** Box and rule pushed at 18:57 UTC. Not searched, because no new field was allowed after 18:15 UTC.
- G: no other TESS field holds it. Ground images from 2025 or 2026 are needed. The orbit is known to 0.07 deg back to January 2025, but only to 0.3 deg in December 2023, where the open DECam images end.

## Not checked
Copies inside the camera, errors of the TESS sky map, a separate stack, any ground image.

Code: `results/followup/code/m_pairGH/`.
