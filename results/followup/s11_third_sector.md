# Sector 11 object (OBJECTS A9): Sectors 100 and 101 taken together

**Why.** The independent review on `fable-s11` looked for the object in Sector 100 (camera 1, CCD 2, February 2026) and Sector 101 (camera 1, CCD 4, March 2026) and did not find it at the brightness that the inverse-square law gives. Its best values were z 3.9 and 2.9. Our own list of sectors had stopped at Sector 94 and missed these two. That was a gap in our search, and the review found it. The review did not stack the two sectors together. This is that test, with the survey's own cleaning.

## Rule, written 15:58 UTC, before either sector was loaded here
What I already know: the review's two z values and the place of its best Sector 100 value. I have not looked at the place of its Sector 101 value. So the test is not fully blind for Sector 100.

- Orbits: one fit to 13 TESS places (Sectors 11 and 37) and the DECam source of 23 May 2018 (chi2 17.4 for 22, q 16.70, e 1.005 +- 0.004). 6,000 orbits from the fit, spread widened 1.5 times. The orbit is good to about 6 pixels (one sigma) along one line.
- Number tested: the largest joint S/N over all these orbits. Each orbit is summed through both sectors with one common brightness.
- Chance: the whole set of orbits moved to 400 random places in each sector. **Pass: p at or below 0.01 for the joint number.**
- Injections before star subtraction: 60 sources on orbits of the set, 20 each at V 22.0, 22.5 and 23.0 on our scale. On that scale the object was V 20.8 in Sector 11. The inverse-square law gives V 22.0 now. If the light also faded with distance from the Sun squared once more (r to the power -4, common for spread-out light), V 22.5.
- **A miss counts against the object at a given brightness if at least 18 of 20 sources of that brightness pass.**
- A pass would be a third TESS epoch. It would not be a detection from the ground.

## Correction and rule 2, 16:20 UTC. Sector 100 is being cleaned; no sum along any track has been made
**A slip of mine.** The orbit set named above should hold the DECam place of 23 May 2018. By a wrong index it held 14 of the 15 TESS places and no DECam place. That is why it was good to only 6 pixels. There are 15 TESS places, not 13. The injections in Sector 100 were already made on the wrong set. They stay, because they only need to be sources on known tracks; Sector 101 gets the same ones.

Three sets of orbits are tested, in this order. All numbers will be given.
1. **Main test (set "may"): 15 TESS places and the DECam source of 23 May 2018.** chi2 21.5 for 26, e 0.9992 +- 0.0023, q 16.74. Its place in both sectors is good to 0.6 px along the line and 0.2 px across. Spread widened 1.5 times, as before.
2. **Set "feb": the same and the faint g source of 15 February 2019**, which the review found again on its own orbit line. chi2 22.8 for 28, e 0.9990 +- 0.0002, q 16.738. Good to 0.5 px.
3. **Set "v1": the wrong set**, close to TESS alone, good to 6 px. This one says how a search without the ground sources does.

Pass line for each: joint p at or below 0.01. The object counts as **seen a third time by TESS** only if set 1 passes. Set 2 is a second look at almost the same place, not a second proof. For sets 1 and 2 each box is moved so that a random orbit of the set runs through the injected source.
If set 1 misses and at least 18 of 20 sources of V 22.5 pass, the TESS object is not at the place that the faint ground source demands, at that brightness.
