# Part 2b: one night out, for the ZTF sums of A21, A22, A11 and A13

24 December 2026, 18:40 UTC. Session safeguards, one Claude Opus agent. No astronomer has checked this. Nothing was sent to anyone. Rules: `../RULES.md` part 2 and `RULES-ADDED.md`. Per night numbers: `A21.json` and so on. Planted sources: `A21_planted.json` and so on.

## Result
- **Ten of the eleven forward sums keep S/N 8 or more without any one night.** "Forward" means: the published test took the orbit from other images.
- **One is weak: A22, days 32 to 50.** S/N 8.83 falls to 7.94 without 20 August 2018. The published value was 7.88 with fewer images, so the published sum was already below 8. This sum also came back 12% higher than published (43 images against 34; the published run had gaps in its image list). So by the letter it is not within 10%.
- A22 still has one sum that holds: days 16 to 32, 10.54, lowest 9.46.
- No sum rests on one night. The largest share of the signal in one night is 17% in the forward sums. It is 36% in the first sum of A22 (S/N 5.8), which falls to 4.3 without that night.
- What this shows: the sums are not made by one bad night. It does not show who the object is, that the orbit is right, or that a fault repeated on many nights is excluded.

## Table
S/N in "found again" is the **highest over a set of orbits**. F is that best orbit frozen, one night removed. R is the highest over the set again. The last column is **one frozen orbit, no search**; that orbit was fitted by others to these same images.

| Object, sum | Images (published) | Nights | Published S/N | Found again (highest over the rebuilt set) | Lowest S/N, one night out (F) and the night | R | Heaviest night, share of weight | Largest share of signal | 95% extent of the set (arcsec) | Highest displaced | Verdict | No search, published final orbit: S/N, lowest |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A21 seed, days -60 to 60 | 38 (38) | 22 | 8.42 | search not repeated | - | - | 22.0%, 2018-11-08 | 11.5%, 2019-02-09 | - | - | not tested (made the orbit) | 7.85, 7.23 |
| A21 F1, days -130 to -60, 60 to 110 | 39 (39) | 18 | 9.14 | 9.63 | 8.63, 2018-09-14 | 8.63 | 12.6%, 2018-09-15 | 14.3%, 2018-09-14 | 52.16 to 114.53 | 5.0 of 200 | Holds | 10.2, 9.2 |
| A21 F2, days 110 to 470 | 59 (62) | 30 | 13.05 | 12.91 | 11.74, 2019-11-25 | 11.92 | 16.1%, 2019-11-25 | 16.7%, 2019-11-25 | 11.34 to 16.69 | 4.94 of 200 | Holds | 13.33, 12.14 |
| A21 F3, days 470 to 840 | 130 (133) | 59 | 18.1 | 18.57 | 18.06, 2020-10-20 | 18.06 | 5.0%, 2020-10-20 | 5.2%, 2020-10-20 | 1.42 to 2.62 | 4.69 of 200 | Holds | 18.62, 18.1 |
| A21 all windows | 266 | 129 | - | - | - | - | 3.7% | 4.0% | 0 | - | (fitted to these images) | 26.25, 25.67 |
| A22 seed, days -16 to 16 | 28 (23) | 10 | 5.12 | search not repeated | - | - | 27.6%, 2018-09-19 | 36.3%, 2018-09-19 | - | - | not tested (made the orbit) | 5.8, 4.34 |
| A22 F1, days -32 to -16, 16 to 32 | 40 (37) | 17 | 9.98 | 10.54 | 9.46, 2018-09-10 | 9.46 | 15.2%, 2018-09-10 | 17.3%, 2018-09-10 | 171.12 to 343.35 | 4.06 of 300 | Holds | 11.11, 10.05 |
| A22 F2, days -50 to -32, 32 to 50 | 43 (34) | 20 | 7.88 | 8.83 (not within 10%) | 7.94, 2018-08-20 | 7.94 | 13.2%, 2018-08-22 | 15.9%, 2018-08-20 | 2.04 to 71.28 | 4.24 of 300 | Not reproduced within 10% (would be weak) | 8.94, 8.04 |
| A22 all windows | 111 | 47 | - | - | - | - | 7.3% | 8.4% | 0 | - | (fitted to these images) | 15.37, 14.63 |
| A11 seed, days -33 to 33 | 57 (48) | 25 | 9.28 | search not repeated | - | - | 11.4%, 2019-11-04 | 12.1%, 2019-10-29 | - | - | not tested (made the orbit) | 10.33, 9.42 |
| A11 F1, days -60 to -33, 33 to 60 | 64 (64) | 26 | 9.83 | 10.65 | 9.72, 2019-09-25 | 9.72 | 11.8%, 2019-10-02 | 12.9%, 2019-10-07 | 2.7 to 14.87 | 4.82 of 200 | Holds | 11.27, 10.35 |
| A11 F2, days -130 to -60, 60 to 110 | 153 (155) | 57 | 16.54 | 18.02 | 17.1, 2019-08-05 | 17.1 | 6.7%, 2020-01-23 | 7.6%, 2019-08-05 | 0.63 to 3.38 | 3.94 of 200 | Holds | 18.32, 17.37 |
| A11 F3, days 110 to 470 | 130 (129) | 75 | 17.78 | 19.24 | 18.68, 2020-08-19 | 18.68 | 5.4%, 2020-08-25 | 4.9%, 2020-08-25 | 1.66 to 2.26 | 4.47 of 200 | Holds | 19.45, 18.88 |
| A11 F4, days 470 to 840 | 79 (80) | 48 | 13.57 | 13.75 | 12.91, 2021-11-05 | 12.91 | 5.9%, 2021-11-05 | 8.9%, 2021-11-05 | 0.46 to 0.8 | 3.59 of 200 | Holds | 13.77, 12.92 |
| A11 all windows | 483 | 231 | - | - | - | - | 2.1% | 2.3% | 0 | - | (fitted to these images) | 33.66, 33.15 |
| A13 1, days -45 to 45 | 99 (97) | 34 | 12.28 | search not repeated | - | - | 14.2%, 2020-01-05 | 13.6%, 2020-01-01 | - | - | not tested (made the orbit) | 13.31, 12.28 |
| A13 3a, days -130 to -45, 45 to 130 | 80 (86) | 36 | 10.31 | 10.08 | 9.15, 2020-02-24 | 9.16 | 13.6%, 2020-02-24 | 15.6%, 2020-02-24 | 1.23 to 29.96 | 4.29 of 500 | Holds | 10.35, 9.41 |
| A13 3b, days 200 to 480 | 245 (254) | 85 | 18.49 | 18.99 | 18.34, 2021-02-12 | 18.34 | 4.0%, 2021-02-12 | 5.4%, 2021-02-12 | 5.03 to 7.59 | 5.08 of 500 | Holds | 19.38, 18.73 |
| A13 all windows | 424 | 154 | - | - | - | - | 4.3% | 3.9% | 0 | - | (fitted to these images) | 25.66, 25.13 |

