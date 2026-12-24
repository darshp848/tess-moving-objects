# Terms to think about, and words to change

Written 24 December 2026 by a Claude Sonnet session asked to review the words only. No astronomer has checked it. No code was run and no number was recomputed. Records are cited as `branch: file (line or section)`. "FINDINGS" is `main: FINDINGS.md`; "details" is the unsent `group_details.txt`; "letter" is `group.txt`.

**Read first: the letter and its details sheet are older than FINDINGS on A13.** Details line for A13 says "a between 52 and 142" and "4 to 14 links this good are expected by chance", and the letter files A13 under "Uncertain ... may be noise or wrong links". FINDINGS says orbit 68.8 au, 12 single-image positions, "Medium to high". Update or label these before anything is sent.

## Part 1. Terms to think about (worst harm first)

### 1. Formal error against real uncertainty (systematic error)
**Meaning.** The "formal" error is what the fitting arithmetic prints if every assumption holds. A kitchen scale that reads 5 g heavy gives the same number every time: very repeatable, still wrong. That shared, repeatable part is systematic error.
**Our question.** Which of our ± values survive systematics? A4, A5, A6, A7 and A11 carry orbit errors such as ±0.001 au. A11's ZTF orbit misses a 2018 camera position by 0.2 to 0.4 arcsec and a 2014 one by 4 arcsec. In an independent review (Astra), simulations with shared errors showed the formal intervals holding the truth far less often than claimed (for the A9 pattern, 30 cases of 120, or 25%, where 68% was claimed).
**Record: partly.** FINDINGS "Weak points" 5 says formal errors are too small "in at least one case (A3)". That understates it: `lead: results/OBJECTS.md` line 166 (A6) and 182 (A7) also say "too small"; `survey-e: results/followup/s0018_867_1974.md` Doubts (A11); `identity-2: identity2/results/A13_places_2027.md` line 3 ("probably too small by a factor of two or more"); `main: assistant/reviews-by-gpt/cloud-orbit-errors.md`. No ± appears anywhere in FINDINGS, although its title is "how uncertain they are".
**Source.** https://arxiv.org/abs/1703.03479 (how observatory error weights had to be revised; faint sources are worse).

### 2. Look-elsewhere effect (trials factor)
**Meaning.** If you flip enough coins, one will come up heads ten times. A signal must be judged against the number of places and tries you gave chance to fool you.
**Our question.** A3's two ZTF one-night passes are "the highest of 32" nights, and 5 Pan-STARRS passes come from 18 usable nights. What would the best 7 of about 50 empty-sky nights look like? One of them (2012-12-31) is matched by 1.5% of empty places.
**Record: partly, well said in the branch, absent from FINDINGS.** `archive-hunt: results/followup/peak4_single_nights.md` says the ZTF S/N "is biased upward", and also gives the fairer test that FINDINGS omits: the 13 failing nights added together give S/N 12.1 where 11.1 is expected. Across the whole search, `linker: LINKS.md` line 168 says 77 links listed against 46 to 53 expected from null lists.
**Source.** https://arxiv.org/abs/1005.1891

### 3. Pre-registration, blind analysis, and changes after a look
**Meaning.** Write down how you will judge before you see the answer, so wishful thinking cannot move the goalposts. Like agreeing the rules of a bet before the race.
**Our question.** A1's "High" rests partly on camera rules that cannot be proven to precede the results. By the letter only 4 of its DECam nights passed. A13's CFHT star tie was changed after a look and moved one place by 0.27 arcsec onto the orbit.
**Record: handled in part.** A13 change is disclosed (FINDINGS A13; `identity-2: identity2/RULES-A13-SINGLE.md`, "A change made after the look"). The A1 "only 4 passed by the letter" is in `lead: results/OBJECTS.md` (A1, "Rule before the look") and missing from FINDINGS, although FINDINGS does give the same kind of count for A4 ("4 of 9").
**Source.** https://arxiv.org/abs/physics/0312102

### 4. Calibrated confidence
**Meaning.** A forecaster who says "90% rain" should be right 9 days in 10. "High" with no number and no track record cannot be checked.
**Our question.** What separates "High" (A1, A2), "Medium to high" (A4, A11, A13) and "Medium" (A3, A5, A8)? Would the same rules have rated a planted fake or a known object the same way?
**Record: not found.** Searched FINDINGS, GLOSSARY and `lead: PROTOCOL.md` for "confidence", "High", "Medium"; PROTOCOL defines linked candidate and pass rules, not these grades.
**Source.** https://en.wikipedia.org/wiki/Calibrated_probability_assessment

