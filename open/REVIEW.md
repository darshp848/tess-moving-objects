# Review of session open-1: three signals "seen again", two weak traces, six "false"

Written 25 December 2026, 01:35 to 02:05 UTC, by a reviewer session (Fable model) that did not do the work. **AI sessions did all of this. No astronomer has checked it. Nothing was sent to anyone.** Code and outputs: `open/code/review/` (`tie.py`, `dscan.py`, `nopred.py`, `stamps.py`, `maskat.py`, `sbident.py`, `horizons.py`, `ve39.py`, `jup.py`, `cutoff.py`, results in `out/`). Images were loaded from the Legacy Surveys viewer, one request at a time, and deleted.

## Verdicts in short

| Claim | Verdict | Weakest point |
|---|---|---|
| C17 seen again | **stands, with changes** | Only two of the five listed predictions pass by their own words. The image at mid-sector (16 Feb 2019) has light at the place, but under a cosmic-ray mask. One TESS sector only. |
| C76 seen again | **stands, with changes** | Four of the six listed predictions do not pass by their own words. The 2024 test checks that the ground object is real; it does not test the tie to TESS. One TESS sector only. |
| C73 seen again | **stands, with changes; the weakest of the three** | Three nights within 8 days. Look 1 alone is no evidence (78 of 100 moved clouds give a chain). Rule 7 is not met as written. Single images of S/N 4 to 8 in my apertures. Two later images show nothing clear. |
| C56 double source | **weak trace, rightly kept open** | No prediction test. Four images on two nights, four days apart. |
| C79 | **weak trace, rightly kept open** | Two images. The 2022 chain and Sector 94 were not found. |
| C24 false | **stands** | Two separate tests (F1 and F4). |
| C77, C7, C18 false | **stand, if the rerun with the repaired cloud confirms** | Computed with the cloud before its repair (C77, C7). |
| C12 false | **stands with a change: 4%, not 1%; at the edge of the rule** | Two of three images are of one night. |
| C66 false | **unsafe; "probably false" fits the rules better** | Three of five images are of one night; that night alone misses 8%. |

## 1. Order of rules, places and pixels (git log and file times)

Commits were pushed 2 to 4 seconds after they were made (`git reflog origin/open-1`). File times of the outputs in the work folder give the time when pixels were read.

- Rules 00:19:43, order 00:23:47, chain test 00:42:34. The earliest look-1 outputs are from 00:39 (C24) and 00:40 (C77): after the rules, but before the chain test was pushed and before the program change of 00:42.
- C17: places for November 2018 pushed 00:59:34, pixels 01:05:11. Places for 16 October, 5 November 2018 and 7 March 2019 pushed 01:07:15, pixels 01:08:32 to 01:08:45. In order.
- C76: 3 July 2023 pushed 00:52:05, pixels 00:53:17. 2022 and 2024 pushed 00:56:00, pixels 01:00:35 and 01:08:15. 2019 to 2021 pushed 01:19:15, pixels 01:20:41 to 01:22:32. In order.
- C73: "prediction 1" (pushed 01:21:56) holds no places. The places came with "prediction 2", pushed 01:22:30; pixels 01:23:37 to 01:26:00. In order, with 67 seconds to spare.
- C17, prediction 1 (16 February and 7 March 2019, pushed 00:49:33): both images lie within 60 days of the sector, and the look-1 program opened them itself (output 00:54:39). Neither is counted, so no harm.
- **After the fact:** the count "chains of three" (`chance3.py`, committed 01:34) and the search for chains of three for C73 (01:21; the pair linker had given nothing at 01:02) were chosen after the look-1 sources were known. Rule 7 asks for all choices to be inside the count.

**Predictions that fail or do not count by their own words**

| Signal | Image | Own rule | Outcome |
|---|---|---|---|
| C17 | 13 and 14 Nov 2018 r (g agrees) | one chain, at most 1 of 100 moved regions | **passes**, 0 of 1,000 |
| C17 | 16 Oct 2018 r | at most 1 of 100 | **passes**, 1 of 100 |
| C17 | 5 Nov 2018 z | at most 1 of 100 | **does not count**: 6 of 100 |
| C17 | 7 Mar 2019 g | at most 2 of 100 | **not decided**: 18 of 100 |
| C17 | 16 Feb 2019 i | one passing source | **not decided**: nothing passes (see section 2) |
| C17 | 15 Jun 2023, 1 Aug 2014, 2 May 2021 | at most 2 of 100 | no test: 63 and 23 of 100; planted stars found in 0% |
| C76 | 24 Aug and 4 Sep 2024 | one chain in both, at most 2 of 100 | **passes**, 0 of 1,000 |
| C76 | 19 Nov 2020 g | at most 2 of 100 | **passes**, 1 of 100 |
| C76 | 7 Nov 2020 g | at most 2 of 100 | **does not count**: 3 of 100 |
| C76 | 1 Oct 2019 i | at most 2 of 100 | **does not count**: 16 of 100 |
| C76 | 3 Jun 2019 g | star-like | **does not count**: shape fails (light of S/N 8 is there) |
| C76 | 3 Jul 2023 z | star-like | support only, as the session says; my aperture gives S/N 4 |
| C76 | 26 Oct 2022 r | | not decided (seeing 2.7 arcsec) |
| C73 | 7 Feb 2021 r | one source, at most 1 of 100 | **passes**, 0 of 100 |
| C73 | 7 Feb 2021 g | same | passes, 0 of 100; same night as r, 50 minutes later, predicted with r already in the orbit |
| C73 | 16 Feb 2021 r | | does not count (S/N 4.6 to 5.5, shape) |
| C73 | 24 Feb 2021 i | | **nothing**: S/N 1.4 at the place, 2.9 within 0.8 arcsec; a star of the expected brightness would give about 4 in my aperture; planted stars found in 48% |

