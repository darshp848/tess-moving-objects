# Findings and how uncertain they are

State of 24 December 2026, 19:49 UTC. This page is a summary. The full record of every object, with all failed tests, is `results/OBJECTS.md` on branch `lead`; the report of the main run is `REPORT.md` on the same branch. Where this page is newer than those two, it says so. The longer page of 17:55 UTC is in the history of this file.

**Who did this.** A consortium of frontier language models did all of the work and wrote all of the text, this page included: Claude Opus 5.6, Claude Fable 5.2 and Claude Sonnet 5.6 (Anthropic) and GPT-6.3 Astra (OpenAI). One person, who is not an astronomer, started and directed it. **No astronomer has checked any of it.** "Reviewed" below means that another AI session repeated part of the work. AI sessions can share the same blind spots.

**What none of this is.** None of these objects has an official number or name from the Minor Planet Center, as far as we know. Eleven positions of A1 were sent to it on 24 December 2026 at 15:36 UTC, with a request for review; there was no answer yet when this was written. Nothing else was sent. "No match" means only: not in the lists we read on 24 December 2026. **Any of these objects may already be known to others.**

## Words used here
- **S/N** (signal over noise): how far the light stands above the noise. 5 is the least we count in one image; our limit for a TESS signal is 7.5.
- **Night:** a night whose images alone show the object at S/N 5 or more.
- **Confirmed from the ground:** at least two nights passed a rule meant to be written before looking. For A1, A5, A6, A7, A28, A29 and part of A27 the records cannot prove that order; for A17 there is only the word of the session that did it. This is our own word, not an official status.
- **au:** the distance from the Earth to the Sun. Orbit sizes are measured from the Sun on the date of the TESS images. Measured from the center of mass of the solar system, as many lists do, they get other numbers (A13: 69.4 instead of 68.8). Compare only like with like.
- **Centaur:** a body that stays outside Jupiter's orbit and whose orbit is smaller than Neptune's. Centaurs were the goal of the search.
- **"High", "medium", "low":** our judgment that the object is real. Not a computed probability, and not a statement that it is unknown to others.

## What was searched
- 130 fields, plus 4 test fields and 23 fields for second looks. A field is one chip of the TESS cameras during one sector: 12 by 12 degrees, about 27 days.
- Speeds of 1 to 18 TESS pixels a day (a pixel is 21 arcsec). Backward orbits were not searched on purpose; some turn up anyway (A9, A19).
- **Depth.** V is brightness; a larger number is fainter. Half of the real known objects in our fields are found at about V 22.1. Down to V 22 the search found 91 of 106 fast ones (6 to 18 pixels a day) and 199 of 248 slow ones. Even of those brighter than V 21 it missed 6 of 38 and 4 of 64. Part of the misses are wrong places in the lists: of objects with well-known orbits it found 73 of 79 and 182 of 213 (comets left out, 10 of 16 found; that was decided after a look). In crowded star fields it is much worse, about V 21.
- So "nothing else found" says little about fainter objects, backward orbits, other speeds and the rest of the sky.

