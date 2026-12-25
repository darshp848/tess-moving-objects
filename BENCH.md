# Our programs against public ones

Session `bench-1`, 24 December 2026. **An AI session did this work and wrote this page. No astronomer has checked it.** A second AI session looked for unfairness to the outside programs; its points changed several results (`bench/review/`). Rules, written before the tests, and every later change: `BENCH-RULES.md`. Nothing was sent to anyone.

## What this means for the objects already published
1. **No position and no orbit was found to be wrong.** Three programs (ours, layup, find_orb) get the same orbit for A1 and for the nine objects in the final report files. Our position errors and orbit errors are honest on known objects. This does not test whether all positions of an object belong to one body.
2. **Weaker than it may sound: the reported positions alone do not say well where A11 and A14 are now.** In April 2027 the place is good to about 146 and 130 arcsec (one sigma); A13 6, A19 3.4, the others under 1.
3. **How faint the slow search reaches: `FINDINGS.md` holds for ordinary fields, not for crowded ones.** It gives V 22.1 for half of the known objects. Of objects planted by us at our limit of 7.5, half are found at about V 21.7 in the ordinary field and 21.1 in the crowded one. These were planted as V minus 0.65 in the TESS band; the slow known objects are redder (0.94), which moves the figures to about 22.0 and 21.4. At V 22 as planted, 20 of 60 were found in the ordinary field and none in the crowded one. Two fields only.
4. **Our search is not a better idea than the public one.** Its lead over KBMOD comes from one step: we measure the noise along random tracks. With that step added, KBMOD finds as many.

## Results
"Better" needs a margin written down before and a 95% range that leaves out zero. Otherwise it says "no difference shown", and we keep ours.

| Task | Ours | Outside program | Numbers that decide | Winner | Taken over? |
|---|---|---|---|---|---|
| **Orbits** (path around the Sun from a few positions) | orbit program of the position reports | layup 1.1.0; find_orb; JPL as the answer | 69 sparse sets of real positions of 14 known objects: typical miss on left-out nights 0.41 arcsec for all three. 138 sets with known noise: 0.23 for all. True places inside our 68% and 95% limits: 67.8% and 95.0% of 500 | no difference shown | as a check: `bench/orbits/outside_check.py` runs layup on any position file |
| **Positions** in single camera images | the two measuring programs behind A24 | SExtractor + PSFEx + SCAMP | 94 images of asteroids, V 21 to 23. Scatter 0.043 and 0.039 against 0.046 arcsec. Inside the stated error 70% and 71% (68% is right); outside 66% | no difference shown | as a third opinion: `bench/positions/outside.py` |
| **Search** (adding up images along a guessed motion) | `search/` | KBMOD, no graphics card | Planted objects of V 21 to 22.5 found, of 180, at the same number of false signals: ordinary field 88 against 77 (its better setting) or 69 (default); crowded 37 against 11 or 5. With our noise step in KBMOD: 88 and 40 | ours over the default; over the better setting no difference shown in the ordinary field; the lead in the crowded one hangs on one corner | no |
| **Star removal** | `search/clean.py` | TESSreduce, TGLC | S/N (signal over noise) of the same planted objects, ours = 1. Ordinary field: TESSreduce 0.34, or 0.49 with its orbit option, TGLC 0.38. Crowded field: 0.30, 0.42 and 0.39 | ours | not alone; see next row |
| Star removal, **extra test**, not in the rules: TGLC first, then ours | ours alone | TGLC + ours | Typical S/N, ours = 1 (95% range). First planted objects: ordinary field 1.07 (1.03 to 1.27), crowded 0.93 (0.80 to 1.29). Fresh ones: 1.08 (0.98 to 1.26) and 1.00 (0.88 to 1.24). **New field, new rule written before it was loaded:** gain per object 1.084 (1.049 to 1.120), limit 1.05 | TGLC + ours, narrowly, in ordinary fields; crowded fields open | yes, for second looks at single objects only: `bench/stars/star_model.py` |
| **Linking** sightings from different dates | | HelioLinC, THOR, digest2 | | not run | |

## What each comparison taught
- **Orbits.** find_orb gives errors about 1.2 to 1.5 times wider than ours for few positions, on purpose. Without that factor they are the same. layup needed a rough starting orbit in about one case in five; ours did not. A second orbit program of ours went to a plainly wrong orbit for A14 when started blind; the reports do not use it for A14.
- **Positions.** Faint asteroids all seem to lie 0.02 arcsec east of JPL's places, in our programs and in the outside ones. Asteroids of V 17.5 to 20 on the same kind of images do not. So nothing needs correcting. The test can miss a difference in scatter of up to about 20%.
- **Search.** For slow objects our program needed about 15 CPU seconds, KBMOD's own processor code about 9,000 (estimated from a rate; it is written for graphics cards). KBMOD's outlier filter did not help our list.
- **Star removal.** The public programs keep about 90% of a slow object's light, ours 44%. But they leave slow changes of the stars, which add up along a track. They were made for other work: sudden events and light curves of stars.
- **TGLC before our cleaning** gains a little: about 8 to 10% in S/N per object in ordinary fields. The measure in our first rules did not show it, a measure chosen later did; so a rule with that measure was pushed first and tested on Sector 9 camera 1 chip 4. It passed; 41 of 55 planted objects gained, and so did all three known objects there (S/N 10.4 to 11.8, 10.3 to 12.1, 9.6 to 11.9). Not tested: whether false signals grow as well. It costs 3 to 4 core hours a chip, where ours takes minutes.

## How to switch
**Nothing has to change in the search or in the reports.** What can be used now:
- **Check any orbit:** install layup once (`uv pip install layup`, then `layup bootstrap`), then `LAYUP_PYTHON=... python bench/orbits/outside_check.py positions.psv`. A difference from ours of more than 0.1 of the error needs a reason. Test: `--test`, about 20 seconds.
- **Check positions:** `bench/positions/outside.py` with SExtractor, PSFEx and SCAMP from conda-forge; about 10 seconds per chip.
- **TGLC star model in second looks at single objects:** call `remove_stars` in `bench/stars/star_model.py` on a block of 3 hour means (128 pixels plus a margin of 11, with the Gaia stars of the block), then run `search/clean.py` on its output. Test: `test_star_model.py`, 6 seconds. MIT License, credit to Han & Brandt 2023. Before it goes into the search it needs a full run, forward and reversed.

## Not run, and why
- **KBMOD on a graphics card** or with its neural network: no such card here, no network trained for TESS.
- **tess-tno-shift-stack** works on cut-outs of 19 pixels, too small for most of these speeds: tried in part, no verdict. **tess-trans-neptune-recoveries** follows known objects; its wider search needs a package that is not public there.
- **Linking.** HelioLinC and THOR join short tracks within weeks; ours joins two sectors months or years apart. A fair test needs its own design. OpenOrb, digest2 and STELLA were not run either.
- **The fast range** (6 to 18 pixels a day) was not compared.

## Doubts
- Small samples: two TESS chips (three for the TGLC test), 14 known distant objects (none nearer than 30 au, so nothing like A14 or A24), a few dozen asteroids.
- JPL's orbits rest partly on the same positions of the 14 objects. The test with known noise does not have this fault.
- The planted objects share their star shape with our search. The weights in the star-removal test follow our own steps; with plain weights the order stayed the same.
- "No difference shown" is not "equal".

Details: `bench/orbits`, `bench/positions`, `bench/search`, `bench/stars`, each with a README. Outside programs, licenses and credit: `bench/THIRD-PARTY.md`.