So the task's lists are too long. By the session's own words: C17 has two predicted passes (November chain, 16 October), C76 two (2024 chain, 19 November 2020), C73 one night (7 February 2021).

## 2. The pixels (`stamps.py`, own program, apertures of 4 pixels, noise from 300 empty places)

| Signal | Images measured | S/N at the claimed place | Same place on other nights |
|---|---|---|---|
| C17 | 9 of 10 (26, 27 Jan 2019; 13, 14 Nov, 5 Nov, 16 Oct 2018) | 10.0, 7.5, 5.6, 9.6, 18.2, 5.5, 7.6, 7.1, 8.1 | -1.2 to 2.1 |
| C76 | 6 of 7 (13, 17, 30, 31 Jul, 3 Jul 2023; 4 Sep 2024) | 8.2, 11.1, 6.9, 6.4, 3.9, 7.6 | -1.0 to 1.5 |
| C73 | 5 of 5 (30 Jan z; 31 Jan g, i, z; 7 Feb r) | 4.0, 5.1, 7.6, 5.5, 7.9 | -1.4 to 1.0 |
| C56 | 2 chips (7 Sep r, 11 Sep g) | 10.5 to 11.6, 6.2 to 7.1; twice as wide as a star | -0.4 to 1.8 |
| C79 | 2 of 2 | 12.5, 17.8 | 0.1 to 0.9 |

- Light is there in every image, within 0.03 to 0.4 arcsec of the claimed place, on unmasked pixels, and missing on other nights. Aperture S/N is about three quarters of the session's matched-filter S/N. The motion within a night (C17 26 January, C73 31 January) follows the orbit.
- I did not measure shape well (my star test failed on several chips). The second program (`open/second/SECOND.md`) did, and I rely on it for width.
- **C17, 16 February 2019 i (0.9 days from mid-sector).** At the place of the final orbit (139.082099 -8.779594, error 0.4 arcsec) there is a soft blob of S/N 11 in my aperture. The camera pipeline flagged 92 pixels there as a cosmic ray (mask value 5), so the session's program could not see it. It is soft, not sharp like a cosmic ray, and reaches about 3 arcsec to one side. The Legacy Surveys sum picture (DR10) shows weak diffuse light near the place (i 7.8, z 6.1, r 3.6 sigma in 9 x 9 pixels), which may be a faint fixed galaxy or this same exposure. **So this image neither confirms nor refutes C17.** The session's line "nothing passes; planted stars come back in 65%" should say that the place is masked. Picture: `out/C17_190216.png`.
- Five chips are not in the viewer's list at the place (13 Nov 2018 r, 16 Feb 2019 i, 31 Jan 2021 i, 24 Feb 2021 i, 24 Aug 2024 i). The viewer still serves them by name. I did not find out why.

## 3. Is each ground object tied to the TESS track?

**Test.** `tie.py` fits the ground places alone (no TESS term) and asks where that orbit puts the object for TESS at the nine track times. TESS error used (from `cloud.py`): 4 to 5 arcsec in place, 0.45 to 0.65 arcsec/day in speed.

| Signal | Ground places | Ground orbit minus TESS track at mid-sector | Speed difference | Spread of the ground-alone orbit there | In TESS sigma (place, speed) |
|---|---|---|---|---|---|
| C17 | 10, Oct 2018 to Jan 2019 | 1.7 W, 0.5 N = 1.8 arcsec | 0.28 arcsec/day of 323 (0.05 deg in direction) | 0.4 arcsec, 0.02 arcsec/day | 0.4, 0.4 |
| C76 | 7, Jul 2023 to Sep 2024 | 2.7 E, 2.6 S = 3.7 arcsec | 0.57 arcsec/day of 102 (0.3 deg) | 0.4 arcsec, 0.01 arcsec/day | 0.7, 0.9 |
| C73 | 5, 30 Jan to 7 Feb 2021 | not fixed by the ground: 169 x 57 arcsec | not fixed: 6.2 x 1.4 arcsec/day | the TESS track lies inside, about 16 arcsec and 1.1 arcsec/day from the nearest member | under 1 |
| C56 | 4, 7 and 11 Sep 2018 | 1.3 E, 2.5 S = 2.8 arcsec | 0.65 arcsec/day of 76 | 2.1 arcsec, 0.12 arcsec/day | 0.5, 1.1 |
| C79 | 2, one of them 0.1 day from mid-sector | 3.9 E, 3.0 N = 4.9 arcsec | 0.27 arcsec/day of 77 | (two places: the fit leans on its prior) | 1.2, 0.6 |