## Verdict per object, by the rule
| Object | Forward sums | Verdict |
|---|---|---|
| A21 | 3 | all three hold |
| A22 | 2 | one holds, one weak. The published S/N 4.0 near the date is below the floor as published (not measured again as that search) |
| A11 | 4 | all four hold |
| A13 | 2 (3a, 3b) | both hold. The sum of 12.3 (window 1) was not tested by the rule |

Each of the four has at least one sum that holds and was not used to make the orbit of its test. So the rule takes no "confirmed by stacked images" away. A22 is listed as "linked candidate"; this test alone is no reason to change that.

## Region searched
The column "95% extent" is the smallest and the largest over the images of a sum. It is wide for the first forward sums (A21 up to 115 arcsec, A22 up to 343) and narrow later. No displaced set reached 5.1.

## Planted sources, 33 of each kind
- **(b) one night only: none of 99 trials holds.** With the published limit on single images (5 sigma, A22 6) the sum never passes 5.4, however bright the source. That limit alone stops a one-night fault. Without the limit and scaled up, sums reach 4.9 to 10.2 (10 of 33 are 8 or more; the aim of about 9 was not met everywhere). Without the night, at most 4.0 is left.
- **(a) even source at the object's own flux: this known answer was not met everywhere.** 22 of 33 hold, 6 are weak, 5 below the floor. With a better interpolation of the PSF 26 of 33 hold, 5 weak, 2 below. All sums that published 13 or more hold (18 of 18). The misses are in the sums near 8 to 10.5: A21 F1, A22 F1 and F2, A11 F1, A13 3a.
- So the line at 8 also fails real sources whose sum is near 9. "Weak" for A22 F2 is what an even real source of that flux often gives. It is not evidence against the object.
- The planted sources are 5 to 20% weaker in S/N than the objects. The linear interpolation of the PSF in the published loader explains about 6%. The rest is not explained; the places are few and the scatter is large.

## Limits
- No value per image was on file. All images were measured again with the published loader and cuts. Image counts agree within a few images, except A22.
- The published sets of orbits are not on file. The sets here were rebuilt with the published sampler from the earlier windows, but **started around the published final orbit**, which knows all images. So this is not a new blind forward test. It tests nights, nothing else.
- The rebuilt sets differ in width from the published ones. For A11 days 33 to 60 the 95% extent is at most 15 arcsec; the published orbits reached 76.
- Displaced sets: 200, 300 or 500 places, up to 60 to 106 arcsec away. A13 was published with 2,000 up to 170.
- A13 also has a sum along the orbit that includes the single-image nights (in the JSON as P2): 10.09 and 18.85, lowest 9.21 and 18.21. That orbit has the ZTF orbits as a prior, so it is not independent.
- A13 was measured twice, because my first image list left out days near the Sun (`RULES-ADDED.md`).
- 14 images got no answer from IRSA: A21 1, A11 3, A13 10 (one in window 1, nine in 3b). They are not in the sums.

## Not tested
- The first sums (A21 -60 to 60 days, A22 0 to 16, A11 +-33, A13 window 1): their searches were not repeated. Given is only the sum along the published orbit, which was fitted to them.
- A13 season 2 (S/N 3.9, 13 images), which failed as published. The DECam nights of A11. The single-image nights of A13.
- Two nights out, or a whole month or one filter out. Han et al. 2026 were followed as RULES.md describes them; their paper was not read by this agent.
