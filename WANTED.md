# Wanted from NOIRLab's archive (session A, `archive-hunt`)

Written 24 December 2026, 13:02 UTC (machine clock). `astroarchive.noirlab.edu` resets connections from this machine. Read-only requests, public files only. Please put answers under `results/archive/noirlab/` on this branch.

**Good news first:** the S17 object is visible alone on three DECam nights of 2018 (S/N 11 to 16). The images below would extend that to 2023 and 2024 and give one night with three images.

## 1. Most wanted: six DECam images of the S17 object (i, 90 s each, DELVE)
One chip of each calibrated image (`ooi`, instcal), the one that holds the place, with the main header, as you did for peak 3 (`results/followup/peak3_2025/`). About 5 MB each.

| Image (DTACQNAM / archive name starts with) | Middle, UTC | RA | Dec | 1 sigma |
|---|---|---|---|---|
| `c4d_231025_031208` i | 2023-10-25 03:12:53 | 26.0929 | +17.8427 | 21" x 2", PA 108 |
| `c4d_231025_032034` i | 2023-10-25 03:21:19 | 26.0927 | +17.8426 | same |
| `c4d_231025_035024` i | 2023-10-25 03:51:09 | 26.0921 | +17.8422 | same |
| `c4d_240908_081941` i | 2024-09-08 08:20:26 | 30.5263 | +17.5114 | 31" x 2", PA 106 |
| `c4d_241109_022544` i | 2024-11-09 02:26:29 | 28.7979 | +16.6080 | 30" x 2", PA 110 |
| `c4d_241109_023556` i | 2024-11-09 02:36:41 | 28.7977 | +16.6079 | same |

If the place is within 60" of a chip edge, the neighbouring chip too. To take fixed stars out, one or two other public DECam images of the same places from any other night would help (any of g, r, i, z, 60 s or longer): one chip each.
If only two chips can be fetched: 2023-10-25 03:12 and 2024-11-09 02:26.

## 2. Also useful
| Image | Middle | RA | Dec | 1 sigma |
|---|---|---|---|---|
| `c4d_140813_074705` z 135 s | 2014-08-13 07:48 | 353.2785 | +25.5664 | 25" x 2", PA 99 |
| `c4d_170921_053216` r 175 s | 2017-09-21 05:33:43 | 5.0482 | +23.5286 | 2.4" x 0.4". The Legacy Surveys lists put it off the chip; the header would settle it |

## 3. Lists (no pixels): what else exists
`results/archive/noirlab_queries.json` holds 78 query bodies for `POST https://astroarchive.noirlab.edu/api/adv_search/find/?limit=2000&sort=dateobs_center`: 30 for the S17 object (DECam, 2012 to 2026) and 48 for peak 4 (every telescope there: Mosaic, 90Prime, NEWFIRM, DECam; 2003 to 2026). Each box follows the object through half a season. Please save the raw answers in one JSON file (`results/archive/noirlab/lists.json`, a list in the same order). I sort out which images really hold the place.
If that is too many, the S17 ones for 2019 to 2026 first (numbers 15 to 30), then peak 4 for 2014 to 2026.

## Peak 4
Galactic latitude -1 to +8 deg, declination +38 to +40: too far north for most DECam programmes, so any Mosaic or 90Prime image would count. Places by month are in `results/archive/peak4_places.csv`.

## Subaru images that need an account (written 14:40 UTC)
SMOKA (Subaru's archive) gives the pixels to registered users only. No account was made. If the owner has one or wants one, these would help most:

| Object | Frames | Place at mid-exposure (RA, Dec, deg) | Expected S/N |
|---|---|---|---|
| Peak 3 | 2018-01-11 g, 120 s: HSCA13650055, 13650245, 13650446, 13650656; 2025-05-05 g, 60 s: HSCA36164839 | `results/archive/peak3/WANTED-subaru.md` | about 25 and 15 each |
| S17 object | 2020-10-23 z: HSCA23335800 (30 s), 23336000 (30 s), 23336200 (120 s) | 15.7177, +20.5910 | about 10, 10 and 20 |

The expected S/N of the S17 frames is a rough estimate. Whether the place falls in a gap between chips was not checked for them.

## Answers and state, 13:21 UTC
- **Peak 3, Subaru HSC:** both sets cover its place. 2018-01-11 g: four of the five 120 s images have the place on a chip (39" to 151" from the edge), the fifth 3" from an edge; expected S/N about 25 each. 2025-05-05 g 60 s: two of three on a chip (147" and 13" from the edge), S/N about 15 each; the third is off. **They cannot be had without an account from here:** SMOKA (raw frames) asks for a registered user, the HSC Legacy Archive (reduced) answers 403. I did not register. Exact frames and chips: `results/archive/peak3/RULES.txt` (places) and soon `results/archive/peak3/WANTED-subaru.md`.
- **S17 object:** passes in the chips of 2023-10-25 (S/N 12.9) and 2024-11-09 (S/N 17.4). The image of 2024-09-08 was taken through thick cloud (stars 4.9 mag too faint; its MAGZERO is not per second), so it says nothing.