- **C17 and C76: tied.** The ground-alone orbit is sharp and passes the TESS track well inside the TESS error, in place, speed and direction. The second program found the same orbits from nine starting distances.
- **Could the ground object be real but unrelated?** It was found by searching inside the cloud, so agreement to about 3 TESS sigma is forced by the search. What remains is how many unrelated real movers the search could pick up. For a sharp ground orbit that is the number of real objects inside the 3-sigma box at mid-sector: 707 square arcsec (5.5e-5 square degrees) times a speed window of 1.9 arcsec/day radius. With 50 moving objects per square degree to r 23 at 20 degrees from the ecliptic and speeds spread over 100 arcsec/day (both my assumptions, set high): 50 x 5.5e-5 x 3.6e-4 = **about 1 in a million per signal**, 6 in 100,000 for all 64 signals. For C76, which moves like a distant object (far fewer of those): well below that. These numbers rest on assumed densities, not on a count.
- **C73: tied, but less well shown.** Eight days of ground places do not fix the orbit alone. Two things help. (a) `dscan.py`: the ground places alone give a distance from TESS at mid-sector of 4.21 +- 0.03 au on a bound orbit, the same as with TESS (4.24). Distances of the asteroid belt fail (chi-square 2,273 at 2.5 au, 241 at 3.5 au, for 10 numbers). So this is a real object beyond Jupiter's distance from the Sun, not a belt asteroid, although JPL lists belt asteroids in this field that move at the same rate and direction (4.6 E, 11.8 N arcsec/hour; listed ones 1.3 to 7.3 E, 9.5 to 15 N). (b) `nopred.py`: the two January nights alone, on bound orbits near this one, predict 7 February to 19 x 8 arcsec; with TESS to 1.6 x 1.4 arcsec, 1.4% of that area; the source lies 0.5 arcsec from the centre. So an unrelated distant object on the January places would land there in about 1 case in 70; a belt asteroid never.
- For C76 the same test shows that the 2024 prediction is as sharp without TESS (50 x 29 against 47 x 29 arcsec). It proves the ground object, not the tie. The tie for C76 is the 3.7 arcsec and 0.57 arcsec/day in the table.
- For C17 the November 2018 region with TESS is 1% to 6% of the ground-alone area.

## 4. Known objects at the ground places

- **JPL sb_ident** (asteroids and comets, box of 0.25 deg, Cerro Tololo; `out/sb_*.txt`): nearest listed object 1,029 arcsec (C17, 27 Jan 2019), 767 arcsec (C73, 31 Jan 2021) and 501 arcsec (C73, 7 Feb 2021), 287 arcsec (C76, 17 Jul 2023) and 291 arcsec (C76, 4 Sep 2024), 189 arcsec (C56), 269 arcsec (C79). No comet within 3,400 arcsec of C73. **Nothing named at any place.**
- **SkyBoT** (0.1 deg): nothing for C73 on both nights and for C17 on 27 Jan 2019; one belt asteroid 249 arcsec from C17 on 16 Oct 2018; 2025 VE39 291 arcsec from C76 on 4 Sep 2024. The service failed for C76 on 17 Jul 2023, C56 and C79 (connection reset); not repeated.
- **C76 and 2025 VE39** (JPL: 15 positions in 8 days, a 34.4, 31.5 au from the Sun; credit to its observers). Its loose orbit passes 230 to 290 arcsec from C76 in 2024, so I tested it apart (`ve39.py`). In October and November 2025, when 2025 VE39 was observed and JPL's place is good, the C76 orbit (error 3 arcsec there) lies 2,350 to 2,440 arcsec east of it. **Not the same object.** The session's rejection holds.
- **C73 as Trojan, Hilda or comet** (`jup.py`): Tisserand value against Jupiter 2.75; perihelion 5.09 au, a 15.7 (the second program: 15.6 +- 0.8), period about 62 years. At mid-sector it is 118 degrees from Jupiter as seen from the Sun and 8.8 au from it. Not a Trojan (60 degrees) and not a Hilda (a near 4). The orbit is of the Centaur or comet kind: a comet at 5 au could show a coma. The second program finds widths of a star in five images (1.41 in g on 31 January). Nobody tested for a faint coma in a sum of the images.
- C17: Tisserand 2.95, 7.0 au. The soft light on 16 February 2019 (section 2) should be looked at for this reason too.
- Not checked by me: the MPC checker, the isolated tracklet file, the lists in the known folder of the session, objects announced since November 2026 beyond what JPL and SkyBoT hold today. `open/KNOWN.md` covers these; I did not repeat it.

## 5. Are the chance counts fair?

- The count on moved clouds is sound in its parts: the true places are taken out, the TESS track moves with the cloud, all three-image combinations are tried.
- **Look 1 alone is no evidence for C17 and C73.** Any chain of three: 143 of 300 (C17), 78 of 100 (C73). The kinder count "as many chains as the true place" (33 of 300 = 0.11; 2 of 100 = 0.03) was chosen after the result. C76: 0 of 300, so at most 1 in 301.
- **Rule 7 is not met as written.** It asks for the whole search, all looks and choices, on at least 100 moved copies. What exists is a product of steps, and the step for a prediction (100 moved places in the same chip) tests chance sources, not an unrelated real mover that follows its own orbit. Section 3 fills that gap by estimate.
- **Combined, by product, with every prediction tried counted as a trial:**
  - C17: look 1 at most 0.48; November chain at most 1 in 1,001; 16 October 2 in 101; eight predictions tried. 0.48 x 8 x 0.001 = 0.004. **Under 1 in 100**, also without 16 October.
  - C76: look 1 at most 1 in 301 alone. **Under 1 in 100.**
  - C73: look 1 0.78 (any chain) or 0.03 (kinder count); 7 February r at most 1 in 101; four predictions tried, two passes on one night. Strict: 0.78 x 4 x 0.0099 = **0.03, not under 1 in 100**. With the kinder count: 0.001. With section 3 (a real distant object, 1 in 70 for the February place, and few such objects per field) I judge the true chance to be under 1 in 100, **but this is my estimate, not the count the rule asks for.** With 100 moved places the smallest value a step can show is 1 in 101; 1,000 would settle it.
