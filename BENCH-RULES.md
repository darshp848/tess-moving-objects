# Rules for the comparison of our programs with public ones (branch `bench-1`)

Written 24 December 2026, before any comparison was run. An AI session wrote this; no astronomer has checked it. Later changes are dated lines at the end, with the reason.

**Read before writing:** `FINDINGS.md`, `CHECKS.md`, `METHODS-PAPERS.md`, the programs of branch `lead`, the reports of `speed`, `safeguards`, `mpc-1`, `mpc-2`, `mpc-3`, and `TOOLS-RULES.md` of `tools-1`. None of them has run one of our programs against KBMOD, find_orb, layup, SExtractor or an outside star model on the same data.

## For every comparison
- Same input for both sides. Outside programs run with settings from their own documents; each setting that we had to choose is listed in `bench/<part>/README.md`. Our programs run exactly as on the branch named, with no change.
- The data were not used to build or tune ours. Fields used for tuning (Sector 19 1-1, 1-2, 1-4 and Sector 23 1-2) are not used.
- **"Better"** needs both: the 95% range of the paired difference (bootstrap over objects) leaves out zero, and the difference is at least the margin written below. Otherwise the result is **"no difference shown"**, and we keep ours.
- An outside program that fails to start or needs hardware we lack is "not run", never "worse".
- A fault that we find in our set-up of an outside program is mended and the part is run again. Both runs are reported.
- A reviewer that has not seen our conclusions tries to show that each comparison is unfair to the outside program.

## 1. Orbits
**Ours:** `mpc/code/orbit.py` of `mpc-1` (O1) and `mpc/code/orb.py` of `mpc-3` (O2). **Outside:** find_orb (Bill Gray, GPL-2, separate program), layup (Smithsonian, MIT, uses ASSIST and REBOUND), a third if time allows. **Answer:** JPL Horizons, whose orbits use the full record of each object.
**Data**
- (a) The 11 positions of A1. No true answer exists: programs are compared with each other.
- (b) At least ten numbered or multi-year objects beyond 12 au, taken from the Minor Planet Center's observation list, with at least 12 nights at station W84 (Dark Energy Camera). Chosen by this rule before any fit. Positions are cut to arcs like ours by a random draw with a fixed seed: arc L, 8 nights over about 7 years; arc M, 6 nights over about 2 years; arc S, 5 nights over about 2 years, all in 2 seasons. One or two positions a night. Given error: 0.10 arcsec per axis for all, unless the record states one.
- (c) The same dates with JPL's own places plus random errors of exactly the stated size, 0.05 arcsec. Only this part separates a wrong error calculation from positions whose stated error is wrong. At least 100 draws.
- (d) The nine objects on `mpc-1`, `mpc-2`, `mpc-3`: programs against each other.
**Numbers that decide**
- Distance between the predicted and JPL's place at each left-out night of the record, and on 1 January, 1 April and 1 July 2027.
- **Honest errors:** share of true places inside the stated 68% and 95% error ellipse in (b) and (c). Honest means: the nominal share lies in the 95% binomial range.
- Better: median prediction miss at least 10% smaller, or honest where the other is not.
- **Alarm:** in (a) or (d) an outside program differs from ours by more than 3 combined errors in any element or in a predicted place, and by more than 0.05 arcsec in place. Then `ALERT.md` at once, after one check that the inputs were read the same way.

## 2. Positions in telescope images
**Ours:** the first and the second measuring code of the final position work (`measA`, `measB` on `lead`, or their successors on `mpc-*`; named in the README). **Outside:** SExtractor with PSFEx (star shape) and SCAMP (tie to Gaia), or, where one of them cannot be built, SEP and photutils.
**Data:** single calibrated chips of the Dark Energy Camera from the Legacy Surveys viewer, bands g, r, i, z. Numbered asteroids with predicted V 21 to 23 and JPL position error under 0.05 arcsec, found by computing places, not by looking. At least 40 asteroid images on at least 15 exposures. Trails longer than 0.4 of the seeing are left out, by calculation.
**Numbers:** offset (median), scatter (robust), share within 1 and 2 stated errors, number measured, each for all and for V under and over 22. An asteroid counts for all codes only if all three measured it; the number that each one missed is given. Blends: another source in the deep catalogue within 2 arcsec at that place is left out for all.
**Better:** scatter at least 10% smaller; or the errors honest where the other's are not.

