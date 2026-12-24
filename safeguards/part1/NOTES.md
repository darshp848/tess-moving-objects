# Part 1: two real objects that link by chance

24 December 2026. One Claude Opus session. No image was used. Rules: `safeguards/RULES.md`. Code: `realpairs.py`, `moved.py`, `count.py`, `screencheck.py`; numbers: `real.json`, `part1.json`.

**Input.** 554 forward peaks of z 6.5 or more that carry a known or reported name (386 objects, 48 sectors), read from all branches at 17:27 UTC. No name had to be merged. An object found in both speed ranges of a field counts twice.

**First count, at the true places.** 148,406 pairs of two different objects from two sectors. For 6,203 of them some bound orbit comes near the second chip ("compatible").
| Limit | Accepted | Rate per compatible pair |
|---|---|---|
| L1, `tools/c/link.py` as it is | 1 (2015 BM518 in S9 with 2016 FR59 in S36, probability 0.0015, e 0.71) | 1 in 6,203; 95% range 1 in 1,100 to 1 in 245,000 |
| L2, L1 plus the linker's grade T, the limit in use | 0 | under 1 in 1,700 |
| L3, L1 cut to the orbit limits of Han et al. | 0 | under 1 in 1,700 |
| Han et al. 2026, sec. 2.4 | 10 of 13,038 | 1 in 1,300 |

**Known answer.** Of 174 pairs of the SAME object, L1 links 171, L2 169, L3 146. So the test can link what belongs together.

**Second count, the same motions at random places.** 6,203 compatible pairs; 40 places for each slow-slow pair, 200 where a fast peak is in it. "Slow" and "fast" are the two search ranges, 1 to 6 and 6 to 18 pixels a day. "Ordinary" means e up to 0.9 and tilt up to 60 deg; "extreme" is the rest.
| Kind of pair | Tries | L1: all (extreme) | L2: all (extreme) | Rate at L2 |
|---|---|---|---|---|
| slow with slow | 116,800 | 75 (53) | 40 (26) | 1 in 2,920 |
| fast with fast | 111,600 | 17 (6) | 1 (0) | 1 in 111,600 |
| slow with fast | 545,000 | 2 (2) | 0 (0) | under 1 in 181,925 |

**A correction after a second look.** The first version of this page used one rate for all kinds of pairs. A Fable subagent found that this was wrong: chance links are nearly all slow with slow, while most pairs of unmatched peaks hold a fast one. The first version called A17 and A25 "over the line"; with the right rates they are not. The first numbers are in `count_v1.log`.

**What it says**
- The reader of the papers expected our rate to be higher than Han's, because our orbit limits are wider. The count does not show that. For slow pairs, the kind Han et al. have, moved places give 1 in 1,600 at L1 and 1 in 2,900 at L2; theirs is 1 in 1,300. Our test also asks for a closer match in motion (errors of 0.3 to 0.8 arcsec a day; theirs is 0.05 pixels, about 1 arcsec a day).
- Extreme orbits are common among chance links (53 of 75 slow ones at L1) and rare among true pairs (5 of 171). **A link with an extreme orbit deserves more doubt than one with an ordinary orbit:** A9, A18, A19, A25.

**Per object.** Expected number of chance pairs of two real objects, if every unmatched peak were a real object. Many are not, so this is an upper limit in that respect. "As strong" means both peaks at least as strong as the two of the object. The brackets give the upper end of the 95% range of the counts.

| | z of the two peaks | Kind, orbit | Unmatched pairs of that kind as strong | Expected, L1 | Expected, L2 | L2, same kind of orbit |
|---|---|---|---|---|---|---|
| A9 | 27.0, 23.4 | fast-fast, extreme | 3 | 0.00046 (0.00073) | 2.7e-05 (0.00015) | 0 (8.1e-05) |
| A13 | 7.3, 8.3 | slow-slow, ordinary | 344 | 0.22 (0.28) | 0.12 (0.16) | 0.041 (0.069) |
| A14 | 13.1, 12.0 | fast-fast, ordinary | 15 | 0.0023 (0.0037) | 0.00013 (0.00075) | 0.00013 (0.00075) |
| A15 | 9.7, 8.9 | slow-slow, ordinary | 38 | 0.024 (0.031) | 0.013 (0.018) | 0.0046 (0.0076) |
| A16 | 8.5, 9.5 | fast-fast, ordinary | 187 | 0.028 (0.046) | 0.0017 (0.0093) | 0.0017 (0.0093) |
| A17 | 8.5, 8.1 | fast-fast, ordinary | 455 | 0.069 (0.11) | 0.0041 (0.023) | 0.0041 (0.023) |
| A18 | 18.1, 20.2 | slow-slow, extreme | 1 | 0.00064 (0.0008) | 0.00034 (0.00047) | 0.00022 (0.00033) |
| A19 | 9.9, 11.3 | fast-fast, extreme | 46 | 0.007 (0.011) | 0.00041 (0.0023) | 0 (0.0012) |
| A20 | 33.1, 30.2 | fast-fast, ordinary | 1 | 0.00015 (0.00024) | 9e-06 (5e-05) | 9e-06 (5e-05) |
| A23 | 7.9, 6.7 | slow-slow, ordinary | 1625 | 1 (1.3) | 0.56 (0.76) | 0.19 (0.33) |
| A24 | 9.0, 8.1 | fast-fast, ordinary | 394 | 0.06 (0.096) | 0.0035 (0.02) | 0.0035 (0.02) |
| A25 | 10.1, 7.2 | slow-slow, extreme | 193 | 0.12 (0.16) | 0.066 (0.09) | 0.043 (0.063) |

- **A18 and A20:** two different real objects are not a likely explanation (under 0.001). On this point the strength of both peaks is a fair argument. It says nothing about copies inside the camera (part 3).
- **A9, A14, A15, A16, A17, A19, A24:** under 0.03 at L2. Two real objects are not the main worry. For the weak ones false peaks are (`LINKS.md`, branch `linker`).
- **A25:** 0.07 at L2, 0.12 at L1: just under and just over the line of 0.1. The strength argument is thin.
- **A23:** 0.6 at L2, 0.2 for ordinary orbits only: over the line. The two peaks do not show that there is one object, even if both peaks are real.
- **A13:** 0.12 from its two TESS peaks. Its case rests on ground images, not on these.

**Limits.** Known objects are mostly ordinary trans-Neptunian objects; unknown ones may move differently. Random places keep the motion but not the crowding of real objects, nor the way motion depends on the angle to the Sun. The count at the true places (1 at L1, 0 at L2) agrees with the moved one, but only shows that the true rate is not more than about 3 to 5 times higher. Several chance links come from the same pair of objects, so the ranges are somewhat too narrow. Each object's own pair, and pairs with other objects of list A, are in the pool.

**Files.** The full list of pairs (`moved.json`, 50 MB) is not kept in the repository (it was pushed by mistake at 17:54 UTC and removed at 17:56, so it is still in the history of this branch: a squash merge would leave it out); `moved.py` makes it again in five minutes. `moved_links.json` holds every chance link and the number of pairs. The counts used are in `part1.json`.

**Check of the quick screen.** 2,000 compatible pairs that the screen had thrown out (the 500 closest to passing and 1,500 random ones) went through the full fit: none links. Run in two pieces, because the first run stopped after 1,800 (`screencheck_first1800.log`, `screencheck.log`).
