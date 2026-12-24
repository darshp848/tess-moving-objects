# Rules of session "safeguards" (branch `safeguards`)

Written 17:20 UTC, 24 December 2026, before any image was opened and before any count was made. A later change is a new dated entry at the end. One Claude Opus session with subagents. No astronomer has checked this.
Read first by this session: Han et al. 2026 (arXiv 2611.18452) sections 2.3, 2.4, 2.5, appendices B and D; Bernstein et al. 2017 (arXiv 1703.01679) sections 4.1 and 4.2 are read before part 4.

What was already known when these rules were written: everything in `results/OBJECTS.md` (branch `lead`, 16:55 UTC), so the published S/N values, the orbits of the links, and that A18 has e 0.985 and A19 a tilt of 108 deg.

## Part 1. Two real objects that link by chance (no images)
- Input: forward peaks with z >= 6.5 after cuts that carry the name of a known or reported object, as `tools/p/link_all.py` (branch `linker`) loads them. One peak per object, field and range. The same name in two sectors is the same object. Different spellings of one object are merged by hand before the count; the list of merges is saved.
- Pairs: two peaks from different sectors with different names. Two denominators are given: all such pairs, and those that are "compatible" (some bound orbit of the linker's grid comes within its screen of the second CCD). Han count compatible pairs, as their 56,809 pairs for some 4,000 detections show; so only the second number may be set beside their 1 in 1,300.
- Limits: L1 = `tools/c/link.py` as it is (probability over 0.001, e < 1, 5 to 150 au). L2 = L1 plus the grade T of `PROTOCOL-P.md` version 2 (distance inside the sector, brightness, perihelion over 2 au). L3 = L1 cut to Han's orbit limits (e < 0.9, q > 15 au, prograde, tilt 60 deg or less).
- Counts for each: all, e > 0.9, tilt > 60 deg; and by strength (both peaks z >= 7.5, both z >= 12).
- Known answers: pairs of the same object must be accepted (share given); the screen is checked by fitting 2,000 random screened-out pairs with the full fit; none may link. An accepted pair of "different" objects is looked at for a double name before it counts.
- Then: expected number of chance pairs of real objects among strong unmatched peaks = rate times number of compatible pairs of unmatched peaks of at least that strength (upper limit, since not all are real).
- What a count means for an object: if the expected number is 0.1 or more for pairs as strong and with an orbit as unusual as its own, "strength of both peaks" is not an argument that it is ONE object, and the record must say so.

## Part 2. One night out (ZTF sums of A8, A10, A11, A13, A14, A21, A22, A3)
- The images, cuts and orbit of the published test are taken over from its record. If the values per image were not saved, the images are measured again with the published code. First the published S/N must come back within 10%; if not, that is said and the object is "not reproduced".
- Night = UT date at Palomar (noon to noon local). Each night is removed in turn, all its images in all filters together.
- Two values per removal: (F) at the frozen best orbit of the full sum; (R) maximum again over the same set of orbits or region that the published test searched, where that set is on file. The lowest F decides, because it cannot profit from a new search; R is given beside it.
- Also given: largest share of the total weight in one night, largest share of the summed signal in one night, number of nights and images, the size of the region searched (95% extent in arcsec, number of orbits and shifts), and the highest displaced search.
- Verdict per sum. "Holds": lowest F >= 8. "Holds, place known": lowest F below 8 but >= 5, above all displaced searches, and the 95% region was within 2 arcsec of a place fixed by other data before. "Weak": the full sum meets one of these and the sum with one night less does not. "Below the floor": the full sum itself meets neither. "Not tested": anything else, with the reason.
- An object keeps "confirmed by stacked images" only if at least one sum that was not used to make the orbit is "Holds" or "Holds, place known".
- Known answers, planted: (a) at an empty place of the same images a source spread evenly over all nights at the object's own flux must hold; (b) at another empty place a false source in one night only, strong enough for a full-sum S/N of about 9, must come out as "Weak" or "Below the floor". Both are run for at least two objects.

## Part 3. Copies inside the camera (both sectors of A20 and A18, then A8, A14, A15)
Tests G1 to G4 as in `review-s11/RULES.md` on branch `fable-s11`, with these details.
- Track: the path of the survey JSON (all times, not a straight line where the JSON path is curved). Raw calibrated frames, no time filter that uses the peak, row bands by HTTP range, one frame about every hour is enough for G1.
- G1, mapped tracks: 4 outputs x 4 CCDs of the camera x copied and mirrored = 32 tracks less the peak's own. PASS: no mapped track holds a source brighter than 300 times the peak's own flux for more than 20% of the bins. A track with less than 80% of its bins measured is "not covered" and is named.
- G1b, fainter sources: the brightest MOVING source on each mapped track is given as a ratio, as information, because the true crosstalk is not known to this session.
- G2, output edge: if the track crosses an output edge, flux on both sides, each S/N > 3 and equal within 3 sigma. If it does not cross, "not testable", not "passed".
- G3, bright bodies: planets, and asteroids and comets with V < 13.5 on the camera plus 3 deg. Flag: same row within 10 px and same readout index within 10 px (copied or mirrored) at any time.
- G4, reflection through the optical centre: within 1.0 deg at mid-sector and motion within 3 px/day.
- G5, repeats (Han sec. 2.3, 61 cases): any other peak of z >= 6.5, forward or reversed, in any field of the same sector in our lists, with the row and readout index within 10 px and the velocity within 0.5 px/day (copied or mirrored, at mid-sector). The number of CCDs of the camera that we have searched in that sector is given. If it is one, G5 is "not testable".
- G6, main-belt asteroid near its turning point: (a) every known asteroid or comet to V 22.5 within 3 arcmin of the place at mid-sector, whose motion is within 1 px/day of the peak's; (b) the search statistic at distances of 1 to 4 au from TESS against the best distant one, if the cube is loaded; else the distance and its error from the JSON. PASS (b): the near distance is worse by more than 9 in S/N squared.
- A pair passes only if BOTH sectors pass G1, G3, G4 and G6(a) and no test fails. Tests that could not be done are listed beside the verdict; the word is then "no copy found", not "passed".
- Known answer: the mapping code gets a made-up peak that is an exact copy, then a mirrored copy, of a real bright source on another CCD; G1 and G3 must flag both. It also gets A9 in Sector 11 as a check against the numbers of `fable-s11` if time allows.

## Part 4. A1 with larger errors
- Same places, same code as `results/followup/code/peak3_final/final.py` (branch `lead`). First the published orbit must come back. Then 0.02 arcsec added in quadrature to both axes of all 11 places, and 0.03 arcsec more along the detector x axis for the three places near a chip edge (x = 63 and 72 on 14 March 2018, x = 125 on 1 June 2021). The detector x axis is turned to the sky with the frame's own WCS; it is not assumed to be east.
- Reported: chi-square, each element with old and new error, shift of each element in old errors, residuals. Known answer: 200 simulated sets with the new errors, refitted; the true a, e, i must lie within the quoted 1 sigma in 60 to 76% of them.
- Nothing is sent to anybody.

## Added 17:23 UTC, before the first refit of part 4 and before any count of part 1
- Part 4: the saved places show a FOURTH image near a chip edge: 1 April 2024, x = 1970 of 2048, 78 px from the high-x edge (the task and the reader name three). So two fits: (A) as written, three edge places; (B) four edge places, and the edge shift of the two images of 14 March 2018, which lie on the same chip 9 px apart, counted as one common shift instead of two free ones. B is the fairer one and is the one to quote; A is given for the record.
- Part 1, L1: the linker's quick fit starts from its orbit grid over all distances (no use of the distance inside the sector). L2 uses that distance, as the linker does.

## Added 17:29 UTC, after the first count of part 1 (1 pair of 6,203 compatible ones by L1, 0 by L2 and L3)
The count is too small to split by strength or by orbit. So a second count, not blind to the first: every pair of different known objects is tried again with the second track moved to 40 random places (up to 6 deg in each axis from the centre of its CCD), its sky motion unchanged. Real motions, random places. This also includes pairs of one object with itself at a wrong place, which are left out. The same limits and splits are used. The rate from here, times the number of compatible pairs of unmatched peaks at least as strong as the two of an object, is the expected number of chance pairs of two real objects. It is an upper limit where the unmatched peaks are partly false.
The screen is checked with the 500 rejected compatible pairs closest to passing and 1,500 random ones, by the full fit of link.py.

## Changed 17:49 UTC, after a second look by a Fable subagent (part 1), not blind
The reviewer found that one pooled rate was used for pairs of unmatched peaks whose mix of speed ranges is very different: nearly all chance links are slow with slow, while most unmatched pairs hold a fast peak. The count is repeated with one rate per kind of pair (slow-slow, fast-fast, mixed), 200 random places where a fast peak is in the pair (40 for slow-slow), and unmatched pairs counted from z 6.5 up. The expected number for an object uses the rate of its own kind of pair times the unmatched pairs of that kind as strong as its own. The other kinds are given as one summed upper limit. The line of 0.1 stays, judged by the rule as first written: as strong AND with the same kind of orbit; both numbers are shown.

## Added 18:42 UTC: A10, single nights of 22 and 23 October 2019. Not blind
What was seen before: on the orbit fitted to all images, 23 October gives S/N 13.1 and 22 October 9.4. That is no test, because the orbit was fitted to these nights.
Test: the orbit is fitted again, from the published start values and with the same code, to the ZTF images of all OTHER nights only (22 and 23 October both left out). The start values come from the TESS track; if they used these two nights in any way, that is said. The 3,000 orbits of that fit are then summed over each of the two nights alone.
PASS for a night: highest S/N over these orbits at least 5.0 and above all of 300 sets moved as a block to other places, at least 15 arcsec beyond the edge of the region where the cutout allows. PASS for A10 as "two nights at places predicted from other nights": both nights pass, and one single orbit of the set gives at least 5.0 in both. If the region is wider than 60 arcsec or the fit without these nights falls below S/N 5, the test is "no decision". The magnitude is given.
Even a pass is one session's result on ZTF images of one season; it does not make a second sector.