- The second program does not help here, as it says itself: it was given the places.

## 6. The verdict "false" (rule F1)

What I checked: the recovery numbers in the work files, which images are of one night, which cloud was used, and how the planted stars are made (`decam.py`, `plant`).

- **Cloud repair.** Before 00:57 the radial speed was drawn about the observer, not the Sun. The share of bound radial speeds left out at one edge is the observer's speed along the line of sight over twice the escape speed (`cutoff.py`): C7 10 to 13%, C77 8 to 21%, C66 6 to 9%, C18 4 to 5%, C12 2 to 3%, C24 1 to 2%. Files of C24 (00:39), C77 (00:40) and C7 (00:43) are from before the repair; C66 (00:57:50) is at the minute of the repair; C12 and C18 are after. Near the sector this hardly moves the cloud, by my rough estimate (C7: about 13 arcsec at 22 days, inside the searched region; C77: under 1 arcsec). The session says it will run these again. Until then the numbers are not final.
- **Images of one night counted as independent.** The session notes this itself; the result table still holds the old numbers.

| Signal | Share missed as written | With one image per night | Remark |
|---|---|---|---|
| C24 | under 1% | 0.015% (three nights) | Also fails F4 on the reload. **Safe.** |
| C77 | under 0.1% | 0.002% (six nights) | Deep g images, three nights in a row. Safe if the rerun agrees. |
| C7 | 1% | 1.1% (four nights) | Crowded: single images find only 53 to 82%. Safe if the rerun agrees. |
| C18 | 2% | 3.0% | A third of the cloud is off the chip on the earliest night. Under 5%. |
| C12 | 1% | **3.8%** | Two of three images are 37 minutes apart; 4 to 6% of the cloud is off the chip that night. Under 5%, but only just. |
| C66 | 0.1% | **8.3% for the night near mid-sector alone**; 3.0% with the two images 54 and 57 days away | Those two hold 87 and 445 passing sources in a cloud of 330 x 130 arcsec, so "no source fits" rests on the linker there. V 22.7, the faintest of the six. By the session's own rule 8% is "probably false". |

- **Planted stars** are round and untrailed, and they skip the brightness rule (their magnitude is set by hand). A real object more than about 1 mag off the assumed brightness or colour (g = V + 0.5 and so on) would be thrown out by the brightness rule and the plants would not show it. The 0.7 mag margin covers a normal colour and the upward bias of a weak TESS peak. C7 and C77 rest almost only on g images, where a very red object loses about 0.2 mag more.
- Zero points: the second program's magnitudes agree with the session's to 0.1 mag for C17, C76 and C73. I did not test them on the six fields.
- C66, 7 November 2018: the passing sources in i and g are 6.5 arcsec apart 2 minutes apart, and the g one has a faint fixed source at its place. Not an object.
- **Net:** I found no real object that slipped through. C24 is safe. C66 should be "probably false" until it is run again with one image per night. C12 is at the edge. C7 and C77 wait for the rerun.

## What I could not check

- No second TESS sector and no ground telescope beyond DECam. Each of the three is **one TESS sector plus ground images**; by the project's rules that is a "linked candidate", not "confirmed from the ground" by an observation made for it.
- Shape and brightness of the sources (second program only). A coma test for C73 and C17.
- Whether the full search on moved clouds (rule 7 as written) would give under 1 in 100 for C73.
- The MPC services, the tracklet file and the private lists.
- The densities in section 3 are assumptions.
- The reruns of F1 with the repaired cloud.
- Why five chips are missing from the viewer's list.

# C25 (S47 1-4 fast, 1282.7, 1127.3): review

Written 25 December 2026, 03:08 to 03:20 UTC, same reviewer. **AI sessions did all of this. No astronomer has checked it. Nothing was sent to anyone.** Code: `open/code/review/c25.py`, `c25map.py`, `c25stack.py`; outputs in `out/` (`c25_peaks.json`, `c25_stack.png`, `c25_stack.log`, `sb_C25.log.txt`). The joint sum of six more Mt Lemmon nights was still being computed and is not in this review.

**Verdict: stands, with changes.** A star-like source moves through the 48 Mt Lemmon images of 5 January 2022 at the place and with the motion that the TESS track of Sector 47 asks for. Status by the project's words: a linked candidate, one ground night, no single image shows it.

**Weakest points.** (1) No single image reaches S/N 5 (about 2.4 each); the pass rests on a rule added for this night. (2) The night lies inside Sector 47, so it is not an observation at a later time. (3) The two moved clouds in Sector 46 that are as high as the signal were not looked into, by the session or by me. (4) The source is 0.3 to 0.7 mag brighter than TESS gives.

## The six questions

