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
