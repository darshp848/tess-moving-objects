# Rules of session three-1: A33, A34, A35

Written 25 December 2026, 02:35 UTC (machine clock), before this session opened an image or compared a list. Seen so far: the notes, places and orbits of `open-1`, and the image lists it used. Its images of these objects are known; these rules are blind to everything outside that. **AI programs do all of this. No astronomer has checked it. Nothing is sent to anyone.**

## Orbits used
Fitted again from `open/positions.json` (branch `open-1`) with `three/code/ours.py`: A33 and A35 from the images alone, A34 from the images and the TESS track (30 arcsec per point), because its images span 8 days. 1-sigma long axis of the place (arcsec), early orbit:

| | 2000 | 2008 | 2011 | 2014 | 2017 | 2021 | 2023 | 2026 |
|---|---|---|---|---|---|---|---|---|
| A33 | 8 | 16 | 20 | 21 | 10 | 6 | 13 | 21 |
| A34 | 2,700 | 2,500 | 2,400 | 2,200 | 1,700 | 3 | 1,000 | 1,800 |
| A35 | 4 | 2 | 1.3 | 0.7 | 0.3 | 0.05 | 0.04 | 0.2 |

## Job 1: known objects
`identity/RULES.md` on branch `identity-3` with its dated entries, unchanged: same lists, limits, decisions, chance counts and known answers. Named changes, all additions:
- Objects A33, A34, A35. The lists that change are read again today.
- **A34, wide screen.** Where S is over 1 degree the old screen says nothing. So for A34 every tracklet and every position of an unnumbered object or comet is also tested against the error region itself: inside 3 sigma along the long axis and 3 sigma + 60 arcsec across it, after refitting, with the motion limit as before. Every one kept gets the joint fit. The same is counted on 100 moved copies.
- **A34, comets.** All comets (periodic, lost, single-apparition, and those marked D/ or X/) are compared by orbit plane, q, and direction of perihelion: listed if the planes are within 5 degrees and q differs by less than 0.5 au. For each listed one: joint fit if positions exist. A comet's own forces can move it, so for comets a miss by less than 1 degree at the perihelion nearest to 2020 is "not decided", not "different".
- The orbit fitted after job 2, if better, is run through the same screens again.

## Job 2: images of other nights
`arcs/RULES.md` on branch `arcs-1`, "A position is accepted only if" 1 to 9 and "The arc is called longer only if" a to c, unchanged. In addition:
- **Before an image is opened** its name, the place, the 1-sigma ellipse and the expected S/N stand in `three/pred/` and are pushed. Names of sources in public catalogues count as opened images.
- Search region: 3 sigma with errors made twice as large, at least 1.5 arcsec. A34: 3 sigma with errors made 1.5 times as large, because the TESS track is in the fit and the region is already wide.
- **A test counts as passed** if exactly one source passes rules 1 to 6 in the region, its magnitude is within 1.0 of the expected, one orbit fits all (chance at least 0.01, nothing over 3.5 sigma), and at most 1 of 100 moved regions passes the same test. If the count of moved regions is higher, two images on different nights are needed that fit one orbit, with at most 1 of 100 moved regions holding such a pair.
- Step by step: nearest dates first, then a new fit, then the next.
- Expected magnitude: from the measured ones, moved by 5 log (r delta), slope 0.05 mag per degree of phase. Images with an expected S/N under 3 are listed, not opened.

## Sums along the uncertain direction
Only for images too shallow one by one. Rules of `a14-blind/RULES.md`: decoy tracks (300, moved as a whole by 8 to 60 arcsec), planted objects in the same images, one free number (place along the long axis, -4 to +4 sigma, steps of 0.4 arcsec or less). **Seen** if the best sum is S/N 6 or more, higher than all 300 decoys searched the same way, brightness within 0.5 mag of the expected, and both halves of the images at S/N 2.5 or more at the same place. A sum gives no position to report.

## Job 3
Pass rules of `tasks/mpc-final.md`, unchanged. A position counts only if two programs measured it separately and agree within 0.15 arcsec per axis and 3 combined errors.
**Coma:** in every image with S/N 9 or more and usable stars, the light of the object in a ring 1.5 to 3 times the star width, minus that of at least 15 stars scaled to the same peak, summed over images. "Coma" if positive at 4 sigma in the sum and at 2 sigma in two images each; otherwise a 3-sigma limit as a fraction of the light and as a magnitude.

## Words
"Not in the lists named" means only that: not found in those files on this date. Changes to this file come as dated lines below.