1. **Is the rule for the night fair?** Yes in substance, with a change of wording. It was pushed at 02:55:26; the earliest cut-out was written at 02:55:28. The sum uses one fixed motion from the orbit and one region, so it has none of the many trials of a search over motions, which is why the ZTF sums stay excluded. But it is a rule change made for one signal after its Sector 46 result was known, and it stands only in `open/pred/C25.md`. It should be a dated line in `open/RULES.md`, and the result line should say "sum of 48 images of one night", not "single images".
2. **The 3 of 476 moved regions that pass** (`c25map.py`, from the session's saved map and Gaia DR3). The map holds 14 peaks of S/N 5 or more; 5 have both half-nights at 3 or more: the source itself (16.5) and four others. All four are star residue: S/N 9.3 at 127.63127 +31.52371, about 30 arcsec from a star of G 11.9 (my own sum at that place gives large negative values, the mark of a bright star's wings; the deep Legacy Surveys picture is empty there); 5.6 at 9.6 arcsec from the same star; 5.5 at 6 arcsec from a G 16.5 star; 5.4 at 5 arcsec from a G 15.7 star. None is a listed asteroid. The source itself is 22 arcsec from the nearest Gaia star (G 15.3), the Legacy Surveys picture is empty at its place (g, r, z under 1 sigma), and no moved region is as high (highest 9.3).
3. **An unlisted ordinary asteroid by chance?**
   - The Sector 47 track alone (no Sector 46, no ground place) puts the object, seen from Mt Lemmon at that hour, 7 arcsec from the source (cloud minus source 3.5 W, 6.2 N; 1 sigma 6.9 x 6.9) and gives a motion of 12.97 +- 0.06 W, 4.02 +- 0.05 N arcsec/hour (`c25.py`). The session measures the motion of the source to 0.2 arcsec/hour of that. So place and motion agree: four numbers.
   - Distances: the Sector 47 cloud holds only 5.05 to 6.22 au from TESS (95%); none of 3,000 members is nearer than 4.5 au. With the ground place: 6.37 au from the Sun, a 12.5; with Sector 46 as well the session finds a 14.2, q 6.1. A belt asteroid does not fit the TESS track at any distance.
   - What the field holds: SkyBoT and JPL list 7 asteroids within 0.15 to 0.2 degrees at that hour. They move 27 to 45 arcsec/hour westward, two to three times faster. In this sum such an object is a streak of 20 arcsec or more, not a round peak (the source is 1.09 star widths).
   - Chance, by estimate: an unrelated object must lie within about 21 arcsec (1.1e-4 square degrees) and share the motion to about 0.5 arcsec/hour, which at this place in the sky needs a distance beyond 5 au. With 0.1 such objects per square degree to G 22.5 (my assumption, set high): about 1 in 100,000. By the map alone: no other clean round peak in 0.054 square degrees, so under 1 in 477 by count.
4. **Are Sector 46 and Sector 47 one object?** Consistent, but weakly tested. The orbit through Sector 47 and the ground place alone predicts the three Sector 46 points with errors of 288 x 91, 122 x 53 and 29 x 16 arcsec (1 sigma); the Sector 46 points lie 62, 38 and 12 arcsec from it, all under 1 sigma. The Sector 46 peak (pixel 1942, 1397) sits 0.5 pixel outside the 95% edge of the box pushed at 00:23. The moved clouds in Sector 46 have a 95% level of 3.9 and a highest value of 9.3, so the two that reach 8.2 are not noise: they run over something real (an asteroid or a star residue). **I did not find out what; that needs the TESS frames, and I was asked to use little computing.** Its stated chance, 3 in 301, is just under 1 in 100. Sector 45 did not pass (4.8). C25 does not need Sector 46 for the ground match, but rule 1 does need it (one ground night plus a second sector).
5. **Push times against file times.** Sector 46 box pushed 00:23:47, result 02:51:21. Sector 45 box pushed 02:51:21, result file 02:59:35. Mt Lemmon place and rule pushed 02:55:26, cut-outs written 02:55:28 to 02:55:54, map 02:58:29. Places for the 1.5 m nights pushed 03:06:09, result of 4 January 03:07:10. All in order. The Sector 46 result file was written again at 03:01, so its earliest time cannot be read from the file.
6. **Known objects.** SkyBoT (0.2 degrees, seen from I52): nearest listed object 2020 RZ68 at 307 arcsec, moving 33 W, 13 N arcsec/hour. JPL sb_ident (0.15 degree box): the same, 306 arcsec; no comet within 1,800 arcsec. **Nothing listed at the place.** MPC services not tried.

## My own sum (`c25stack.py`, no code of the session)

Stamps at the moving place, minus the median of the same sky place in images more than 18 minutes away, summed without weights; noise from 40 moved places.

| Sum | S/N at the place |
|---|---|
| along the predicted motion | 8.8, peak on the predicted pixel |
| along the reversed motion | -0.4 |
| without motion | 1.0 |
| early half, late half | 5.1, 7.3, both on the same pixel |

Lower than the session's 16.5 because the sum is crude (no weights, no fit of the star light), but the source is there, compact, and moves. Picture: `out/c25_stack.png`.

## Changes asked for

- Put the one-night rule into `open/RULES.md` as a dated change and call the result a sum.
- Say that 5 January 2022 lies inside Sector 47, and that the place follows from Sector 47 alone to 7 arcsec.
- Look at the two high moved clouds of Sector 46 before the 0.010 is used.
- State the brightness gap: G 21.7 to 21.95 on the ground against V 22.4 to 22.6 from TESS.
- "The three moved regions that pass were not looked at one by one": they are star residue (above).

## Not checked

The TESS sums of Sectors 46 and 45 themselves; the 1.5 m nights (4 January: S/N 4.2, not counted by the session); zero point of the Mt Lemmon sum; shape beyond the session's width; the second program for C25, which rule 8 still asks for; MPC lists.

# C35 (S17 1-1 fast, 1156.9, 1519.9): review

Written 25 December 2026, 03:50 to 04:00 UTC, same reviewer. **AI sessions did all of this. No astronomer has checked it. Nothing was sent to anyone.** Code: `open/code/review/c35pix.py`, `tie.py`; outputs `out/c35_pix.png`, `out/c35_pix.json`. Light computing only: I did not repeat the ZTF sums or the TESS sum of Sector 58.

