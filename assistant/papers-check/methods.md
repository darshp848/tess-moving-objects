# Methods in the code against the papers they come from

24 December 2026. One Claude Opus session, read only. I opened each paper named in the table and the code line beside it. No astronomer has checked this. Error handling already traced in `main: assistant/uncertainty/trail.md` is not repeated. What our text says about papers is in `CITATIONS.md` (another session).

"S/N" is signal over noise. "px" is one TESS pixel, 21 arcsec. "V" is brightness in visual light, "T" in the TESS band; larger numbers are fainter. "V50" is the brightness at which half of the objects are found.

**Short result.** I found no wrong formula in the parts of the search, orbit and Gaia code that I read. Two things are misapplied: a cut on a speed grid that is coarser than the papers allow, which throws away weak real objects, and one fixed colour for all objects, cited to a paper about a single object. Three safeguards of the closest paper (Han et al. 2026) are missing or looser here: a ghost test for strong pairs, a minimum S/N with a one-night-out test for ZTF sums, and a count of two real objects that link by chance.

## Table

| # | Method | Paper and part opened | What the paper requires | What our code does | Verdict | Touches |
|---|---|---|---|---|---|---|
| 1 | TESS's own motion in the track | Rice & Laughlin 2020, 4.1 (2010.13791) | TESS's orbit round the Earth moves an object by up to 19" at 35 au, more than 1 px inside 32 au; it must be in the track for nearer objects | True TESS places from Horizons, hourly, spline: `lead: search/geom.py:16-31` | **Applied correctly** | all |
| 2 | One distance and one speed per track, no speed along the line of sight | Holman 2019, theory section (1910.06383); Payne 2019 (1911.03676) | Over one sector the line-of-sight speed does not show; distance must be stepped, more steps for nearer objects | Curved two-body path, distance steps set by path shape (`lead: search/geom.py:63-75, 115-138`), line-of-sight speed 0 | **Applied correctly.** Own test 7a: 149 of 149 plants with high line-of-sight speed found | all |
| 3 | Step of the speed grid | Holman 2019: about 1 px over the whole span, 0.037 px/day; Han 2026, 2.2 (2611.18452): 0.04 px/day; Nguyen 2024, Sect. 4: 1/128 px per frame, also 1 px over its stack | The object must stay within about 1 px of the best track | 0.14 (fast) and 0.10 px/day (slow): `lead: search/geom.py:9-10`. Over 26 days that is 3.6 and 2.6 px. The best grid track keeps about 75% of the S/N (own test 3), then a fit refines it | **Harmless above S/N 8.5** (95 to 100% of plants found). **Misapplied below**, see problem 1 | second sectors of A1, A3, A5, A13; linking |
| 4 | Star removal by common patterns (PCA) and splines | Rice & Laughlin 2020, 3.1.3 | Patterns come from other pixels, none within 5 px of the target, and only 3 patterns, so that the object is not removed with the stars | Patterns from all pixels of a 128 x 128 block, target included; 32 (fast) or 16 (slow) patterns plus splines: `lead: search/clean.py:14, 27-50`. 50-65% of the light is left in the fast range, 25-62% in the slow one (own test 16); Han keep at least 90% | **Different, but measured.** Depth is right, because plants go in before this step. Listed brightness is 0.5 to 1.5 mag too faint. Astra tested a joint fit: more light, worse S/N. Keep it, except in crowded fields (see "should", 3) | V of every one-sector signal; Ixion missed |
| 5 | TESS pixel response, matched filter | Whidden 2019, 2.1 (1901.02492); Han 2026, 2.2 (Gaussian, 0.8 px) | Sum of (data x shape / noise²) over sum of (shape² / noise²); noise checked on empty tracks | Same sums with the official TESS response (`lead: search/clean.py:94-98`, `prf.py:8-51`), noise from random tracks (`stack.py:77-91`) | **Applied correctly** | all |
| 6 | S/N against local noise | Han 2026, 2.3 | S/N is always scaled to the local scatter (typical factor 0.84) | Only if the local scatter is over 15% too high: `lead: search/report.py:35`, `z / max(1., f / 1.15)` | **Harmless inside the survey** (false alarms are counted with the same z). Our 7.5 can be 6.5 on Han's scale, so the two numbers must not be compared directly | any sentence that sets our S/N beside Han's |
| 7 | False alarms from a reversed search | Han 2026, 2.3 and App. B; Whidden 2019, 5 (shuffled times) | Same search on time-reversed paths; no S/N limit makes a one-sector signal reliable | Mirrored paths (`lead: search/stack.py:42`); place shuffles in the linker (`linker: PROTOCOL-P.md`); fast counts over 14 px/day marked as unfair | **Applied correctly.** Its known weakness is stated in FINDINGS | C list, links |
| 8 | Completeness from planted objects | Han 2026, 3.2; Whidden 2019, 4.1; Rice & Laughlin 2020 | Logistic curve; say what counts as found; plant before processing. Han use known objects and catalogue brightness instead | Plants before star removal, after sky subtraction (`lead: search/inject.py:33-36`, `load.py:92`), logistic with free ceiling, 50% of all (`evaluate.py`, function `v50`) | **Method correct; the V scale is misapplied**, see problem 2 | FINDINGS "V 22.0" and "V 21.6" |
| 9 | One colour, V - T = 0.65 | Han et al. 2610.40106, "Color": 0.65 for the one object 2026 ED138, Sun 0.58; Payne 2019: V - Ic about 1.2 for Kuiper belt objects; Han 2026, 2.7: offset fitted to recovered known objects, scatter 0.24 | A colour that fits the kind of object, or a fit to known ones | `lead: search/inject.py:10`: `VT = 0.65   # V - Tmag used in the literature for these objects (Han 2026, Walton)`; used in `vet.py:38` | **Misapplied** in the slow range, fits the fast one; see problem 2 | V of all TESS signals; V50 |
| 10 | ZTF difference images: shape, zero point, flags, reference | Masci 2019, 3.5.2, 3.6, 3.7, 4 (1902.01872) | Shape file of the difference image; zero point plus colour term; reference is a clipped mean of 15 to 40 images | Own shape file, header zero point, noise from image scatter, bad-image cut: `lead: tools/b/ztf_stack.py:20-45`, `search/followup.py:113`. No colour term | **Harmless.** A slow object leaves at most 1/15 to 1/40 of its light in the reference, 0.07 mag or less. The records say that the colour term is missing | ZTF magnitudes of A2, A3, A4, A11, A13 |
| 11 | When a ZTF sum counts | Han 2026, App. D | Beat all 192 displaced searches **and** reach S/N 8; they also remove each night in turn | Beat all 168 displaced searches (`lead: search/followup.py:29`, p < 0.01); at most 4 images per night and filter, 15% of the weight per image. No S/N floor, no one-night-out | **Looser**, see problem 4 | A8, A4 (ZTF part), A10, A22 |
| 12 | Orbit fit on summed images | Han 2026, 2.6 | ln L = half the sum of max(S/N, 0)²; light time; planets; one shared shift per survey (ZTF 0.1") | Same formula, light time, planets: `lead: search/orbit.py:138, 188`, `followup.py:281`. No shared shift for ZTF | **Formula correct, shared shift left out.** The effect is in trail.md (ZTF places 0.2 to 0.5" west for A3 and A11) | errors of A3, A7, A11 |
| 13 | Orbit description at 7 to 15 au | Bernstein & Khushalani 2000, 2.1 to 2.5, 3.2, App. B (astro-ph/9912234) | Its short formulas are for far objects (over about 30 au, 10 au at the limit); one season does not fix a and e; elements about the barycentre | Only its six parameters are borrowed; motion is exact, with giant planets and light time: `lead: tools/c/link.py:84-92, 184-190` | **Applied correctly.** The distance limit does not apply, because the approximation is not used. The prior on line-of-sight speed is 1.7 times wider than the paper's, the careful side | A6, A8, A10, A12, links |
| 14 | Linking two sectors | Han 2026, 2.4 and App. B | chi2 < 4 for 2, prograde, e < 0.9, closest point over 15 au, tilt 60 deg or less; chance rate from control pairs **and** from pairs of different known objects | Fit probability over 0.001, e < 1, 5 to 150 au, any tilt: `lead: tools/c/link.py:286`; chance from reversed and shuffled lists: `linker: LINKS.md` | **Wider on purpose** (Centaurs, backward orbits); the shuffles show the price. The second chance rate is missing, see problem 5 | A9, A14 to A20, A23 to A25 |
| 15 | DECam places of A1 | Bernstein 2017, Sect. 3 to 5, Table 3 (1703.01679) | Colour shift by air; air turbulence 10 to 30 mas in 30 s; tree rings up to 0.05"; stretched pixels within about 180 px of the chip edges, 0.03" | Colour term, cubic map to Gaia, 0.01" for the rest: `lead: results/followup/code/peak3_final/measA.py:45-61`, `final.py:6-7` | **Correct, two small effects left out**, see problem 6 | orbit error of A1 |
| 16 | Gaia on-board log | Gaia DR4 documentation: page of the table `onboard_detection_af_xp`, page on the search for unmatched objects | Decode time and view from `transit_id`; drop virtual objects; places already corrected for aberration, good to about 0.18"; G = 21 - g/64 | Same decoding, virtual objects dropped, light time in the orbit, 0.07" per axis: `gaia: gaia/reduce.py:61`, `geom.py:12-15, 109`, `judge.py:7` | **Applied correctly.** Stricter than the official search (5 visits here, 2 or 3 passages there) | "534 of 534 known" |

