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