### 5. False-alarm probability (and what "0 of 2,000" means)
**Meaning.** The chance that noise alone would pass your test. Zero successes in N tries does not mean zero chance; a rule of thumb puts it below about 3/N with 95% confidence.
**Our question.** A13's "0 of 2,000 shifted searches" means "below about 0.15%", per window. Were the shifted places like the real one (stars, chip edges)? The fast-range reversed-track count is known to be unfair above 14 pixels a day.
**Record: handled for single tests** (shifted and shuffled controls throughout; FINDINGS weak point 3; `checker: CORRECTIONS.md` round 17). **Partly** for the whole search (see term 2).
**Source.** https://en.wikipedia.org/wiki/Rule_of_three_(statistics)

### 6. Short arc: distance and speed cannot be told apart
**Meaning.** A few weeks of watching shows which way something drifts across the sky, but hardly whether it is coming toward you. Many different orbits fit. **Arc** is the time span covered.
**Our question.** A12, A10 and the new pairs N1 to N3 print one orbit (e.g. A12 "14.7 au, rough"; N2 "8.0 au"). What is the range of orbits that fit? For A9, Astra finds 22.6% to 72.4% chance it is bound, depending only on the starting assumption (**prior**).
**Record: handled in part.** `lead: results/OBJECTS.md` and `checker: CORRECTIONS.md` (round 3, point 16; prior in GLOSSARY) say so; FINDINGS states distances of N1 to N4 with no range.
**Source.** https://arxiv.org/abs/astro-ph/0008348

### 7. Linking and mislinking
**Meaning.** Joining dots from different dates into one object. With many dots, some unrelated ones line up by luck, like seeing shapes in stars.
**Our question.** Which of A8, A9 and the N1 to N4 pairs have something beyond two TESS dots? A8 has no passing single night; A9 failed its deciding test.
**Record: handled.** FINDINGS A8, A9, "Still open"; `linker: STATUS-P.md` ("a TESS pair alone can hardly pass"). The Minor Planet Center itself warns about single-tracklet links.
**Source.** https://docs.minorplanetcenter.net/mpc-ops-docs/identifications/

### 8. Correlated errors, covariance and error propagation
**Meaning.** Errors that move together. Two photos taken minutes apart look through the same air, so their mistakes are partly the same and do not average away. **Covariance** records how errors move together; **propagation** carries them from pixels to sky position to orbit to a predicted place.
**Our question.** A1's 11 images include three same-night pairs and are fitted as 11 independent ones. A9, A11 and A13 predicted places: do their ellipses include shared errors? Astra found that modelling shared errors widened A11 by 1.4 times.
**Record: partly.** Star-tie, plate model and colour terms are added per image (`lead: results/followup/peak3_final.md`, Method). No correlation between images: searched "covarian|correlated|shared by|in common" on lead, fable-review, asteroid-control; only correlated *pixel* noise and `main: cloud-orbit-errors.md` turned up. For A1 the likely size (ground turbulence of order 0.01 arcsec) is small beside its errors.
**Source.** https://arxiv.org/abs/2010.13742

### 9. Independence (of reviewers and of data)
**Meaning.** Two people copying one textbook are not two witnesses. A second program on the same pictures checks the measuring, not the sky; a second AI may share the first one's habits.
**Our question.** "A second session re-measured" A1, A2, A3: which of these used different pixels?
**Record: handled in the branches, thin on the page.** `checker: CORRECTIONS.md` rounds 9, 10, 13 say same pixels, same agents. FINDINGS top says sessions can share blind spots; the table's "re-measured by a second session" and "A second session could not break it" do not say "same images". Studies find different language models often make the same mistakes.
**Source.** https://arxiv.org/abs/2506.07962

### 10. Chi-square per degree of freedom well below 1
**Meaning.** A score of how far points miss a curve compared with their stated errors. About 1 per free number is expected. Much below 1 means the errors were probably set too large, or points are not independent; it is not extra proof.
**Our question.** A13: 6.4 for 24 numbers, with errors set as a floor of "0.1 arcsec or more"; its ± on a (68.776 ± 0.014) then means little either way. A1: 12.8 for 22 numbers (16 free), which is unremarkable and fine. A9: 8.68 for 24.
**Record: partly.** Stated in `identity-2: RULES-A13-SINGLE.md`; A9 caveat in Astra's review; a p-value given for A1 in `peak3_final.md`. A13 not discussed. Note the source: its authors say that reduced chi-square must not be used for nonlinear fits, and orbit fits are nonlinear.
**Source.** https://arxiv.org/abs/1012.3754

