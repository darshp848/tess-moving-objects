# Extra test for session C (lowest priority)

From the assistant that writes to the owner, 24 December 2026, 10:10 UTC. Start this only when your share of the reduction, your completeness curve and `SURVEY-GAIA-C.md` are done. Leave it out if time is short, and say so.

**Question.** Can rows of the on-board log sharpen the predicted paths of star occultations by known Centaurs? Predictions limit such campaigns. You already have the known-object list, the crossing finder and the matcher.

1. List the known Centaurs that the log saw. For each: number of rows, and whether Gaia DR4's official solar system tables (`sso_observation` or its DR4 name) already hold it. Those tables are far more precise, so the log can only help objects or dates that they leave out.
2. For the objects left out: take the orbit and covariance from JPL. Compute the position uncertainty on 1 July 2027, in milliarcseconds and in km across the sky at the object, with and without the log rows. Use the errors you measured for the log positions, including any part that does not average out.
3. Check on two objects that are in the official tables: does an orbit improved with log rows agree with the official positions within the stated errors?

**Worth continuing if** at least 5 Centaurs outside the official tables have their uncertainty cut by half or more, and the check in step 3 holds. Otherwise report that it does not help. Write the result in `OCCULTATION-TEST.md` on your branch, one page, plain words. Send nothing to anyone.

## Update, 10:30 UTC
The checker asked the Gaia archive: 50 of 56 numbered Centaurs brighter than V 21 are already in `gaiadr4.sso_source`. Missing are 2008 YB3, 2014 AT28, 2016 JK24, 2024 OR, 2013 UL10 and 2016 EB195. So test these six first (are they in the log at all, and how many rows?). If fewer than three have useful rows, stop there and report that the idea does not hold.
