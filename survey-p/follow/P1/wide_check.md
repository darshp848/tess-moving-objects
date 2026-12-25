# P1 as a wide source on three Mt Lemmon nights

25 December 2026, 03:31 to 03:52 UTC. AI checker session; no astronomer has checked this. Nothing was sent to anyone. Rule: `wide_rule.md`; code: `wide_check.py`.
**Result: no light at P1's place in any circle (chance 0.52 for the whole set). At TESS's brightness this excludes a steady point or a source 5 arcsec wide, makes 10 arcsec unlikely, and does not exclude 20 arcsec.**

## P1, 9 September + 24 September + 4 October 2024
| Radius, arcsec | 3 | 5 | 10 | 20 | whole set |
|---|---|---|---|---|---|
| Highest S/N within 15 arcsec | 2.4 | 1.9 | 2.4 | 2.0 | |
| Middle of 282 other regions | 2.6 | 2.3 | 2.0 | 1.5 | |
| Chance | 0.58 | 0.78 | 0.27 | 0.29 | **0.52** |

Extra, outside the rule, whole set: 9 September alone 0.12; 24 September 0.54; 4 October 0.12; first two nights 0.28; regions of 30 arcsec 0.82 (80 regions); centres from the search orbit instead of `places.json` 0.36. None passes.
The regions do not overlap, but the 20 arcsec circles reach into the next region, so they are not fully independent.

## What could have been seen: planted sources, share found, 59 tries each
| FWHM, arcsec | G 20.8 | **G 21.3** | G 21.8 | G 22.3 | by circle 3, 5, 10, 20 at G 21.3 | G 21.3, place differs between nights* | by the rule |
|---|---|---|---|---|---|---|---|
| point | 100% | **100%** | 100% | 95% | 98, 100, 98, 76% | 98% | excluded |
| 5 | 100% | **100%** | 83% | 22% | 100, 100, 100, 73% | 81% | excluded |
| 10 | 100% | **81%** | 14% | 2% | 27, 81, 93, 63% | 47% | unlikely |
| 20 | 68% | **7%** | 2% | 2% | 2, 5, 46, 46% | 2% | not excluded |

*Extra, outside the rule: scatter of 4, 4 and 10 arcsec per axis on the three nights. The search orbit puts P1 12 arcsec from `places.json` on 4 October, so this case is real. Then 5 arcsec is only unlikely and 10 arcsec is not excluded.
G 21.3 was used for V 21.3. TESS gives V 21.2 to 21.5, which is about G 21.0 to 21.3 for solar colours. The planted sources are smooth Gaussians; a comet has a bright middle and would be easier to see. Changes in brightness are not covered.

## Controls
- **Plate solution:** 25 to 42 Gaia stars per image; median offset at most 0.13 arcsec, taken out; scatter under 0.1 arcsec. Every G zero point scatters by 0.02 to 0.04 mag.
- **Time:** header time and list agree to 0.1 s on all 12 images. Known asteroids in the same images, against JPL: 2019 NX116 (V 21.4) on 9 September, S/N 9.2, within 0.1 arcsec; 334482 (V 19.2) and 584300 (V 21.5, S/N 8.4) on 4 October, within 0.8 arcsec. None usable on 24 September.
- **Okyrhoe** (V 21.1): S/N 12.9 on 10 September 2021 and 9.9 on 11 September, 0.6 to 0.8 arcsec from JPL; together 15.9; chance 0.004, the lowest possible.

## Changes and gaps
- The first run stopped in the Okyrhoe control, before any P1 number. The limit for masking leftovers in the reference stack was corrected then. The Gaia list for 4 October came back empty at first and was asked for again.
- **DECam, 26 August 2024: not looked at.** My step for it failed with a code error twice, and I removed it.
- Shared with the first search: the images, the download code, the Gaia list and `places.json`.