### 11. Signal-to-noise, threshold, and how the noise was measured
**Meaning.** How far a signal stands above the random flicker. It depends entirely on how the flicker is measured, like judging a whisper in a quiet or a noisy room.
**Our question.** TESS "z", ZTF stack S/N and single-image S/N are measured differently; can a reader compare them? A1's second sector (6.7 against 7.5) and A13's first (7.3) are below the limit. A4's ZTF 27.9 became 6 to 8 once noise was measured properly. A1's deepest CFHT night gives 2.9 where 6.5 was expected.
**Record: handled** for A1 and A4 (FINDINGS; GLOSSARY "S/N"); A13's below-limit TESS peak is not in FINDINGS (`identity-2: identity2/RULES-A13.md` line 3).
**Source.** https://arxiv.org/abs/2611.18452

### 12. Completeness and selection effects
**Meaning.** A net with wide holes tells you nothing about small fish. Completeness is the share of planted or known objects the search catches.
**Our question.** "Half of them are found at V 22.0" comes from planted objects built with the search's own model of the camera, in one field. What is it against real known objects?
**Record: partly.** FINDINGS says "in one field". The shared-model limit is in `lead: PROTOCOL.md` "Completeness" and CORRECTIONS round 5, not on the page. Slow-range caveats: CORRECTIONS round 19.
**Source.** https://arxiv.org/abs/2611.18452 (measures recovery of known objects).

### 13. Which centre and which date an orbit refers to
**Meaning.** Orbit numbers change with the reference point (Sun, or the balance point of the whole solar system, the **barycentre**) and with the date they are quoted for (**epoch**).
**Our question.** A1's a is 45.6869 ± 0.0011 au about the Sun and 45.6479 au about the barycentre: a gap of 35 times the error. Are we comparing like with like against other lists, many of which use either?
**Record: partly.** Both given in `peak3_final.md`; FINDINGS says neither which nor when. The first sentence about A13's distance (37.6 au) and details (37.3 au) differ, probably by date; not stated.
**Source.** https://ssd.jpl.nasa.gov/horizons/manual.html

### 14. Astrometric tie, catalogue proper motion, colour refraction
**Meaning.** Positions are measured against background stars, like pacing from fence posts. The posts themselves move slowly (**proper motion**), and air bends blue and red light differently.
**Our question.** A1 is done with care. Were A2 to A11 and A13 tied the same way? A13's CFHT tie needed a different fit on one chip; A2's Pan-STARRS catalogue positions scatter more than their errors.
**Record: handled for A1** (`peak3_final.md`: Gaia DR3, proper motion, parallax, colour). **Partly elsewhere.**
**Source.** https://arxiv.org/abs/2010.13742

### 15. Time standard and mid-exposure time
**Meaning.** Clock time (UTC), the physicists' even-running time (TDB), and the middle of the shutter opening are not the same thing.
**Our question.** Is every table on mid-exposure UTC? An earlier A1 table used exposure ends.
**Record: handled.** Found and fixed (`lead: peak3_review.md` line 39); tested on known asteroids (`asteroid-control: results/checks/asteroid_control.md`), though never on A1's own chip, as FINDINGS says.
**Source.** https://docs.minorplanetcenter.net/mpc-ops-docs/archival-submissions/how-archival-observations-are-validated/

### 16. Photometry: zero point, colour terms, light curve, phase
**Meaning.** Turning counts into a brightness needs a calibration (**zero point**) and a correction for filter differences (**colour term**). A lumpy spinning body brightens and fades (**light curve**); brightness also changes with viewing angle (**phase**).
**Our question.** A4 changed almost 1 magnitude in a day, about 2.5 times in light. Is that a tumbling shape, or two different sources? A1 is 0.3 mag brighter in 2024 than 2021.
**Record: partly.** FINDINGS says "not explained" and weak point 4. No light-curve test found: searched "light curve|rotation|phase" in `lead: results/OBJECTS.md`.
**Source.** For zero points and color terms only: https://arxiv.org/abs/1203.0297. No source is given here for light curves or phase.

