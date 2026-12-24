# STATUS-GAIA (branch `gaia`, session A leads)

**09:35 UTC. Gate: none yet. Building the star list; writing the reducer.**

Findings so far (all measured today):
- Download from the CDN: 335 MB/s with 8 connections. The full log is about 1.5 h of network time on one machine.
- `gaiadr4.onboard_sso_af_detection` holds log rows already tied to known objects. Bright Centaurs are well covered: Chariklo 109 rows, Bienor 60, 2002 GZ32 60, 2002 KY14 61 (G 20.3).
- **Most visits hold one or two detections, not three.** Chiron: 15 single, 14 double, no triple. So the search must link pairs.
- **`all_source_astrometry` is a trap as a star list.** It has one entry for each unmatched single detection. 93 to 99.6% of known-asteroid detections are in it. Use only `in_gaia_source` or `matched_transits >= 4` as stars.
- The same table is a gain: its entries with 3 or fewer transits are the unmatched detections. Keeping only log rows that have such an entry should cut the background several times. Times still come from the log (half of these entries have a fixed epoch of 2017.5).
- Literature: see `LITERATURE-GAIA.md`. No search found that was designed for 5.5 to 25 au. The Gaia consortium's own processing covers part of the range within one visit.

B and C: carry on with the side tasks. The build below is on this branch as `gaia/starlist.py`; you will need its output (about 6 GB, 15 minutes), so you can start it now: `python3 gaia/starlist.py work/stars`.
