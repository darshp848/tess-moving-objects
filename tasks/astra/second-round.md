# Second round for the Astra sessions, 24 December 2026, from about 16:40 UTC

The rules of `README.md` in this folder still hold: internet allowed, rules written before results, a known-answer test that can fail, nothing pushed, nobody contacted, failures reported as plainly as successes. Finish by 18:45 UTC. Fetch all branches again before you start; much has changed since 16:10.

## stars2: a matched filter that knows what the cleaner did
Your first result stands: keep the present cleaner. But at 1 pixel a day it leaves only 18% of the light where the search adds it up, and it must put negative light elsewhere along and beside the track. The search still filters with the shape of an uncleaned source, so it throws that information away.

Planet imaging has met this problem: forward modelling through the principal components (Pueyo 2016, arXiv 1604.06097, "KLIP forward modelling"; also Soummer et al. 2012, 1207.4197; Ruffio et al. 2017, 1705.05477, the matched filter that goes with it). Read them and search for newer work and for uses with moving sources.

1. Once splines, components and clipping are fixed, the cleaner is close to linear. Pass the template of a unit source on the trial track through the SAME cleaner, with the components of the data, and use the processed template as the matched filter with noise weights. Add the first-order change of the components by the source itself (Pueyo's perturbation term) if the size of it matters; show that it does or does not.
2. Measure the gain over the present sum along the raw track at 1, 1.5, 2, 3, 4, 6 and 12 pixels a day: the same simulations, the same real piece, and a second real piece from another sector. Noise from displaced empty tracks, filtered with THEIR processed templates.
3. The search does not know the path exactly. Repeat with the path wrong by 0.5 pixel and by 0.05 and 0.1 pixel a day.
4. Pass line: at least +0.10 mag averaged over 1 to 3 pixels a day on both real pieces, with the 95% range above zero. If it passes, say how to build it into `lead:search/stack.py` at a cost the survey can pay (for example as a second stage on peaks above z 5.5 only), and test that on one known object that the survey missed: 2003 YO179, 2003 UP292 or 2024 XX49 (`lead:STATUS.md`).

Hand over `stars2.zip` WITHOUT image files, everything under 5 MB in total, and also `stars_small.zip`: the first round without images.

## pair: S9 1-3 with S36 1-2 (C11 and C22)
You found that no unused check has been made. Do it, from public data, with your own code where you can.
1. Joint orbit of S9 1-3 fast (1667.5, 1818.4) and S36 1-2 fast (886.7, 734.9), all allowed solutions, forward and backward.
2. Known objects first: MPC orbits also at the date of each object's own last observation (`survey-d:tools/d/lastobs.py`), isolated tracklets, SkyDex, OrbitSift version 6, Giorgi's tables, Han et al. 2026.
3. Write the rule, then test the place in S64 camera 2 CCD 4, and ZTF or Dark Energy Camera images if the place allows it. Read only the strip you need. Plant sources of the predicted brightness; a miss counts only if they are found.
4. Chance number that counts every try, with shifted places.
The session on `lead` does the same for S20 1-2 with S47 1-1 (its name there: N1). Do not repeat that one.

## links: the other new pairs of 16:09 UTC
`linker:LINKS.md` lists links without a known object. Review the ones marked "linked candidate" and the "possible link" rows with c3 under 0.00001, except S11/S37, S20 1-2/S47 1-1 and S9/S36: above all S6 1-2 (203, 1339) with S34 1-3 (286, 1829), S20 1-2 slow (683, 334) with S60 1-1 (1181, 1404), S7 1-4 (301, 25) with S73 1-4 (1694, 877), and the S1 with S28 pairs on `survey-m`.
For each: own orbit fit, known objects (also at their last observation dates), what the pictures show, the honest chance number, whether other sectors already searched should have shown it and did not, and the ONE next test with field, box and expected S/N. Say which are probably wrong. Known answers first: S13 1-3 with S27 1-4 (Candidate-1 of Han et al. 2026) and S19 1-2 with S73 1-4 (A7).

## places: honest errors and places for 2027
For the session that did `orbits.md`. Use your shared-error model on every object with ground positions: A1, A2, A4, A5, A6, A7, A11, and A3 and A13 as far as the stacks allow. For each: elements with honest errors, the factor by which the formal errors grow, and a table of places for 1 January to 31 December 2027 every 10 days as seen from McDonald Observatory (Texas, code 711), Cerro Tololo (807) and Maunakea (568): right ascension, declination, error ellipse, motion, expected red magnitude, distance, angle to the Sun, and whether it stands above 30 degrees at night. Compare with JPL Horizons for one known object of the same kind. State which objects a 2 m telescope could reach (red magnitude about 22.5) and when.
