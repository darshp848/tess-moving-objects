# Protocol of the linking desk (session P)

Version 1, written 24 December 2026, 12:46 UTC, before any pair of unknown peaks was linked by this desk.

**Input.** All peaks with z >= 6.5 after cuts, forward and reversed, fast and slow range, from every branch. A field that is on several branches counts once. Fields marked `noisy` are linked but their links do not count.
Track: straight line per sector as in `tools/c/from_peak.py`, with its fixed errors (5 arcsec and 0.8 arcsec/day below z 7.5; 4 and 0.5 to z 12; 3 and 0.3 above).
**Pairs.** Every pair of peaks from two different sectors, any distance in time, fast with slow too. A screen drops pairs that no bound orbit can join; the rest go through the orbit fit of `tools/c/link.py` and its four fixed conditions (fit probability over 0.001, e < 1, 5 to 150 au from the Sun).
**Brightness.** Estimated V of both peaks, corrected for distance and phase, must agree within 0.75 mag (1.6 in flux is 0.5 mag; below z 7.5 the estimate is only good to about 0.2 mag each). Links that fail are listed, but do not count.

**Three chance numbers beside every link**
1. `c1`, this pair of fields: how many links the first peak would make with unrelated peaks of the second CCD. Every peak there, forward and reversed, is put at random places and keeps its speed (as in `search/chance.py`), scaled to the mean number of peaks per list.
2. `c2`, all fields: the sum of c1 over all fields this peak was tried against.
3. `desk`, the whole desk: how many links with a c1 as small as this one come out of (a) the reversed lists, with every velocity turned round, and (b) the forward lists of the second sector shifted by 100 to 400 px, averaged over at least 10 shifts. Both are given. This one includes the number of pairs tried.

**A link counts as "linked candidate"** if: neither peak is a known object; c1 < 0.05 (`FOLLOWUP.md`); brightness agrees; and the desk number is below 0.5 in both (a) and (b). A link with c1 < 0.05 but a desk number of 0.5 or more is "a possible link": worth a third epoch, nothing more. c1 = 0.05 with 100 peaks tried still means about five chance links, so c1 alone is not enough.
Links with c1 >= 0.05 are only counted, not listed one by one, unless a third sector joins.
**Test first.** Known objects found in two or more sectors must link, and links between different known objects are chance links. Peaks 3 and 4 of the lead (both confirmed from the ground) must come out too, with c1 near the 0.03 the lead measured.
**No threshold below z 6.5.**

**Boxes.** Before a field is loaded, the orbit cloud of the peak is carried to it: all bound orbits that fit the track within its errors, uniform in velocity, flat in log distance (4.5 to 150 au). Only the line is used, not the curve inside the sector, so these boxes are larger than those of `search/orbit.py`. `NEXT-FIELDS.md` gives the 95% box, the share of orbits on the CCD, the speed and the expected z.

## Version 2, 24 December 2026, 13:40 UTC: distance and brightness join the test, chance numbers corrected
**What had been seen before this was written.** All links of version 1 (rounds of 12:58, 13:02 and 13:09 UTC), and their in-sector distances beside the joint orbits: three of the four fast links disagreed there, and peaks 3, 4 and the S3 1-3 pair agreed. So version 2 is not blind for those links. The widths below come from injections, not from links. `LINKS.md` keeps the version 1 verdict of the first-round links beside the new one.
**Why.** An outside review (Fable subagent, 13:37 UTC) and own checks found: c1 was halved by averaging forward and reversed lists; the reversed lists give 2.3 times fewer pairs than the forward ones; half of the shifted links were copies of a real link moved along its own band; some "links" passed within 2 au of the Sun, where the integrator is not reliable. And the curve inside one sector measures the distance well, which version 1 ignored.

