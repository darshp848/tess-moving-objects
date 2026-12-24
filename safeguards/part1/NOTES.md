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

**Second count, the same motions at random places** (40 per compatible pair, 248,120 tries; its rule was written after the first count).
| Limit | All | e over 0.9 | Tilt over 60 deg | Neither |
|---|---|---|---|---|
| L1 | 67 (1 in 3,700) | 42 | 32 | 16 |
| L2 | 30 (1 in 8,300) | 17 | 14 | 8 |
| L3 | 11 (1 in 22,600) | 0 | 0 | 11 |
An orbit can be in both middle columns.

**What it says**
- The reader of the papers expected our rate to be higher than that of Han et al., because our orbit limits are wider. It is not higher. Our test also asks for a closer match in motion (0.3 to 0.8 arcsec a day; theirs is 0.05 pixels, about 1 arcsec a day).
- Our wide orbit limits do cost something: 51 of the 67 chance links at L1 have e over 0.9 or a tilt over 60 deg. Of the true pairs, 5 of 171 have e over 0.9 and 1 has a tilt over 60 deg. **So a link with an extreme orbit deserves more doubt than one with an ordinary orbit.** This concerns A9, A18, A19 and A25.

**Per object.** Number of chance pairs of two real objects to expect, if every unmatched peak were a real object (many are not, so this is an upper limit). "As strong" means both peaks at least as strong as the two of the object. A15 has a third sector, which is not used here.

| | z of the two peaks | Unmatched pairs as strong | Expected, L1 | Expected, L2 | L2, same kind of orbit |
|---|---|---|---|---|---|
| A9 | 27.0, 23.4 | 3 | 0.0003 (up to 0.0006) | 9e-05 (up to 0.0003) | 5e-05 (up to 0.0003) (e>0.9) |
| A14 | 13.1, 12.0 | 34 | 0.003 (up to 0.007) | 0.001 (up to 0.004) | 0.0005 (up to 0.003) (ordinary) |
| A15 | 9.7, 8.9 | 278 | 0.07 (up to 0.09) | 0.03 (up to 0.05) | 0.004 (up to 0.01) (ordinary) |
| A16 | 9.5, 8.5 | 467 | 0.1 (up to 0.2) | 0.05 (up to 0.08) | 0.007 (up to 0.02) (ordinary) |
| A17 | 8.5, 8.1 | 992 | 0.2 (up to 0.3) | 0.1 (up to 0.2) | 0.02 (up to 0.04) (ordinary) |
| A18 | 20.2, 18.1 | 10 | 0.0009 (up to 0.002) | 0.0003 (up to 0.001) | 0.0002 (up to 0.0009) (e>0.9) |
| A19 | 11.3, 9.9 | 112 | 0.03 (up to 0.04) | 0.01 (up to 0.02) | 0.007 (up to 0.01) (tilt>60) |
| A20 | 33.1, 30.2 | 1 | 9e-05 (up to 0.0002) | 3e-05 (up to 0.0001) | 2e-05 (up to 9e-05) (ordinary) |
| A23 | 7.9, 6.7 | 4414 | 1 (up to 1) | 0.5 (up to 0.8) | 0.07 (up to 0.2) (ordinary) |
| A24 | 9.0, 8.1 | 832 | 0.2 (up to 0.3) | 0.09 (up to 0.1) | 0.01 (up to 0.04) (ordinary) |
| A25 | 10.1, 7.2 | 1388 | 0.3 (up to 0.5) | 0.2 (up to 0.2) | 0.1 (up to 0.2) (e>0.9) |

For A23 and A25 the second peak is under z 7.5, but only pairs from 7.5 up were counted, so their numbers are too low.
"Up to" is the upper end of the 95% range of the counts alone.

- **A18 and A20:** two different real objects are not a likely explanation (at most about 0.002 and 0.0002 expected). Here the strength argument holds. It says nothing about copies inside the camera; that is part 3.
- **A9, A14, A15, A19:** 0.05 or less at both ends of L2.
- **A16, A24:** 0.05 and 0.09, near the line of 0.1 set before.
- **A17, A23, A25:** 0.11, 0.5 or more, 0.16 or more: over the line. For these three the two peaks do not show that there is ONE object, even if both peaks are real. Chance pairs of FALSE peaks come on top (`LINKS.md`, branch `linker`).

**Limits.** Known objects are mostly ordinary trans-Neptunian objects; unknown ones may move differently. The random places keep the motion but not the crowding of real objects. The grade T uses brightness, and known objects have their own spread of it.
