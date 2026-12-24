# Report: a blind search of TESS images for slow objects beyond Jupiter

24 December 2026. **Draft of 17:11 UTC; the final version comes before 19:45.** AI sessions did the work and wrote this text. No astronomer has checked it. Special terms: `GLOSSARY.md` on branch `checker`.

## Answer
The search works, and it found real objects. Several match no list that we checked, among them bodies of the kind we set out to find: **Centaurs**, which orbit between Jupiter and Neptune. "No match" means only: not in the lists we read on 24 December 2026. Others may know them.

- **Confirmed from the ground, no match found:** A1, A2, A4, A5, A13 (beyond Neptune) and A14 (a Centaur). A26 is confirmed too, but one night of it belongs to another survey.
- The owner sent 11 positions of A1 to the Minor Planet Center. There is no answer yet. Nothing else was sent to anyone.
- One TESS signal alone never counts as an object here.

"Confirmed" is our own word: at least two nights on the ground passed a rule.

## What was searched
A field is one TESS camera chip (12 by 12 degrees) during one sector (about 27 days). We searched FIELDCOUNT, each at 6 to 18 pixels per day (fast) and 1 to 6 (slow). One pixel is 21 arcsec. The list is `results/checks/fields_done.json`.

For each field the stars were removed, and the images were added up along millions of possible orbits. The strength of a signal is z, its brightness divided by the noise. The limit z 7.5 was fixed before the survey. Known objects were not used in the search.

Backward orbits were not searched on purpose.

## How deep it goes
Planted objects were put into the raw images and searched blind. V is brightness; a larger number is fainter.

| Field | Fast: half found at | Slow: half found at |
|---|---|---|
| Sparse to normal star fields (three fields) | V 22.0 to 22.15 | V 21.6 to 21.8 |
| Milky Way, S39 camera 1 chip 3 | V 21.2 | V 20.6 |
| Middle of all fields (estimate from a depth test in each) | V 22.06 | V 21.7 |

The slowest third of the slow range is about 0.4 mag worse. Very red objects count about 0.5 mag fainter in V.

Real objects tell the same story. RECOVERY

## Forward and reversed counts
The same search was run along paths reversed in time. No real object can appear there.

COUNTS

These numbers must be read with care:
- **Slow range:** the reversed count is a fair measure of chance.
- **Fast range at 14 pixels per day and more:** it is not. Faint asteroids lift the forward count. In shuffled data the search finds about 1.2 false forward signals per field. So most unexplained fast signals just above the limit are probably false. The surplus is not a count of undiscovered objects.
- The slow search was adjusted after two known objects had failed in it, before the survey began.

## Objects
OBJECTTABLE

Every row has its full record, with failed tests, in `results/OBJECTS.md`. **The list of links between two sectors as a whole almost surely holds some false ones.**

**The Sector 11 object (A9).** It moves backward on a nearly parabolic orbit that comes no closer to the Sun than 16.7 au. It is strong in 2019 and 2021. An outside review found that TESS also covered it in 2026 and did not see it at the brightness expected. We then added both 2026 sectors along one orbit, with the rule pushed first: a weak signal is there (z 5.1, none of 400 shifted copies as high), about one magnitude fainter than a solid body would be. A faint source was at the right place on one ground night in 2018. All other nights together did not pass (chance 0.006 where 0.005 was needed). It is a linked candidate. We do not know what it is.

## Found by others first
31 more signals belong to objects that others had reported, among them TNO-8 and TNO-9, and very probably Candidate-1 and Candidate-3, of Han et al. 2026, 2026 XB1 (Cerati), GCT0088, P9c0002 (SkyDex) and Rubin objects such as 2026 EH139. The finds are theirs. That a blind search meets them shows that the method works. For the two candidates of Han et al. we found ground images, which their paper did not have.

Others searched this ground before. Han et al. 2026 covered 1 to 6 pixels per day in 572 fields. Nguyen et al. 2024 included our fast speeds on one chip, and Powell et al. 2026 ran a neural network on Sectors 1 to 26. We found no published wide search that says how complete it is at 6 to 18 pixels per day.

## What could be wrong
- Some rules reached the repository together with their results. For those nights nobody can prove which came first. Some rules were changed after a first failure. `OBJECTS.md` names them.
- Reviewers were other AI sessions. They can share our blind spots.
- Brightness is not tied together between telescopes; differences of 0.3 to 0.5 mag are common.
- Errors of the orbits come from the fits alone and are too small.
- TESS positions can be off by up to half a pixel, because the sky map of the images is not perfect.
- Bright slow objects can be lost near the Milky Way: Ixion (V 19.4) was missed in Sector 39.

## What was not checked
- Embargoed lists, the text of the newest circulars, and SkyBoT, which refuses this machine.
- NOIRLab's archive and several others that need an account.
- Backward orbits in most fields, and speeds under 1 or over 18 pixels per day.
- CCOUNT open one-sector signals of z 8 or more. Most have had only a first look.

## Next steps
1. **The owner decides** whether to report more objects, after somebody with experience has looked at the images. A14, A13 and A2 are the best prepared.
2. Read the newest lists again on that day.
3. One deep image now would settle A9 and A8.
4. A better treatment of faint asteroids in the fast range, and of crowded fields, before more fields are searched.

Code and instructions: `READY.md`. Rules: `PROTOCOL.md`. Corrections: `CORRECTIONS.md` on branch `checker`.
