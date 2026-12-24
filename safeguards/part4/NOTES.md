# Part 4: A1 with room for tree rings and chip edges

24 December 2026. One Claude Opus session. The 11 places were not measured again. Rules: `safeguards/RULES.md`. Code: `refit.py` (orbit code `orbit.py` from branch `lead`, only the path of one file changed). Numbers: `refit.json`, `sim.json`.

**The paper.** Bernstein et al. 2017 (arXiv 1703.01679), Table 2 and sections 4.1 and 4.2: tree rings shift a place by up to about 0.05 arcsec, the stretched pixels near a chip edge by up to about 0.03 arcsec, within 180 pixels of the edge and along x only. Their method takes both out with templates. We have no templates here, so we only widen the errors. (The task file cites Table 3; the table in the version read here is number 2.)

**Two things the task did not have right**
1. FOUR images lie near an edge, not three. The fourth is 1 April 2024, x = 1970 of 2046, 76 pixels from the edge. It matters most, because it is the last place of the arc.
2. Detector x points south on this camera, not east (read from three of the four images; the fourth, of 2024, could not be opened and is assumed alike). So the edge term widens the errors in Dec.

**Known answer.** The published orbit comes back exactly (chi-square 12.84). In 200 simulated sets with the new errors the true value lies within the quoted 1 sigma in 70% (a), 75% (e), 68% (i) and 70% (q); 68% is ideal, 60 to 76% was the rule.

| | Old | Old error | Fit B (to be quoted) | New error | Error grows by |
|---|---|---|---|---|---|
| a, au | 45.68692 | 0.00108 | 45.68704 | 0.00123 | 14% |
| e | 0.163616 | 0.000023 | 0.163620 | 0.000027 | 18% |
| i, deg | 27.877842 | 0.0000047 | 27.877842 | 0.0000057 | 20% |
| q, au | 38.21180 | 0.00097 | 38.21173 | 0.00106 | 10% |
| node, deg | 98.644993 | 0.00014 | 98.644983 | 0.00018 | 27% |
| argument of perihelion, deg | 159.5797 | 0.0062 | 159.5797 | 0.0067 | 9% |
| distance from the Sun, au | 42.18180 | 0.00022 | 42.18181 | 0.00025 | 12% |
| chi-square for 16 | 12.84 | | 11.51 | | |

Heliocentric, JD 2458941.25 TDB. Fit B: 0.02 arcsec on both axes of all places, 0.03 arcsec along x for four places, one common shift for the two images of 14 March 2018. Fit A (three edge places, as the task had it) gives the same errors for a and q and smaller ones for i and the node.
Error of the place on the sky in April 2027: 0.13 arcsec east, 0.09 north (0.07 before).

**What it means.** The orbit moves by less than 0.2 of its old error. The status of A1 does not change. The larger errors should be quoted.
**Not tested.** The real size of both effects on these chips; the air above the telescope (10 to 30 mas in 30 s in the paper); the two sums of errors for one night. The errors are still those of a fit.
