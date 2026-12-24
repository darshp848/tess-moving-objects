# Pair E in DECam images: no star-like source at the predicted places

Written 24 December 2026, 18:24 UTC. **A fourth sector (S106 1-2) came later: see the last entry.** Pair E (A18 in the lead's list) is one orbit through three TESS sectors: S28 1-1, S68 1-2 and S96 1-1.

**Result.** Eleven DECam images of eight nights (2017 to 2021) were searched. None shows it. **The ground images count strongly against a star-like object as bright as TESS says on this orbit. They do not prove that it is absent.**
- An object of V about 21.6 would be missed in both wide looks with a chance of 4%. With all nights the chance is 2.2%. For V about 22.1 the numbers are 2.4% and 1.6%.
- These numbers use the orbits allowed by the wider TESS errors (13" per sector) and the measured shares of planted stars found. They assume that misses on different nights are independent, and that one orbit links the three TESS peaks.
- The images say less about a spread-out source: see below.

**Status: linked candidate in three TESS sectors, not confirmed from the ground.** No night passed. There is no measured position from the ground.

## Orbit used
Measured from the Sun, at JD 2459074.5 (August 2020). Ranges hold 95% of 2000 orbits.

| | 5" error per sector | with 13" more per sector and axis |
|---|---|---|
| distance, au | 24.20 (24.11 to 24.30) | 24.20 (24.11 to 24.29) |
| perihelion, au | 22.86 (22.76 to 22.97) | 22.85 (22.74 to 22.98) |
| e | 1.000 (0.977 to 1.026) | 1.000 (0.976 to 1.024) |
| tilt, deg | 27.051 (27.045 to 27.057) | 27.051 (27.038 to 27.065) |
| node, deg | 76.253 (76.230 to 76.275) | 76.255 (76.187 to 76.321) |

- About half of the orbits are slightly unbound measured from the Sun. The size of the orbit is not measured. Worker M's fit measured from the center of mass gives 5% unbound.
- The orbit was not refined, because no ground position passed.
- The 13" comes from the review `assistant/uncertainty/trail.md` (Break 1): the TESS sky map can be off by that much at some places.

## Star-like source, wide regions (13" errors): the main test
The rule was pushed at 18:08 UTC, before the look (commit 2afae1a4).

| exposure | band | sigma, arcsec | limit | sources in region | passing | shifted regions passing | planted stars found (band magnitude: share) | excluded at 80% or more |
|---|---|---|---|---|---|---|---|---|
| c4d_170604_102648 | r | 26.4 x 91.1 | 23.33 | 220 | 1 | 0 of 200 | 21.0: 80%; 21.5: 86%; 22.0: 92%; 22.5: 88%; 23.0: 68% | V 22.7 |
| c4d_211119_004953 | z | 9.6 x 21.7 | 22.69 | 5 | 0 | 0 of 200 | 20.7: 88%; 21.2: 86%; 21.7: 92%; 22.2: 92%; 22.7: 52% | V 22.5 |

- **19 November 2021, z: empty.** No source passes, down to the limit. Planted stars are found at 86 to 92% from z 20.7 to 22.2. A star-like object is excluded there to V 22.5. The TESS brightness gives about V 21.7 for that date (V 21.5 in August 2020, scaled with distance).
- **4 June 2017, r: no pass in the main range** (r 20.5 to 22.1). Planted stars are found at 80 to 92% from r 21.0 to 22.5. A star-like object is excluded there to about V 22.3, the end of the main range, and to V 22.7 with the faint range, where only the source of the next point is left. The TESS brightness gives about V 21.3 for that date.
- **One faint source passed the star-like points in June 2017 and failed the chance rule.** r 23.28, S/N 5.1, RA 305.641546 Dec -38.901310. In 144 of 200 shifted regions a source passes as well; at most 8 were allowed. It is also about 2 mag too faint. It is not evidence for pair E.
- V is worked out with the colors of the Sun (V = r + 0.18, z + 0.32, i + 0.29). A redder object is brighter in these bands, so the limits are on the careful side. For g the careful side is a red object: V = g - 0.6.
- The narrow regions had been looked at before, so this look was not fully blind.
- **Sources in the regions that failed on width or brightness alone were checked too.** November 2021: 3, all there on other nights. June 2017: 89, of which 87 are there on other nights. The other two look like cosmic rays. One (r 20.73) is a streak with pixel flag 5. The other (r 21.18, RA 305.693949 Dec -38.899286) has no flag, but it covers 2 to 3 pixels, 0.35 of the width of a star, much sharper than any star in this image.

## Star-like source, narrow regions (5" errors): all nights
These regions may be too small. They hold 33 to 55% of the wider set of orbits, so a miss here counts less.

| exposure | band | sigma, arcsec | limit | sources in region | passing | shifted regions passing | planted stars found (band magnitude: share) | excluded at 80% or more |
|---|---|---|---|---|---|---|---|---|
| c4d_170604_102648 | r | 11.1 x 38.6 | 23.34 | 39 | 0 | 0 of 200 | 21.0: 79%; 21.5: 84%; 22.0: 62% | none at 80% |
| c4d_170605_052657 | z | 11.0 x 38.5 | 21.72 | 22 | 0 | 0 of 200 | 20.7: 71%; 21.2: 70%; 21.7: 40% | none at 80% |
| c4d_170703_095434 | g | 9.4 x 35.7 | 23.61 | 21 | 0 | 0 of 200 | 21.6: 90%; 22.1: 86%; 22.6: 81% | V 22.0 |
| c4d_170808_014010 | z | 9.1 x 33.5 | 21.88 | 28 | 0 | 0 of 200 | 20.7: 81%; 21.2: 63%; 21.7: 38% | V 21.0 |
| c4d_170808_032311 | z | 9.1 x 33.5 | 21.91 | 28 | 0 | 0 of 200 | 20.7: 51%; 21.2: 51%; 21.7: 45% | none at 80% |
| c4d_170808_070206 | z | 9.1 x 33.5 | 20.23 | 11 | 0 | 0 of 200 | 20.7: 2%; 21.2: 0%; 21.7: 0% | none at 80% |
| c4d_191107_012713 | i | 5.5 x 16.7 | 22.89 | 6 | 0 | 9 of 200 | 20.8: 86%; 21.3: 90%; 21.8: 85% | V 22.1 |
| c4d_191107_015141 | i | 5.5 x 16.7 | 22.54 | 4 | 0 | 1 of 200 | 20.8: 89%; 21.3: 87%; 21.8: 67% | V 21.6 |
| c4d_201125_012857 | i | 4.2 x 16.3 | 22.75 | 6 | 0 | 0 of 200 | 20.8: 63%; 21.3: 74%; 21.8: 76% | none at 80% |
| c4d_210922_040702 | z | 3.6 x 12.8 | 22.11 | 1 | 0 | 0 of 200 | 20.7: 84%; 21.2: 84%; 21.7: 76% | V 21.5 |
| c4d_211119_004953 | z | 3.5 x 18.5 | 22.69 | 1 | 0 | 0 of 200 | 20.7: 94%; 21.2: 87%; 21.7: 95% | V 22.0 |

- **No night passed.** July 2017 (g), November 2019 (i, two images) and November 2021 (z) are deep and clean.
- 22 September 2021 (z) is empty too: 76 to 84% of planted stars are found, to a limit of z 22.1.
- 5 June 2017 (z) reaches z 21.72. That is short of the 21.8 asked, so it does not count.
- 8 August 2017 is weak: 38 to 81% found, and the third image is too shallow. A bright star lies in the region.
- 25 November 2020 is weak: an i 15.8 star lies 8" from the place, and only 63 to 76% of planted stars are found.
- In image c4d_191107_012713 9 of 200 shifted regions hold a passing source, one more than allowed. A single pass there would not have counted.
- "Excluded" means: if the object lies in the region. It is the faintest planted star up to which at least 80% are found.

## Spread-out source: mostly not excluded
TESS pixels are 21" wide. A source with a broad halo could look like a point in TESS and be missed by a search for stars.

| exposure | regions | 5-sigma limits by width | region hidden | passing | shifted regions passing | planted broad sources found |
|---|---|---|---|---|---|---|
| c4d_170604_102648 r | wide | 1.1": 23.4, 2.5": 22.4, 4.0": 21.8, 6.0": 21.1, 10.0": 20.3 | 19% | 6 | 200 of 200 | 4" r 20.0: 12 of 12; 4" r 20.5: 12 of 12; 4" r 21.0: 11 of 12; 4" r 21.5: 11 of 12; 10" r 20.0: 11 of 12; 10" r 20.5: 0 of 12; 10" r 21.0: 2 of 12; 10" r 21.5: 0 of 12 |
| c4d_211119_004953 z | wide | 0.8": 22.7, 2.5": 21.3, 4.0": 20.7, 6.0": 20.1, 10.0": 19.3 | 10% | 0 | 34 of 200 | 4" z 19.7: 16 of 16; 4" z 20.2: 16 of 16; 4" z 20.7: 6 of 16; 4" z 21.2: 0 of 16; 10" z 19.7: 0 of 16; 10" z 20.2: 2 of 16; 10" z 20.7: 1 of 16; 10" z 21.2: 0 of 16 |
| c4d_170604_102648 r | narrow, shares too high | 1.1": 23.4, 2.5": 22.4, 4.0": 21.8, 6.0": 21.3 | 19% | 0 | 34 of 200 | 4" r 21.0: 11 of 12; 4" r 21.5: 10 of 12 |
| c4d_170703_095434 g | narrow, shares too high | 1.6": 23.7, 2.5": 23.2, 4.0": 22.6, 6.0": 22.1 | 19% | 0 | 0 of 200 | 4" g 21.6: 10 of 12; 4" g 22.1: 11 of 12 |
| c4d_191107_012713 i | narrow, shares too high | 1.0": 22.9, 2.5": 21.8, 4.0": 21.3, 6.0": 20.7 | 18% | 0 | 24 of 200 | 4" i 20.8: 11 of 12; 4" i 21.3: 3 of 12 |
| c4d_191107_015141 i | narrow, shares too high | 1.4": 22.6, 2.5": 21.9, 4.0": 21.3, 6.0": 20.8 | 16% | 0 | 59 of 200 | 4" i 20.8: 11 of 12; 4" i 21.3: 5 of 12 |
| c4d_201125_012857 i | narrow, shares too high | 1.2": 22.8, 2.5": 21.9, 4.0": 21.2, 6.0": 20.7 | 32% | 0 | 32 of 200 | 4" i 20.8: 12 of 12; 4" i 21.3: 4 of 12 |
| c4d_211119_004953 z | narrow, shares too high | 0.8": 22.7, 2.5": 21.3, 4.0": 20.7, 6.0": 20.2 | 5% | 0 | 13 of 200 | 4" z 20.7: 6 of 12; 4" z 21.2: 1 of 12 |

- **November 2021:** no peak at any width in the region. **June 2017:** 6 peaks in the region pass the points of the rule, but so does at least one in all 200 of 200 shifted regions. The rule fails on chance. The 6 peaks are the two cosmic rays above and the source of r 23.28, seen at several smoothing widths.
- In most other images more than 8 of 200 shifted regions pass as well, so a pass would not have counted there. None passed.
- **4" wide, round:** 80% or more are found to r 21.5 in June 2017 (V 21.7) but only to z 20.2 in November 2021 (V 20.5). So at the brightness of TESS it is excluded in June 2017 and **not** in November 2021.
- **10" wide, round:** found only to r 20.0 in June 2017 (V 20.2), and at no brightness tried in November 2021 (z 19.7 and fainter). So at the brightness of TESS it is **not excluded on either night**.
- Planted broad sources of i 19.8 and 20.3 were counted as found also when they came out up to 1 mag brighter than the range of the rule.

## Is it a known object?
- **JPL service (sb_ident), 24 December 2026, asteroids and comets.** S28 place (V to 24): nearest 6107 at 525" (V 16.7). S68 place: nearest 873421 at 586" (V 21.5). S96 place (V to 24): only 671483 (2014 MK13), V 20.2, 604" away and moving 27"/h, against about 4.3"/h for the peak. None fits.
- **Minor Planet Center file and JPL comets.** Ten distant orbits lie within 1.6 deg of the tilt and 2.8 deg of the node. The nearest is (668381) 2011 WJ157 (i 27.07, node 76.41). JPL puts it at RA 106 to 118, Dec +35 to +37 and 39 au on the three dates. It is another object. Every comet within 4 deg of the tilt and 6 deg of the node has its perihelion inside 3 au.
- **3,117 reported orbits (supp.json.gz) and Han et al. 2026:** the five nearest planes belong to orbits of 38 to 49 au with e up to 0.26. None fits.
- A search that finds no match does not show that an object was never reported.

## Checks that passed
- My predictor against JPL Horizons for three distant objects on 8 dates from 2013 to 2025: difference below 0.001".
- The orbit cloud gives back the TESS tracks it was made from.
- Known asteroids were found by the same code in image A: 674675 (V 21.8) at S/N 14.7, 0.22" from the JPL place, and 745321 (V 22.0) at S/N 10.0, 0.50" off.
- The same code picked out the known asteroid 415319 (2013 HZ14) in image E without being told of it (i 20.95, 0.12" from the JPL place).
- **The way of linking can work.** It gave TNO-4 of Han et al. 2026 in four sectors with the published orbit, and pair A was found in DECam images at places predicted from TESS (worker M, `STATUS-M.md`). That does not rescue pair E.

## What failed or went wrong
- **One of my processes used 5.1 GB and was killed by the kernel at 17:18 UTC.** My limit was 2 GB. Another used about 6 GB and I stopped it. The survey run was not hit. The limit was then set to 1 GB for all my jobs. Two later runs of the broad search reached 1.07 and 1.10 GB, and for part of the first a paused job of mine held 0.34 GB more.
- **The difference test of image A is not valid.** The subtraction kernel came out near zero, so nothing was subtracted. No number from it is used.
- **The first broad-source test gave shares that are too high** (background boxes of 17", sources put in after the background step). The wide looks correct this. The other nights were not run again.
- **Planted stars were added after the background had been measured.** For sources this small the effect should be small. It was not measured.
- **The first rule used the DR10 catalog to reject sources.** That was wrong, because DR10 was made from some of these same images. It was changed at 17:45 UTC, before the looks at the three-sector places.
- The first looks (two-sector regions, images A to E) gave no pass either. Their numbers are in the rules file.
- The spot of g 19.7 in the July 2017 image, 9" from the narrow middle, is a cosmic ray: 0.27 star widths wide, pixel flag 5.

## What was not checked
- **Images that could not be reached.** CADC lists 45 more exposures near the orbit from 2014 to January 2026 (all in the rules file). The NOIRLab archive (`astroarchive.noirlab.edu`) resets the connection. The narrow region is smallest in two i images of 23 August 2024 (sigma 3.5" x 3.9"). They would be the best next test.
- The TESS sky-map error on these three CCDs was not measured. The 13" is taken from another place.
- Wide regions were used on two nights only, as planned. The other nights have narrow regions only.
- The test for fainter sources (entry of 18:04) was run on the two wide looks only, not on July 2017 and November 2019.
- Objects much redder or bluer than the Sun, strongly variable, or broader than 10" were not tested.
- Whether a fault of the camera can make three peaks that follow one orbit was not tested here.
- 15 April 2017 (z) was not looked at.

## Files
- Rules with all dated entries: `results/followup/m_pairE_rules.txt`.
- Scripts: `results/followup/code/m_pairE/`. Wide looks: `cloud13.py`, `reg13.py`, `look6.py`, `look7.py`, `chkw.py`, `miss.py`.

## Entry 24 December 2026, 18:47 UTC: four TESS sectors, places only
Worker M reports the peak in a fourth sector: S106 1-2 slow (692.99, 760.66), z 14.9, V about 22.05, within 1 px of the place written before (`results/part-epoch2/s0106_1_2_slow.json`). No pixels were opened for this entry. Two new clouds of 2000 orbits each go through all four sectors.

| | 5" error per sector | with 13" more per sector and axis |
|---|---|---|
| distance (August 2020), au | 24.22 (24.16 to 24.28) | 24.19 (24.11 to 24.28) |
| perihelion, au | 22.88 (22.80 to 22.95) | 22.84 (22.73 to 22.96) |
| e, from the Sun | 1.006 (0.995 to 1.018) | 1.001 (0.985 to 1.018) |
| tilt, deg | 27.053 (27.049 to 27.056) | 27.052 (27.043 to 27.062) |

**Where the new clouds put the object, against the regions already searched.** Sigma is short x long axis. "Offset" is the distance from the middle of the searched region. "Inside" is the share of the new cloud in that region.

| exposure, searched region | cloud | RA, Dec | sigma, arcsec (PA) | offset | inside |
|---|---|---|---|---|---|
| c4d_170604_102648 r, wide | 5" | 305.67061 -38.90913 | 9.2 x 24.3 (101) | 8.5" | 100% |
| | 13" | 305.66756 -38.90765 | 23.6 x 66.3 (99) | 16.9" | 98.5% |
| c4d_211119_004953 z, wide | 5" | 325.00600 -39.12903 | 3.4 x 9.3 (100) | 8.4" | 100% |
| | 13" | 325.00338 -39.12859 | 9.4 x 15.8 (100) | 0.9" | 97.7% |
| c4d_170703_095434 g, narrow | 5" | 304.87819 -39.40801 | 8.2 x 25.8 (99) | 15.7" | 98.7% |
| | 13" | 304.87383 -39.40702 | 22.7 x 68.4 (97) | 28.2" | 46% |
| c4d_191107_012713 i, narrow | 5" | 314.09075 -39.84777 | 5.2 x 14.6 (97) | 3.1" | 97.1% |
| | 13" | 314.08678 -39.84731 | 14.7 x 29.1 (95) | 8.0" | 46% |

- **More than 95% of both new clouds lies inside each wide region that was searched.** 96.8% of the 13" cloud lies inside both at once, and all of the 5" cloud. No new search is needed for these two images.
- The narrow regions of July 2017 and November 2019 cover the 5" cloud. They cover less than half of the 13" cloud.
- **Chance that a star-like object was missed in both wide looks** (shares of planted stars found as measured on 24 December, 32 of 37 and 32 of 37 for V 21.6, 24 of 26 and 34 of 37 for V 22.1):

| | three sectors, 13" (before) | four sectors, 5" | four sectors, 13" |
|---|---|---|---|
| V about 21.6 | 3.9% | 1.8% | 2.8% |
| V about 22.1 | 2.4% | 0.6% | 1.5% |

- **So the fourth sector makes the case against a star-like object on this orbit a little stronger, not weaker.** The TESS peaks and the ground images still disagree. This entry does not explain why. What was said above about broad sources stays: 10" wide at the brightness of TESS is not excluded on either night.
- Doubts: the shares found come from planted stars spread over the wide regions, not only near the new places. They rest on 26 to 37 stars each. Misses on the two nights are taken as independent. A shift of the sky map that changes within a sector is not in the clouds.
- Checks: the first three tracks are unchanged. My copy of the linker gives M's chi-square for four sectors (21.65 for 11). Both clouds return all four TESS places within 7".
- Status is unchanged from the ground: no night passed.
- Files: `results/followup/m_pairE_four.json`, scripts `tracks4.py`, `cloud4.py`, `cloud4_13.py`, `places4.py` in `results/followup/code/m_pairE/`.