## Misunderstood or misapplied, worst first

### 1. Coarse speed grid plus a cut at 6.0 loses weak real objects (row 3)
**What is wrong.** The papers step the speed finely enough to lose little. Our grid is about three times coarser, so a real object with true S/N 7 often shows only 5.3 on the grid. `lead: search/stack.py:118` refines only what is above `FLOOR, CAP = 6.0, 250`.

**Size** (own tests 36, 38 and 37, `methods: METHODS.md:260-262`), planted objects with true S/N 6.5 to 7.5:

| Range, field | Found with floor 6.0 | With a lower floor |
|---|---|---|
| slow, S19 1-2 | 33 of 46 | 42 (floor 5.0) |
| slow, S23 1-2 | 25 of 41 | 36 (floor 5.0) |
| fast, S19 1-2 | 54 of 68 | 59 (floor 5.5) |

**The repair was not adopted.** Commit `b01f9ab` (floor 5.0 for the slow range) is marked "adopt now", but is only on `methods`. `lead`, `linker`, all eight survey branches and five others still have 6.0.

**Touches** the linking list, which starts at 6.5. Second-sector peaks that could confirm or break slow signals such as A3, A11 and A13 can be missing, and "nothing else found" is weaker than it looks in the slow range.

**Fix.** Adopt `b01f9ab`. Rerun the slow range first on second-sector fields of one-sector signals (about 25 s more per field), then the linker with its shuffles. Expect more false peaks over 6.5: 20 to 24 on reversed tracks instead of 17 to 21.

