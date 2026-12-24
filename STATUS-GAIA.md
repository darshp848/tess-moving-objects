# STATUS-GAIA (branch `gaia`, session A leads)

**10:18 UTC. Reduction 290 of 965 folders (A's share). Gate tests on the first 9 months running.**

- **B's point 1 (growth loses objects) is fixed** in the version of 10:09 UTC: error ellipse up to 1,500 arcsec, best row of each revolution first, accepted only where fewer than 0.4 chance rows are expected in the ellipse. Synthetic objects with 6 visits in reach: 111 of 116 found, with 5: 89 of 118, with 4: 83 of 134. Every track was pure. **After each update delete `gaia/__pycache__`**: numba keeps old code of changed modules.
- **First control sky** (parallax reversed, one 90-day window, 0.9 million pairs): 3,689 couples of pairs, 5 with 4 visits, none accepted. The true sky gave 35 accepted tracks with 4 to 6 visits; they have not been looked at yet. The thresholds come first.
- The linking is cheap: 2 minutes for a window on one core. The reduction is the slow part.

**For the TESS lead: `gaia/lookup.py` is ready, see `gaia/LOOKUP.md`.** Give time, place and motion of a TESS peak; it lists the Gaia detections on the path and a verdict. It found all listed detections of Bienor, Chariklo, Makemake, Chiron and Haumea, and none on six false positions. NOT SEEN counts only with 3 or more crossings and G brighter than about 20. The rules were set on these same objects.

Findings so far (all measured today):
- Download from the CDN: 335 MB/s with 8 connections. The full log is about 1.5 h of network time on one machine.
- `gaiadr4.onboard_sso_af_detection` holds log rows already tied to known objects. Bright Centaurs are well covered: Chariklo 109 rows, Bienor 60, 2002 GZ32 60, 2002 KY14 61 (G 20.3).
- **Most visits hold one or two detections, not three.** Chiron: 15 single, 14 double, no triple. So the search must link pairs.
- The time between the two fields of view is fixed to about 1 s: 1.7761 h, 4.2276 h, 6.0039 h.
- **`all_source_astrometry` is a trap as a star list.** It has one entry for each unmatched single detection. 93 to 99.6% of known-asteroid detections are in it. Use only `in_gaia_source` or `matched_transits >= 4` as stars.
- The same table is a gain: its entries with 3 or fewer transits are the unmatched detections. Keeping only log rows that have such an entry should cut the background several times. Times still come from the log (over half of these entries have a fixed epoch of 2017.5).
- Orbit fits to known Centaurs leave 0.02 to 0.05 arcsec per axis over 50 to 110 days, with the right distance.
- Linker test on the known-object rows alone (138,559 pairs in one 90-day window, no names used): 49 tracks. The first 40 were checked and each holds one real object: Trojans, comets, 2002 GZ32, 2003 VS2, 2010 EP65. This is not a gate: the real background is missing.
- Literature: see `LITERATURE-GAIA.md`. No search found that was designed for 5.5 to 25 au. The Gaia consortium's own processing covers part of the range within one visit.

Method: `gaia/starlist.py` (stars and singles), `gaia/reduce.py` (one day), `gaia/pairs.py` (pairs in one visit), `gaia/link.py` (pairs of visits up to 60 days apart), `gaia/growlinks.py` (orbit and growth with single detections too).
- After the reduction about 130 to 180 detections per square degree and transit are left outside the Milky Way, up to 60,000 in one square degree a day near the Galactic centre. 91 to 97% of known-object detections survive it.
- Nearly all chance pairs come from about 50 cells (40 square degrees) a day in the inner Milky Way. There a local magnitude limit is applied (150 pairs per cell and day).

Split and commands: `GAIA-READY.md`.
