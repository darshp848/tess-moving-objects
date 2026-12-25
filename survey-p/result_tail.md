"Fwd" counts tracks as real objects move, "rev" the same search along reversed tracks. The last column is estimated from planted objects of V 20.5 in each field, with the formula of `results/checks/depth_by_field.py`; the two tests with a full set of planted objects gave 0.4 mag less (S42 1-2 slow) and 0.1 mag more or less (S43 1-3). S42 1-2 failed its test and is not well searched.
- Fast, 14 pixels a day and more: faint asteroids lift the forward count, so the reversed count is not a fair measure there. The 255 forward peaks of S43 2-4 are a cloud of Jupiter Trojans: 206 matched, one probably, 36 with asteroid light on the track, 12 unexplained (six of these move like Trojans).
- All peaks of 7.5 or more, with place, motion and match: `peaks.csv`.

**Known objects found blind** (sound orbits, beyond 4.5 au, 20 days or more on the chip): slow, down to V 22: @SLOWREC@. Fast, down to V 22, without S43 2-4: @FASTREC@. In S43 2-4: 125 of 145 Trojans brighter than V 21.5 (@TROJ@), 38 of 80 at V 21.5 to 22.

## P4: seen again from the ground
A faint body beyond Neptune. First peak: Sector 83 camera 1 chip 3, slow, x 2014.0, y 1917.3, z 8.5 (18 September 2024: RA 347.50, Dec +14.70).

| | |
|---|---|
| Orbit, 2015 to 2025, heliocentric at JD 2460571.5 | a 41.615 au (41.606 to 41.626), e 0.0813, tilt 31.044 deg, closest approach 38.23 au; 44.2 au from the Sun in 2024. Errors are formal and too small |
| Single images | DECam: 29 October 2015 (S/N 6), 21 July 2017 (two images, 12 to 19), 25 July (9 to 17), 21 August (10 to 13), 22 August 2017 (14, second program only), 26 August 2024 (8 to 10). About G 22.3 to 22.8 |
| Places written and pushed before the look | the 2015 and 2017 images of the first program (`follow/P4r3/places.json`, `places_b.json`); the reviewer checked the times |
| Weak support | Mt Lemmon, 2023 to 2025: single nights of S/N 3.5 to 5.6, 17 when 18 nights are added |
| Second program | same places within 0.22 arcsec; its orbit from DECam alone: a 41.612 au |
| Nothing there on other dates | up to seven other DECam images for each place, all under S/N 1.8 |
| Chance, on shifted copies of the 2017 search | @COPIES@ |
| Review by Fable | could not break it (`follow/P4review.md`). It said "linked candidate" because the shifted copies were not yet counted; they were counted after it |
| Known? | @KNOWNP4@ |

**Doubts**
- The first step was weak. The 2024 DECam spot alone means little (0.6 such spots by chance in its region), and the test that linked it to Mt Lemmon was thought of after the spot was seen. The images of 2017 are what carries the case.
- **TESS Sector 56 did not pass:** S/N 2.3 where 4.5 was expected.
- The shifted copies were made after the real result was known. The second program and the reviewer knew where to look. All programs use the same images and the same star list.
- The second program set itself a stricter limit (fewer than 1% of random places as bright). Five of its seven images pass it; 29 October 2015 and 21 August 2017 have 1.5%.
- One TESS sector only. The 2015 image alone would not count for much.
Positions: `follow/P4r3/positions.json`. Places for 2027: `follow/P4r3/places_2027.md`.

## P1: linked in two TESS sectors, but not there in ground images
| | Sector 83 (September 2024) | Sector 70 (September and October 2023) |
|---|---|---|
| Chip, place, z | 1-4 fast (1539.9, 144.3), z 11.0 | 1-3 fast (706.3, 1273.3), z 11.5 |
| Sky, mid-sector; speed | RA 0.618, Dec +9.406; 13.4 px/day | RA 343.176, Dec +0.986; 10.5 px/day |
| V, on the pipeline's scale (about 0.45 too faint) | 21.8 | 22.1 |
| Shape | point, all eight parts positive | point, seven of eight parts positive |

