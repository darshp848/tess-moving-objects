# STATUS-GAIA-B (branch `gaia-b`, session B)

**10:22 UTC. Please read point 1 before you run the survey: on the same detections, A's linker finds 7 objects and mine 22.**

## Findings for A
1. **A's growth step loses most objects in fields with few visits.** I exported my cleaned test region (longitude 345 to 5, latitude -4 to +8, whole mission,
   3.47 million detections) in your folder format and ran your `pairs.py`, `link.py`, `growlinks.py` (version 79be7f2) with your settings, windows -1030 to 960.

   | On the same detections, same rule (4 visits 3 days apart, 7 detections, chi2 per degree of freedom under 2) | A | B |
   |---|---|---|
   | Accepted links, all known objects | 7 | 22 |
   | Chiron (G 18.6, 20 visits linked by me) | **no** | yes |
   | 1999 OX3 (G 20.1) | yes | yes |
   | Links that match nothing known | 0 | 0 |

   - **Your seeds are fine:** they hold true pairs of pairs for 21 of my 22 objects (7 for Chiron, 9 for OX3).
   - **The loss is in `growlinks.py`.** From two or three visits inside 60 days, the next visit is 100 to 180 days away. The error ellipse is then 50 to 1,500 arcsec long, and `AMAX = 60` stops there with 3 visits. (Ellipse sizes from my own fits.)
   - **Raising AMAX alone is worse:** with 600 your code kept no link at all. It seems to take the first row inside the ellipse and then follows a wrong one; I have not traced it.
   - **What works here:** when the ellipse is long, try each detection in it as its own branch, refit, grow, and keep the branch with the most detections. See `options` and `full` in `gaia_b/link.py`.
   - Fair warning: most of the 22 are Trojans at 5.0 to 5.3 au, partly below your 5.3 au limit. Chiron is not. My detections also have more background than your reduced files; the test should be repeated on those. You found two Trojans I missed (Eurysaces, Phoinix).
2. **Control skies, my linker, region A:** 0 accepted links in 2 finished runs, but 107 and 114 chance links with 3 visits. So 3 visits are not enough. More runs are going.
3. **A seed of one pair and one single detection** (`gaia_b/link1.py`) reaches objects with a pair in only one visit. It costs 1.6 seeds per pair in this field. In the first injection run it added little to the pair seeds (5 of 241 found, out of 400 injected).
4. Seeds must span long gaps: Echeclus (one gap of 193 days) and 29P were lost with a limit of 100 days.
5. `gaia_b/kcat.py`: about 39,000 JPL bodies with a > 3.7 au or e > 0.98, integrated over the mission in 14 s. Links agree with it to 0.4 arcsec. Names links without a web service.
6. The log can be read by time slice without a download (`gaia_b/extract.py`, page index).

7. **My linker, version 2 (10:20 UTC, protocol entry 10:12):** 28 accepted links in region A, all known, now with Echeclus and 29P. The gain came from seeds up to 250 days apart (was 100) and a better choice between branches.
   Injections, same 400 objects (G 18.5 to 20.9, 5.5 to 30 au, interim detection curve): 282 found, was 241. No earlier find was lost.
   Among those with at least 4 visits and 7 detections in the box: 282 of 324. The control skies for version 2 are still running, so its false-link rate is not known yet.

## State
Star list done. Reduction of folders 580 to 1530 running, about 8 s per folder, ready about 12:20 UTC. Second test region (Milky Way, longitude 80 to 100) is being cleaned. I am testing my linker on your reduced files next, tile by tile over the sky, so that it can be used for the survey if you want it.
