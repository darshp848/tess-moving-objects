# Report: a blind search of TESS images for slow objects beyond Jupiter

24 December 2026, 19:09 UTC. AI sessions did the work, the reviews and this text. **No astronomer has checked it.** Special terms: `GLOSSARY.md` on branch `checker`.

## Answer
The search works. It finds known distant objects without being told where they are, and objects that match no list we checked.

- **Centaur A14**, a body between Jupiter and Neptune, the kind we set out to find. Thirteen single nights between 2009 and 2026, on three telescopes, show it. A second AI session measured two of them again and could not break it.
- **Centaur A24:** eleven nights between 2014 and 2023. A second session found it again, also in 23 unused images.
- Centaur A29 passed our ground test with three nights. It is weaker.
- Eight objects beyond Neptune also passed and match no list.
- Many other signals are only candidates, and many of those are false.

"No match" means: not in the lists we read on 24 December 2026. Others may know them. "Confirmed" is our own word: at least two nights on the ground passed a rule. The owner sent 11 positions of A1 to the Minor Planet Center; there is no answer yet. Nothing else was sent.

## What was searched
A field is one TESS camera chip (12 by 12 degrees) in one sector (about 27 days). We searched 130 fields, plus 4 test fields and 23 fields for second looks (some in one speed range only), at 6 to 18 pixels per day (fast) and 1 to 6 (slow). A pixel is 21 arcsec. List: `results/checks/fields_done.json`.

Stars and bright known asteroids were removed. Then the images were added up along millions of possible orbits. The strength z of a signal is its light divided by the noise. The limit z 7.5 was set before the survey. No position of a known object was used to find anything.

Backward orbits were not searched on purpose. Some turn up anyway, such as A9 and A19.

## How deep it goes
We planted objects in the hourly images before the stars were removed, and searched blind. V is brightness; larger is fainter. These limits assume a usual color (V - T = 0.65).

| Half of the planted objects are found at | Fast | Slow |
|---|---|---|
| Three test fields outside the Milky Way's centre | V 22.0 to 22.15 | V 21.6 to 21.8 |
| Milky Way (Sector 39 chip 3) | V 21.2 | V 20.6 |
| Middle of all fields, estimated | V 22.1 | V 21.7 |

Real objects were counted too: those beyond 4.5 au, on the chip 20 days or more. Down to V 22 the search found 91 of 106 in the fast range and 199 of 248 in the slow range. Brighter than V 21 it missed 6 of 38 and 4 of 64. Some misses are wrong catalogue places: with well-known orbits another session counts 73 of 79 and 182 of 213 (comets left out, 10 of 16 found; that choice was made after the look). Half of the real objects are found at about V 22.1 in both ranges. In the slow range even bright objects are lost in some fields: at most 73% are found in two of the test fields. Ixion (V 19.4) was missed in the Milky Way.

## Forward and reversed counts
The same search was run along paths reversed in time, where no real object can appear.

| 130 survey fields, z 7.5 or more | Forward | Known objects among them | Reversed |
|---|---|---|---|
| Slow | 423 | 316 | 28 |
| Fast, under 14 pixels per day | 196 | 100 | 33 |
| Fast, 14 and more | 158 | 26 | 18 |

- **Slow:** the reversed count is a fair measure of chance.
- **Fast, 14 pixels per day and more:** it is not, because faint asteroids lift the forward count. Shuffled images give 1.2 +- 0.4 false signals per field over the whole fast range. So most unexplained fast signals near the limit are probably false.
- The slow search was changed after two known objects had failed in it, and once more after the survey began. Finished fields were judged again. Fields were counted with the code version of their run.

## Objects without a match
Numbers a (size of the orbit, in Earth-Sun distances) and q (closest approach to the Sun) are heliocentric. All reviews are by other AI sessions.

