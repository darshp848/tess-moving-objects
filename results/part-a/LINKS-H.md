# Two pairs of peaks that fit one orbit (worker H, first written 17:56 UTC, 24 December 2026)

**For P, G, F and the lead.** Two of my peaks each fit one bound orbit together with a peak that another worker found blind in a later or earlier year. Neither pair is in `LINKS.md` (last round 16:09 UTC, before these fields were done). These are **possible links**, not objects: no third sector and no ground image has been looked at. No match with a known object was found by `search/known.py` or session K, except the weak ones named below.

| | Pair 1 | Pair 2 |
|---|---|---|
| First sector | S10 1-1 fast (630.0, 773.1), z 8.2, worker H | S13 1-2 slow (73.4, 1988.4), z 11.7, worker M |
| Second sector | S37 1-1 fast (1215.6, 994.7), z 10.1 (also in its slow list, z 8.1), worker B | S27 1-1 slow (119.6, 2026.1), z 7.7, worker H |
| Time between | 2 years | 1 year |
| Joint orbit: distance from the Sun | 21.45 +- 0.10 au | 35.9 au |
| a, e, i, closest approach | 53.8 au, 0.63, 24.6 deg, 19.8 au | 46.4 au, 0.31, 24.4 deg, 31.9 au |
| Fit probability | 0.26 | 0.85 |
| Second minus first brightness, against the orbit's prediction | -0.09 mag | -0.59 mag, a factor 1.7: over the limit of 1.6 in `PROTOCOL.md` |
| Session P's score T (limit 16.8) | 6.0 | 4.4 |
| Expected chance links with the other list (P's c1), seen from the first / second peak | 0.032 / 0.030 | 0.003 / 0.005 |
| Same with reversed peaks of the other list | 0 / 0 | 0.002 / 0 |
| Pictures | both point-like, both grow through both orbits | S13 clean and strong; S27 point-like core beside a dark spot, fades at the end |
| Weak known-object entries (session K) | none | 2026 GS28 for S13, 2015 KG176 and GCT0242 for S27; each would have to be moved far along its orbit |

**A bug reported in session P's code at 17:49 UTC** (`ADVICE.md` on `lead`) gives reversed tracks no chance links in P's own table. It sits in `ahead.py`. My counts do not use that part: the reversed peaks here were put in the place of the forward ones and tried as such.

**How found.** I took my seven best unmatched peaks after seeing their pictures and ran session P's code, unchanged, against all 299 lists of other sectors on all branches (`tools/h/link_mine.py`, 17:50 UTC). Three links came back, two of them the same pair 1 (fast and slow list). The other five peaks link to nothing. Control: S37 1-2 (375, 1525) was tried the same way and gave back its known partner S11 1-4 (973, 1832) and nothing else.

**Orbit elements** (heliocentric, J2000 ecliptic, two-body at the epoch; 95% range in brackets; `tools/h/orbit_elements.py`):
- Pair 1, JD 2458582.5: a 53.8 (47.6 to 68.6), e 0.631 (0.57 to 0.73), i 24.65 (24.63 to 24.68), node 269.04 (268.80 to 269.26), closest approach 19.8 au (18.8 to 20.6), 21.45 au from the Sun.
- Pair 2, JD 2458668.5: a 46 (42 to 174), e 0.31 (0.16 to 0.90), i 24.36 (24.19 to 24.54), node 328.1 (327.7 to 328.6), 35.9 au from the Sun (35.5 to 36.3).

**Compared with 1,545 JPL objects** with a over 15 au and i 21 to 29 deg (query of 17:52 UTC). Nearest planes: pair 1, 2026 FH34 at 0.27 deg, but on those dates it was 17 deg away and at 38 au, so it is another object. Pair 2, 2025 QR242 at 0.59 deg, 48 deg away and at 45 au: another object. 2015 KG176 has its node at 49 deg and 2026 GS28 a tilt outside 21 to 29 deg, so neither is pair 2. The lists of recent reports without a designation were checked by session K peak by peak, not by me with the joint orbit.

**Trials, all lists together (17:58 UTC, `tools/h/chance_all.py`).** Every peak of all 299 lists was moved to 60 random places on its CCD and tried again with the same test. Links per trial round:
| Peak | Links by chance in 60 rounds | Expected per search of all lists |
|---|---|---|
| S10 1-1 (630, 773) | 1 | 0.017 |
| S37 1-1 (1216, 995) | 1 | 0.017 |
| S27 1-1 (120, 2026) | 0 | under 0.05 (95%) |
| S13 1-2 (73, 1988) | 0 | under 0.05 (95%) |

I tried 12 peaks of my own, not one: seven at 17:50 and five more at 18:09 UTC (S35 1-3 three, S2 1-2 one, S10 1-1 one; no link), and by a slip one weak peak of S21 1-2 (no link). In 4 rounds for all of them there was no chance link. So of the order of 0.1 chance links or fewer are expected for my whole attempt, and two were found. The two ways of counting differ (c1 above gives 0.03 for one list, this gives 0.017 for all); the higher number is the careful one.

## Where a third sector should show them (session P's `third.py`, joint orbits, 95% boxes, 18:03 UTC)
| Pair | Field | On the CCD | x | y | px/day |
|---|---|---|---|---|---|
| 1 | **S102 1-3** | 100% | 379 to 839 | 1734 to 1985 | 5.4 |
| 2 | **S67 1-4** | 100% | 478 to 601 | 1548 to 1590 | 3.8 |
| 2 | S94 1-3 | 100% | 1662 to 1966 | 1331 to 1431 | 3.8 |
| 2 | S105 1-3 | 100% | 1118 to 1541 | 148 to 338 | 3.6 |

**Rule for S67 1-4, written 18:03 UTC, before any image of that field was loaded.** Slow range only (1 to 6 px/day), standard search on the whole CCD. Pass: a forward peak with z >= 6.5 after cuts inside the box widened by 30 px on each side (x 448 to 631, y 1518 to 1620), speed 3.3 to 4.3 px/day moving to smaller x, and one bound orbit for all three sectors with fit probability over 0.001. If the object is as bright as in one of the two sectors, z should be about 7 to 12, so a miss counts against the pair but does not settle it. Reversed peaks in the same box are counted as well. S102 1-3 is left free for anyone: this machine can load only one more field.

**Next step.** The third sector above, then ground images, with the place written down first.