### 17. Precovery, attribution and "not found in the lists"
**Meaning.** **Precovery**: finding it in pictures taken before anyone knew. **Attribution**: matching new sightings to something already recorded, including the Center's file of unlinked sightings (ITF).
**Our question.** Was the ITF checked for A5 to A13 as it was for A1 to A4?
**Record: partly.** OBJECTS.md lists ITF checks for A1 to A4; `main: assistant/earlier-discoveries/` found ITF tracklets for A6, A7. For A13 FINDINGS says the lists were not rechecked with the sharper orbit. A5 to A12 ITF coverage: not confirmed by me.
**Source.** https://docs.minorplanetcenter.net/mpc-ops-docs/identifications/

## Part 2. Words that mislead or that outsiders will not understand (worst first)

1. FINDINGS A1: "one orbit fits them with a typical error of 0.06 arcsec in each direction" (letter: same). A reader takes this as how accurate our positions or orbit are. It is the typical leftover miss. **Use:** "one orbit passes through them, missing by about 0.06 arcsec on average (at most 0.17), which is about what the measuring errors predict."
2. FINDINGS weak point 5: "Formal errors of the orbits are too small in at least one case (A3)." **Use:** "All orbit errors here come from the fit alone. For A3, A6, A7, A11 and A13 our own records say they are too small; treat every ± as a lower limit."
3. Letter and details on A13: "Uncertain: ... (A7 to A10, A12 and A13)"; "a between 52 and 142"; "4 to 14 links this good are expected by chance". Out of date against FINDINGS. **Use:** A13's current status, plus "measured by one AI session, not reviewed", and either delete the chance sentence or say it applied to the TESS pair before the ground images.
4. FINDINGS A13: "one orbit fits them with sums of ZTF images from 2019 to 2021 and two TESS sectors, largest difference 0.11 arcsec." Reads as TESS agreeing to 0.11 arcsec; a TESS pixel is 21 arcsec. **Use:** "one orbit, also consistent with ZTF sums and two TESS sectors (one below our limit), misses the 12 single-image positions by at most 0.11 arcsec."
5. FINDINGS A1: "**High** that it is real." and no note of the letter-of-rule count. **Use:** "High (our judgement, not a computed probability). By the letter of our rules only 4 camera nights passed; the six 2004 to 2014 nights have rules provably written first."
6. README and FINDINGS: "**Confirmed** from the ground" (A11 included, while its own review says two single nights are unproven). The page defines it, but skimmers read "confirmed" as official. **Use:** "passed our ground test".
7. FINDINGS A6: "reviewed: 'stands with corrections'". Sounds like peer review. **Use:** "a second AI session rechecked it and kept it, with corrections".
8. FINDINGS A5: "A second session could not break it". **Use:** "a second AI session, using the same kind of data and its own rule, found no fault that removed it".
9. FINDINGS A3: "strong sums of hundreds of ZTF images; agrees with Pan-STARRS sums". "Agrees" has no number. **Use:** "the five Pan-STARRS one-night sums lie within about 0.15 arcsec of the orbit", and add "the two ZTF one-night sums are the best of 32".
10. FINDINGS A1: "six older nights, 2004 to 2014, agree". **Use:** "six older nights, mostly sums of weak images, show a source where the orbit says, by a rule written first".
11. FINDINGS A11: "one orbit fits 486 ZTF images". Most images cannot show so faint an object singly. **Use:** "one orbit gives a clear signal when 486 ZTF images are added together".
12. Letter: "The models rate it as probably real." Good, but the reader cannot tell what "probably" rests on. **Add:** "No person has inspected the images."
13. details: "42.2 au; a 45.7, e 0.164, i 27.9 ... the true errors may be larger". **Use:** "are very likely larger", and say "a, e, i are about the Sun".
14. details "Gaia ... All 534 were already known." Missing the depth. **Add:** "it saw nearly everything only down to about G 20.5 to 20.75" (FINDINGS and CORRECTIONS round 19).
15. Too many digits (in OBJECTS.md, not FINDINGS): "e 0.16362 +- 0.00002; i 27.87784 +- 0.00001". Outsiders read this as superb accuracy. **Use:** "e 0.164, i 27.88 (formal fit errors are far smaller than real ones)".

## Limits of this review
- Read: FINDINGS, README, letter, details, GLOSSARY, CORRECTIONS, A1 final file, parts of OBJECTS, PROTOCOL, A13 rules, A3 single nights, A11 note, asteroid control, start of the Astra orbit review. Not read: METHODS, FOLLOWUP, most per-object files, other GPT reviews.
- A2, A4 to A10 and A12 records were only sampled.
- No image, orbit or statistic was rechecked. Branches may have moved after about 16:45 UTC.
- Source pages were read through a summarising fetch tool, mostly abstracts.
