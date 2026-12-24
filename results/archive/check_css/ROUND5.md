# Round 5: A4 on Mt Lemmon nights

Rule written 18:57:40 UTC, 2026-12-24, before any pixel of these nights was opened by me. I have not read the first measurement's values for A4. I did see the
orbit file with its "source" text, the table of predicted places, and in `RULES.txt` the entry on the A4 places and the line on search radius and expected brightness. While looking for these two I also saw the first 28 characters of a few
other lines, among them headings of RESULT lines on other objects; none was on A4. The Gaia catalogue (no image) was read for the places before the choice.

## Nights, chosen without looking at any image or result
As in round 4: follow-up fields (names with "u"), nights with fewer than 3 images and nights whose field has no second night are dropped (50 of 53 stay). The first night of every group of 4 is taken;
if a Gaia star covers the place, the next one of the group. Order of the run: every other one first, then the rest.
- Nights (12): 2020-01-07 n03056, 2020-10-17 n01057, 2020-12-07 n01057, 2021-12-03 n01058, 2022-03-03 n01057, 2022-11-19 n01059, 2023-04-17 n01058, 2024-02-05 n01059, 2024-11-01 s01060, 2025-02-01 s01059, 2025-03-25 n01059, 2026-01-16 s01060
- Passed over because of a star: 2020-02-27, 2021-11-10, 2026-03-19, 2026-04-19 (the last group had only two nights, both covered, so it gives none)

## Rule (as in round 4; what is new is marked)
- Places: for the header time of every image from `a4_orbit.json`, with `eph.py`. Same check with my own integrator (`place2.py`) on the nights used.
- Expected brightness: G = r 22.45 scaled with distance (`RULES.txt`), which is the column G_expected of the table (22.47 to 22.55 on these nights).
- Images, star shape, zero point, subtraction, noise, reference nights, S/N, star rule, sum and shifted sets (20000; A all places, main; B places above 5 removed; C capped at 5 for the object too) as in `ROUND4.md`.
- Seen if the sum at the exact places has S/N of at least 5, no more than 1 in 1000 sets of kind A is as high, and the share agrees with 1 within 2 sigma. If only the share fails, I say so.
- Motion inside the night: rate 1 must beat the still and the reversed path by at least 3. If a real source of the expected brightness would give less than 3, the test is too weak and I say so.
- Implants: mean share recovered 0.9 to 1.1. Control night (same sky place, object elsewhere): sum within 3 sigma of 0.
- **New: early and late nights apart** (to December 2022; from January 2023), each with its own sum and share.
- **New: place of the peak**, now part of the rule. The images are subtracted again without implants and summed along the predicted path on a grid of 0.125" within 3". A parabola through S/N squared within 1" of the highest point gives the place; a fall of 1 gives the error.
  Early and late nights: a shift from the predicted place, or between early and late, of more than 3 errors counts as a drift of the orbit. The main sum stays at the exact predicted place in any case; a sum at the shifted peak is only a note, since its place is chosen after looking.
- **New: SkyBoT** for all nights used, one request at a time. A known object within 10" of the place marks the night; the sum is then also given without it. No answer is written as no answer.
- Nights that fail in the code or lack images are listed as not read, never as a miss or a hit.

# Results

Measured 18:57 to 19:03 UTC. All 12 nights were read by the code, but 2020-01-07 holds no usable information (place on the edge of the image, see doubts).

**A4 does not pass the whole rule.** There is light at the predicted places (S/N 5.8; 1 of 20000 shifted sets as high), but only 0.68 ± 0.12 of the expected light, 2.7 sigma too little. Motion inside the night is not confirmed. No drift of the orbit is seen.

| Sum | nights | S/N | expected | share of the light | positive | A: sets as high (highest) | B | C (object, highest) |
|---|---|---|---|---|---|---|---|---|
| A4, main: star rule kept | 12 | **5.8** | 8.4 | 0.68 ± 0.12 | 11 of 12 | 1 of 20000 (6.3) | 0 (4.8) | 0 (5.8, 4.0) |
| A4, early nights, to December 2022 | 6 | **4.7** | 6.6 | 0.70 ± 0.15 | 5 of 6 | 59 of 20000 (8.4) | 0 (4.5) | 3 (4.7, 5.3) |
| A4, late nights, from January 2023 | 6 | **3.4** | 5.2 | 0.65 ± 0.19 | 6 of 6 | 4 of 20000 (3.8) | 6 (3.9) | 7 (3.4, 4.0) |

