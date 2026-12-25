# Rules for the 64 open signals (session open-1)

Written 2026-12-25 00:19:41 UTC (machine clock), before this session opened any image. The old notes were read first (`OBJECTS.md` group C, `FOLLOWUP.md`, `mpc/RULES.md`), so I knew which signals had failed a test before. Up to now this session has read only peak lists, rebuilt the sky tracks from them (`open/code/tracks.py`, ends within 0.5 pixel of the saved ones) and asked a table which images exist. No astronomer has checked this work. Nothing is sent to anyone.

## Words
**Cloud:** all bound orbits, forward and backward, that pass the TESS track within its error (12 arcsec per point, 15 below z 9). **Look:** one search of one written set of images or one TESS sector with one rule. **Night:** all images of one telescope in one night.

## What makes a signal false
Any one of these. The first two need a test that shows that a real object would have been seen.
- **F1. Missing in deep images.** Copies of a star with the brightness TESS gives (V from the peak file, r = V - 0.2, i = V - 0.4, g = V + 0.5, z = V - 0.5), made **0.7 mag fainter**, are planted at places of the cloud in the real images and go through the same search. If less than 5% of the cloud is left as "off the image or not recoverable", all images of the written set together, and no source fits, the signal is **false** as a steady point of light. 5 to 20%: **probably false**, counted as still open. A comet-like spread-out source is not excluded by F1; for signals wider than a star this is said.
- **F2. Missing in a second TESS sector** (neighbouring sector or later). At least 95% of the cloud on good pixels, copies planted in the raw frames at the brightness of the first sector less 0.5 mag come back in 95% of cases, and nothing at S/N 5 or more fits.
- **F3. Made by the detector or by starlight.** On a reload of the first sector with a separate, simple cleaning: the summed picture is wider than 1.6 times a star of the same chip in either axis, or the light comes from one place on the chip (a bad column, a row or column strip, the edge, a star brighter than T 11 within 3 pixels of the path), or taking out the bins in which a known asteroid brighter than V 15 or such a star is within 5 pixels lowers S/N to under 5, or one half of the sector shows less than 35% of the flux of the other at more than 3.5 sigma difference.
- **F4. Not there on a reload.** The separate cleaning gives S/N under 4 on the best path within 2 pixels, where copies of the same brightness planted beside the path give 6.5 or more in 95% of cases.
- **Field with too many signals.** In a field where the count of unexplained forward peaks over 7.5 is more than 10 (S46 1-4: 40 forward, 1 reversed), a single peak carries little weight. That alone does not make it false. It needs F1 to F4 or stays open with this reason.

## What counts as known to others
The published orbit or place of a listed object agrees with the track: within 30 arcsec and 1 arcsec/day at mid-sector for a good orbit; for a short-arc orbit, one orbit must fit its published positions and the TESS track (chance at least 0.01) while three controls moved by 0.5 degrees fail. Agreement of elements alone is "probable" and is named as a doubt. Lists: MPCORB of today, JPL (asteroids and comets), MPC isolated tracklets, SkyDex, arXiv 2611.14330v6 (OrbitSift), the reported lists that worker D's tool holds.

## What counts as seen again
All of these:
1. **Two nights** with single images at S/N 5 or more, or **one such night and a second TESS sector** (S/N 6 or more) at a place written and pushed before.
2. Star-like: width 0.7 to 1.4 of the stars of the chip (below S/N 8 the range of planted copies). Not on a masked pixel, not a cosmic ray, 10 pixels from an edge.
3. Nothing (under 3.5) at the same places on two other nights deep enough, or in a deep catalogue (then marked "catalogue only").
4. One orbit through the first sector (10 arcsec per axis) and all places (0.2 arcsec): chi-square chance at least 0.01.
5. Brightness: within 1.0 mag of what TESS gives, in every image.
6. **At least one of the nights or the second sector was predicted**: orbit fitted without it, place and error pushed before the pixels were opened, source inside the 3-sigma region.
7. **Chance under 1 in 100 for the whole search of that signal:** the full search, all looks and all choices included, is run on at least 100 copies of the cloud moved by 0.5 to 10 arcmin in the same images; the number of copies that also give a success, plus one, over the number of copies plus one. The TESS first sector stays fixed relative to the cloud.
8. A second program, written by a session that gets only image names and rounded places, finds the same nights. A reviewer on the Fable model tried to break it.
One night alone, or two nights that fail 6 or 7: **"weak trace"**, and the signal stays open.