**Verdict: stands, with changes. Of all signals reviewed here this one is the best supported from the ground:** seven single CFHT images on five nights in three years (2017, 2020, 2022), each with a star-like source of S/N 10 or more in my own apertures, on one orbit that passes the S17 track.

**Weakest points.** (1) By the letter of the rule written at 03:35 no night of 2020 or 2022 passes: the pair test within a night could never be made (the second image always missed the place), and 20 July 2022 had no catalogue check. Only 22 September 2017 passes its written rule, and its files were on disk before its sharp place was pushed. (2) The 2022 sources lie at 2.65 sigma, so the stated orbit errors were too small by a factor of 2 to 3. (3) The TESS S58 result and the ZTF sums were not repeated by anyone.

## The questions

1. **Is the source in each CFHT image real and star-like?** Yes (`c35pix.py`, apertures of 5 pixels, noise from 300 empty apertures over the cut-out, so lower than the session's numbers).

| Image | Date | My S/N | Session S/N | Pan-STARRS DR1 within 6 arcsec |
|---|---|---|---|---|
| 2184196 to 2184198 | 22 Sep 2017 | 22 to 29 (all three places, measured in the third image only: a fault of my program) | 25, 27, 26 | none |
| 2506865 | 18 Aug 2020 | 16.8 | 31 | none |
| 2770934 | 20 Jul 2022 | 9.9 | 26 | none (the session had not checked this one) |
| 2780503 | 31 Aug 2022 | 17.6 | 38 | one star of r 18.2, 4.0 arcsec away, not at the place |
| 2780758 | 1 Sep 2022 | 31.9 | 49 | one faint source 5.0 arcsec away |

   Each is round and compact in the picture (`out/c35_pix.png`). On 1 September 2022 a cosmic ray lies 1.7 arcsec from the source; it is apart from it, and the session lists it as a separate sharp source (width 0.38).
2. **Not a fixed star.** The place of 31 August 2022 is empty in the image of 1 September (S/N 2.0, the neighbouring stars are still there), and the place of 1 September is empty in two images of 31 August (0.4, -0.3). In 2017 the session's three places, 81 seconds apart, move 0.29 arcsec westward in all, against 0.27 predicted, with errors of 0.02: motion is seen within three minutes. For 2020 and July 2022 the case rests on the empty Pan-STARRS catalogue (a star of r 22 would be in it only near its limit, so this is the weaker check) and on the orbit.
3. **The 2.65-sigma offsets of 2022: honest, and a chance star is excluded.** The three offsets (21 to 25 arcsec) lie along the long axis with the same sign, as one error of the orbit gives, and inside the 3-sigma ellipse the rule set. They are reported as they are. They show that the errors of the orbit from the ZTF sums were about 2.7 times too small (the session says its formal errors may be too small). A chance star is excluded by point 2, and by 2017: with the 2022 places in the orbit the 2017 place was predicted to 0.45 x 0.09 arcsec and found 0.1 arcsec away, with 0 of 300 moved places passing. No count on moved ellipses was made for the three nights of 2022; for 18 August 2020 it is 0 of 300.
4. **Orbit from the CFHT places alone against the S17 track** (`tie.py`, no ZTF place, no TESS term in the fit):

| CFHT places | Orbit minus S17 track at mid-sector | Speed difference | Spread of the CFHT-alone orbit there | In TESS sigma (place, speed) |
|---|---|---|---|---|
| 4 (2020, 2022) | 0.7 E, 0.9 N = 1.1 arcsec | 0.25 E, 0.73 N arcsec/day of 150 | 2.3 x 1.3 arcsec, 0.02 arcsec/day | 0.2, 1.5 |
| 7 (with 2017) | 0.6 E, 0.8 N = 1.0 arcsec | the same | 0.3 x 0.1 arcsec, 0.01 arcsec/day | 0.2, 1.5 |

   **Tied.** The seven CFHT places alone give a 29.81, e 0.373, i 30.10, q 18.70, the same as the session's orbit, and fit to 0.1 arcsec. The speed difference of 0.73 arcsec/day northward is 1.5 TESS sigma: not alarming, worth a line. As for C17 and C76, an unrelated real object so close in place, speed and direction is a matter of about 1 in a million on assumed densities.
5. **Push times against file times.** CFHT rule and places pushed 03:35:21; the two 2020 files written 03:35:32 and 03:35:38. 2022 places pushed 03:37:52; 2022 files 03:40:24 to 03:40:59. In order. **2017:** files written 03:41:06 to 03:41:17, sharp place pushed 03:43:00, result file 03:43:19. The session says so itself. A looser 2017 place (error 10.5 x 0.3 arcsec) had been pushed at 03:37:52, before the files; the source lies 28 arcsec from it, 2.7 sigma, the same error as in 2022. So 2017 is a predicted place in the loose form and a nearly predicted one in the sharp form.
6. **Known objects.** `open/KNOWN.md` finds nothing for C35 and JPL's table holds no such orbit (the session's check). JPL sb_ident at three CFHT places (box of 0.15 degrees, seen from Mauna Kea; `out/sb_C35.log.txt`): 18 August 2020 nearest listed object 129 arcsec (a belt asteroid of V 19.8); 1 September 2022 none within 700 arcsec; 22 September 2017 nearest 2020 HE142 at 100 arcsec, V 22.3, moving 28 arcsec/hour, which is 1.4 arcsec in the three minutes in which the source moved 0.29. No comet near. **Nothing listed at the places.** SkyBoT reset the connection four times; MPC services not tried.