| Path in the night, times the predicted rate | -1 | 0 | 0.5 | 1 | 1.5 | 2 | against still (a real source would give) | against reversed (a real source would give) |
|---|---|---|---|---|---|---|---|---|
| A4, main: star rule kept | 5.0 | 5.5 | 5.7 | 5.8 | 5.8 | 5.7 | 1.6 (1.6) | 2.8 (3.1) |
| A4, early nights, to December 2022 | 4.1 | 4.4 | 4.6 | 4.7 | 4.7 | 4.7 | 1.5 (1.3) | 2.3 (2.4) |
| A4, late nights, from January 2023 | 3.0 | 3.3 | 3.4 | 3.4 | 3.3 | 3.2 | 0.8 (1.0) | 1.6 (1.9) |

| Summed picture | nights | S/N at the predicted place | highest S/N within 3" | place of the peak, east | north | highest beyond 6", within 20" |
|---|---|---|---|---|---|---|
| all nights | 12 | 5.8 | 5.9 | -0.13" ± 0.36 | -0.22" ± 0.30 | 3.9 |
| early, to December 2022 | 6 | 4.7 | 4.7 | -0.10" ± 0.49 | -0.19" ± 0.36 | 5.0 |
| late, from January 2023 | 6 | 3.4 | 3.4 | -0.15" ± 0.53 | -0.27" ± 0.57 | 2.8 |

| Night | S/N | expected | share | four images | shifted places as high | implants, mean share | control night, S/N | nearest known object (SkyBoT) |
|---|---|---|---|---|---|---|---|---|
| 2020-01-07 | 0.5 | 0.2 | 3.00 ± 6.53 | 5.1, 3.4, 0.8, 2.5 | 12 of 536 | 0.90 ± 0.11 (11) | 2020-01-27: 3.9 | 2004 TG81, V 22.2, 534" |
| 2020-10-17 | 2.3 | 3.1 | 0.75 ± 0.32 | 0.8, 0.9, 0.7, 0.5 | 8 of 651 | 1.13 ± 0.07 (25) | 2020-11-16: -1.1 | 2016 GU4, V 23.4, 282" |
| 2020-12-07 | -0.5 | 1.4 | -0.35 ± 0.70 | -0.8, 0.0, -0.1, -0.5 | 569 of 803 | 1.14 ± 0.13 (25) | 2020-11-25: 0.8 | 2024 SA55, V 23.3, 169" |
| 2021-12-03 | 2.5 | 3.7 | 0.66 ± 0.27 | 0.3, 0.6, 0.5, 1.4 | 9 of 683 | 1.06 ± 0.05 (24) | 2021-11-10: -0.2 | 2008 SC19, V 22.8, 672" |
| 2022-03-03 | 3.2 | 2.8 | 1.12 ± 0.35 | 1.1, 1.1, 1.2, 1.1 | 1 of 592 | 0.95 ± 0.06 (25) | 2022-04-04: -0.8 | 2014 HZ153, V 23.2, 58" |
| 2022-11-19 | 2.0 | 3.2 | 0.61 ± 0.31 | 0.8, 0.6, 0.8, 0.2 | 26 of 631 | 1.03 ± 0.06 (25) | 2022-12-01: 0.6 | Berkhey, V 19.5, 371" |
| 2023-04-17 | 0.1 | 2.4 | 0.05 ± 0.42 | -0.2, -0.1, 0.2, 0.2 | 346 of 761 | 0.88 ± 0.07 (25) | 2023-02-28: -0.4 | 2016 TF157, V 21.9, 370" |
| 2024-02-05 | 1.8 | 2.6 | 0.68 ± 0.38 | 0.4, 0.7, 1.7, -0.1 | 15 of 673 | 0.94 ± 0.08 (25) | 2024-01-14: -1.2 | 2011 SB99, V 22.8, 561" |
| 2024-11-01 | 1.6 | 0.9 | 1.67 ± 1.06 | 1.9, -2.7, -2.0, 23.7 | 52 of 749 | 1.05 ± 0.26 (25) | 2024-12-01: 0.9 | 2001 QL284, V 19.9, 363" |
| 2025-02-01 | 1.5 | 0.9 | 1.73 ± 1.16 | 4.5, 2.3, -1.1, -0.0 | 48 of 748 | 1.20 ± 0.21 (25) | 2025-02-04: -0.5 | 2023 RQ74, V 22.3, 404" |
| 2025-03-25 | 3.5 | 2.7 | 1.33 ± 0.37 | 0.9, 0.7, 1.8, 1.9 | 0 of 813 | 1.17 ± 0.10 (25) | 2024-02-05: -0.3 | 2001 RR39, V 18.2, 211" |
| 2026-01-16 | 0.2 | 2.4 | 0.08 ± 0.41 | -0.6, 0.5, -0.3, 0.9 | 352 of 795 | 1.08 ± 0.06 (25) | 2026-02-08: -2.2 | 2015 XP32, V 23.0, 207" |

