# Safeguards that the search had left out

Branch `safeguards`, 24 December 2026. **First version, 17:33 UTC: parts 1 and 4 are done, parts 2 and 3 are half done. Corrected 17:58 UTC: the first text called A17 and A25 weaker because of a wrong rate.** Made by one Claude Opus session with subagents. No astronomer has checked it. Nothing was sent to anyone. Rules, pushed before the counts and pixels: `safeguards/RULES.md`.

| Object | Test | Result | What it means for its status | Not tested |
|---|---|---|---|---|
| A18 | two real objects by chance | under 0.001 expected | strength of both peaks is a fair argument on this point; the extreme orbit (e 0.985) is more typical of chance links than of true ones | ground |
| A18 | copies in the camera, S28 and S68 | no copy found | no change | repeats at one row in S68 (only one chip searched) |
| A20 | two real objects by chance | under 0.0001 | the same argument holds | ground |
| A20 | copies in the camera, S1 and S29 | no copy found; one flag in S29 for 9 hours, explained | no change | output-edge test (no edge crossed) |
| A8 | one night out | sums 7.5, 6.8, 8.2 fall to 6.6, 6.2, 7.7: none holds | **stays a linked candidate**; "confirmed from the ground" in its record is not supported | |
| A21 | one night out | three sums hold | keeps "confirmed by stacked images" | |
| A23 | two real objects by chance | 0.6 expected | **weaker:** the two peaks alone do not show one object | |
| A25 | two real objects by chance | 0.07 (0.12 with the wider limit) | thin | |
| A9, A14 to A17, A19, A24 | two real objects by chance | under 0.03 | no change; false peaks are the main worry for the weak ones | |
| A1 | larger errors for tree rings and chip edges | orbit moves by less than 0.2 of its old error; errors grow by 9 to 27% | no change; quote the larger errors | real size of the effects on these chips |
| A3, A10, A11, A13, A14, A22 | one night out | running | | |

Details of part 1: `safeguards/part1/NOTES.md`. Part 4: `safeguards/part4/refit.log`.