### 2. One colour for all objects, and a depth that is not what it says (rows 8 and 9)
**What is wrong.** The code comment gives 0.65 as the literature value "for these objects". The Han paper that has 0.65 measured it on one object, 2026 ED138. The survey paper of the same group gives no such value: it fits the offset to the known objects it found. Payne 2019 uses about 1.2 for Kuiper belt objects. `methods: METHODS.md:249` and `lead: results/followup/RECIPE.md:45` already say that 0.65 does not fit red objects. The public page does not say which colour its depth assumes.

**Size, worked out here** from the saved field files of all survey branches: 124 fields per range, known objects beyond 4.5 au that stay on the chip 20 days or more, found = S/N 7.5 after cuts, V from the catalogue, logistic with free ceiling, errors from resampling.

| Range | V50 from known objects | V50 from plants with V - T = 0.65 |
|---|---|---|
| slow, 536 objects, nearly all at 2.8 to 6 px/day | **22.09 +- 0.05** | 21.8 above 2.7 px/day, 21.4 below; the page gives 21.6 for all |
| fast, 164 objects, 6 to 18 px/day | **22.14 +- 0.04** | 22.0 to 22.1 |

This answers the open question in `main: assistant/uncertainty/terms-to-think-about.md:77` ("What is it against real known objects?") and is the fairer number for claim 8 in `main: CLAIMS.md` (as deep as MIT). The planted field S22 1-4 is an average field (S/N 24.3 for a V 20.5 plant, median of 136 slow fields 24.6; fast 30.9 against 32.8), so the choice of field does not explain the slow gap. A V - T of about 0.95 does. For the fast range 0.65 fits. Catalogue V is itself uncertain by something like 0.1 to 0.2 mag (my estimate, not measured). So:
- For real trans-Neptunian objects at 2.8 to 6 px/day the page's slow limit is 0.3 to 0.5 mag **too shallow**: an error on the careful side. Below 2.8 px/day only plants speak: V 21.4 with the 0.65, perhaps 21.7 for a redder object.
- Han's 21.57 comes from known objects at S/N 7.95. The like number here is **22.06** (21.9 if our S/N is first cut by the 15% of row 6), not 21.6. The sky and the data differ, so this alone does not show a deeper search.
- Bright known objects are missed too: about 4 of 62 brighter than V 21 in the slow range, 6 of 35 in the fast one. The page does not say this.
- V of a trans-Neptunian TESS signal carries two errors of opposite sign: 0.5 to 1.5 mag too faint from star removal, about 0.3 to 0.6 too bright from the colour (own estimate for A1: V - T about 1.3).

