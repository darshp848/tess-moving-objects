# A14: **linked**. All other Pan-STARRS images show it at the same place, not only the ones where something was found

**First version**, 25 December 2026. The A11 check is not finished; the A14 part is. Made by an AI program (Claude). **No astronomer has checked this work.** Nothing was sent to anyone.

## The clean number
Orbits through the positions of 2009 (CFHT) and 2018 (Bok) alone leave a strip on the sky for the years between. I measured the brightness along the whole strip in all public Pan-STARRS images of 2010 to 2015, and left out the five images on which the link had rested.

| Sum | Images | Highest peak, S/N | Place s, arcsec | Brightness, 1 = expected | Decoys as high |
|---|---|---|---|---|---|
| **Clean: without the five accepted images** | 77 | **13.9** | **-22.75** (accepted link: -22.85) | **0.87 +- 0.06** | **0 of 222 and 0 of 1,000** (highest 6.0) |
| All | 82 | 17.6 | -22.75 | 0.86 +- 0.05 | 0 of 222, 0 of 1,000 (7.2) |
| The five accepted alone | 5 | 10.7 | -22.75 | 0.84 +- 0.08 | 0 of 222, 0 of 1,000 (8.7) |

All three conditions of `RULES.md`, pushed before the measurement, hold: place within 1 arcsec, fewer than 1 in 200 decoys, brightness within a factor of 1.6. At the peak itself 66 of the 77 clean images have a value; in 11 it is masked. The strip searched is 210 arcsec long; the next highest place on it apart from the side of the peak has 4.4.

![Sum along the strip, and brightness by season](strip.png)

**Planted objects:** 220 false objects of the expected brightness, put into the images: 220 found (S/N 13.5 to 16.3 for the middle two thirds). A14 lies in that range.

## Is it more than a few lucky images?
Added after the first sums, not in the rules (`seasons.json`). Each group of clean images was searched alone over the whole strip.

| Clean images | Number | Peak S/N | Place s | Brightness | Decoys as high, of 222 |
|---|---|---|---|---|---|
| Season 2010-11 | 28 | 5.6 | -23.0 | 0.83 | 1 |
| Season 2011-12 | 9 | 6.8 | -23.0 | 1.20 | 1 |
| Season 2012-13 | 10 | 6.8 | -22.0 | 0.85 | 0 |
| Season 2013-14 | 14 | 8.5 | -22.5 | 0.99 | 0 |
| Season 2014-15 | 16 | 5.4 | -23.25 | 0.83 | 21 |
| Without the three nights that hold accepted images | 71 | 12.8 | -22.75 | 0.92 | 0 |
| Every second image; the other half | 39; 38 | 10.8; 8.8 | -22.75; -22.75 | 0.89; 0.85 | 0; 0 |

The filters g, i, z and y also peak there when taken alone. The r images do not: without the accepted ones the best place is not covered well enough, and the search goes elsewhere. At the place itself r gives S/N 5.6. No single night matters: without any one of them the clean sum stays at 12.9 or more.

## What this means
- An object of the right brightness moves along one orbit that passes through 2009, all five seasons from 2010 to 2015, and 2018. The link does not rest on picked noise.
- The five accepted images show the object with 0.84 of the expected brightness. By this measurement they are not too bright. The second image of 24 October 2012 gives S/N 2.8 where 4.5 is expected: low by 1.7 sigma, which is normal among 77 images.

## Doubts and limits
- **I knew earlier results.** Other sessions had measured many of these images near the accepted place, and I had read their numbers before I wrote the rules. Nobody had picked the images for this sum, but it is not true that nobody had looked at them.
- **The strip has a second freedom** (t, up to 1 arcsec sideways). The best of nine values was taken, for A14, decoys and planted objects alike. This lifts the whole curve by about 1. At fixed t the decoys average 0.04 with a scatter of 1.07, as they should.
- **33 of the 115 listed images were not used.** 32 of them have no good pixel anywhere on the strip (`code/unused.py`). One (z, 27 August 2013) shows the place but has too few clean stars for the rule. In 11 of the other 82 the peak itself is masked (chip gaps, defects or a star). None was dropped there for being too bright or too faint.
- **Expected brightness** rests on the CFHT and Bok r magnitudes and on assumed colors in g, i and y; a change of brightness by rotation is not known. Season 2014-15 is low at the common place (0.63 +- 0.15).
- **A small error of mine in the rules:** the CFHT r magnitudes of 2009 average 22.75, not 22.72 (the reviewer saw it). This moves the expected brightness by about 1 percent. Nothing was changed.
- Planted objects have the star shape of the same image and no error in the sky tie, so they are a little easier than a real object.
- The stack used to remove fixed stars holds a little light of the object itself; this is allowed for, not measured.
- The test says that the detections belong to one object. It does not say that nobody else knows it.

## Reviewer
A second AI session, on the Fable model, had data and code, not the result. It wrote its own photometry and sum (`review/REVIEW.md`) and opened my numbers only after its own were written.
- **Its verdict: linked.** Clean peak 13.7 at s = -22.75, brightness 0.91 +- 0.07. Decoys: 0 of 112, 0 of 1,000, and 0 of 1,000 with each night slid along the strip.
- Its own orbit program gives the same places to 0.0001 arcsec.
- The rule that drops outliers does not make the peak: with a symmetric rule or none it is the same.
- It planted no objects of its own. Both of us used the same images, stacks and brightness scale.
- It says that 33 images have no pixel on the strip; by my count it is 32.

## One comparison, not part of the test
The three accepted positions of January 2021 lie within 0.4 arcsec of the orbit at the peak (s = -22.75, t = +0.1), which was found without them (`code/later.py`).

## Not done
- **ZTF images of 2018 to 2024.** The archive (irsa.ipac.caltech.edu) reset or timed out all but one of about 30 requests between 01:19 and 01:31 UTC, so I stopped. The public storage bucket of ZTF holds no single images. The years after 2018 were therefore not tested here.
- No other archive was searched (only Pan-STARRS). A rotation of the object was not looked for.
- The second job, A11 against known objects: running.

## Files
Rules `RULES.md`; every image with expected and measured brightness `IMAGES.md`; list made before any image was opened `ps1_all.json`; depth of each image `quality.json`; all sums and decoys `sums.json`; planted objects `planted_1.0.json`; orbit family `family.json`; programs `code/` (order: family, list_ps1, get_ps1, quality, accepted, search measure, search sum, plant, seasons, table).