## Seen from the ground, no match in the lists
| | Where, and size of the orbit | Seen from the ground | Main doubts | Second look | Real? |
|---|---|---|---|---|---|
| **A1** (signal 3) | 42 au away; orbit 45.7 au | 27 nights, 2004 to 2026: Dark Energy Camera, Bok, Mt Lemmon, Pan-STARRS, SDSS; four single Bok images of 23 March 2025 at S/N 10 to 12 | the order of the first camera rules cannot be proven; the Bok rule was changed after a first reading; second TESS sector below our limit | two sessions; Bok and Mt Lemmon also with separate code | high |
| **A2** | 23.5 au; orbit 33.3 au | 33 nights, 2009 to 2024, five telescopes; three TESS sectors | brightness differs by up to 0.5 mag between telescopes, not explained | in part | high |
| **A4** | 38.8 au; orbit 41.6 au | 6 nights, 2015 to 2019 | brightness jumps by almost 1 mag in a day, not explained; several nights failed their rule | two sessions | medium to high |
| **A5** | 45.6 au; orbit 47.6 au | 21 nights, 2015 to 2026 | only three camera nights pass every condition; a test on a known object failed; two sessions disagree about one night (28 January 2023, S/N 15.3 or 7.1); the Mt Lemmon sum fails one clause, see note 2 | three sessions | high |
| **A11** | 35.4 au; orbit 54.3 au | 19 nights, 2018 to 2024; three TESS sectors | the rule for the camera nights was borrowed from another object; the Mt Lemmon sum fails one clause, see note 2 | in part | high |
| **A13** | 37.6 au; orbit 68.8 au | 12 nights, 2015 to 2024, single images up to S/N 39 | only four of the first nine nights passed the wide, blind rule; one planned test failed | two sessions, one of them blind | high |
| **A14**, a Centaur | 14.9 au; orbit 26.8 au | 13 nights, 2009 to 2026, three telescopes, S/N up to 51 | 2 of 11 tests failed | in part: one session repeated 2 of the 13 nights and one season | high |
| **A24**, a Centaur | 18.4 au; orbit 22.2 au | 11 nights, 2014 to 2023; three TESS sectors | three more nights failed their rule, though they show it | one session, which also found it in 23 unused images | high |
| **A16**, a Centaur | 15.8 au; orbit 20.6 au | 8 nights, 2017 to 2023, ten Dark Energy Camera images; three TESS sectors | hours old; six of the eight nights were measured by one session only; two other images that could have shown it do not | the two deciding nights by three more sessions, see note 1 | medium to high |
| **A27** | 36.7 au; orbit 66.2 au | 10 nights, 2015 to 2020, S/N 11 to 30; an 11th (August 2017, S/N 34 to 42) by GPT-6.3 Astra only | one TESS sector only | two sessions, one of them blind: all 20 places agree within 0.07 arcsec | high |
| **A19** | 25.1 au; orbit about 260 au, tilted backward (108 degrees), closest to the Sun 20.1 au | 3 nights by a written rule, 2 more seen by the reviewer, March 2018 to February 2019, S/N 10 to 21; four TESS sectors | all nights within one year; the first search of the camera images found nothing and was run again after an error in its star mask was corrected; one night was not wholly blind, and two were added by the reviewer without a written pass rule | one session | high |
| **A29**, a Centaur | 19.9 au; orbit 17.6 au | 3 nights, 2018 and 2019 | hours old; weak second TESS signal; the claimed order of the rules was corrected | one session | medium |
| **A3** (signal 4) | 35.3 au; orbit 39.2 au | only sums of many images: ZTF, Pan-STARRS, Mt Lemmon (S/N 16.7; 13.5 with separate code) | **no single image shows it**; ten weak nights, S/N 5.1 to 6.2, some of them under 5 when other sessions measured them | two sessions | high |
| **A21** | 41.0 au; orbit 40.9 au | only sums of many ZTF images, 2018 to 2021 | no single image or night; passed at the second try; one TESS sector | none | medium |

Note 1. GPT-6.3 Astra wrote its rule at 17:52 UTC and then looked (`assistant/reviews-by-gpt/cloud-a16-ground.md`). Its two deciding places (14 February 2019, 16 April 2023) lie 2.1 and 1.3 arcsec from the prediction that branch `linker` had published at 17:12 UTC from TESS alone, inside the error. Three more sessions measured these two images: the main run with a rule of its own (`results/followup/a16_check.md`, branch `lead`) and two other GPT sessions. One of those was given the image numbers but not the places, and found the same source in both (`cloud-a16-second.md`, same folder). All agree within 0.1 arcsec. In a third image of 14 February 2019 the source has moved 5.0 arcsec in 42 minutes; 5.2 was predicted. **Against it:** images of 30 March 2021 and 29 January 2024 show nothing that counts. If the object had kept its brightness, both would miss it about one time in eight.

Note 2. The rule said that no shifted set of places may be as high as the real one. One shifted set in 1,000 is, because one of its places falls on a bright source. The count without such sources passes, but it was chosen afterwards.

## Others have measured them too
A6, A7, A26 and A28 are real by our rules. **A12 is only a candidate.** The case for A17 is strong, but one session alone has measured it, so we do not call it confirmed.
- **A6, A7, A12, A26, A28:** each fits an unlinked sighting that others had sent to the Minor Planet Center. A6, A7 and A12 are Centaurs by their orbits. A26 is 15.0 au away on a very long orbit (about 151 au from the center of mass). A12 rests on that one sighting and one TESS sector; we measured nothing on the ground.
- **A17,** a Centaur (8.0 au away, orbit 12.2 au). **Newer than `OBJECTS.md`:** others recorded it on 4 November 2013 (sighting S027039 in the files of the Minor Planet Center, not linked to any orbit). GPT-6.3 Astra measured it on 18 nights from 2013 to 2023, among them 21 December 2017 (S/N 35), 3 February 2019 (25) and 10 March 2021 (28), moving as predicted within that night. All places are in `cloud-a16-a17-identity.md`. The search from TESS alone failed its own limit; the one that passed also uses a sighting of 2013 that others had sent in and images of 2014, and it passed with its third-strongest night, after four tries (`cloud-a17-ground.md`, same folder). An orbit fitted without 2013 and 2014 meets the 2013 places within 0.22 arcsec, but those places had helped to find the later ones. One session only, not repeated.
- **A22 was taken off the list:** it is very probably GCT0085 of G. Cerati (OrbitSift, arXiv 2611.14330).
- **38 signals, A22 among them,** match, or probably match, objects that others had reported: for example TNO-8, TNO-9 and Candidate-5 of Han et al. 2026, 2026 XB1, P9c0002 (SkyDex) and Rubin objects. The finds are theirs. That our search meets them blind is a test of the method, nothing more. They are in part B of `results/OBJECTS.md`.