## 3. Search
**Fields** (chosen by rule from our field list, without looking at how our search did there): among the fields of Sectors 1 to 26 not used for tuning, those with most known objects of V 20 to 22.5: ordinary, star density near the middle of the list: **Sector 10 camera 1 chip 4** (264 stars per sq deg to G 15, 21 known). Crowded, more than 1,000: **Sector 13 camera 1 chip 3** (1,358; 15 known).
**Ours:** `search/` on `lead`, with the faster code of branch `speed`, which gives the same lists. **Outside:** KBMOD on the processor alone, because there is no graphics card; and one TESS program for distant objects if it can search blind on given images.
**Set-up**
- Slow range, 1 to 6 pixels a day, 3 hour bins. The same region of each chip for all, at least 1,024 x 1,024 pixels or as much as the run time allows. It is fixed from a timing test, before any result is seen.
- Fakes go into the images before star removal: 60 each at V 20, 21, 22 and 22.5 per field, random orbits, seeds fixed here (101 ordinary, 102 crowded).
- KBMOD gets (i) images cleaned by our star removal, to compare the search alone, and (ii) simple difference images as in its papers, if time allows. KBMOD searches straight lines, so it also gets images corrected for the Earth's motion at a few guessed distances, as its documents describe.
- **Same false alarms:** each program's limit is set where its own search with motion reversed gives the same number of false signals in the same region. Recovery is compared there, and also at each program's usual limit.
**Numbers:** share found at each V, S/N of the same object, reversed signals, run time, memory.
**Better:** at V 22, or over V 21 to 22.5 together, at least 10 percentage points more at the same false-alarm count, with the paired 95% range above zero.

## 4. Star removal
**Ours:** `search/clean.py`. **Outside:** one or two of TESSreduce, TGLC, a star model with TESS_PRF; `tools/scene.py` of `tools-1` if it is there. Same two regions, same fakes.
**Numbers:** noise left (robust, in 3 hour bins, after the same star-shaped filter for all); share of the fakes' light that survives (cleaned with fakes minus cleaned without, divided by what was put in); their quotient as S/N along the true track; and S/N of the known objects. S/N is divided by the measured scatter along random tracks, the same way for all.
**Better:** median S/N of the same objects at least 5% higher, with the paired 95% range above zero, in either field, and not more than 5% lower in the other.

## 5. Linking
Only if time is left.

## Taking over
MIT and BSD code may be copied with notice and credit. GPL programs stay separate programs. Code without a license is run and compared, never copied. `bench/THIRD-PARTY.md` holds name, address, commit, license, use and credit. A program taken over gets a test under one minute.

## What this cannot show
Two chips, a few dozen asteroids and a few dozen orbits are a small sample. "No difference shown" does not mean "equal".

## Later changes
- **24 December, 22:08 UTC, orbits, before any result on the known objects was read as a whole (a trial run of 4 arcs had been seen).**
  1. find_orb chooses by itself which planets to include, and for distant objects it often left some or all out. Its state was then compared with programs that include all of them, which is a fault of our set-up. It now runs with all planets and the Moon (`PERTURBERS=7fe`, the setting its own file describes) and one last full fit (`-j`).
  2. find_orb and layup sometimes find no first orbit on arcs with few nights, or drop most positions. That is counted. They then get a rough starting orbit, wrong by about 1% in distance and in each part of the speed, so that the fits themselves can be compared.
  3. layup gives every position an error of 1 arcsec unless told otherwise. We use its option for supplied errors.
  4. All solutions are carried to the left-out dates by one integrator, so that only the fits differ. This integrator is checked against JPL separately.
  5. Our own second program (O2) runs on every third arc only, because it is slow.
  6. In (b) JPL's orbit rests partly on the same positions, so its places at the left-out nights are not wholly independent. Dates in 2027 count in (b) only where JPL's own 3-sigma error is under 0.6 arcsec.
  7. Fourteen objects met the rule. Not every object allows every arc: 69 arcs in all. Arc L is 4.5 to 6 years long, not 7, because most of these records end in 2018.
- **24 December, 22:47 UTC, orbits, after the reviewer's report.** (8) Three arcs held one exposure twice; they now hold it once and were run again in (b) and (c). (9) Where find_orb left positions out, it now runs first with its own outlier cut switched off, without a start from us. (10) The shares inside the error limits use all nights, with ranges drawn object by object, instead of one random night per arc. (11) find_orb's errors are shown as they come and without its own widening factor. (12) Added after a low value was seen: 500 more noise draws for O1. (13) In (c) O2 ran on every ninth arc and the second layup method not at all, to save time.
- **25 December, 00:06 UTC, search and star removal, after their reviews.** (14) Search: rows for more than 5 reversed signals and for the usual limits are not used; KBMOD without its outlier filter, and with our noise step, were added after its default result was seen; ranges now also redraw the limits. (15) Star removal: a combination, TGLC before our cleaning, was added after its numbers were seen; the measure in our rules does not show a gain on fresh planted objects, a measure chosen later does.
- **25 December, 00:06 UTC, a new test, written before its field was loaded.** Question: does TGLC before our cleaning raise the S/N of slow objects? Field: **Sector 9 camera 1 chip 4** (241 stars per sq deg, the ordinary field with most known objects after Sector 10 1-4; not used for tuning or here before). Region: 512 x 512 px on the block grid with most known objects of V 20 to 22.5, by the catalog only. 64 planted objects, seed 301, 16 each at V 20, 21, 22, 22.5. **Deciding number: the median of the single ratios, (TGLC + ours) over (ours), for objects that ours sees at S/N 4 or more. Passed if it is at least 1.05 and its 95% range is above 1.** The ratio of the medians is given beside it. A pass allows use in second looks at single objects; use in the whole search needs a full run, forward and reversed. If it is not finished by 00:35 UTC it is reported as not finished.
