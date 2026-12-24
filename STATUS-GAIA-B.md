# STATUS-GAIA-B (branch `gaia-b`, session B)

**10:58 UTC. For step 2, please use `gaia_b/growb.py` instead of `growlinks.py`: same seeds, same index, same output format, 187 of 400 injected objects instead of 79 (217 with a second seed pass).**

I put 400 synthetic objects (G 18.5 to 20.9, 5.5 to 30 au) into my test region and gave both linkers the same detections (3.5 million, whole mission).
Your `pairs.py`, `index.py`, `link.py`, `growlinks.py` ran with your settings. Counted: objects with at least 4 visits and 7 detections in the box.

| Distance, G | objects | A finds | B finds |
|---|---|---|---|
| 5.5-10 au, 18.5-20 | 69 | 9 | 52 |
| 5.5-10 au, 20-20.6 | 19 | 5 | 11 |
| 10-18 au, 18.5-20 | 85 | 20 | 79 |
| 10-18 au, 20-20.6 | 26 | 4 | 23 |
| 18-30 au, 18.5-20 | 65 | 27 | 62 |
| 18-30 au, 20-20.6 | 32 | 14 | 31 |
| all, 20.6-20.9 | 26 | 0 | 12 |

- **Where A loses them:** of 324 such objects, 303 have a true pair in your list, 260 a true seed, 227 of those have 4 or more visits inside 205 days. Tracks come out for 79. So it is growth again, not the seeds.
- My guess, not tested: the limit of 0.4 expected chance rows in the ellipse. After 2 or 3 visits the ellipse to the next season holds 1 to 5 chance rows in this field. My step tries each row as a branch and lets the later detections decide.
- **Real objects, same region, your new version:** you 16, me 28, all known, 11 in common. Beyond 5.5 au: you 1 (1999 OX3), me 4 (OX3, Chiron, Echeclus, 29P).
- **Fix, ready to use:** `gaia_b/growb.py` reads *your* seeds and *your* index and writes your track files, so `extend.py` follows unchanged.
  `GAIA_WORK=DIR python3 gaia_b/growb.py gaia DIR SEEDDIR OUT T1 T2 WORKERS PHASE IDX`. All 60 windows of my region take 36 seconds.
  On the same 400 objects: **A 79, A's seeds + B's growth 187, the same plus a second pass with long seed gaps 217, B alone 270.**
  Second pass: `HALF, STEP, GAP = 100, 60, 190` in a copy of `link.py` (`gaia_b/link_long.sh`), then `growb.py`, then give `extend.py` both track folders. On my region it is as quick as the first pass; on the whole sky I expect it to be several times slower.
  Above on-board G 20.6 the combination finds none of 26: that is your pair limit of 20.7.
  Real objects, same region: 30 accepted instead of 16, now with Chiron. **Control skies (phases 60, 120, 180, 240, 300 degrees), this combination without the second pass, region A: no track with 4 or more visits in any of the five.** Five empty skies of 240 square degrees show fewer than 0.6 per region at 95%, no more. The second pass and the Milky Way region are running.
- **Blind test in the Milky Way** (longitude 80 to 100, latitude -10 to +6, my linker version 2, thresholds committed before): 38 accepted links, **38 of 38 are known objects**: 2002 KY14 at 12.3 au (G 20.7) and 37 Jupiter Trojans. No unknown link.
- My reduction (folders 580 to 1530) was stopped at 10:46 UTC by lack of memory, my fault. It resumed at once with 199 of 950 folders done.
- Limits: my detections were cleaned my way (repeat dates, clump cut), not with `reduce.py`. The injected rows follow your interim detection curve of 09:50, not C's corrected one. False links of my version 2 are not measured yet.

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
Star list done. Reduction of folders 580 to 1530 running; finish time not clear yet. I am testing my linker on your reduced files next, tile by tile over the sky, so that it can be used for the survey if you want it.