**Fix.** Public page: "half of the known distant objects are found at about V 22.1; about one bright object in ten is missed", plus the planted limits in T (21.4 fast; 21.15 slow above 2.7 px/day, 20.75 below). Code: correct the comment, set VT per range from known objects, print T beside V. **Test for a cloud session:** V - T of each recovered known object from its matched-filter light (after the table of test 16); median and scatter per range and per sector length.

### 3. No ghost test for the strongest unlinked pairs (rows 7 and 14)
**What the paper says.** Han 2026, 2.3: electronic copies of Uranus and Neptune, and main-belt asteroids near their turning points, pass every test at high S/N. Three of their linked pairs with S/N over 8 were thrown out because ZTF did not show them. They also reject signals that repeat at the same detector row (61 cases).

**What we do.** The test was done for A9 (`fable-s11: REVIEW-S11-FABLE.md:47-53`, passes) and in part for A20 (its motion does not copy a planet, `survey-m: STATUS-M.md:153`). For A18 (S/N 18 and 20) the record says "no ghost test". I found no such step in the survey code or in `linker: PROTOCOL-P.md`. For A18 and A20 the strength of both peaks is the main argument (`lead: results/OBJECTS.md`, table of links), which is the argument the paper warns about. A18 and A20 are not on the public findings page, but they are in OBJECTS.md, which is public too.

**Fix.** Run the A9 checks (steps G1 to G4 on `fable-s11`) on both sectors of A18, A20, A14, A15 and A8 before any of them moves up. Then the ground. A18 and A20 lie near Dec -40, out of reach of ZTF. A20 at V 20.1 to 20.5 should show in single images of a southern survey such as SkyMapper (coverage on the date not checked). A18 (V 21.5) needs DECam.

### 4. ZTF sums pass without a minimum S/N and without a one-night-out test (row 11)
**What is wrong.** Beating 168 nearby places means p of 0.006 at best. Han ask for S/N 8 as well, because empty places in their data reach 5.3 to 8.1, and they remove each night in turn. Their floor belongs to a search over 1,500 orbits and shifts of 6". That is like our first step. Where the place is already known to an arcsec, a lower floor is fair.

**Effect by object:**
- **A8:** 7.7 to 8.5, 6.7 and 8.2. One of three sums is below 8, two are at the edge. In 2020 six blank images that carried nearly all the weight had to be dropped by hand, which is what such a test catches.
- **A4:** 6 to 8 by our own correction. Its case rests on DECam.
- **A10:** 9.3, then 6.5, then 2.6 where 9 was expected.
- **A22:** 4.0, 10.0, 7.9.
- **A11** (9.8 to 17.8), **A13** (10.3 to 18.5), **A21** (9.1 to 18.1), **A3** (26 to 33): all over the floor. I found no one-night-out result for their sums.

**Fix.** For A8, A10, A11, A13, A14, A21, A22: drop each night in turn, report the lowest S/N and the largest share of one night. Call a sum "passed" only if it is over 8, or if the search region was under about 2".

### 5. Two real objects that link by chance are not counted (row 14)
**What is wrong.** Reversed and shuffled lists count pairs with at least one false peak or a false place. I found no count of how often two different **real** bodies fit one orbit. Han measured this apart: 1 in 1,300 for their tight limits, at any S/N. Our limits are wider (e up to 1, any tilt, probability over 0.001), so our rate is probably higher.

**Touches** pairs whose main argument is strength: A18 (e 0.985, at the limit), A20, and A14 and A15 less, since they have ZTF sums or a third sector. For A9 the reviewer's "few in a million" is about chance peaks. A wrong pair of real objects could also land at the edge of a bound orbit.