- **Written before the look:** the box in Sector 70 was pushed at 02:36 UTC; the field was searched at 05:18 to 05:30. The peak lies in it. One bound orbit takes both sectors: probability 0.91, brightness ratio 0.92 of the expected. Chance links from shifted forward and reversed peaks: 0 in 65,200 tries (about 75 reached the orbit step). The linked peak itself, moved by 100 to 400 pixels, still links in 3.5% of tries: the test is strict in speed and loose in place along the band.
- **Orbit from TESS alone:** a about 19.3 au, e 0.57, tilt 7.6 deg, closest approach 8.4 au, 9.2 au from the Sun: a Centaur, if both peaks are one body. @P1ORBIT@
- **Second code, raw images:** Sector 83 S/N 12.4, above all 2,680 shifted paths. Sector 70: @P1S70@
- **Against it: three Mt Lemmon nights inside Sector 83 show nothing** where S/N 8 to 16 was expected. A known object of like speed and brightness shows there. A source up to 5 arcsec wide is excluded as well; one 20 arcsec wide, like a comet's haze, is not. @P1GROUND@
- **Sector 55** (August 2022): not seen, but it should reach only S/N 1.7 in those rows, so this says nothing.
- **Known?** @P1KNOWN@
- S70 1-3 was added as a second look; its light check (0.71) is below our limit, and it is not a test of the field rule. Faint asteroids are many in that field: 77 fast forward peaks, 55 of them known, one probably known, 19 with asteroid light on the track.
- A reviewer (Fable) tried for a short time and did not break the link (`follow/P1review.md`). Its words: "linked candidate in TESS, not seen from the ground". **Status: a link between two TESS sectors that the ground contradicts.** Still possible: a wide glow, or something inside TESS. It is not a reflection at a fixed distance from Saturn, which moves almost like it: the offset between the two is 13.9 and 9.3 deg in Sector 70, and 19.4 and 10.6 deg in Sector 83. Inside Sector 83 P1 also drifts 15 pixels across Saturn's path.

## The other unexplained peaks
| | Peak | z | What was done | State |
|---|---|---|---|---|
| P5 | S83 1-4 slow (1674.9, 525.8), 3.6 px/day, 38 to 55 au, V 22.0 to 22.8 | 7.7 | @P5@ | open |
| P6 | S83 1-4 fast (358.2, 551.6), 11 px/day | 8.0 | @P6@ | open |
| P7 | S43 1-1 fast (427.4, 1231.0), 15 px/day | 8.4 | @P7@ | open, doubtful |
| P8 | S44 1-4 fast (1379.8, 306.6), 16 px/day | 8.1 | @P8@ | open, doubtful |
| - | S70 1-3 slow, (1772, 1938) and (1787, 1940), two parts of one patch; fast (1569, 179) | 7.9 to 8.4 | pictures only | open, probably residue and noise |
| P2, P3 | S42 1-2 fast (1747, 1090) and (1774, 1342) | 8.0, 8.0 | pictures only; field spoilt by scattered light | open, probably noise |
| - | S42 1-2 fast (1547, 613); S43 1-1 slow (793, 256); S43 2-3 slow (1994, 868), (1996, 825) | 7.6 to 8.0 | half of the sector empty, or residue at the chip edge | false |
| - | S44 1-4 fast, three peaks in rows 242 to 245 | 8.2 to 13.2 | place and motion of the planet Uranus and its smear | false |
| - | S43 1-4 fast (1519, 423); S82 1-4 fast (1478, 156) | 7.5, 7.6 | not followed | open, weak |
| - | S43 2-4 fast, 12 peaks | 7.6 to 9.3 | not followed; probably unlisted Trojans, listed ones with poor orbits, and noise | open |

**A8, a candidate of the main run, turned up blind** in S44 1-4 (412.4, 1483.7), z 11.9, 2.7 pixels from its old orbit. The main run had already seen it in the same images with a sum at a known place, so this is the same light. But this time the search was not told where to look.
**GCT0088** of G. Cerati (OrbitSift) turned up blind in S43 2-4, z 8.8. The find is Cerati's.

## What was not checked
- Lists that their authors hold back, MPEC texts, tracklets before 2010. The Legacy Surveys catalogue answered with errors.
- ZTF gave almost no answers tonight, and the NOIRLab archive none. No outside images were opened for the peaks marked "not followed".
- Peaks between z 6.5 and 7.5 were not linked to other sectors.
- Slower than 1 or faster than 18 pixels a day, and backward orbits, were not searched.
- 200-second fields: @DEEPTEST@
- @SKIPPED@

## Next steps
1. Somebody who measures such objects should look at the DECam images of P4 (`follow/P4r3/P4_decam_2017.png`, `follow/P4second/decam_stamps.png`). **Then the owner decides** whether to report it.
2. P1 needs one deep image. @P1NEXT@
3. The rest of Sectors 82 and 83 (S83 1-1, 1-2, S82 1-1): fresh sky, little scattered light, no Trojan flood.