## Changes asked for

- Say plainly that the pair rule of 03:35 was met on no night of 2020 and 2022, and that the claim rests on single images on five nights plus the orbit.
- Make up the missing checks for 2022: catalogue for 20 July (done here: nothing in Pan-STARRS), moved ellipses for the three nights.
- Widen the errors of the ZTF normal places by about 2.7, or say that they were too small.
- By the project's words this is a linked candidate with ground images of three years; "confirmed from the ground" would need an observation made for it.

## Not checked

The ZTF sums (S/N 15.4, 15.3, 11.9, 17.6) and the TESS S58 sum (10.3): taken as stated. Brightness and zero points. SkyBoT and the MPC services for known objects. The second program for C35.

# C44 (S31 1-1 fast, 1645.2, 1564.9) and the Euclid tracklet ELC000Q: review

Written 25 December 2026, 03:55 to 04:05 UTC, same reviewer. **AI sessions did all of this. No astronomer has checked it. Nothing was sent to anyone.** The 159 Euclid places were measured and sent in by others; the credit for them is theirs. Code: `open/code/review/c44.py`, `c44itf.py`; output `out/c44_band.json`. I did not repeat the ZTF sums and did not load the MPC file myself: I used the session's copy of the tracklet and its table of the file.

**Verdict: the link stands, with changes. The name does not stand as written.** The link between the orbit of 2020 and ELC000Q is strong, but for another reason than the one given. "Seen again" in the sense of `open/RULES.md` is not met; "linked to an unlinked tracklet measured by others" is the fair name.

**Weakest points.** (1) The 2020 side is a sum of ZTF images only (blind 9.6, predicted 7.1, highest single image 3.5): no single image of ours shows this object. (2) The link was found by a list search, not at a place pushed before. (3) The stated chance test (24 moved copies) does not measure chance. (4) Nobody here has seen the Euclid pixels.

## How strong is the link really?