## Looks allowed, and false matches expected
- Per signal at most **three looks**: (1) images within 60 days of the sector (75 if there are none), (2) one neighbouring or later TESS sector, (3) with a better orbit, images of other years. A look repeated after a mended fault counts as the same look, and the fault is written down.
- Sums of ZTF images count as a look too. Alone they never make a success under rule 1; they can only point to a place for single images.
- 64 signals at a limit of 1 in 100 would give at most 0.6 false successes in all if every one were searched to the limit. With rule 6 on top I expect under 0.1. Weak traces: about one false one per ten signals searched is expected near the ecliptic, where unrelated asteroids are many. They are not successes.

## Tests of the chain before it is used
- Two known distant objects of V 21.5 to 22.5: their track is taken from JPL, blurred by the errors above, turned into a cloud and followed by the same programs without the known place. They must pass rules 1 to 7.
- Ten empty places: tracks of the same kind at random places in the same fields. None may pass; the number of weak traces is written down.
- If a control fails, the reason is found first. No verdict F1 or F2 is given by a program that did not find its control.

## Order of follow-up
In `open/ORDER.md`, written from the TESS records and image lists only, pushed before any outside image is opened.

Any later change is a dated line below this one.

## Dated changes
- **2026-12-25 01:43 UTC, F5, light lent by asteroids.** On the reload, all hours in which any listed asteroid of V 15 to 24 is within 3 pixels of the path are left out. The signal is false if the S/N falls under 4 and to less than half of what a steady source of the same flux would keep. **Written after the numbers of the eight S46 1-4 signals were known** (the idea came from C40), so for C51 and C65, which no older rule catches, this is a rule after the fact. For all signals reloaded later it is written before.
- Same time, notes on how rules were used. The width rule: my program also asks for an axis ratio of at most 1.35 (1.9 below S/N 8). That was not in the written rule; it only ever threw sources out (C76, 3 July 2023 and 3 June 2019). "Two other nights deep enough": where only one other night was usable in look 1, it was accepted; the final places of the successes have at least two. C56 has a rule of its own for double sources (open/pred/C56.md). F1 multiplies the losses of different images as if they were independent; for images of one night this is too kind, and then the best single image counts.
- The orbit cloud was repaired at 00:57 UTC (radial speed, see open/TESS.md). The F1 verdicts are computed again with the repaired cloud before the final version.
- **2026-12-25 02:04 UTC, more looks.** A signal that has already passed as "seen again" may get further predicted tests (C76 in TESS S107 and S1). Each is reported, pass or miss; none can turn a failure into a success. C28 gets a second TESS sector as its second look; it may be a comet, so a spread-out picture is no reason to reject it there.
- **2026-12-25 02:55 UTC (written here at 04:32), C25:** the 48 one-minute images of one telescope within 78 minutes on 5 January 2022 count as one picture under rule 1. The rule was pushed with the prediction in `pred/C25.md`, seconds before the first cut-out was loaded. Sums over several nights stay excluded.
- **2026-12-25 03:35 to 04:08 UTC, looks:** when an orbit from ZTF sums existed, images of other years were searched step by step (C35, C44, C50, C54), each step with its place and rule pushed before, except for C44 on 23 December 2021, where only the wider place was pushed. Steps along one orbit are counted as one look. C50 had three looks at the Bok and Mosaic images and passed none.
- **2026-12-25 04:32 UTC, C54 stays open.** The CFHT source at the pushed place fails rule 7 (12 of 100 moved regions, counted at 04:33), and the peak in a second sector was found, not predicted. The rule is not changed for it.
