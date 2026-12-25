# The 64 open signals: result

Session open-1, 25 December 2026. AI sessions did all of this. **No astronomer has checked it.** Nothing was sent to anyone.

**Three of the 64 are now seen again:** C17, C73 and C76, called A33, A34 and A35. No list we read holds them; that does not show that nobody has found them. {KNOWNLINE}

{COUNTS}

- **Seen again:** single images of several nights, at least one of them at a place written and pushed before, on one orbit with the TESS track. Rules: [RULES.md](RULES.md).
- **False:** not a steady point of light. Either deep images do not show it where planted stars of its brightness are found, or a second look at the TESS frames shows star residue or the light of listed asteroids.
- **Open:** nobody can tell from what we could look at. "Probably false" and "weak trace" are said where they apply.

## The three
| | Signal | Distance and orbit | Seen | Tie to TESS | Weakest point |
|---|---|---|---|---|---|
| **A33** | C17 | 7.0 au from the Sun; orbit 15.2 au, tilted 20.3 degrees: a Centaur | 11 images, 7 nights, October 2018 to March 2019 | the orbit from the images alone passes 1.8 arcsec from the TESS track | five months, one camera, one TESS sector |
| **A34** | C73 | 5.1 au from the Sun; orbit about 15.7 au, tilted 19.0 degrees; comet-like orbit, no coma or tail seen (light within 3 arcsec: under half more than a star at 3 sigma) | 6 images, 3 nights, 30 January to 7 February 2021 | one night predicted to 1.6 arcsec, source 0.5 arcsec away | **the weakest of the three:** only 8 days, 57 days after the sector; a test at Mt Lemmon missed (S/N 2.3, rule 3) |
| **A35** | C76 | 27.6 au from the Sun; orbit 44.0 au, tilted 19.4 degrees | 11 images, 11 nights, June 2019 to September 2024; TESS S107 (S/N 6.3), and S1 with 5.94 just under our limit | the orbit from the images alone passes 3.7 arcsec from the TESS track | one ground camera |

A second program, written blind, found all three with the same orbits ([second/SECOND.md](second/SECOND.md)). A reviewer on the Fable model tried to break them; all three stand, with corrections that are now in the pages ([REVIEW.md](REVIEW.md)). Places: [positions.json](positions.json). Pages: [C17](C17.md), [C73](C73.md), [C76](C76.md).

**Chance.** The search near the sector alone would not be enough for C17 and C73: moved clouds often give a chain of three sources too (143 of 300 and 78 of 100). With the predicted images the chance is 0.004, 0.001 and under 0.003. These are products of steps, not one count of the whole search as the rule asked.

## The strongest of the rest
- **C56:** a double source, two equal stars of light 1.5 arcsec apart, on 7 and 11 September 2018 in four images, 2.8 arcsec from the TESS track. Found by worker C of the main run. If it is one object, it is a wide pair about 40 au away. It lacks a predicted night; no further image holds the place. TESS S30 gives S/N 5.0, not enough.
- **C39:** star-like, with weak light in two neighbouring sectors on one orbit, but nothing in CFHT images.
- **C70, C74:** hold on a separate cleaning, star-like, no asteroid light. No camera image exists for them.
- **C79:** two camera nights fit, but later tests at the predicted places failed.

## What went wrong on the way
- The first check against known objects called C28 unlisted. It was not: a program had dropped all orbits with e of 1 or more. We found the comet again in TESS, ZTF and DECam before we learned that Frank Liao had listed it.
- The orbit cloud left out part of the radial speeds until 00:57 UTC. The verdicts from before were checked again with the repaired cloud; none changed.
- Some predicted images do not count by their own rule. Each page lists them.
- The rule on light lent by asteroids was written after the numbers of the S46 1-4 signals were known.

## Not done, or not reachable
- `astroarchive.noirlab.edu` resets every connection, so DECam images outside the Legacy Surveys were not seen. Data Lab's tables were overloaded for most of the night; the NOIRLab catalogue was checked for exposures up to Sector 19 only.
- ZTF covers only the northern signals and reaches V 21.5 to 22: most are fainter.
- For 27 signals no deep camera image near the sector exists in the lists we could search.
- Position services for images after September 2024, Mt Lemmon and Pan-STARRS single images of these dates were not searched.
- No observation was made for this work, and the second program was given the places.
