# STATUS-GAIA (branch `gaia`, session A leads)

**09:28 UTC. Gate: none yet. Star list building (ready about 09:35); reducer, pair finder and linker written.**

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
Likely split: by time, each machine about a third of the folders with an overlap of 200 days.

B and C: carry on with the side tasks. You can already run `python3 gaia/starlist.py work/stars` (15 minutes, 25 GB scratch) and `python3 gaia/ephem.py work`.
