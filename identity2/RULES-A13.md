# A13 in ZTF: rule, written before any image list or pixel of these places was opened by this session

Written 15:34 UTC, 24 December 2026 (machine clock). A13 = S20 1-1 slow (1120.4, 1823.7), z 7.3, with S47 1-1 slow (1704.9, 1823.1), z 8.3. Part 1 did not name it: no published object of the lists in RULES-Q.md passes the screen. Place at mid-sector: RA 117.96, Dec +40.84 (JD 2458855.7) and RA 122.59, Dec +40.17 (JD 2459593.4). Region from the two TESS lines (one sigma): 5 arcsec at mid-sector, 32 x 6 arcsec 45 days before, 31 x 5 after; in the second season 4 arcsec, 22 x 4 at the ends. TESS V 22.3 and 22.7, so r about 21.7 to 22.3.

**Images.** ZTF difference images (scimrefdiffimg) in g, r and i, list from IRSA, 45 days on each side of mid-sector: season 1 around S20, season 2 around S47. Listed depth over 20.0; at most 8 per night and filter, deepest first. Matched filter with the image's own PSF. Dropped: images whose noise is off by 1.6 or more from the listed one, blank ones; pixels beyond 5 sigma are masked; no image may carry more than 15% of the weight. Colours fixed at g - r = 0.5, r - i = 0.2.

**Season 1.** 30,000 orbits drawn from the joint fit of both TESS lines (bound or not); best summed S/N, then the best 20 are improved by small random steps (6 rounds of 60 trials each). The same search, with the same orbits and the same steps, at 2,000 places shifted by 25 to 170 arcsec. **Pass: S/N at least 7, and fewer than 10 of 2,000 shifted searches (0.5%) reach it.**

**Season 2.** The orbit is frozen: 400 orbits drawn from what season 1 and the TESS lines allow (weight exp(z^2/2) times the TESS prior). Nothing of season 2 goes into them. Highest S/N over the 400. The same bundle at 2,000 shifted places, 25 to 170 arcsec. **Pass: S/N at least 5, and fewer than 10 of 2,000 as good.** Season 2 is run and reported also if season 1 fails, but then it cannot make a pass.

**Reverse order** (season 2 first, season 1 predicted) is made afterwards for information only. It cannot turn a failure into a pass.

**Controls, run with the same code before A13:** the two other slow pairs of the same two CCDs, objects published by others: P9c0002 (S20 (331.0, 364.0), S47 (830.6, 576.2)) and very probably TESS TNO-3 (S20 (534.1, 725.0), S47 (1179.9, 886.4)). If neither passes, a failure of A13 says nothing. Also given: the S/N that a source of r 22.0 and 22.5 would have on the best orbit, so that a miss can be read.

**If both pass:** joint orbit of all images of both seasons, then the lists of part 1 again with that orbit, then other archives, each with a rule of its own. One pass of both seasons is a sum of many nights, not a sighting on one night.

## Addendum, 15:46 UTC, after the image lists, before any S/N was computed
The lists: season 1 has 393 images, 100 after the cuts (33 nights). **Season 2 has only 25, 13 after the cuts, on 5 nights.** So the test of season 2 may have no power. It is made as written and its expected S/N is given; a miss there with an expected S/N under 5 at r 22.0 is "no decision", not a failure of the object, and also not a pass.
**Season 3, a further prediction test with the same frozen orbits, the same cuts, the same bundle rule and the same pass line (S/N at least 5, fewer than 10 of 2,000 shifted bundles as good):** all ZTF images from 45 to 130 days on both sides of the S20 mid-sector, and those of the next season, 200 to 480 days after it. These are two separate tests, 3a and 3b. If the 400 orbits spread over more than 150 arcsec in a window, that window is left out and said so. For 3b the orbits are first drawn again from season 1 and 3a together, but only if 3a passed.
**Words:** season 1 and 3a and 3b passing = "seen in sums of ZTF images, predicted twice". The verdict of the task's own rule (seasons 1 and 2) is reported separately and unchanged.

## Results of seasons 1 and 2, 15:53 UTC
- Controls: P9c0002 season 1 S/N 10.2 (33 images; best of 2,000 shifted 5.2): passes; season 2 5.0 (54 of 2,000 as good): fails. TNO-3 season 1 14.9 (82 images, 0 of 2,000): passes; season 2 4.3 (4 as good): fails on the S/N line. **So season 2 fails also for the two objects that are real and brighter: it has little power.**
- **A13 season 1: S/N 12.3 (97 images), 0 of 2,000 shifted searches as good (best 11.3, median 5.3): passes.** r 22.55, g 23.6.
- **A13 season 2: S/N 3.9 (13 images), 56 of 2,000 as good: does not pass.** Expected at r 22.0: 6.3, so by the letter of the addendum this is a failure and not "no decision". At the r of 22.55 that season 1 gives, 3.8 is expected; that number came afterwards. **The task's own rule (both seasons) is NOT passed.**

## Result of window 3a, 15:58 UTC
- **S/N 10.3 (86 images, 45 to 130 days before and after mid-sector), 0 of 2,000 shifted bundles as good (best 5.0, median 2.0): passes.** The orbits came from season 1 and the TESS lines only. r 22.4 and g 22.9 there.
- A slip: the test was first run while 49 of the 89 images were still missing (S/N 5.4, 0 of 2,000; `results/A13_predict_3a_partial_look.json`). Nothing was changed because of that look; the code now refuses incomplete windows. The result above is the full window.
- Orbit from seasons 1 and 3a: a 69.6 +- 0.7, e 0.543 +- 0.007, i 19.108, node 27.37, q 31.8 +- 0.15 au, r 37.58 au. Used next, frozen, for 3b (397 listed, 294 images). Their download started seconds before this line was pushed; no S/N was computed before it.

## Result of window 3b, 16:02 UTC
- **S/N 18.5 (254 images, 232 to 480 days after mid-sector), 0 of 2,000 shifted bundles as good (best 5.8, median 3.3): passes.** The orbits came from season 1, 3a and the TESS lines.
- All three windows together: S/N 24.6, 437 images. a 68.94 +- 0.19, e 0.537 +- 0.002, i 19.108, node 27.36, q 31.94 +- 0.04, r 37.58 au (Jan 2020; heliocentric, formal errors). r 22.4, g 23.2, i 22.2 (season 3b, no colour terms).