## Conditions of the rule
- S/N of at least 5: 5.8. Passed, with little to spare. A source of the expected brightness would give 8.4.
- Shifted sets of kind A: 1 of 20000 as high, limit 20. Passed. B and C: 0 of 20000. In a run of 1000000 sets, made after the rule, 73 were as high.
- Share of the light within 2 sigma of 1: 0.68 ± 0.12. **Failed** (2.7 sigma low). If the light is that of A4, it was 0.41 mag fainter than expected (0.24 to 0.62), about G 22.9 in place of 22.45. Early and late nights agree: 0.70 ± 0.15 and 0.65 ± 0.19.
- Motion inside the night: rate 1 beats the still path by 1.6 (a real source would give 1.6): **too weak**. It beats the reversed path by 2.8 (a real source would give 3.1), below the 3 of the rule: **not passed**. For a source with the share found here one would expect about 2.1, so the value does not speak against motion either.
- Implants: mean share 1.05 ± 0.04 (285). Passed. So the missing light is not a loss in the subtraction.
- Control nights (same sky place, object elsewhere): S/N -0.2, share -0.02 ± 0.12. Passed.
- Single nights at 5 or more: none. The highest are 2025-03-25 (3.5) and 2022-03-03 (3.2). 11 of 12 are positive.
- Early nights alone 4.7, late nights alone 3.4: neither half reaches 5 alone. For the early half, 59 of 20000 sets of kind A are as high, which is more than 1 in 1000.
- Drift: the peak lies 0.13" ± 0.36 west and 0.22" ± 0.30 south of the predicted place; early 0.10" west and 0.19" south, late 0.15" west and 0.27" south, with errors of 0.4" to 0.6". No drift by the rule. The errors are large: a drift below about 1.5" in one of the halves would not reach the limit of 3 errors.
  The share does not rise at the peak in a way that matters (S/N 5.8 to 5.9), so a wrong place does not explain the missing light.
- Known objects: SkyBoT answered for all 12 nights, one request at a time. The nearest known object is 58" away (2014 HZ153, V 23.2, on 2022-03-03). No night is marked.
- Times: header time equals `jd_mid` in all nights; sidereal time agrees to 16 to 17 s as before. Places: my own integrator agrees with `eph.py` to 0.004" on all 12 nights; the table of places agrees to 0.03".

## Doubts
- 2020-01-07: the place lies on the edge of the images, in rows with almost no light. The field edge was not part of the choice of nights, which is a gap in my rule. The noise estimate sees it (expected S/N 0.2), so the night has almost no weight; without it the sum is the same (5.8, share 0.68 ± 0.12). Its control night (S/N 3.9) has the same fault.
- 2024-11-01 and 2025-02-01 have poor images (expected S/N 0.9 each), and 2020-12-07 is weak (1.4). So 8 nights carry the sum, not 12.
- Two nights with a fair expected S/N of 2.4 show almost nothing: 2023-04-17 (0.05 ± 0.42) and 2026-01-16 (0.08 ± 0.41). Each is 2.2 sigma low. The scatter between nights is within the noise (chi squared 13.1 for 11).
- The sum leans on single nights: without 2022-03-03 it is 5.0, without 2025-03-25 it is 4.9. Without the two empty nights it would be 6.2; all of these are choices made after looking.
- In the picture of the early nights a place 6" to 20" away reaches 5.0, higher than the object (4.7). In the picture of all nights the highest other place is 3.9 against 5.8. On 2020-12-07, 34 of 803 shifted places are above 5 in absolute value (highest 20.2), from a source I did not identify.
- The missing light can mean that A4 is fainter than 22.45, that its brightness changes, that part of the nights miss it, or chance. These data do not decide between them.
- A4 is the weakest of the objects I checked. This check alone would not be enough to claim it; it agrees with an object at the predicted places that is fainter than expected.
- Same public images, orbit and image server as the first measurement; only the code is separate. That the orbit holds no Mt Lemmon night is taken from its file text.
- Not done: the other 38 usable nights, the Bok night 2026-01-13, reversed tracks across nights.