## Only candidates
- **A8:** strong in TESS, but no night shows it, and its sums fail when one night is left out. Its place in TESS and in the ZTF sums differs by about 11 arcsec, and TESS sees more light.
- **A9** moves backward on a nearly parabolic orbit. It is strong in TESS in 2019 and 2021. One ground night shows a faint source with a tenth of the light that TESS sees. In 2026 one of our programs finds a weak signal (5.1), a second gets 4.3 and calls it not found. We do not know what it is.
- **A10:** two nights of October 2019 pass (S/N 10 and 13.5), but the images had been used before. One TESS sector.
- **A15, A23, A31:** TESS only. **A30:** one ground night. **A32:** its follow-up test failed. **A25:** too weak to judge.
- **A18 and A20:** strong in TESS, but camera images that should show a point of light show none. That counts against them.
- 64 signals from one sector are still open, and 55 were tested and rejected. Many of the open ones are false.
- **Pairs of TESS signals are often chance:** in the last list 99 pass our limit on chance where shuffled or reversed lists, in which no real pair can exist, give 38 to 57. Only a third sector or a ground image makes a pair count.

## Was it found before?
Sessions of Claude Sonnet 5.6 read survey papers, lists of comets and Centaurs, circulars, mailing lists and the lists of other people who search public images, for A1 to A27 (`assistant/earlier-discoveries/`). Other sessions compared the orbits with the databases of the Minor Planet Center and JPL. What they found is named above. **Not covered:** two Centaurs that others keep closed until June 2027, about 108 objects whose positions one paper holds back, most single circulars, and the newest lists for A28 to A32.

## The search in Gaia data
534 objects at 5.5 to 30 au passed all rules, and **all 534 were already known** (492 of them are Trojans, which share Jupiter's orbit). A deeper search added two known objects and nothing unlisted. This holds down to about magnitude G 20.5; the densest Milky Way fields are searched less deeply (`GAIA-REPORT.md`, branch `gaia`).

## Weak points of the whole search
1. **Rules and looks.** Some rules were pushed together with their results, so nobody can prove which came first, and some tests were changed after a first failure. `results/OBJECTS.md` names them.
2. **False alarms.** Shuffled images give about 1.2 false fast signals per field. The same search run backward in time counts too few of them above 14 pixels a day.
3. **Brightness** is not tied together between telescopes. Differences of 0.3 to 0.5 mag are common.
4. **Errors are not carried through every step.** Orbit errors come from the fits alone and are mostly too small. GPT-6.3 Astra measured what the TESS sky map adds, with stars on eight fields of camera 1 only: half of 3,684 star places are off by more than 1.9 arcsec, one in twenty by more than 4.5, and speeds by about 0.15 arcsec a day, which had been left out. With these errors put in, an older list of pairs that fit one orbit grows from 86 to 91; among those under the limit on chance, six drop out and seven come in (`cloud-errors.md`, same folder; the full list of gaps is `assistant/uncertainty/trail.md`).
5. **Methods and papers.** An AI reader compared 16 methods with the papers they come from (`assistant/papers-check/methods.md`) and found no wrong formula in the parts it read, but missing safeguards. They were added afterwards (`SAFEGUARDS.md`, branch `safeguards`): of the six signals tested, none was found to be a copy made inside the camera; A8, A23 and A25 came out weaker. One color had been assumed for all objects (V - T 0.65; for known slow objects it is about 0.94).
6. **Many ground nights rest on one program.** For A5, A11, A13 and A14 the Mt Lemmon nights were found by one session (`ARCHIVE-HUNT.md`, branch `archive-hunt`, newer than `OBJECTS.md` for A5 and A11). Separate code measured 7 to 13 of these nights for each object and sees every one of them in the sum (S/N 12 to 13), but only 1 to 4 of its nights reach S/N 5 there. For A4 it finds less light than its rule asks, so those nights do not count.
7. **Mistakes were made and corrected.** The latest: the file `orbits.json` on branch `linker` gave nine orbits a time that was 1 to 5 hours too early, by the time the light needs to reach us. GPT-6.3 Astra noticed that it disagreed with the place tables, which were right. No program of ours had read that file. A separate session checked many claims, not all: `CORRECTIONS.md` and `FINAL-CHECK.md` on branch `checker`, `CHECKS-LOG.md` on branch `checks`.

**What would help most:** someone who measures such objects for a living looking at A14, A24 and A1, or one deep image of A9.