1. **Grade.** T = chi-square of the joint orbit + (dV / s_V)^2 + sum over both sectors of (ln(distance on the joint orbit / distance fitted inside the sector) / s_d)^2. A link needs the four old conditions, a perihelion of at least 2 au, and T <= 16.8 (1% point of chi-square with 6 degrees of freedom; 15.1 with 5 where a brightness is missing). The separate 0.75 mag cut is dropped.
2. **Widths**, from 500 injections per range in S19 1-2 (random bound orbits with random radial speed, V 20.75 to 22.25, unchanged pipeline; 95% limit divided by 2, rounded up): s_d fast 0.13 below z 7.5, 0.09 above; slow 0.18 below z 7.5, 0.17 above. The injections alone gave 0.12 / 0.07 and 0.16 / 0.10; the larger values cover the known objects of all fields, whose tails are wider (95% within 0.18 fast, 0.33 slow). s_V is 0.15 (fast) or 0.21 (slow) per peak, added in quadrature with 0.15 for a real change of brightness.
   Limit: one field only for the injections.
3. **c1** = expected chance links of the first peak with the forward peaks of the second list that match no known object, each with its own speed, put at random places on the CCD (reversed peaks for a reversed first peak). In practice nearly all of it comes from the partner itself. Its counting error is given.
4. **Desk (a)**: reversed lists, scaled by the number of pairs tried, separately for fast-fast, slow-slow and mixed. **Desk (b)**: forward lists with every second-sector peak put at random places of its CCD, at least 100 px away; copies of pairs that link in their true place are left out.
5. The rule for "linked candidate" stays: no known object, c1 < 0.05, desk numbers (a) and (b) below 0.5.

## Version 3, 24 December 2026, 14:40 UTC: the strength of the peaks counts
**What had been seen.** The round of 14:37 UTC with version 2 verdicts for all its links. So this change is not blind for them, and `LINKS.md` shows the version 2 verdict beside the new one for every link.
**Why.** c1 takes the partner peak as given (outside review, 13:37 UTC, before those links existed). It therefore gives two peaks of z 6.6 the same rank as two of z 25, although strong false peaks are rare. The null links are nearly all made of peaks near 6.5.
- **c3** = expected number of links between this first peak and an average list on the second CCD, made of all unmatched forward peaks of that range from all lists that are at least as strong as the partner (own speed and direction to the ecliptic, random places), times the share of unmatched forward peaks at least as strong as the first peak. Real unknown objects are in that pool, so c3 is on the high side.
- c3 is computed in the same way for the links of the null lists. **Desk numbers (a), (a2) and (b) now count null links with a c3 as small as this one.**
- **Linked candidate:** passes T, no known object, c3 < 0.01, and desk (a) and (b) below 0.5. **Possible link:** c3 < 0.01 and a desk number of 0.5 or more. The rest is chance level.
- c1, c2 and the version 2 verdict stay in the table.
- 15:11 UTC, correction of the code: where none of the 150,000 random places linked, c3 was set to a fixed tiny number. It is now the value of one hit, for real and null links alike.
- 15:21 UTC: the column with the version 2 verdict is dropped after the round of 15:12, because its null values took half of the computing time. c1 and c2 stay. The lists of 14:37 and 15:12 with both verdicts are in the git history.
- 15:52 UTC: the shifted null lists (a2) and (b) now use a fixed random 40% of their links (as if 4 shifts instead of 10), because c3 for all of them would take half an hour a round. Real links and plain reversed links are complete.
- 16:24 UTC: new pairs of lists get 4 random shifts instead of 10. The averages were already made from 40% of the shifts, so the null rates keep their meaning.
- 17:30 UTC: c3 samples 500 partner peaks (before: 1,500) with three times as many places each, for speed. The least value that can be stated stays the same.
- 17:39 UTC: a pair of peaks is used only if at least one of the two has z >= 7.0. Pairs of two peaks between 6.5 and 7.0 were at chance level in every round and took two thirds of the time. The same cut holds for the null lists and for the count of pairs, also for pairs computed earlier. No link listed as a linked candidate is affected.
