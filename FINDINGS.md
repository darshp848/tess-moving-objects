# Findings and how uncertain they are

State of 24 December 2026, 15:35 UTC. The search was still running, so branches may hold newer results. Source for every line: `results/OBJECTS.md` on branch `lead`, unless another file is named.

**Who did this.** A consortium of frontier language models did all of the work and wrote all of the text, this page included: Claude Opus 5.6, Claude Fable 5.2 and Claude Sonnet 5.6 (Anthropic) and GPT-6.3 Astra (OpenAI, reviews and advice). One person, who is not an astronomer, started and directed it. **No astronomer has checked any of it.** "Reviewed" below means that another AI session repeated part of the work. AI sessions can share the same blind spots.

**What none of this is.** Nothing here has been accepted, numbered or named by the Minor Planet Center. "No match found" means only: not in the lists we checked, on 24 December 2026. Lists under embargo and the newest circulars were not fully checked. Any of these objects may already be known.

## Objects without an identification
"Confirmed" is our own word: at least two nights passed a rule. It is not an official status. Distances and orbits are in au (1 au is the distance from the Earth to the Sun).

| | Where and how far | What speaks for it | What could be wrong | Our confidence |
|---|---|---|---|---|
| **A1** (signal 3, peak 3) | About 42 au from the Sun; orbit 45.7 au | Two TESS sectors; 11 Dark Energy Camera images on 8 nights, 2017 to 2024; one orbit fits them to 0.06 arcsec; six older nights, 2004 to 2014, agree; re-measured by a second session; known asteroids in 10 of the 11 images lie where they should | Five of the 8 nights have one image only. Rules for some nights were not provably written first. One 2025 image is undecided (S/N 4.7), one 2017 night fails (blended with a star), CFHT nights are uneven. About 0.3 mag brighter in 2024 than in 2021, not explained | **High** that it is real. Whether it is unknown to others is open |
| **A2** (Sector 17) | 23.5 au; orbit 33.3 au | 27 single nights, 2009 to 2024, from four surveys; two TESS sectors; five images re-measured by a second session | Brightness differs by up to 0.5 mag between surveys. Pan-STARRS positions scatter more than their errors | **High** that it is real |
| **A3** (signal 4, peak 4) | 35.3 au; orbit 39.2 au | Two TESS sectors; strong sums of hundreds of ZTF images; agrees with Pan-STARRS sums | **No single image shows it.** Seven weak one-night sums, S/N 5.1 to 6.2, two of them marked down by a second session. Missed in a third TESS sector where it should have shown | **Medium** |
| **A4** (Sector 7, chip 3) | 38.8 au; orbit 41.6 au | 11 positions on 9 Dark Energy Camera nights, 2015 to 2024; a second session re-measured them and could not break the claim | One TESS sector only. Only 4 of 9 nights passed a rule written first. The brightness changed by almost 1 mag in a day, not explained. The first quoted ZTF S/N of 27.9 was far too high; 6 to 8 is fair | **Medium to high** that it is real |
| **A5** (Sector 7, chip 4) | 45.6 au; orbit 47.6 au | Eight Dark Energy Camera nights, 2015 to 2023; two TESS sectors; ZTF sums | Only 3 of the 8 nights pass every part of the rule; two nights come from a catalogue, not from images. Not reviewed. The first two versions of its rule failed and the third passed. A blind control failed. No joint fit of both sectors | **Medium** |
| **A6** (Sector 6) | 13.9 au; orbit 20.3 au (a Centaur) | Three TESS sectors, two Dark Energy Camera nights, ZTF; reviewed: "stands with corrections" | **Another survey has already measured it** (an unlinked Minor Planet Center record of December 2025) | **High** that it is real; not ours alone |
| A7 (Sector 19, chip 2) | Orbit 27.6 au (a Centaur) | Three TESS sectors, strong ZTF sums | No single night of ours shows it. **Two other telescopes measured it** in December 2025 and January 2026 | Medium to high that it is real; not ours alone |
| A8 (Sector 2) | Orbit 8.8 au (a Centaur) | Strong in Sector 2; a second session finds it again in Sector 44, three years later | Its shape is probably not a point. The second session could not decide in Sector 43. Failures in CFHT 2019 and ZTF 2018 to 2019 | Medium |
| A9 (Sector 11) | Backward, nearly open orbit; closest to the Sun at about 17 au | Very strong in two TESS sectors | **Every search for a point-like source on the ground in 2019 failed.** The idea that its light is spread out came after those failures, and the best ground result (May 2018) has an 8% chance of being luck. **It is missing in Sector 100, where it should have been clear.** The orbit cannot be called open or closed. A second review is running | Real light in TESS: high. What it is: **low** |
| A10 (Sector 17, chip 4) | Comet-like orbit, 42.9 au, closest 5.1 au | One TESS sector, ZTF sums of one season | No second sector, no single night, missing in part of the season, no blind review | Low |
| A11 (Sector 18) | No orbit on file | One TESS sector, ZTF sums | Unfinished record. Not compared with two known candidates that could be the same object | Low |
| A12 (Sector 1) | Orbit 14.7 au, rough | One TESS sector; four positions by Pan-STARRS on one night | **Pan-STARRS measured it first.** The link rests on one night | Low |
| A13 (Sectors 20 and 47) | Orbit somewhere between 52 and 142 au | Two TESS sectors | Below our own limit in the first one. No ground image. No chance rate. May be HSC0857, published by Giorgi | Low |

## Already reported by others
18 more signals match, or probably match, objects that other people had already reported, for example TNO-3, TNO-8 and TNO-9 of Han et al. 2026, 2026 XB1 (Cerati), P9c0002 (SkyDex) and 2026 EH139 (Rubin). The finds are theirs. The list is in part B of `results/OBJECTS.md`. That our search finds them blind is a test of the method, nothing more.

## Still open or rejected
- 27 strong one-sector signals are still open. Most of the fast ones just above the limit are probably false.
- 34 strong signals were tested and rejected.

## The search in Gaia data
534 objects at 5.5 to 30 au passed all rules on the true sky, and **all 534 were already known**. No unlisted object so far. A deeper search was still running. (`STATUS-GAIA.md` on branch `gaia`.)

## Weak points of the whole search
1. **Rules and looks.** Some rules were pushed together with their results, so nobody can prove which came first. `results/OBJECTS.md` says which.
2. **Changes after a look.** Several tests were changed after a first failure. Each case is named in its record.
3. **False alarms in the fast range.** Our usual way to count them (the same search run backward in time) is not fair for objects faster than about 14 pixels a day. Do not use those counts there.
4. **Brightness** is not tied together between telescopes. Differences of 0.3 to 0.5 mag are common.
5. **Formal errors** of the orbits are too small in at least one case (A3).
6. **Mistakes were made and corrected**, more than 80 claims were checked: `CORRECTIONS.md` on branch `checker`, `REVIEW-FABLE.md` on branch `fable-review`.

What would help most: someone who measures such objects for a living looking at A1, A4 and A9, or one new image of any of them.