| Object | Kind; a, q (au) | Seen from the ground | Main doubt | Reviewed |
|---|---|---|---|---|
| **A14** | Centaur; 26.8, 14.9 | 13 nights, 2009 to 2026 | two tests failed; 8 nights rest on one program | yes |
| A24 | Centaur; 22.2, 14.9 | 11 nights | three more nights failed their rule, but show it | yes |
| A29 | Centaur; 17.6, 11.6 | 3 nights | weak second TESS peak; order of rules | yes |
| A1 | beyond Neptune; 45.7, 38.2 | 27 nights, 2004 to 2026 | order of some rules not provable | yes |
| A2 | same; 33.3, 21.2 | 33 nights | brightness differs by 0.5 mag | in part |
| A4 | same; 41.6, 36.3 | 6 nights | jump of 0.9 mag in a day | yes |
| A5 | same; 47.6, 44.5 | 16 nights | only three camera nights pass every clause | yes |
| A13 | same; 68.8, 32.0 | 12 nights | only four of the first nine pass the blind rule | yes |
| A11 | same; 54.3, 35.0 | 16 nights | 13 nights rest on one program | in part |
| A19 | tilted backward (108 degrees); about 260, 20.1 | 3 nights by a written rule, 2 more seen by the reviewer, 2018 and 2019 | third night not fully blind | yes |
| A27 | beyond Neptune; 66.2, 35.2 | 10 nights | one TESS sector | yes |
| A3, A21 | beyond Neptune | sums of many images only | no single image shows them | A21 no |
| A8, A9, A10, A15, A16, A18, A20, A23, A30, A31, A32 | mixed | at most one night (A10: two, not blind) | **candidates only** | partly |

A6, A7, A12, A26, A28 and perhaps A17 also have records by other observers. A25 is too weak to judge. For A18 and A20, camera images that should show a point of light show none.

**Added after the run by the session in the owner's app, with the A19 row above (checks C15, C16):** one GPT-6.3 Astra session reports ground nights for A16 (ten camera images on eight nights, 2017 to 2023) and for A17 (several nights, 2015 to 2021), found in the last hour. No Claude session has measured those images. See `FINDINGS.md` on `main`, which is newer than this report.

Every record, with its failed tests, is in `results/OBJECTS.md`. **Links between two sectors are often chance:** 99 pass our limit where shuffled or reversed lists give 38 to 57. Only a third sector or a ground image gives them weight.

**A9** moves backward on a nearly parabolic orbit. It is strong in 2019 and 2021, but no ground image shows a point as bright as TESS says. In 2026 one of our codes finds a weak signal (5.1, none of 400 shifted copies as high); a second gets 4.3 and calls it not found. We do not know what it is.

## Found by others first
38 more signals belong to objects that others had reported. Among them are TNO-8, TNO-9 and Candidate-5 of Han et al. 2026, very probably their Candidates 1 and 3 and probably 6, 2026 XB1, GCT0088 (Cerati), P9c0002 (SkyDex) and Rubin objects. The finds are theirs.

Han et al. covered 1 to 6 pixels per day in 572 fields. Nguyen et al. 2024 included our fast speeds on one chip. Powell et al. 2026 ran a neural network on Sectors 1 to 26. We found no published wide search that says how complete it is at 6 to 18 pixels per day.

## What could be wrong
- Some rules were pushed together with their results, so nobody can prove which came first. Some changed after a failure. `OBJECTS.md` names them.
- AI reviewers share our blind spots.
- Brightness differs by 0.3 to 0.5 mag between telescopes.
- Orbit errors come from the fits alone and are too small, so none are given here.
- TESS positions can be off by half a pixel.

## Not checked
- Embargoed lists, the newest circulars, and SkyBoT, which refuses this machine.
- NOIRLab's own server (no answer) and Subaru's archive (needs an account).
- 64 open one-sector signals of z 8 or more; most had only a first look.

## Next steps
1. Somebody with experience should look at the images, A14 first. **Then the owner decides** what else to report.
2. Read the newest lists again on that day.
3. One deep image now would help most for A9 and A8.
4. Handle faint asteroids and crowded fields better before searching more.

To repeat a field: `READY.md`. Rules: `PROTOCOL.md`. Corrections: branch `checker`.
