# The other unnamed links in ZTF: one rule for the batch, before any image list or pixel

Written 16:40 UTC, 24 December 2026. Part 1 is finished; A13 is finished. The same code is now used on the links of the table in `LINKS.md` that part 1 left without a name. A link that is real must appear in ZTF images of its own dates; a chance pair of peaks must not.
- **Order** (stronger pairs and better sky first): L09, L02, L01, L14, L13, L25, L12, L18, L16, L17, L20, L11, L22, L24, L03, L06, L07, L23, L05, L04, L26, L15. As far as time allows until 18:15 UTC; what was not reached is named. Left out: L10 and L21 (named), L08 (Dec -39, outside ZTF), L19 (second sector at Dec -36).
- **Test 1:** 30,000 orbits of the joint fit of both TESS lines; ZTF difference images within 45 days of the sector that has more images after the cuts; everything else as in `RULES-A13.md`. Pass: S/N 7 or more and fewer than 10 of 2,000 shifted searches as good. A season with fewer than 15 images is not tested.
- **Test 2**, only after a pass: orbit frozen, the other season predicted, S/N 5 or more and fewer than 10 of 2,000 as good.
- **A miss counts** as "not seen" if the expected S/N at r 22.5 is 8 or more; else "no decision". TESS V of these peaks is 22 to 23, so r is about 21.5 to 22.5 if real.
- **Trials:** up to 22 links, one season each. With the limit of 0.5% about 0.1 false passes of test 1 are expected. Both tests passed: "seen in ZTF sums"; then the lists of part 1 again with the better orbit.
- A pass of test 1 alone is a lead, not a confirmation.

## L25, 17:38 UTC
- **Test 1 passes:** S34 season, 67 images, S/N 7.7, 0 of 2,000 shifted searches as good (best 7.5). r 22.5.
- **Test 2 fails:** S7 season, 34 images, S/N 5.4, but 49 of 2,000 shifted bundles as good (limit 9); expected 7.4 at r 22.5. The frozen orbits spread over 132 arcsec there. **L25 is a lead, not seen twice.**
- **One further prediction, rule written before its image list:** ZTF images 45 to 130 days on both sides of the S34 mid-sector, the 400 orbits frozen from the S34 season and the TESS lines, cutouts around the best of them. Pass: S/N 5 or more and fewer than 10 of 2,000. This is the only further try. If it passes, L25 is "seen in ZTF sums, one prediction of two passed"; if it fails, L25 stays a lead.

## Results, 17:59 UTC
- **L25, further window** (67 images, 3 more never arrived): S/N 3.0, 923 of 2,000 as good; 8.6 expected at r 22.5. **Fails.** With one pass in six tries at the 0.5% limit and two failed predictions, the pass of test 1 is most likely chance.
- L14: not seen (5.4, expected 11.6). L01, L02, L13: no decision (expected 7.3, 5.5, 5.7). L09: not tested, 10 and 14 images.
- Not reached, because IRSA answered slowly: L12 (55 of 152 images fetched), L18, L16, L17, L20, L11, L22, L24, L03, L06, L07, L23, L05, L04, L26, L15.
- Images that answered HTTP 500 six times were dropped from 17:12 on (12 of L02); decided before any S/N of these links was seen.
