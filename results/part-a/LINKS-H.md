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

**How found.** I took my seven best unmatched peaks after seeing their pictures and ran session P's code, unchanged, against all 299 lists of other sectors on all branches (`tools/h/link_mine.py`, 17:50 UTC). Three links came back, two of them the same pair 1 (fast and slow list). The other five peaks link to nothing. Control: S37 1-2 (375, 1525) was tried the same way and gave back its known partner S11 1-4 (973, 1832) and nothing else.

**Trials.** c1 is for one pair of lists. The number for all lists together is being measured and will stand here.

**Next step.** A third sector or ground images, with the place written down first. Not done by me.