1. **The orbit of 2020 carried to November 2023, seen from the spacecraft** (`c44.py`: the session's fit through the seven ZTF normal places and the S31 track, 2,500 allowed orbits). The best orbit lies 656 arcsec west and 0 arcsec north of the tracklet's start (the session: 647 and under 0.5). The allowed orbits form a band 28 arcmin long (1 sigma; the session: 26) and, with the errors of the seven places as given (1.5 to 2.7 arcsec), 93 arcsec thick (1 sigma). The tracklet lies 0.35 sigma along the band and 35 arcsec from its middle line, 0.4 sigma. **So "less than 0.5 arcsec off in Dec" is a property of the one best orbit, not a test: the band is far thicker.** Place alone says only: inside a region of about 0.4 square degrees (3 sigma).
2. **The motion is the real test.** At the point of the band where the tracklet lies, the allowed orbits fix where the object must be 1.18 and 2.35 days later to 0.7 x 0.4 and 1.3 x 0.8 arcsec (1 sigma). The tracklet is there within 0.23 E, 0.15 N and 0.45 W, 0.29 N arcsec, having moved 581 arcsec east and 211 south. Two numbers, each matched to about 1 part in 400.
3. **How many tracklets were tried, and how many could match?** The file holds 2,516,921 tracklet rows of 1995 to 2026 (session's table); the session's search ran over all of them and found no other that fits. Around this place the file is nearly empty: within 3 degrees and 30 days of the tracklet there is 1 other row (a fast one); ELC000Q is the only Euclid tracklet within 3 days anywhere in the file; within 3 degrees and one year there are 2,325 rows, none moving within 1 arcsec/hour of it (`c44itf.py`). Of all rows in the file, 0.019% move within 1 arcsec/hour of the Euclid motion (10.7 E, 3.9 S arcsec/hour) and 0.18% within 3.
4. **Chance, by estimate.** A tracklet must be in the band on its date and move as the band asks. If about 500 rows of the file fall in the band over all years (my rough figure from the density above and a band of 1 to 3 square degrees; the session found 58 for another signal), then with the usual motion error of a short tracklet (1 arcsec/hour) about 0.1 chance matches are expected in the whole file. That is the level at which the session did find chance pairs for C73 and C35. ELC000Q is matched about 100 times more sharply (1.3 x 0.8 arcsec over 2.35 days), so for a tracklet of its kind the expected number is about 0.001 to 0.01. **Under 1 in 100, by estimate, not by a count.**
5. **The 24 moved copies** shift the Euclid places by 0.3 to 3 degrees and keep their motion. That mostly moves them off the thin band, so chi-square must explode (2,082 and more). It shows that the fit is sensitive, not how often an unrelated tracklet would fit. A fair count needs other real tracklets, or copies of this one with motions drawn from real tracklets near the band. The file gives nearly none near this place and date, which is itself the best evidence.
6. **Chi-square 1.7 for 30** is too low to mean anything, as the session says: the ZTF places came from one fitted orbit. The Euclid places scatter 0.01 arcsec about a smooth curve, so any orbit that takes their place and motion fits them.

## Is "seen again, measured by others, unlinked there" a fair name?

- **"Measured by others, unlinked there": fair.** The places are in the file of tracklets without an orbit, under the name ELC000Q, station 273, and no listed orbit or name was found.
- **"Seen again": not in the sense of the rules.** Rule 6 asks for a place written and pushed before the pixels or the list were opened; this was a search of a list with an orbit that was 28 arcmin loose. Rule 7 asks for a count on moved copies of the whole search; there is none that measures chance. Rules 2 and 3 (star-like, empty on other nights) cannot be checked without the Euclid images. And the object's own side has no single image at S/N 5.
- **Fair wording:** "C44: its orbit of 2020 (ZTF sums and one TESS sector) meets the unlinked Euclid tracklet ELC000Q of November 2023 in place and motion; chance by estimate under 1 in 100; a linked candidate; the Euclid places belong to those who measured them." It should not be counted with C17, C76, C73 and C35 without that line, and it should get no claim of ours beyond the link.
- A real test is at hand: the joint orbit now gives places good to arcseconds for other years. Single images at such places, pushed before they are opened, would settle it by the rules.

## Not checked

The ZTF sums; the MPC file itself and whether ELC000Q has since been linked by the MPC; the Euclid pixels; brightness of the tracklet (G 22.6 to 22.9) against the distance in 2023; listed objects at the Euclid place by position search (the session's `KNOWN.md` covers lists); the second program.

# C54 (S6 1-2 slow, 1123.2, 1110.9): review, and an update on C44

Written 25 December 2026, 04:29 to 04:40 UTC, same reviewer. **AI sessions did all of this. No astronomer has checked it. Nothing was sent to anyone.** Code: `open/code/review/c54.py`, `c54ps1.py`. Short review, light computing: I used the session's measured places and source lists (`look6.txt`) and did not measure the CFHT pixels myself.

**Verdict on C54: I agree with "open, one rule short". I would add a second reason: a faint fixed star at the CFHT place is not yet excluded.**

1. **Times.** Places and rule pushed 04:08:12; the six clear images written 04:18:24. In order.
2. **The numbers hold** (`c54.py`). Orbit from the S6 track and the ten ZTF places alone: the CFHT source lies 9.7 arcsec east and 0.5 south of it (1 sigma 17.0 x 1.6), as stated. Orbit from S6, ZTF and CFHT without S33: it passes the middle S33 row at 6.2 W, 2.0 S = 6.5 arcsec (1 sigma 21 x 1, TESS 12), as stated; the two end rows lie 23 and 24 arcsec off, with 20 arcsec of error each.
3. **Does the CFHT source move?** From the session's six places (8.5 minutes): north 0.153 +- 0.075 arcsec (predicted 0.162), east -0.079 +- 0.075 (predicted 0.011). Against a fixed star that is 2.0 and 1.1 sigma; against the prediction 0.1 and 1.2 sigma. The mover is about six times likelier than a fixed star on these numbers. **That is a hint, not proof.** The telescope followed an asteroid, so the shape cannot tell either: stars and source are trailed alike.
4. **Chance of an uncatalogued faint star.** In the session's lists the 3-sigma ellipse that was pushed (50 x 3 arcsec, about 4,350 square arcsec) holds 3 to 4 star-like sources of r 20.9 to 22.9 that are in the Pan-STARRS catalogue, and one that is not: the claimed source, r 22.0, nothing within 8 arcsec. So Pan-STARRS does list stars this faint here. In the smaller ellipse that does not use S33 (17 x 1.6, about 770 square arcsec) about 0.6 catalogued stars of that brightness are expected. If the catalogue misses a tenth to a third of them at r 22 in this crowded field (my assumption), 0.07 to 0.3 uncatalogued ones are expected there. **So a chance star is at the level of 1 in 4 to 1 in 14 before the motion, a few in 100 with it. Not excluded.**
5. **Empty in another image?** Not shown by anyone. The clouded earlier group is too shallow. I asked the Pan-STARRS picture service for the stack pictures at the place; the cut-out call returned an error twice and I ran out of time. **This is the cheapest missing check:** an r 22.0 star would show in the stack at S/N of about 10 or more. The session's count on 300 moved ellipses is not in the result text.
6. **Is S33 independent evidence?** Yes for the orbit, no for the rule. The S33 peak is a blind peak of the survey, found without the ZTF or CFHT places, and the orbit without it passes it within the errors. A chance blind peak so close in place and speed is very unlikely per peak. But it was found by searching lists (how many peaks and signals were tried is not stated), z is 7.8, and no box was pushed before. It supports that the S6 signal is a real object on this orbit; it does not support the CFHT source by itself, and the CFHT place that was pushed used S33.
7. **What would close it:** one more night of single images at a place pushed before (the orbit now gives places to arcseconds near 2018 to 2021), or a predicted TESS sector; and the Pan-STARRS stack or any other deep image at the place of 22 March 2018.

## Update on C44 (two DECam single images, 23 December 2021 and 1 April 2024)

**Yes, the verdict on the name changes.** With two single-image nights (S/N 14.1 and 23.3, each empty on two other nights, 0 of 100 moved places), one of them at a place pushed before with an error of 3.5 x 2.6 arcsec, the rules for "seen again" are met in substance, and "seen again; also measured by others (Euclid, ELC000Q), unlinked there" is now a fair name. Three lines belong beside it: (1) on 1 April 2024 the axis ratio is 1.36 against the program's 1.35, a limit that is not in the written rule; (2) the sharp place for 23 December 2021 was not pushed before the image was opened, only the wide one (26.9 x 1.0 arcsec, source 6.4 arcsec along it); (3) the pushed April 2024 place came from an orbit that held eight Euclid places, so that image tests the Euclid link too, and it passed. The second program's statement that TESS, ZTF and DECam without Euclid give the Euclid places to 0.05 arcsec, if right, makes the link to ELC000Q a predicted one; **I did not repeat that fit or look at the DECam pixels.** My earlier point stands that the 24 moved copies do not measure chance.
