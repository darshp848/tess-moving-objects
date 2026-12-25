# The 64 open signals: result

Session open-1, 25 December 2026. AI sessions did all of this. **No astronomer has checked it.** Nothing was sent to anyone.

**Six of the 64 are now seen again:** C17, C73, C76, C25, C35 and C44, called A33 to A38. One of them, C44, was measured before us by others (Euclid tracklet ELC000Q, not linked to an object in the file). For the other five no list we read holds them; that does not show that nobody has found them. {KNOWNLINE}

{COUNTS}

- **Seen again:** found on nights or in sectors other than its own, at least one of them at a place written and pushed before, on one orbit with the TESS track. Rules: [RULES.md](RULES.md).
- **False:** not a steady point of light. Either deep images do not show it where planted stars of its brightness are found, or a second look at the TESS frames shows star residue, the light of listed asteroids, or nothing.
- **Open:** nobody can tell from what we could look at. "Probably false", "weak trace" and "pointer" are said where they apply.

## The six
| | Signal | Distance and orbit | Seen | Weakest point |
|---|---|---|---|---|
| **A33** | [C17](C17.md) | 7.0 au from the Sun; a 15.2 au, tilt 20.3 degrees | 11 single images, 7 nights, October 2018 to March 2019 | five months, one camera, one TESS sector |
| **A34** | [C73](C73.md) | 5.1 au; a about 15.7, tilt 19.0; comet-like orbit, no coma or tail seen | 6 single images, 3 nights, 30 January to 7 February 2021 | **the weakest:** only 8 days, 57 days after the sector; a test at Mt Lemmon missed (S/N 2.3, rule 3) |
| **A35** | [C76](C76.md) | 27.6 au; a 44.0, tilt 19.4 | 11 single images, 11 nights, June 2019 to September 2024; TESS S107 (S/N 6.3) | one ground camera |
| **A36** | [C25](C25.md) | 6.3 au; a 13.8, tilt 11.0 | TESS S46 (S/N 8.2); 5 January 2022, sum of 48 images (S/N 16.5); five weaker nights | **no single image shows it**, only sums of images; seven weeks |
| **A37** | [C35](C35.md) | 19.0 au; a 29.8, tilt 30.1 | 7 single images, 5 nights, September 2017 to September 2022; ZTF sums; TESS S58 (S/N 10.3) | the best supported; by the letter of one rule (a pair of images a night) only 2017 passes |
| **A38** | [C44](C44.md) | 6.2 au; a 10.1, tilt 21.6 | 2 single images, December 2021 and April 2024; ZTF sums; **159 Euclid places by others**, November 2023 | the picture of April 2024 is a little long (1.36 against my 1.35) |

A second program, written blind, found {SECOND} ([second/SECOND.md](second/SECOND.md)). A reviewer on the Fable model tried to break them; all stand, with corrections that are now in the pages ([REVIEW.md](REVIEW.md)). Places: [positions.json](positions.json).

**Chance.** For C17 and C73 the search near the sector alone would not be enough: moved clouds often give a chain of three sources too (143 of 300 and 78 of 100). With the predicted images the chance is 0.004, 0.001 and under 0.003 for C17, C73 and C76. These are products of steps, not one count of the whole search as the rule asked. For C25, C35 and C44 the counts of each step are on their pages; no single number for the whole search was made.

## The strongest of the rest
- **C54: found again, but one rule short.** {C54LINE}
- **C50:** {C50LINE}
- **C56:** a double source, two equal stars of light 1.5 arcsec apart, on 7 and 11 September 2018 in four images, 2.8 arcsec from the TESS track. Found by worker C of the main run. If it is one object, it is a wide pair about 40 au away. It lacks a predicted night; no further image holds the place. TESS S30 gives S/N 5.0, not enough.
- **C39:** one night at Mt Lemmon shows a moving source with the right motion near the right place, seven times. Eight other nights and CFHT do not.
- **C47, C57:** pointers from sums. For C47 the predicted test failed; for C57 it could not be made.
- **C68, C5, C4, C74, C70, C75:** hold on a separate cleaning of the TESS frames, star-like. No camera image deep enough exists for them in the lists we searched.
- **C79:** two camera nights fit, but later tests at the predicted places failed.

## What went wrong on the way
- The first check against known objects called C28 unlisted. It was not: the list builder read tables only, and this orbit stands in the text of a page. We found the comet again in TESS, ZTF and DECam before we learned that Frank Liao had listed it. All 64 signals were checked again with the mended lists.
- Tracklets measured from spacecraft were first compared as if seen from the Earth. This was mended for the signals with an orbit, not for the others: a Euclid tracklet could have been missed there.
- The orbit cloud left out part of the radial speeds until 00:57 UTC. The verdicts from before were checked again with the repaired cloud; none changed.
- Some predicted images do not count by their own rule. Each page lists them.
- Two rules were written late: the one on light lent by asteroids, after the numbers of the S46 1-4 signals were known; and the one that lets 48 images of one night count as one picture (C25), just before that night was opened.
- For C44 the sharper place for December 2021 was not pushed before the image was opened; a wider one was.
- For some minutes the TESS loaders sent 10 to 16 requests at once to one host; the limit is 8.

## Not done, or not reachable
- `astroarchive.noirlab.edu` resets every connection, so DECam images outside the Legacy Surveys were not seen. Data Lab's tables were overloaded for most of the night; the NOIRLab catalogue was checked for exposures up to Sector 19 only.
- ZTF (to V 21.5 to 22.5 in sums) and Mt Lemmon (to about V 22.4) were summed for northern signals only, and not for all: [ZTF.md](ZTF.md), [LEMMON.md](LEMMON.md).
- CFHT and other CADC images of other years can be searched only when an orbit is known. That was done for C25, C35, C44, C47, C50, C54 and C57, not for the first three. For C47 five CFHT images of January 2019 were listed and three loaded, but no result was read, because its orbit had failed by then.
- Position services for images after September 2024 and Pan-STARRS single images were not searched.
- 28 signals were not reloaded from the TESS frames ([TESS.md](TESS.md)).
- No observation was made for this work, and the second program was given the rounded places.