**Fix.** Pair every recovered known object with every other known object from another sector through `tools/c/link.py` with the present limits. Count acceptances, all and with e over 0.9 or tilt over 60 deg. The lists exist (436 known or reported peaks); no images are needed.

### 6. A1: chip edges and tree rings left out (row 15)
**What is wrong.** Three of the 11 places lie within 180 px of a chip edge (x = 63 and 72 on 14 March 2018, x = 125 on 1 June 2021), where the paper finds stretch of about 0.03". Tree rings (up to 0.05" at the worst places) have no term. A cubic map with 38 to 72 stars cannot follow either.

**Size.** Small. The errors of those three places are 0.06 to 0.10", so 0.03" more makes them 5 to 11% larger. Tree rings matter most for the sharpest place, 20 February 2021 (0.025").

**Fix.** Refit with 0.02" added in quadrature to all places and 0.03" more along x for the three edge places; quote the larger errors. The fit has chi2 12.8 for 16 degrees of freedom, so nothing points to a wrong place.

## What the papers do that we do not and should
1. **Fit the brightness scale on recovered known objects**, scatter included (Han 2026, 2.7). The data are already saved.
2. **Test every strong peak for electronic copies and for repeats at one detector row** (Han 2026, 2.3).
3. **Subtract a star model built from the Gaia catalogue in crowded fields** (Han 2026, 2.1; in 2610.40106, 2, the scatter left is 1.5 to 2.7 times smaller than with a running median alone). Our worst miss is of this kind: Ixion, V 19.4, gives 6.3 where about 40 was expected (`lead: results/checks/ixion.md`). Han find 110 of 113 known objects brighter than V 20.5.
4. **For every summed detection, drop each night in turn, and give each survey one shared position shift in the orbit fit**, 0.1" for ZTF (Han 2026, App. D and 2.6). The shift widens the errors of A3, A7 and A11 without new data.
5. **Count pairs of different real objects that link** (Han 2026, 2.4 and App. B).

## Checked and found in order
- **"One season does not fix the orbit"** (Bernstein & Khushalani) does not hurt A10. That rule is for far bodies. For 5.1 au and 77 days a small sum gives an error of a of 0.02 to 0.06 au from places good to 0.2 to 0.5"; the record says 0.13. For a body at 42 au the same arc gives 0.4 au, and 0.03 in e. The doubt about A10 is whether it is one object, not the formula.
- **Letter, "Papers".** Papers named as used were used for what the letter says: Han for known objects, Bernstein 2017 and Holman 2026 for places and times of A1, the others for comparison or advice.
- **Bernardinelli 2020** (1909.01478, Eq. 16 and Sect. 4). Expected false matches are counted here with shifted places, which does the same job. Their test on images that did not show the object by themselves is matched by our sums of unused seasons. Their limit of twice the square root of the number of images was tuned to the Dark Energy Survey. `main: METHODS-PAPERS.md` lists it without that condition; it should not be used on ZTF sums (A3: 33 in 704 images, where the rule would ask 53).

## Not opened, not compared
- **Nguyen 2024** (AJ 167, 113): read through a page summary and searched in a saved text, not read in full. Its algorithm section was not compared.
- **Rice & Laughlin 2020 and Masci 2019**: the pages on these methods, not every page. **Whidden 2019 and Bernardinelli 2020**: the pages on method.
- **Holman 2026** (2610.38693), **Hu 2022**, **Ferreira 2025**, **Abhijeet**, **Smith & Sartori 2023**, **Alexandersen 2026**: not opened by me. The use of Holman 2026 is taken from our records.
- **ZTF bad-image flag**: Masci 2019, as far as I read it, does not define the number used in the code. Its explanatory supplement was not opened.
- **ZTF colour term**: its size was not read from image headers.
- **Walton** (Zenodo, not a paper), the second source named beside 0.65: not opened. Our notes say it uses V = 20.89 for 1 e/s, which is V - T = 0.45, so by our own notes it does not support 0.65 either.
- **Gaia**: `growlinks.py`, `extend.py` and the synthetic objects not read line by line.
- **DECam measurements of A2, A4, A5 and the code of A13** (`identity2/`): not compared with Bernstein 2017.
- Nothing was run on images. The numbers in problem 2 and for A10 are small sums on saved results. Scripts: `papers_check/work/` (`known.py`, `extra.py`, `rates.py`).
