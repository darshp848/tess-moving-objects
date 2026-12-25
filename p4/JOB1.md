# Job 1: two new measurements, compared 25 December 2026, 06:03 UTC

Both results were pushed before they were compared (`second/`, `first.json`). AI programs; no astronomer has checked them. Nothing was sent to anyone.

**All six images that can be measured count. The two programs agree to 0.01 arcsec, also in the two images where the older programs did not** (21 July 2017 g, 26 August 2024 i).

| Image | Middle, UTC | S/N first, second | Second minus first, E, N (arcsec) | First program, as run | Second program | Counts? |
|---|---|---|---|---|---|---|
| 488158-N1 z | 2015-10-29 00:53:18 | 6.8, 7.2 | +0.003, +0.003 | rejected: axis ratio 1.99 (its limit 1.86) | accepted | yes, by the rule as written, see 1 |
| 660462-N26 r | 2017-07-21 05:42:20 | 15.8, 15.9 | -0.003, +0.008 | accepted | accepted | yes |
| 660463-N26 g | 2017-07-21 05:44:39 | 19.0, 19.7 | -0.005, -0.002 | accepted | accepted | yes |
| 661964-N27 r | 2017-07-25 06:49:34 | 14.6, 14.3 | -0.005, +0.005 | rejected: "blend" | accepted | yes, by the rule as written, see 2 |
| 669945-S28 r | 2017-08-21 04:20:02 | 11.5, 10.4 | +0.001, +0.010 | accepted | accepted | yes |
| 1321786-S11 i | 2024-08-26 06:28:56 | 10.1, 10.0 | -0.007, -0.001 | accepted | accepted | yes |
| 670328-N27 r | 2017-08-22 04:01:55 | - | - | place at the edge of this chip, no fit | center 2 px from the edge, nothing | no |

**Twice my program did not do what the written rule says. I saw this only after the numbers. The rule was not changed; both ways of counting are given.**
1. 29 October 2015: the rule lets "the central 95% of planted copies" stand in for the shape limits. My program cut the axis ratio at the 95th percentile (as in `three-1`), not at the end of the central 95%, which is the 97.5th. For the same 149 copies this is 1.86 against 2.03. The source has 1.99; 3.4% of the copies are longer. It passes, barely.
2. 25 July 2017: the rule forbids a fixed **source** within 2.0 arcsec. My program took the highest light within 1.95 arcsec, which is the edge of a brighter fixed source 3.2 to 3.5 arcsec away. In three images of other nights there is no peak nearer than that, and nothing at the place itself.

**Count with my program exactly as run: 4 positions on 3 nights. By the rule as written: 6 positions on 5 nights.**

**The blind test.** 21 regions: 7 with P4's place, 14 controls (key: `second/key.json`; its SHA-256 stood in `RULES.md` before). Accepted by the second program: 6 of the 6 P4 regions that lie on a chip, 0 of the controls. Four of the 14 controls were off the chip or at its edge, so 10 count.

**What this does not show.** Both programs use the same pixels and the same star catalogue. An error common to both would not show. The second program names two doubts: 29 October 2015 (long shape, and one single Pan-STARRS detection of g 21.7 within 0.1 arcsec of the place, not repeated); and 26 August 2024 (a peak of S/N 3.9 on another night, 1.4 arcsec away).
